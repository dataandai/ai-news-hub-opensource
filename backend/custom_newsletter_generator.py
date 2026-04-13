"""
Custom Newsletter Generator

Generates and sends personalized newsletters for Custom and Premium tier subscribers.
Uses their selected categories to create tailored content summaries.

Schedule: Weekly on Saturday at 09:00 UTC
"""
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from sqlalchemy.orm import Session

from database import SessionLocal, Article, NewsletterSubscriber
from models.newsletter import CustomNewsletterContent, NEWSLETTER_CATEGORIES

logger = logging.getLogger(__name__)


def get_category_articles(db: Session, category: str, days: int = 7) -> List[Dict]:
    """Fetch recent articles for a specific category."""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    articles = db.query(Article).filter(
        Article.timestamp >= cutoff_date,
        Article.category == category
    ).order_by(Article.timestamp.desc()).limit(5).all()
    
    return [
        {
            "id": a.id,
            "title": a.title,
            "summary": a.summary[:300] if a.summary else "",
            "category": a.category,
            "timestamp": a.timestamp.isoformat() if a.timestamp else "",
            "url": f"https://theainewshub.com/articles/{a.id}"
        }
        for a in articles
    ]


def generate_category_summaries(db: Session, categories: List[str]) -> Dict[str, Any]:
    """Generate summaries for each selected category."""
    summaries = {}
    
    for category in categories:
        if category not in NEWSLETTER_CATEGORIES:
            continue
            
        articles = get_category_articles(db, category)
        
        if articles:
            summaries[category] = {
                "articles": articles,
                "count": len(articles),
                "summary": f"This week in {category}: {len(articles)} new articles covering the latest developments."
            }
    
    return summaries


def generate_custom_newsletter_html(subscriber_email: str, categories: List[str], summaries: Dict, tier: str, unsubscribe_token: str = None) -> Dict[str, str]:
    """Generate HTML newsletter content for a custom/premium subscriber."""
    
    tier_badge = "🔷 Custom Builder" if tier == "custom" else "👑 Grand Master"
    tier_color = "#f59e0b" if tier == "custom" else "#a855f7"
    
    # Build category sections
    category_html = ""
    category_text = ""
    
    for category, data in summaries.items():
        articles_list = ""
        articles_text_list = ""
        
        for article in data.get("articles", []):
            articles_list += f'''
            <tr>
                <td style="padding: 12px 0; border-bottom: 1px solid #374151;">
                    <a href="{article['url']}" style="color: #60a5fa; text-decoration: none; font-weight: 600;">
                        {article['title']}
                    </a>
                    <p style="margin: 4px 0 0 0; color: #9ca3af; font-size: 13px;">
                        {article['summary'][:150]}...
                    </p>
                </td>
            </tr>
            '''
            articles_text_list += f"- {article['title']}\n  {article['url']}\n\n"
        
        category_icon = {
            "Coding": "💻", "Science": "🔬", "Medical AI": "🏥",
            "Chemistry": "⚗️", "arXiv": "📄", "China AI": "🇨🇳",
            "Social Science": "👥", "Editorial": "✍️"
        }.get(category, "📰")
        
        category_html += f'''
        <div style="margin-bottom: 24px; background: #1f2937; border-radius: 12px; padding: 20px;">
            <h3 style="color: white; margin: 0 0 16px 0; font-size: 18px;">
                {category_icon} {category}
            </h3>
            <table width="100%" cellpadding="0" cellspacing="0">
                {articles_list}
            </table>
        </div>
        '''
        
        category_text += f"\n\n== {category_icon} {category} ==\n{articles_text_list}"
    
    # Build full HTML
    unsubscribe_url = f"https://theainewshub.com/api/newsletter/unsubscribe/{unsubscribe_token}" if unsubscribe_token else "#"
    
    html = f'''
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; background: #111827; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
    <table width="100%" cellpadding="0" cellspacing="0" style="background: #111827;">
        <tr>
            <td align="center" style="padding: 40px 20px;">
                <table width="600" cellpadding="0" cellspacing="0" style="max-width: 600px;">
                    
                    <!-- Header -->
                    <tr>
                        <td style="background: linear-gradient(135deg, {tier_color}, #ec4899); border-radius: 16px 16px 0 0; padding: 32px; text-align: center;">
                            <h1 style="color: white; margin: 0; font-size: 28px;">
                                {tier_badge}
                            </h1>
                            <p style="color: rgba(255,255,255,0.8); margin: 8px 0 0 0;">
                                Your Personalized AI News Digest
                            </p>
                            <p style="color: rgba(255,255,255,0.6); margin: 4px 0 0 0; font-size: 14px;">
                                Week of {datetime.utcnow().strftime("%B %d, %Y")}
                            </p>
                        </td>
                    </tr>
                    
                    <!-- Content -->
                    <tr>
                        <td style="background: #1f2937; padding: 32px;">
                            <p style="color: #d1d5db; margin: 0 0 24px 0; font-size: 16px;">
                                Hi there! Here's your personalized weekly digest based on the topics you selected:
                                <strong style="color: white;">{", ".join(categories)}</strong>
                            </p>
                            
                            {category_html}
                        </td>
                    </tr>
                    
                    <!-- Footer -->
                    <tr>
                        <td style="background: #111827; border-radius: 0 0 16px 16px; padding: 24px; text-align: center; border-top: 1px solid #374151;">
                            <p style="color: #6b7280; margin: 0 0 8px 0; font-size: 12px;">
                                You're receiving this because you subscribed at theainewshub.com
                            </p>
                            <a href="{unsubscribe_url}" style="color: #9ca3af; font-size: 12px; text-decoration: underline;">
                                Unsubscribe
                            </a>
                            <span style="color: #4b5563;"> | </span>
                            <a href="https://theainewshub.com/newsletter/settings" style="color: #9ca3af; font-size: 12px; text-decoration: underline;">
                                Manage Preferences
                            </a>
                        </td>
                    </tr>
                    
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
    '''
    
    # Plain text version
    text = f"""
{tier_badge} - Your Personalized AI News Digest
Week of {datetime.utcnow().strftime("%B %d, %Y")}

Hi there! Here's your personalized weekly digest based on your selected topics: {", ".join(categories)}

{category_text}

---
You're receiving this because you subscribed at theainewshub.com
Unsubscribe: {unsubscribe_url}
Manage Preferences: https://theainewshub.com/newsletter/settings
    """
    
    subject = f"🎯 Your {tier_badge} Weekly Digest - {datetime.utcnow().strftime('%b %d')}"
    
    return {
        "subject": subject,
        "content_html": html,
        "content_text": text.strip()
    }


