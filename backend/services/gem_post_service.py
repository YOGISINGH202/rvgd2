# backend/services/gem_post_service.py
from sqlalchemy.orm import Session
from ..models.gem_post import GemPost
from ..models.post_comment import PostComment
from ..schemas.gem_post import GemPostCreate, PostCommentCreate
from typing import List, Optional
import uuid
import os
from pathlib import Path

def get_post(db: Session, post_id: int) -> Optional[GemPost]:
    return db.query(GemPost).filter(GemPost.id == post_id).first()

def get_posts_for_gem(db: Session, gem_id: int, skip: int = 0, limit: int = 100) -> List[GemPost]:
    return (db.query(GemPost)
            .filter(GemPost.gem_id == gem_id)
            .order_by(GemPost.votes.desc())
            .offset(skip)
            .limit(limit)
            .all())

from ..models.gem import Gem

# Update the create_post function
def create_post(db: Session, post: GemPostCreate, user_id: int, image_url: Optional[str] = None) -> GemPost:
    # Verify gem exists
    gem = db.query(Gem).filter(Gem.id == post.gem_id).first()
    if not gem:
        raise ValueError("Gem not found")
    
    db_post = GemPost(
        gem_id=post.gem_id,
        user_id=user_id,
        caption=post.caption,
        image_url=image_url,
        votes=0
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

def vote_post(db: Session, post_id: int) -> Optional[GemPost]:
    db_post = get_post(db, post_id)
    if db_post:
        db_post.votes += 1
        db.commit()
        db.refresh(db_post)
        return db_post
    return None

def create_comment(db: Session, comment: PostCommentCreate, post_id: int, user_id: int) -> PostComment:
    db_comment = PostComment(
        post_id=post_id,
        user_id=user_id,
        content=comment.content
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment

def get_comments_for_post(db: Session, post_id: int) -> List[PostComment]:
    return db.query(PostComment).filter(PostComment.post_id == post_id).all()

def delete_post(db: Session, post_id: int) -> bool:
    db_post = get_post(db, post_id)
    if db_post:
        db.delete(db_post)
        db.commit()
        return True
    return False
