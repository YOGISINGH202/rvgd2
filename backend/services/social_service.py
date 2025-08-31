# backend/services/social_service.py
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from ..models.post import Post
from ..models.comment import Comment
from ..models.like import Like
from ..models.badge import Badge
from ..models.user_badge import UserBadge
from ..models.leaderboard import Leaderboard
from ..schemas.social import PostCreate, CommentCreate, LikeCreate, BadgeCreate, UserBadgeCreate
from .gamification_service import award_points, check_badge_earnings
from .file_storage_service import upload_file
import uuid
import os
from pathlib import Path

class SocialService:
    def __init__(self, db: Session):
        self.db = db

    def create_post(self, user_id: int, content: str, image_file = None) -> Post:
        """Create a new post with optional image upload"""
        image_url = None
        if image_file:
            # Generate unique filename
            file_extension = os.path.splitext(image_file.filename)[1]
            file_name = f"post_{uuid.uuid4()}{file_extension}"
            file_path = f"static/images/posts/{file_name}"
            
            # Ensure directory exists
            os.makedirs(Path(file_path).parent, exist_ok=True)
            
            # Save file locally (in production, this would go to S3)
            with open(file_path, "wb") as f:
                content = image_file.file.read()
                f.write(content)
            
            # In production, use: image_url = upload_file(image_file, f"posts/{file_name}")
            image_url = f"/static/images/posts/{file_name}"

        # Create post
        db_post = Post(
            user_id=user_id,
            content=content,
            image_url=image_url
        )
        self.db.add(db_post)
        self.db.commit()
        self.db.refresh(db_post)

        # Award points for posting (15 points)
        award_points(self.db, user_id, 15, "Posted content")

        # Check for badge earnings
        check_badge_earnings(self.db, user_id)

        return db_post

    def get_posts(self, skip: int = 0, limit: int = 100) -> List[Post]:
        """Get all posts ordered by creation date"""
        return self.db.query(Post).order_by(desc(Post.created_at)).offset(skip).limit(limit).all()

    def get_post(self, post_id: int) -> Optional[Post]:
        """Get a specific post by ID"""
        return self.db.query(Post).filter(Post.id == post_id).first()

    def like_post(self, user_id: int, post_id: int) -> bool:
        """Like a post (returns True if successful)"""
        # Check if user already liked this post
        existing_like = self.db.query(Like).filter(
            Like.post_id == post_id,
            Like.user_id == user_id
        ).first()
        
        if existing_like:
            return False  # Already liked

        # Create like
        db_like = Like(
            post_id=post_id,
            user_id=user_id
        )
        self.db.add(db_like)
        
        # Update post likes count
        post = self.db.query(Post).filter(Post.id == post_id).first()
        if post:
            post.likes_count += 1
        
        self.db.commit()

        # Award points for liking (5 points)
        award_points(self.db, user_id, 5, "Liked a post")

        # Check for badge earnings
        check_badge_earnings(self.db, user_id)

        return True

    def unlike_post(self, user_id: int, post_id: int) -> bool:
        """Unlike a post (returns True if successful)"""
        like = self.db.query(Like).filter(
            Like.post_id == post_id,
            Like.user_id == user_id
        ).first()
        
        if not like:
            return False  # Not liked

        # Remove like
        self.db.delete(like)
        
        # Update post likes count
        post = self.db.query(Post).filter(Post.id == post_id).first()
        if post and post.likes_count > 0:
            post.likes_count -= 1
        
        self.db.commit()
        return True

    def add_comment(self, user_id: int, post_id: int, content: str) -> Comment:
        """Add a comment to a post"""
        db_comment = Comment(
            post_id=post_id,
            user_id=user_id,
            content=content
        )
        self.db.add(db_comment)
        
        # Update post comments count
        post = self.db.query(Post).filter(Post.id == post_id).first()
        if post:
            post.comments_count += 1
        
        self.db.commit()
        self.db.refresh(db_comment)

        # Award points for commenting (10 points)
        award_points(self.db, user_id, 10, "Added comment")

        # Check for badge earnings
        check_badge_earnings(self.db, user_id)

        return db_comment

    def get_comments_for_post(self, post_id: int) -> List[Comment]:
        """Get all comments for a specific post"""
        return self.db.query(Comment).filter(Comment.post_id == post_id).order_by(Comment.created_at).all()

    def create_badge(self, badge_data: BadgeCreate) -> Badge:
        """Create a new badge"""
        db_badge = Badge(**badge_data.dict())
        self.db.add(db_badge)
        self.db.commit()
        self.db.refresh(db_badge)
        return db_badge

    def get_badges(self) -> List[Badge]:
        """Get all badges"""
        return self.db.query(Badge).all()

    def award_badge(self, user_id: int, badge_id: int) -> bool:
        """Award a badge to a user (returns True if successful)"""
        # Check if user already has this badge
        existing_award = self.db.query(UserBadge).filter(
            UserBadge.user_id == user_id,
            UserBadge.badge_id == badge_id
        ).first()
        
        if existing_award:
            return False  # Already awarded

        # Award badge
        db_user_badge = UserBadge(
            user_id=user_id,
            badge_id=badge_id
        )
        self.db.add(db_user_badge)
        self.db.commit()
        return True

    def get_user_badges(self, user_id: int) -> List[Badge]:
        """Get all badges awarded to a user"""
        return self.db.query(Badge).join(UserBadge).filter(UserBadge.user_id == user_id).all()

    def get_leaderboard(self, limit: int = 10) -> List[dict]:
        """Get leaderboard with user info"""
        # This would join with user table in production
        leaderboard_entries = self.db.query(Leaderboard).order_by(desc(Leaderboard.total_points)).limit(limit).all()
        
        result = []
        for i, entry in enumerate(leaderboard_entries):
            result.append({
                "user_id": entry.user_id,
                "user_name": f"User {entry.user_id}",  # Placeholder - would join with user table
                "total_points": entry.total_points,
                "streak_days": entry.streak_days,
                "rank": i + 1
            })
        
        return result

    def update_leaderboard(self, user_id: int, points: int) -> None:
        """Update user's points in leaderboard"""
        leaderboard_entry = self.db.query(Leaderboard).filter(Leaderboard.user_id == user_id).first()
        
        if not leaderboard_entry:
            leaderboard_entry = Leaderboard(user_id=user_id, total_points=points)
            self.db.add(leaderboard_entry)
        else:
            leaderboard_entry.total_points += points
            
        self.db.commit()

# Convenience function
def get_social_service(db: Session):
    return SocialService(db)
