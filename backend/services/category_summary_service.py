"""
Category Summary Service

Generates personalized weekly category summaries for Custom/Premium tier subscribers.
Uses the vector database to find relevant articles based on subscriber preferences.
"""
import json
import logging
import re
from agents.custom_research_crew import CustomResearchCrew

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

from sqlalchemy.orm import Session

from database import SessionLocal, NewsletterSubscriber, Article
from models.newsletter import (
    CustomNewsletterContent, GrandmasterBacklog,
    NEWSLETTER_CATEGORIES, SUBSCRIPTION_TIERS
)
from model_config import get_model_config
from rate_limiter import call_with_retry

logger = logging.getLogger(__name__)


def clean_article_content(content: str) -> str:
    """
    Remove CrewAI artifacts and prompt leaks from agent output.
    
    Cleans:
    - "Final Answer:" prefix and variations
    - Thinking artifacts ("Thought:", "I will now...")
    - Raw backlog JSON data
    - Checkboxes and structural markers
    - Meta-commentary about the process
    """
    if not content:
        return content
    
    original_length = len(content)
    
    # 1. Remove "Final Answer:" prefix and variations
    content = re.sub(r'^Final Answer[:\s]*', '', content, flags=re.IGNORECASE | re.MULTILINE)
    content = re.sub(r'The final answer is[^.]*\.?\s*', '', content, flags=re.IGNORECASE)
    content = re.sub(r'^## Final Answer\s*\n?', '', content, flags=re.IGNORECASE | re.MULTILINE)
    
    # 2. Remove thinking/process artifacts
    content = re.sub(r'Thought:\s*.*?(?=\n\n|\n[A-Z#]|\Z)', '', content, flags=re.DOTALL)
    content = re.sub(r'I will now.*?(?=\n|\Z)', '', content, flags=re.IGNORECASE)
    content = re.sub(r'Let me now.*?(?=\n|\Z)', '', content, flags=re.IGNORECASE)
    content = re.sub(r'I am now.*?(?=\n|\Z)', '', content, flags=re.IGNORECASE)
    content = re.sub(r'Now I will.*?(?=\n|\Z)', '', content, flags=re.IGNORECASE)
    
    # 3. Remove raw backlog JSON/dict artifacts
    content = re.sub(r"\{'action':\s*'research_backlog_entry'[^}]+\}", '', content)
    content = re.sub(r"- \{'action'[^}]+\}\s*", '', content)
    content = re.sub(r"The research backlog contains.*?backlog\.\s*", '', content, flags=re.DOTALL | re.IGNORECASE)
    content = re.sub(r"The following entries are available.*?:\s*-", '', content, flags=re.DOTALL | re.IGNORECASE)
    
    # 4. Remove checkboxes and structural markers
    content = re.sub(r'[□✓✗❌✅]', '', content)
    content = re.sub(r'\*\*STEP \d+[:\*]+.*?\*\*\s*', '', content)
    content = re.sub(r'MANDATORY:\s*', '', content, flags=re.IGNORECASE)
    content = re.sub(r'CRITICAL:\s*', '', content, flags=re.IGNORECASE)
    
    # 5. Remove meta-commentary about process
    content = re.sub(r'(?:Before|After) (?:writing|finalizing|editing).*?(?:\n|\Z)', '', content, flags=re.IGNORECASE)
    content = re.sub(r'Using Tool:.*?(?:\n|\Z)', '', content, flags=re.IGNORECASE)
    content = re.sub(r'\*\*Word Count Check:\*\*.*?(?:\n\n|\Z)', '', content, flags=re.DOTALL)
    content = re.sub(r'\*\*Final Review.*?(?:\n\n|\Z)', '', content, flags=re.DOTALL)
    content = re.sub(r'\*\*Anti[- ]Hallucination.*?(?:\n\n|\Z)', '', content, flags=re.DOTALL | re.IGNORECASE)
    content = re.sub(r'\*\*Quality Self-Check.*?(?:\n\n|\Z)', '', content, flags=re.DOTALL | re.IGNORECASE)
    
    # 6. Remove expansion strategy and similar meta sections
    content = re.sub(r'\*\*Expansion Strategy:\*\*.*?(?:\n\n[A-Z#]|\Z)', '', content, flags=re.DOTALL)
    content = re.sub(r'\*\*Adding Visual Structure:\*\*.*?(?:\n\n[A-Z#]|\Z)', '', content, flags=re.DOTALL)
    
    # 7. Clean up excessive whitespace
    content = re.sub(r'\n{4,}', '\n\n\n', content)
    content = re.sub(r'^\s+', '', content)
    
    cleaned_length = len(content)
    if original_length - cleaned_length > 100:
        logger.info(f"🧹 Cleaned article: removed {original_length - cleaned_length} chars of artifacts")
    
    return content.strip()


