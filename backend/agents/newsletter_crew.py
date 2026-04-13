"""
Newsletter AI Agent (CrewAI)

Generates weekly newsletter content for 3 topics:
- ai_tech: Weekly AI Tech News
- general_ai: Weekly General AI News
- ai_human: Weekly AI & Human Relations

Uses the existing database articles to compile summaries.
"""
import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from crewai import Agent, Task, Crew, Process
from sqlalchemy.orm import Session

from tools.search_tools import search_tool
from tools.date_tools import get_current_date_tool
from rate_limiter import gemini_rate_limiter
from model_config import get_model_config
from models.newsletter import NEWSLETTER_TOPICS

logger = logging.getLogger(__name__)
llm = get_model_config("newsletter")


class NewsletterCrew:
    """
    AI-powered newsletter content generator.
    
    Features:
    - Generates topic-specific newsletter content
    - Pulls from recent database articles
    - Creates engaging, human-like summaries
    - Outputs HTML and plaintext versions
    """
    
    def __init__(self, db: Session = None):
        self.db = db
        try:
            self.current_date = get_current_date_tool()
        except:
            self.current_date = datetime.now().strftime("%Y %B %d")
    
    def _get_recent_articles(self, topic: str, days: int = 7) -> List[Dict]:
        """Fetch recent articles relevant to the newsletter topic."""
        if not self.db:
            return []
        
        from database import Article
        
        # Map newsletter topics to article categories
        topic_to_categories = {
            "ai_tech": ["Technology", "Coding", "arXiv"],
            "general_ai": ["General", "Business", "Editorial"],
            "ai_human": ["Social Science", "Insight"]
        }
        
        categories = topic_to_categories.get(topic, [])
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        articles = self.db.query(Article).filter(
            Article.timestamp >= cutoff_date,
            Article.category.in_(categories) if categories else True
        ).order_by(Article.timestamp.desc()).limit(10).all()
        
        return [
            {
                "id": a.id,
                "title": a.title,
                "summary": a.summary[:500] if a.summary else "",
                "category": a.category,
                "timestamp": a.timestamp.isoformat() if a.timestamp else ""
            }
            for a in articles
        ]
    
    def generate_newsletter(self, topic: str) -> Dict[str, Any]:
        """
        Generate newsletter content for a specific topic.
        
        Args:
            topic: One of 'ai_tech', 'general_ai', 'ai_human'
            
        Returns:
            Dict with subject, content_html, content_text
        """
        if topic not in NEWSLETTER_TOPICS:
            raise ValueError(f"Invalid topic: {topic}. Must be one of {list(NEWSLETTER_TOPICS.keys())}")
        
        topic_config = NEWSLETTER_TOPICS[topic]
        topic_name = topic_config["name"]
        
        # Get recent articles for context
        recent_articles = self._get_recent_articles(topic)
        articles_context = json.dumps(recent_articles, indent=2) if recent_articles else "No recent articles available."
        
        # Create the newsletter writer agent
        writer = Agent(
            role=f'{topic_name} Newsletter Editor',
            goal=f'Create an engaging, informative {topic_name} newsletter that readers love to open.',
            backstory=f"""You are a seasoned AI journalist with 15 years of tech writing experience.
            You specialize in making complex AI topics accessible and engaging.
            Your newsletters have a 60% open rate because you:
            - Lead with a compelling hook
            - Use conversational, friendly language
            - Include practical insights readers can use
            - Balance depth with readability
            - Never use clickbait or hype
            
            The newsletter topic is: {topic_name}
            Focus area: {topic_config['description']}
            
            Today's date: {self.current_date}
            """,
            verbose=True,
            allow_delegation=False,
            tools=[search_tool],
            llm=llm
        )
        
        # Newsletter generation task
        newsletter_task = Task(
            description=f"""Create this week's {topic_name} newsletter.
            
            DATE: {self.current_date}
            
            BASE_URL: https://theainewshub.com
            
            RECENT ARTICLES FROM OUR DATABASE:
            {articles_context}
            
            NEWSLETTER STRUCTURE:
            ═══════════════════════════════════════════════════════
            
            1. SUBJECT LINE (max 60 chars)
               - Must be compelling and specific
               - Avoid clickbait
               - Example: "🤖 GPT-5 Early Access Details + 3 AI Tools You Missed"
            
            2. INTRO (2-3 sentences)
               - Greet the reader warmly
               - Tease what's coming
               - Set the tone
            
            3. MAIN STORIES (3-5 items)
               - Use the articles provided above as starting points
               - Each story: headline + 2-3 paragraph summary
               - IMPORTANT: Each article title MUST be a clickable link!
               - Link format: https://theainewshub.com/articles/{{article_id}}
               - Include "Read more →" link after each summary
               - Include why it matters to the reader
            
            4. QUICK BITES (3-5 shorter items)
               - One-liners with key takeaways
               - Industry moves, funding, product launches
            
            5. EDITOR'S PICK
               - One highlight you personally recommend
               - Brief personal note on why it matters
            
            6. UPGRADE SECTION (MANDATORY!)
               - Include a section with the heading "🚀 Want More?"
               - Add two upgrade buttons:
                 a) "✨ Subscribe to personalized newsletter!" -> link to https://theainewshub.com/pricing
                 b) "👑 Subscribe to premium newsletter & article writer!" -> link to https://theainewshub.com/pricing
               - Style the buttons with gradient backgrounds
            
            7. FOOTER (MANDATORY!)
               - Text: "AI News Portal | You received this because you subscribed to {topic_name}."
               - Add "Unsubscribe" link to https://theainewshub.com/newsletter/unsubscribe
            
            WRITING STYLE:
            ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            ✅ Write in English language
            ✅ Conversational and warm
            ✅ Use "you" and "we"
            ✅ Short paragraphs (2-3 sentences max)
            ✅ Include emojis sparingly for emphasis
            ✅ Be opinionated when appropriate
            
            ❌ No corporate speak
            ❌ No "exciting news" or "groundbreaking"
            ❌ No walls of text
            ❌ No clickbait
            
            OUTPUT FORMAT:
            Return a JSON object with this structure:
            {{
                "subject": "Email subject line",
                "content_html": "Full HTML newsletter with styling",
                "content_text": "Plain text version for email clients"
            }}
            
            Make the HTML beautiful with inline CSS (newsletters don't support external CSS).
            Use a clean, modern design with gradient header (purple/pink) and good typography.
            ALL ARTICLE TITLES MUST BE CLICKABLE LINKS TO https://theainewshub.com/articles/{{id}}
            THE UPGRADE SECTION AND FOOTER WITH UNSUBSCRIBE ARE MANDATORY!
            """,
            agent=writer,
            expected_output="JSON with subject, content_html, and content_text"
        )
        
        crew = Crew(
            agents=[writer],
            tasks=[newsletter_task],
            verbose=True,
            process=Process.sequential
        )
        
        gemini_rate_limiter.wait_if_needed()
        result = crew.kickoff()
        
        # Parse result
        try:
            res_str = str(result)
            if "```json" in res_str:
                res_str = res_str.split("```json")[1].split("```")[0]
            elif "```" in res_str:
                res_str = res_str.split("```")[1].split("```")[0]
            
            newsletter_content = json.loads(res_str)
            
            # Add metadata
            newsletter_content["topic"] = topic
            newsletter_content["topic_name"] = topic_name
            newsletter_content["generated_at"] = datetime.utcnow().isoformat()
            
            return newsletter_content
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse newsletter content: {e}")
            # Return fallback content
            return self._generate_fallback_newsletter(topic, topic_name, recent_articles)
    
    def _generate_fallback_newsletter(self, topic: str, topic_name: str, articles: List[Dict], unsubscribe_token: str = None) -> Dict[str, Any]:
        """Generate a simple fallback newsletter if AI fails."""
        subject = f"📰 {topic_name} - {datetime.now().strftime('%B %d, %Y')}"
        
        base_url = "https://theainewshub.com"
        
        # Build simple content from articles with CLICKABLE LINKS
        articles_html = ""
        articles_text = ""
        
        for article in articles[:5]:
            article_id = article.get('id', '')
            article_url = f"{base_url}/articles/{article_id}" if article_id else "#"
            
            articles_html += f"""
            <div style="margin-bottom: 20px; padding-bottom: 20px; border-bottom: 1px solid #eee;">
                <h3 style="margin: 0 0 10px 0;">
                    <a href="{article_url}" style="color: #1a1a2e; text-decoration: none; font-weight: bold;">
                        {article['title']}
                    </a>
                </h3>
                <p style="color: #666; margin: 0;">{article['summary'][:200]}...</p>
                <a href="{article_url}" style="color: #667eea; font-size: 14px;">Read more →</a>
            </div>
            """
            articles_text += f"\n## {article['title']}\n{article['summary'][:200]}...\nLink: {article_url}\n"
        
        # Unsubscribe link
        unsubscribe_url = f"{base_url}/api/newsletter/unsubscribe/{unsubscribe_token}" if unsubscribe_token else f"{base_url}/newsletter/unsubscribe"
        
        content_html = f"""
        <!DOCTYPE html>
        <html>
        <head><meta charset="utf-8"></head>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f8f9fa;">
            <!-- Header -->
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 10px 10px 0 0; text-align: center;">
                <h1 style="color: white; margin: 0; font-size: 28px;">🤖 AI News Portal</h1>
                <p style="color: rgba(255,255,255,0.9); margin: 10px 0 0 0;">{topic_name}</p>
            </div>
            
            <!-- Main Content -->
            <div style="background: white; padding: 30px; border-radius: 0 0 10px 10px;">
                <p style="color: #333; font-size: 16px;">Hi! Here are this week's top AI stories:</p>
                
                {articles_html}
                
                <!-- Upgrade Section -->
                <div style="background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%); padding: 25px; border-radius: 10px; margin: 30px 0; text-align: center;">
                    <h3 style="color: #1a1a2e; margin: 0 0 15px 0;">🚀 Want More?</h3>
                    <p style="color: #666; margin: 0 0 20px 0; font-size: 14px;">Choose from our premium services:</p>
                    
                    <!-- Custom Tier Button -->
                    <a href="{base_url}/pricing" style="display: inline-block; background: linear-gradient(135deg, #f5af19 0%, #f12711 100%); color: white; padding: 12px 24px; border-radius: 25px; text-decoration: none; font-weight: bold; margin: 5px; font-size: 14px;">
                        ✨ Subscribe to personalized newsletter!
                    </a>
                    <br/>
                    <!-- Premium Tier Button -->
                    <a href="{base_url}/pricing" style="display: inline-block; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 12px 24px; border-radius: 25px; text-decoration: none; font-weight: bold; margin: 5px; font-size: 14px;">
                        👑 Subscribe to premium newsletter & article writer!
                    </a>
                </div>
                
                <hr style="border: none; border-top: 1px solid #eee; margin: 30px 0;">
                
                <!-- Footer -->
                <div style="text-align: center;">
                    <p style="color: #999; font-size: 12px; margin: 0 0 10px 0;">
                        AI News Portal | You received this because you subscribed to {topic_name}.
                    </p>
                    <a href="{unsubscribe_url}" style="color: #999; font-size: 12px;">
                        Unsubscribe
                    </a>
                </div>
            </div>
        </body>
        </html>
        """
        
        content_text = f"""
# {topic_name}

Hi! Here are this week's top AI stories:
{articles_text}

---
🚀 WANT MORE?

✨ Subscribe to personalized newsletter!
{base_url}/pricing

👑 Subscribe to premium newsletter & article writer!
{base_url}/pricing

---
AI News Portal | You received this because you subscribed to {topic_name}.
Unsubscribe: {unsubscribe_url}
        """
        
        return {
            "subject": subject,
            "content_html": content_html,
            "content_text": content_text,
            "topic": topic,
            "topic_name": topic_name,
            "generated_at": datetime.utcnow().isoformat(),
            "is_fallback": True
        }