def send_custom_newsletters():
    """
    Send personalized newsletters to all Custom and Premium tier subscribers.
    
    Called by APScheduler weekly (Saturday 09:00 UTC).
    """
    from services.email_service import get_email_service
    from models.newsletter import NewsletterSendLog
    
    logger.info("📧 Starting custom newsletter generation for paid subscribers...")
    
    db = SessionLocal()
    email_service = get_email_service()
    
    try:
        # Get all active paid subscribers
        paid_subscribers = db.query(NewsletterSubscriber).filter(
            NewsletterSubscriber.is_active == 1,
            NewsletterSubscriber.email_verified == 1,
            NewsletterSubscriber.gdpr_consent == 1,
            NewsletterSubscriber.subscription_tier.in_(["custom", "premium"]),
            NewsletterSubscriber.subscription_status == "active"
        ).all()
        
        if not paid_subscribers:
            logger.info("No active paid subscribers found - skipping custom newsletters")
            return
        
        logger.info(f"Found {len(paid_subscribers)} paid subscribers to process")
        
        success_count = 0
        
        for subscriber in paid_subscribers:
            try:
                # Parse their selected categories
                categories = []
                if subscriber.custom_categories:
                    try:
                        categories = json.loads(subscriber.custom_categories)
                    except:
                        categories = []
                
                # Default to popular categories if none selected
                if not categories:
                    categories = ["Science", "Coding", "Medical AI"]
                
                # Generate category summaries
                summaries = generate_category_summaries(db, categories)
                
                if not summaries:
                    logger.warning(f"No articles found for subscriber {subscriber.email}'s categories")
                    continue
                
                # Generate newsletter content
                newsletter = generate_custom_newsletter_html(
                    subscriber_email=subscriber.email,
                    categories=categories,
                    summaries=summaries,
                    tier=subscriber.subscription_tier,
                    unsubscribe_token=subscriber.unsubscribe_token
                )
                
                # Save custom content to database
                custom_content = CustomNewsletterContent(
                    subscriber_id=subscriber.id,
                    category_summaries=summaries,
                    content_type="category_summary",
                    included_in_newsletter=True,
                    delivered_at=datetime.utcnow()
                )
                db.add(custom_content)
                
                # Send email
                sent = email_service.send_newsletter(
                    to_email=subscriber.email,
                    subject=newsletter["subject"],
                    content_html=newsletter["content_html"],
                    content_text=newsletter["content_text"],
                    unsubscribe_token=subscriber.unsubscribe_token
                )
                
                if sent:
                    success_count += 1
                    subscriber.last_email_sent_at = datetime.utcnow()
                    subscriber.total_emails_received = (subscriber.total_emails_received or 0) + 1
                    logger.info(f"✅ Sent custom newsletter to {subscriber.email}")
                else:
                    logger.warning(f"❌ Failed to send to {subscriber.email}")
                    
            except Exception as e:
                logger.error(f"Error processing subscriber {subscriber.email}: {e}")
        
        db.commit()
        logger.info(f"✅ Custom newsletters complete: {success_count}/{len(paid_subscribers)} successful")
        
    except Exception as e:
        logger.error(f"❌ Custom newsletter generation failed: {e}")
        db.rollback()
    finally:
        db.close()