def merge_knowledge_graphs(main_kg: dict, sub_graphs: list, topic: str) -> dict:
    """
    Merge delegated agent knowledge graphs into the main grand master KG.
    
    Each sub-graph is prefixed with its source to avoid ID collisions and
    connected to the main topic node.
    
    Args:
        main_kg: The main knowledge graph dict with 'nodes' and 'links'
        sub_graphs: List of (source_agent, kg_dict) tuples
        topic: The main topic to connect sub-graphs to
    
    Returns:
        Merged knowledge graph
    """
    if not main_kg:
        main_kg = {"nodes": [], "links": []}
    
    nodes = main_kg.get("nodes", [])
    links = main_kg.get("links", [])
    
    # Ensure main topic node exists
    main_topic_id = topic.lower().replace(" ", "_")[:30]
    topic_exists = any(n.get("id") == main_topic_id for n in nodes)
    if not topic_exists:
        nodes.append({
            "id": main_topic_id,
            "label": topic,
            "type": "main_topic",
            "weight": 10
        })
    
    # Merge each sub-graph
    for source_agent, sub_kg in sub_graphs:
        if not sub_kg or not isinstance(sub_kg, dict):
            continue
        
        sub_nodes = sub_kg.get("nodes", [])
        sub_links = sub_kg.get("links", [])
        
        # Prefix all node IDs to avoid collisions
        prefix = f"{source_agent}_"
        
        # Add sub-graph nodes with prefix
        for node in sub_nodes:
            if not node.get("id"):
                continue
            new_node = node.copy()
            new_node["id"] = prefix + str(node["id"])
            new_node["source_agent"] = source_agent  # Tag origin
            nodes.append(new_node)
            
            # Connect first major node to main topic
            if node.get("weight", 0) >= 5 or node.get("type") == "concept":
                links.append({
                    "source": main_topic_id,
                    "target": new_node["id"],
                    "type": "has_subgraph",
                    "weight": 3
                })
        
        # Add sub-graph links with prefixed IDs
        for link in sub_links:
            new_link = link.copy()
            new_link["source"] = prefix + str(link.get("source", ""))
            new_link["target"] = prefix + str(link.get("target", ""))
            links.append(new_link)
        
        logger.info(f"🔗 Merged {len(sub_nodes)} nodes from {source_agent} into main KG")
    
    return {
        "nodes": nodes,
        "links": links,
        "merged_from": [s[0] for s in sub_graphs if s[1]]
    }


