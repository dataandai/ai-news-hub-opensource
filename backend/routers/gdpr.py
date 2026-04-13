"""
GDPR Compliance Router

Endpoints for EU GDPR compliance:
- Data export (Art. 20 - Right to Portability)
- Data deletion (Art. 17 - Right to Erasure)
- Consent history viewing
- Privacy policy
"""
import json
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, NewsletterSubscriber
from models.newsletter import GDPRConsentLog

router = APIRouter(prefix="/api/gdpr", tags=["GDPR"])


# ═══════════════════════════════════════════════════════════════
# PRIVACY POLICY
# ═══════════════════════════════════════════════════════════════

PRIVACY_POLICY = {
    "en": {
        "version": "1.0",
        "last_updated": "2024-12-05",
        "title": "Privacy Policy - AI News Portal Newsletter",
        "content": """
# Privacy Policy

## 1. Data Controller
AI News Portal is the data controller for the newsletter service.

## 2. Data Collected
We collect the following personal data:
- Email address (required)
- IP address (for security and consent logging)
- Subscription preferences (newsletter topics)
- Consent timestamps

## 3. Purpose of Processing
Your data is processed for:
- Sending weekly AI newsletter editions
- Managing your subscription preferences
- Ensuring legal compliance (GDPR)

## 4. Legal Basis
Processing is based on your explicit consent (GDPR Art. 6(1)(a)).

## 5. Data Retention
- Active subscriptions: Data retained while subscription is active
- Unsubscribed: Email retained for 30 days, then deleted
- Consent logs: Retained for 5 years for legal compliance

## 6. Your Rights
You have the right to:
- Access your data (Art. 15)
- Rectify your data (Art. 16)
- Erase your data (Art. 17)
- Export your data (Art. 20)
- Withdraw consent at any time

## 7. Contact
For data protection inquiries, contact: privacy@ainewsportal.com

## 8. Changes
This policy may be updated. Subscribers will be notified of significant changes.
        """
    },
    "hu": {
        "version": "1.0",
        "last_updated": "2024-12-05",
        "title": "Adatvédelmi Nyilatkozat - AI News Portal Hírlevél",
        "content": """
# Adatvédelmi Nyilatkozat

## 1. Adatkezelő
Az AI News Portal a hírlevél szolgáltatás adatkezelője.

## 2. Gyűjtött Adatok
Az alábbi személyes adatokat gyűjtjük:
- Email cím (kötelező)
- IP cím (biztonsági és hozzájárulási naplózáshoz)
- Feliratkozási preferenciák (hírlevél témakörök)
- Hozzájárulási időbélyegek

## 3. Adatkezelés Célja
Adatai kezelése a következő célokra történik:
- Heti AI hírlevél kiadások küldése
- Feliratkozási preferenciák kezelése
- Jogi megfelelőség biztosítása (GDPR)

## 4. Jogalap
Az adatkezelés az Ön kifejezett hozzájárulásán alapul (GDPR 6. cikk (1) a)).

## 5. Adatmegőrzés
- Aktív feliratkozások: Adatok megőrzése amíg a feliratkozás aktív
- Leiratkozás: Email 30 napig megőrizve, majd törlés
- Hozzájárulási naplók: 5 évig megőrizve jogi megfelelőség miatt

## 6. Az Ön Jogai
Önnek joga van:
- Adataihoz hozzáférni (15. cikk)
- Adatait helyesbíteni (16. cikk)
- Adatait töröltetni (17. cikk)
- Adatait exportálni (20. cikk)
- Hozzájárulását bármikor visszavonni

## 7. Kapcsolat
Adatvédelmi kérdésekkel kapcsolatban: privacy@ainewsportal.com

## 8. Változtatások
Ez a szabályzat frissülhet. A feliratkozókat jelentős változásokról értesítjük.
        """
    }
}


# ═══════════════════════════════════════════════════════════════
# ENDPOINTS
# ═══════════════════════════════════════════════════════════════

@router.get("/privacy-policy")
async def get_privacy_policy(lang: str = "en"):
    """Get the privacy policy in specified language"""
    if lang not in PRIVACY_POLICY:
        lang = "en"
    
    return PRIVACY_POLICY[lang]


