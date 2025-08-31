# backend/api/v1/users.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import datetime
import json

from ..models.user import User
from ..models.post import Post
from ..models.badge import Badge
from ..models.follow import Follow
from ..schemas.user import (
    User, UserCreate, UserUpdate, UserProfileResponse, 
    PostCreate, Post as PostSchema
)
from ..config.database import get_db
from ..services.gamification_service import update_user_points

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/{user_id}/profile", response_model=User)
def get_user_profile(user_id: int, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.get("/profile", response_model=UserProfileResponse)
def get_user_profile(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get complete user profile with all details"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get user's posts
    posts = db.query(Post).filter(Post.author_id == user_id).order_by(desc(Post.created_at)).all()
    
    # Get user's badges
    badge_objects = []
    if user.badges:
        badge_ids = [b['id'] if isinstance(b, dict) else b for b in user.badges]
        badge_objects = db.query(Badge).filter(Badge.id.in_(badge_ids)).all()
    
    # Calculate additional profile data
    total_visits = len(user.travel_history) if user.travel_history else 0
    last_visited = None
    if user.travel_history:
        last_visited_item = max(user.travel_history, key=lambda x: x['timestamp'])
        last_visited = last_visited_item['timestamp']
    
    # Get user rank (simplified - top by points)
    rank_query = db.query(User.id, func.rank().over(
        order_by=desc(User.points)
    ).label('rank')).subquery()
    
    user_rank = db.query(rank_query.c.rank).filter(rank_query.c.id == user_id).first()
    rank = user_rank.rank if user_rank else None
    
    return UserProfileResponse(
        id=user.id,
        email=user.email,
        name=user.name,
        country=user.country,
        language_pref=user.language_pref,
        avatar_url=user.avatar_url,
        points=user.points,
        travel_history=user.travel_history or [],
        badges=badge_objects,
        followers_count=user.followers_count,
        following_count=user.following_count,
        is_verified=user.is_verified,
        bio=user.bio,
        posts=posts,
        created_at=user.created_at,
        total_visits=total_visits,
        last_visited=last_visited,
        rank=rank
    )

@router.put("/profile", response_model=User)
def update_user_profile(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db)
):
    """Update user profile information"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = user_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)
    
    db.commit()
    db.refresh(user)
    return user

@router.post("/track-visit")
def track_visit(user_id: int, poi_id: int, poi_name: str = None):
    """Track user visit to a POI"""
    db = next(get_db())
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        visit_data = {
            "poi_id": poi_id,
            "poi_name": poi_name,
            "timestamp": datetime.utcnow().isoformat()
        }

        # Append to travel_history
        if not user.travel_history:
            user.travel_history = []
        user.travel_history.append(visit_data)

        # Award points for visit (gamification)
        update_user_points(user_id, 10, "visited_poi", db)  # 10 points per visit

        db.commit()
        return {"message": "Visit tracked successfully", "points_awarded": 10}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.post("/posts", response_model=PostSchema)
def create_post(
    user_id: int,
    post: PostCreate,
    db: Session = Depends(get_db)
):
    """Create a new post by user"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db_post = Post(**post.dict(), author_id=user_id)
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    
    # Update user's post count
    user.posts_count = (user.posts_count or 0) + 1
    db.commit()
    
    return db_post

@router.get("/posts", response_model=List[PostSchema])
def get_user_posts(
    user_id: int,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get all posts by a user"""
    posts = db.query(Post).filter(Post.author_id == user_id).order_by(desc(Post.created_at)).offset(skip).limit(limit).all()
    return posts

@router.post("/follow")
def follow_user(
    follower_id: int,
    followed_id: int,
    db: Session = Depends(get_db)
):
    """Follow another user"""
    if follower_id == followed_id:
        raise HTTPException(status_code=400, detail="Cannot follow yourself")
    
    # Check if already following
    existing_follow = db.query(Follow).filter(
        Follow.follower_id == follower_id,
        Follow.followed_id == followed_id
    ).first()
    
    if existing_follow:
        raise HTTPException(status_code=400, detail="Already following this user")
    
    # Create follow relationship
    follow = Follow(follower_id=follower_id, followed_id=followed_id)
    db.add(follow)
    
    # Update counts
    follower = db.query(User).filter(User.id == follower_id).first()
    followed = db.query(User).filter(User.id == followed_id).first()
    
    if follower and followed:
        follower.following_count = (follower.following_count or 0) + 1
        followed.followers_count = (followed.followers_count or 0) + 1
    
    db.commit()
    return {"message": "Successfully followed user"}

@router.delete("/unfollow")
def unfollow_user(
    follower_id: int,
    followed_id: int,
    db: Session = Depends(get_db)
):
    """Unfollow a user"""
    follow = db.query(Follow).filter(
        Follow.follower_id == follower_id,
        Follow.followed_id == followed_id
    ).first()
    
    if not follow:
        raise HTTPException(status_code=400, detail="Not following this user")
    
    db.delete(follow)
    
    # Update counts
    follower = db.query(User).filter(User.id == follower_id).first()
    followed = db.query(User).filter(User.id == followed_id).first()
    
    if follower and followed:
        follower.following_count = max(0, (follower.following_count or 0) - 1)
        followed.followers_count = max(0, (followed.followers_count or 0) - 1)
    
    db.commit()
    return {"message": "Successfully unfollowed user"}

@router.get("/followers", response_model=List[User])
def get_followers(
    user_id: int,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get followers of a user"""
    followers = db.query(User).join(Follow, Follow.follower_id == User.id).filter(
        Follow.followed_id == user_id
    ).offset(skip).limit(limit).all()
    return followers

@router.get("/following", response_model=List[User])
def get_following(
    user_id: int,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get users that a user is following"""
    following = db.query(User).join(Follow, Follow.followed_id == User.id).filter(
        Follow.follower_id == user_id
    ).offset(skip).limit(limit).all()
    return following