class CategorySummaryService:
    """
    Generates personalized category summaries for paid subscribers.
    
    Features:
    - Queries vector DB for relevant articles per category
    - Generates AI summaries for each selected category
    - Stores results in CustomNewsletterContent table
    """
    
    def __init__(self, db: Session = None):
        self.db = db or SessionLocal()
        self.llm = get_model_config("newsletter")
        self.vector_db = None
        try:
            from vector_db import get_vector_db
            self.vector_db = get_vector_db()
        except Exception as e:
            logger.warning(f"Vector DB not available: {e}")
    
    def _get_articles_by_category(self, category: str, days: int = 7, limit: int = 10) -> List[Dict]:
        """Fetch recent articles for a specific category."""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        articles = self.db.query(Article).filter(
            Article.timestamp >= cutoff_date,
            Article.category == category
        ).order_by(Article.timestamp.desc()).limit(limit).all()
        
        return [
            {
                "id": a.id,
                "title": a.title,
                "summary": a.summary[:500] if a.summary else "",
                "category": a.category,
                "timestamp": a.timestamp.isoformat() if a.timestamp else "",
                "source": a.source
            }
            for a in articles
        ]
    
    def _search_vector_db(self, query: str, limit: int = 10) -> List[Dict]:
        """Search vector DB for semantically similar articles."""
        if not self.vector_db:
            return []
        
        try:
            results = self.vector_db.search(query, limit=limit)
            return results
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []
    
    def _generate_category_summary(self, category: str, articles: List[Dict]) -> str:
        """Use LLM to generate a summary for a category's articles."""
        if not articles:
            return f"No recent articles found for {category}."
        
        articles_text = "\n\n".join([
            f"**{a['title']}**\n{a['summary']}"
            for a in articles[:5]
        ])
        
        prompt = f"""You are an AI news summarizer. Create a concise weekly summary for the "{category}" category.

ARTICLES FROM THIS WEEK:
{articles_text}

REQUIREMENTS:
1. Write 2-3 paragraphs summarizing the key developments
2. Highlight the most important trends
3. Use a professional but engaging tone
4. Maximum 250 words

Write the summary now:"""

        try:
            response = call_with_retry(
                self.llm.call,
                [{"role": "user", "content": prompt}]
            )
            return response.strip()
        except Exception as e:
            logger.error(f"Failed to generate summary: {e}")
            # Fallback: concatenate article summaries
            return f"**This Week in {category}**\n\n" + "\n\n".join([
                f"• {a['title']}" for a in articles[:3]
            ])
    
    def generate_subscriber_content(self, subscriber: NewsletterSubscriber) -> Optional[CustomNewsletterContent]:
        """Generate personalized content for a subscriber based on their selected categories."""
        
        # Check tier
        tier = subscriber.subscription_tier or "free"
        if tier not in ["custom", "premium"]:
            logger.info(f"Subscriber {subscriber.email} is on free tier, skipping personalization")
            return None
        
        # Get selected categories
        try:
            categories = json.loads(subscriber.custom_categories) if subscriber.custom_categories else []
        except:
            categories = []
        
        if not categories:
            # Default to all categories for paid subscribers
            categories = NEWSLETTER_CATEGORIES[:4]
        
        # Generate summaries for each category
        category_summaries = {}
        
        for category in categories:
            logger.info(f"Generating summary for {category}...")
            
            # Get articles from DB
            articles = self._get_articles_by_category(category)
            
            # Also search vector DB for semantic matches
            vector_results = self._search_vector_db(f"Latest news about {category} in AI")
            
            # Merge and dedupe
            article_ids = {a["id"] for a in articles}
            for vr in vector_results:
                if vr.get("id") not in article_ids:
                    articles.append({
                        "id": vr["id"],
                        "title": vr.get("payload", {}).get("title", ""),
                        "summary": vr.get("payload", {}).get("content", "")[:500],
                        "category": vr.get("payload", {}).get("category", category),
                        "score": vr.get("score", 0)
                    })
            
            # Generate summary
            summary = self._generate_category_summary(category, articles)
            
            category_summaries[category] = {
                "articles": [{"id": a["id"], "title": a["title"]} for a in articles[:5]],
                "summary": summary,
                "article_count": len(articles)
            }
        
        # Create CustomNewsletterContent record
        content = CustomNewsletterContent(
            subscriber_id=subscriber.id,
            category_summaries=category_summaries,
            content_type="category_summary",
            generated_at=datetime.utcnow()
        )
        
        self.db.add(content)
        self.db.commit()
        
        logger.info(f"Generated personalized content for {subscriber.email}: {len(categories)} categories")
        return content
    
    def process_pending_agent_requests(self) -> int:
        """Process all pending agent requests from subscribers using CustomResearchCrew."""
        
        pending = self.db.query(NewsletterSubscriber).filter(
            NewsletterSubscriber.agent_request_status == "pending"
        ).all()
        
        processed = 0
        for subscriber in pending:
            try:
                logger.info(f"🚀 Processing agent request for {subscriber.email} with CustomResearchCrew...")
                
                # Update status
                subscriber.agent_request_status = "processing"
                self.db.commit()
                
                # Run CustomResearchCrew (elite 4-agent team for 2500-3000 word articles)
                crew = CustomResearchCrew(
                    topic=subscriber.agent_request_topic,
                    description=subscriber.agent_request_description or "Comprehensive analysis and insights",
                    user_tier=subscriber.subscription_tier or "premium"
                )
                result = crew.run()
                
                # Parse result from CustomResearchCrew
                article_title = result.get("title", subscriber.agent_request_topic)
                article_content = result.get("content", "")
                article_summary = result.get("summary", "")
                word_count = result.get("word_count", 0)
                tldr = result.get("tldr", [])
                
                # CRITICAL: Clean the article content to remove CrewAI artifacts
                article_content = clean_article_content(article_content)
                article_summary = clean_article_content(article_summary)
                
                logger.info(f"📝 Generated article: '{article_title}' ({word_count} words)")
                
                # Generate Knowledge Graph from content
                kg_data = None
                if article_content and len(article_content) > 500:
                    try:
                        from kg_generator import generate_knowledge_graph_from_text
                        kg_data = generate_knowledge_graph_from_text(article_content, article_title)
                        logger.info(f"🧠 Generated KG for '{article_title}' with {len(kg_data.get('nodes', []))} nodes")
                    except Exception as kg_err:
                        logger.warning(f"❌ KG generation failed: {kg_err}")
                
                # Create CustomNewsletterContent record
                content = CustomNewsletterContent(
                    subscriber_id=subscriber.id,
                    content_type="agent_request",
                    agent_article_title=article_title,
                    agent_article_content=article_content,
                    agent_article_summary="; ".join(tldr) if tldr else article_summary[:500],
                    agent_article_knowledge_graph=kg_data,
                    generated_at=datetime.utcnow()
                )
                self.db.add(content)
                
                # Mark as completed
                subscriber.agent_request_status = "completed"
                self.db.commit()
                processed += 1
                
                logger.info(f"✅ Completed agent request for {subscriber.email}")
                
            except Exception as e:
                logger.error(f"❌ Failed to process agent request for {subscriber.email}: {e}")
                import traceback
                traceback.print_exc()
                subscriber.agent_request_status = "failed"
                self.db.commit()
        
        return processed
    
    def generate_all_subscriber_content(self) -> int:
        """Generate personalized content for all eligible subscribers."""
        # Get all paid subscribers
        subscribers = self.db.query(NewsletterSubscriber).filter(
            NewsletterSubscriber.subscription_tier.in_(["custom", "premium"]),
            NewsletterSubscriber.is_active == 1,
            NewsletterSubscriber.subscription_status == "active"
        ).all()
        
        generated = 0
        for subscriber in subscribers:
            try:
                content = self.generate_subscriber_content(subscriber)
                if content:
                    generated += 1
            except Exception as e:
                logger.error(f"Failed to generate content for {subscriber.email}: {e}")
        
        return generated


def run_category_summary_generation():
    """Scheduled task to generate all personalized content."""
    logger.info("🔄 Starting category summary generation...")
    
    db = SessionLocal()
    try:
        service = CategorySummaryService(db)
        
        # 1. Generate category summaries for paid subscribers
        content_count = service.generate_all_subscriber_content()
        logger.info(f"✅ Generated content for {content_count} subscribers")
        
        # 2. Process pending agent requests
        requests_processed = service.process_pending_agent_requests()
        logger.info(f"✅ Processed {requests_processed} agent requests")
        
    except Exception as e:
        logger.error(f"❌ Category summary generation failed: {e}")
    finally:
        db.close()