def send_scheduled_newsletter(topic: str):
    """
    Scheduled task to generate and send a newsletter for a topic.
    Called by APScheduler.
    """
    from database import SessionLocal, NewsletterSubscriber
    from models.newsletter import NewsletterEdition, NewsletterSendLog
    from services.email_service import get_email_service
    import json
    
    logger.info(f"📧 Starting scheduled newsletter send for topic: {topic}")
    
    db = SessionLocal()
    email_service = get_email_service()
    
    try:
        # Generate newsletter content
        crew = NewsletterCrew(db)
        newsletter = crew.generate_newsletter(topic)
        
        # Get active subscribers for this topic
        subscribers = db.query(NewsletterSubscriber).filter(
            NewsletterSubscriber.is_active == 1,
            NewsletterSubscriber.email_verified == 1,
            NewsletterSubscriber.gdpr_consent == 1
        ).all()
        
        # Filter by topic preference
        topic_subscribers = []
        for sub in subscribers:
            try:
                prefs = json.loads(sub.topic_preferences) if sub.topic_preferences else []
                if topic in prefs:
                    topic_subscribers.append(sub)
            except:
                # Default to all topics if parsing fails
                topic_subscribers.append(sub)
        
        # Save newsletter edition FIRST (so it can be viewed even without subscribers)
        edition = NewsletterEdition(
            topic=topic,
            subject=newsletter["subject"],
            content_html=newsletter["content_html"],
            content_text=newsletter["content_text"],
            recipient_count=len(topic_subscribers)
        )
        db.add(edition)
        db.commit()
        logger.info(f"✅ Newsletter edition saved for topic: {topic}")
        
        if not topic_subscribers:
            logger.warning(f"No subscribers found for topic: {topic} - newsletter saved but not sent")
            return
        
        # Send to all subscribers
        success_count = 0
        for subscriber in topic_subscribers:
            try:
                sent = email_service.send_newsletter(
                    to_email=subscriber.email,
                    subject=newsletter["subject"],
                    content_html=newsletter["content_html"],
                    content_text=newsletter["content_text"],
                    unsubscribe_token=subscriber.unsubscribe_token
                )
                
                # Log the send
                send_log = NewsletterSendLog(
                    edition_id=edition.id,
                    subscriber_id=subscriber.id,
                    bounced=not sent
                )
                db.add(send_log)
                
                if sent:
                    success_count += 1
                    subscriber.last_email_sent_at = datetime.utcnow()
                    subscriber.total_emails_received = (subscriber.total_emails_received or 0) + 1
                    
            except Exception as e:
                logger.error(f"Failed to send to {subscriber.email}: {e}")
        
        db.commit()
        logger.info(f"✅ Newsletter sent: {success_count}/{len(topic_subscribers)} successful for {topic}")
        
    except Exception as e:
        logger.error(f"❌ Newsletter generation failed for {topic}: {e}")
        db.rollback()
    finally:
        db.close()
