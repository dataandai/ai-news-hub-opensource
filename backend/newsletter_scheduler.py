"""
Newsletter Scheduler

Automated newsletter sending using APScheduler.
Schedules weekly newsletters for Free tier subscribers:
- ai_tech: Monday 9:00 UTC
- general_ai: Wednesday 9:00 UTC  
- ai_human: Friday 9:00 UTC
"""
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.jobstores.base import JobLookupError

from models.newsletter import NEWSLETTER_TOPICS

logger = logging.getLogger(__name__)

# Global scheduler instance
scheduler: BackgroundScheduler = None


def get_day_of_week(day_name: str) -> str:
    """Convert day name to cron day of week format."""
    days = {
        "monday": "mon",
        "tuesday": "tue", 
        "wednesday": "wed",
        "thursday": "thu",
        "friday": "fri",
        "saturday": "sat",
        "sunday": "sun"
    }
    return days.get(day_name.lower(), "mon")


def init_newsletter_scheduler() -> BackgroundScheduler:
    """
    Initialize and start the newsletter scheduler.
    
    Creates cron jobs for each newsletter topic based on their configuration.
    Should be called once at application startup.
    """
    global scheduler
    
    if scheduler is not None:
        logger.warning("Newsletter scheduler already initialized")
        return scheduler
    
    scheduler = BackgroundScheduler(
        job_defaults={
            'coalesce': True,  # Combine missed jobs
            'max_instances': 1,  # Only one instance per job
            'misfire_grace_time': 3600  # Allow 1 hour delay
        },
        timezone='UTC'
    )
    
    # Import here to avoid circular imports
    from agents.newsletter_crew import send_scheduled_newsletter
    
    # Register jobs for each newsletter topic
    for topic, config in NEWSLETTER_TOPICS.items():
        day = get_day_of_week(config.get("schedule_day", "monday"))
        hour = config.get("schedule_hour", 9)
        minute = config.get("schedule_minute", 0)
        
        trigger = CronTrigger(
            day_of_week=day,
            hour=hour,
            minute=minute,
            timezone='UTC'
        )
        
        job_id = f"newsletter_{topic}"
        
        scheduler.add_job(
            send_scheduled_newsletter,
            trigger=trigger,
            args=[topic],
            id=job_id,
            name=f"Send {config['name']}",
            replace_existing=True
        )
        
        logger.info(f"📅 Scheduled newsletter job: {job_id} on {day} at {hour:02d}:{minute:02d} UTC")
    
    scheduler.start()
    logger.info("✅ Newsletter scheduler started successfully")
    
    return scheduler


def shutdown_newsletter_scheduler():
    """Gracefully shutdown the scheduler."""
    global scheduler
    
    if scheduler is not None:
        scheduler.shutdown(wait=False)
        scheduler = None
        logger.info("Newsletter scheduler shutdown complete")


def trigger_newsletter_now(topic: str) -> bool:
    """
    Manually trigger a newsletter send immediately.
    Useful for testing or admin-triggered sends.
    """
    from agents.newsletter_crew import send_scheduled_newsletter
    
    if topic not in NEWSLETTER_TOPICS:
        logger.error(f"Invalid newsletter topic: {topic}")
        return False
    
    try:
        logger.info(f"🚀 Manually triggering newsletter: {topic}")
        send_scheduled_newsletter(topic)
        return True
    except Exception as e:
        logger.error(f"Failed to trigger newsletter {topic}: {e}")
        return False


def get_scheduled_jobs() -> list:
    """Get list of all scheduled newsletter jobs with next run times."""
    global scheduler
    
    if scheduler is None:
        return []
    
    jobs = []
    for job in scheduler.get_jobs():
        jobs.append({
            "id": job.id,
            "name": job.name,
            "next_run": job.next_run_time.isoformat() if job.next_run_time else None,
            "trigger": str(job.trigger)
        })
    
    return jobs