@router.get("/export")
async def export_my_data(email: str, db: Session = Depends(get_db)):
    """
    Export all data associated with an email address.
    GDPR Article 20 - Right to Data Portability
    """
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found in our records")
    
    # Get consent history
    consent_logs = db.query(GDPRConsentLog).filter(
        GDPRConsentLog.subscriber_id == subscriber.id
    ).all()
    
    # Build export data
    export_data = {
        "export_date": datetime.utcnow().isoformat(),
        "format_version": "1.0",
        "subscriber": {
            "email": subscriber.email,
            "subscribed_at": subscriber.subscribed_at.isoformat() if subscriber.subscribed_at else None,
            "is_active": subscriber.is_active == 1,
            "email_verified": subscriber.email_verified == 1,
            "verified_at": subscriber.verified_at.isoformat() if subscriber.verified_at else None,
            "topic_preferences": json.loads(subscriber.topic_preferences) if subscriber.topic_preferences else [],
            "total_emails_received": subscriber.total_emails_received or 0,
            "last_email_sent_at": subscriber.last_email_sent_at.isoformat() if subscriber.last_email_sent_at else None,
            "unsubscribed_at": subscriber.unsubscribed_at.isoformat() if subscriber.unsubscribed_at else None
        },
        "gdpr_consent": {
            "consent_given": subscriber.gdpr_consent == 1,
            "consent_date": subscriber.gdpr_consent_date.isoformat() if subscriber.gdpr_consent_date else None,
            "consent_ip": subscriber.gdpr_consent_ip,
            "privacy_version": subscriber.privacy_version
        },
        "consent_history": [
            {
                "action": log.action,
                "timestamp": log.timestamp.isoformat() if log.timestamp else None,
                "ip_address": log.ip_address,
                "details": log.details
            }
            for log in consent_logs
        ]
    }
    
    # Log the export
    log = GDPRConsentLog(
        subscriber_id=subscriber.id,
        action="data_exported",
        details={"export_version": "1.0"}
    )
    db.add(log)
    db.commit()
    
    return JSONResponse(
        content=export_data,
        headers={
            "Content-Disposition": f'attachment; filename="gdpr_export_{email}_{datetime.utcnow().strftime("%Y%m%d")}.json"'
        }
    )


@router.delete("/delete-me")
async def delete_my_data(email: str, req: Request, db: Session = Depends(get_db)):
    """
    Delete all data associated with an email address.
    GDPR Article 17 - Right to Erasure (Right to be Forgotten)
    """
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found in our records")
    
    subscriber_id = subscriber.id
    ip_address = req.client.host if req.client else None
    user_agent = req.headers.get("user-agent", "")[:500]
    
    # Log the deletion request BEFORE deleting (for compliance)
    # Note: We keep an anonymized record of the deletion for audit purposes
    deletion_log = GDPRConsentLog(
        subscriber_id=None,  # Anonymized - no link to deleted data
        action="data_deleted",
        ip_address=ip_address,
        user_agent=user_agent,
        details={
            "deleted_email_hash": hash(email) % 10**10,  # Hash for audit without PII
            "deletion_date": datetime.utcnow().isoformat()
        }
    )
    db.add(deletion_log)
    
    # Delete consent logs for this subscriber
    db.query(GDPRConsentLog).filter(
        GDPRConsentLog.subscriber_id == subscriber_id
    ).delete()
    
    # Delete the subscriber
    db.delete(subscriber)
    db.commit()
    
    return {
        "status": "deleted",
        "message": "All your data has been permanently deleted",
        "confirmation_date": datetime.utcnow().isoformat()
    }


@router.get("/consent-log")
async def get_consent_history(email: str, db: Session = Depends(get_db)):
    """
    View consent history for an email address.
    For compliance verification.
    """
    subscriber = db.query(NewsletterSubscriber).filter(
        NewsletterSubscriber.email == email.lower().strip()
    ).first()
    
    if not subscriber:
        raise HTTPException(status_code=404, detail="Email not found")
    
    consent_logs = db.query(GDPRConsentLog).filter(
        GDPRConsentLog.subscriber_id == subscriber.id
    ).order_by(GDPRConsentLog.timestamp.desc()).all()
    
    return {
        "email": subscriber.email,
        "current_consent_status": subscriber.gdpr_consent == 1,
        "consent_history": [
            {
                "action": log.action,
                "timestamp": log.timestamp.isoformat() if log.timestamp else None,
                "ip_address": log.ip_address,
                "privacy_version": log.privacy_version
            }
            for log in consent_logs
        ]
    }
