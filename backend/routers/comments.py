"""
Comments Router

Handles comment CRUD operations and moderation.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db, Comment, Article
from datetime import datetime

router = APIRouter()


class CommentCreate(BaseModel):
    article_id: int
    author: str
    content: str


class CommentUpdate(BaseModel):
    content: str


@router.get("/comments/{article_id}", tags=["Comments"])
async def get_comments(article_id: int, db: Session = Depends(get_db)):
    """Get all approved comments for an article"""
    comments = db.query(Comment).filter(
        Comment.article_id == article_id,
        Comment.status == "approved"
    ).order_by(Comment.timestamp.desc()).all()
    
    return {"comments": comments}


@router.post("/comments", tags=["Comments"])
async def create_comment(comment: CommentCreate, db: Session = Depends(get_db)):
    """Create a new comment (requires moderation)"""
    try:
        from moderation import is_content_appropriate
        is_appropriate, reason = is_content_appropriate(comment.content)
        
        new_comment = Comment(
            article_id=comment.article_id,
            author_name=comment.author,
            content=comment.content,
            status="approved" if is_appropriate else "rejected",
            moderation_reason=reason if not is_appropriate else "Auto-approved",
            timestamp=datetime.now()
        )
        
        db.add(new_comment)
        db.commit()
        db.refresh(new_comment)
        
        return {"status": "created", "comment": new_comment, "moderation_status": new_comment.status}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/comments/{comment_id}", tags=["Comments"])
async def edit_comment(comment_id: int, update: CommentUpdate, db: Session = Depends(get_db)):
    """Edit an existing comment"""
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    
    comment.content = update.content
    comment.updated_at = datetime.now()
    comment.is_edited = 1
    
    # Re-run moderation
    try:
        from moderation import is_content_appropriate
        is_appropriate, reason = is_content_appropriate(update.content)
        comment.status = "approved" if is_appropriate else "rejected"
        comment.moderation_reason = reason if not is_appropriate else "Edited content approved"
    except:
        pass
    
    db.commit()
    db.refresh(comment)
    
    return {"status": "updated", "is_edited": comment.is_edited, "moderation_status": comment.status}


@router.delete("/comments/{comment_id}", tags=["Comments"])
async def delete_comment(comment_id: int, db: Session = Depends(get_db)):
    """Delete a comment"""
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    
    db.delete(comment)
    db.commit()
    
    return {"status": "deleted"}
