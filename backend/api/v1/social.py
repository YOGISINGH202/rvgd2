# backend/api/v1/social.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List

from ...models.post import Post as PostModel
from ...models.comment import Comment as CommentModel
from ...models.like import Like as LikeModel
from ...models.leaderboard import Leaderboard as LeaderboardModel
from ...schemas.social import Post, Comment, Like, LeaderboardEntry
from ...config.database import get_db
from ...services.file_storage_service import save_image
from ...services.gamification_service import award_points

router = APIRouter(prefix="/social", tags=["Social"])

# --- POST /posts ---
@router.post("/posts", response_model=Post)
async def create_post(
    user_id: int = Form(...),
    content: str = Form(None),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    image_url = None
    if image:
        image_url = save_image(image)

    post = PostModel(
        user_id=user_id,
        content=content,
        image_url=image_url
    )
    db.add(post)
    db.commit()
    db.refresh(post)

    # Award 15 points for posting
    award_points(db, user_id, 15)

    return post

# --- GET /posts ---
@router.get("/posts", response_model=List[Post])
def get_all_posts(db: Session = Depends(get_db)):
    posts = db.query(PostModel).order_by(PostModel.created_at.desc()).all()
    return posts

# --- POST /posts/{post_id}/like ---
@router.post("/posts/{post_id}/like", response_model=Like)
def like_post(post_id: int, user_id: int, db: Session = Depends(get_db)):
    existing_like = db.query(LikeModel).filter(
        LikeModel.post_id == post_id,
        LikeModel.user_id == user_id
    ).first()

    if existing_like:
        raise HTTPException(status_code=400, detail="Already liked this post")

    like = LikeModel(post_id=post_id, user_id=user_id)
    db.add(like)
    db.commit()
    db.refresh(like)

    # Increment likes count
    post = db.query(PostModel).filter(PostModel.id == post_id).first()
    post.likes_count += 1
    db.commit()

    # Award 5 points for liking
    award_points(db, user_id, 5)

    return like

# --- POST /posts/{post_id}/comment ---
@router.post("/posts/{post_id}/comment", response_model=Comment)
def add_comment(post_id: int, user_id: int, content: str, db: Session = Depends(get_db)):
    comment = CommentModel(post_id=post_id, user_id=user_id, content=content)
    db.add(comment)
    db.commit()
    db.refresh(comment)

    # Increment comments count
    post = db.query(PostModel).filter(PostModel.id == post_id).first()
    post.comments_count += 1
    db.commit()

    return comment

# --- GET /leaderboard ---
@router.get("/leaderboard", response_model=List[LeaderboardEntry])
def get_leaderboard(db: Session = Depends(get_db)):
    entries = db.query(LeaderboardModel).order_by(LeaderboardModel.total_points.desc()).limit(10).all()
    return entries