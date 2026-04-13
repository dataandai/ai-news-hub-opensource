"""
Billing API Router
Handles invoices, usage tracking, and billing management.

Endpoints:
- GET /api/billing/invoices - List user's invoices
- GET /api/billing/invoices/{id}/pdf - Download invoice PDF
- GET /api/billing/usage - Get current usage statistics
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import io

from database import get_db
from auth import get_current_user
from models.subscription_models import (
    Invoice, Subscription, SubscriptionPlan, UserArticle,
    InvoiceStatus, ArticleStatus
)

router = APIRouter(prefix="/api/billing", tags=["billing"])


# ═══════════════════════════════════════════════════════════════
# PYDANTIC SCHEMAS
# ═══════════════════════════════════════════════════════════════

class InvoiceResponse(BaseModel):
    id: int
    invoice_number: str
    amount_total: float
    currency: str
    status: str
    created_at: datetime
    paid_at: Optional[datetime]
    pdf_url: Optional[str]
    period_start: Optional[datetime]
    period_end: Optional[datetime]
    
    class Config:
        from_attributes = True


class UsageResponse(BaseModel):
    subscription_active: bool
    plan_name: Optional[str]
    articles_used: int
    articles_limit: int
    articles_remaining: int
    period_end: Optional[datetime]
    recent_articles: List[dict]


class ArticleHistoryItem(BaseModel):
    id: int
    topic: str
    status: str
    queued_at: datetime
    completed_at: Optional[datetime]
    execution_time_seconds: int
    tokens_used: int
    
    class Config:
        from_attributes = True


# ═══════════════════════════════════════════════════════════════
# INVOICE ENDPOINTS
# ═══════════════════════════════════════════════════════════════

@router.get("/invoices", response_model=List[InvoiceResponse])
async def get_invoices(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 12  # Last 12 months by default
):
    """
    Get user's invoice history.
    """
    user_id = current_user.id if hasattr(current_user, 'id') else current_user.get('id')
    
    invoices = db.query(Invoice).filter(
        Invoice.user_id == user_id
    ).order_by(Invoice.created_at.desc()).limit(limit).all()
    
    return [
        InvoiceResponse(
            id=inv.id,
            invoice_number=inv.invoice_number,
            amount_total=float(inv.amount_total),
            currency=inv.currency,
            status=inv.status,
            created_at=inv.created_at,
            paid_at=inv.paid_at,
            pdf_url=inv.pdf_url,
            period_start=inv.period_start,
            period_end=inv.period_end
        )
        for inv in invoices
    ]


@router.get("/invoices/{invoice_id}/pdf")
async def download_invoice_pdf(
    invoice_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Download invoice as PDF.
    Generates IGIC-compliant invoice for Canary Islands.
    """
    user_id = current_user.id if hasattr(current_user, 'id') else current_user.get('id')
    
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.user_id == user_id
    ).first()
    
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    # If PDF already generated, return it
    if invoice.pdf_url:
        # TODO: Return from storage (Phase 4)
        pass
    
    # TODO: Generate PDF with InvoiceService (Phase 4)
    raise HTTPException(
        status_code=501,
        detail="PDF generation pending. Coming in Phase 4!"
    )


# ═══════════════════════════════════════════════════════════════
# USAGE ENDPOINTS
# ═══════════════════════════════════════════════════════════════

@router.get("/usage", response_model=UsageResponse)
async def get_usage_statistics(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current usage statistics for the billing period.
    Includes subscription status and article generation history.
    """
    user_id = current_user.id if hasattr(current_user, 'id') else current_user.get('id')
    
    # Get active subscription
    subscription = db.query(Subscription).filter(
        Subscription.user_id == user_id
    ).first()
    
    if not subscription:
        return UsageResponse(
            subscription_active=False,
            plan_name=None,
            articles_used=0,
            articles_limit=0,
            articles_remaining=0,
            period_end=None,
            recent_articles=[]
        )
    
    # Get plan details
    plan = db.query(SubscriptionPlan).filter(
        SubscriptionPlan.id == subscription.plan_id
    ).first()
    
    # Get recent articles
    recent_articles = db.query(UserArticle).filter(
        UserArticle.user_id == user_id
    ).order_by(UserArticle.queued_at.desc()).limit(10).all()
    
    articles_remaining = 0
    articles_limit = 0
    plan_name = None
    
    if plan:
        articles_limit = plan.article_limit_monthly
        articles_remaining = max(0, articles_limit - subscription.articles_used_this_period)
        plan_name = plan.display_name
    
    return UsageResponse(
        subscription_active=subscription.status in ["active", "trialing"],
        plan_name=plan_name,
        articles_used=subscription.articles_used_this_period,
        articles_limit=articles_limit,
        articles_remaining=articles_remaining,
        period_end=subscription.current_period_end,
        recent_articles=[
            {
                "id": art.id,
                "topic": art.topic[:100] + "..." if len(art.topic) > 100 else art.topic,
                "status": art.status,
                "queued_at": art.queued_at.isoformat() if art.queued_at else None,
                "completed_at": art.completed_at.isoformat() if art.completed_at else None
            }
            for art in recent_articles
        ]
    )


@router.get("/articles", response_model=List[ArticleHistoryItem])
async def get_article_history(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 50,
    status: Optional[str] = None
):
    """
    Get user's Grand Master article generation history.
    """
    user_id = current_user.id if hasattr(current_user, 'id') else current_user.get('id')
    
    query = db.query(UserArticle).filter(UserArticle.user_id == user_id)
    
    if status:
        query = query.filter(UserArticle.status == status)
    
    articles = query.order_by(UserArticle.queued_at.desc()).limit(limit).all()
    
    return [
        ArticleHistoryItem(
            id=art.id,
            topic=art.topic,
            status=art.status,
            queued_at=art.queued_at,
            completed_at=art.completed_at,
            execution_time_seconds=art.execution_time_seconds or 0,
            tokens_used=art.tokens_used or 0
        )
        for art in articles
    ]
