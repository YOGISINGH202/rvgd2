# backend/api/v1/posts.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from typing import List, Optional
import os
from datetime import datetime

from ..models.post import Post, Comment, PostVote, CommentVote
from ..models.user import User
from ..schemas.post import (
    PostCreate, PostUpdate, PostResponse, 
    CommentCreate, CommentUpdate, CommentResponse,
    VoteCreate, VoteResponse
)
from ..config.database import get_db
from ..services.file_storage_service import upload_file
from ..services.notification_service import send_notification

router = APIRouter(prefix="/posts", tags=["posts"])

@router.post("/", response_model=PostResponse)
async def create_post(
    title: str,
    content: Optional[str] = None,
    poi_id: Optional[int] = None,
    image: UploadFile = File(None),
    audio: UploadFile = File(None),
    author_id: int = None,
    db: Session = Depends(get_db)
):
    """Create a new post with optional image/audio"""
    # Upload files if provided
    image_url = None
    audio_url = None
    
    if image:
        image_url = await upload_file(image, "posts/images/")
    if audio:
        audio_url = await upload_file(audio, "posts/audio/")
    
    # Create post
    post = Post(
        title=title,
        content=content,
        image_url=image_url,
        audio_url=audio_url,
        author_id=author_id,
        poi_id=poi_id
    )
    
    db.add(post)
    db.commit()
    db.refresh(post)
    
    # Get author info for response
    author = db.query(User).filter(User.id == post.author_id).first()
    
    return PostResponse(
        id=post.id,
        title=post.title,
        content=post.content,
        image_url=post.image_url,
        audio_url=post.audio_url,
        poi_id=post.poi_id,
        author={
            "id": author.id,
            "name": author.name,
            "avatar_url": author.avatar_url,
            "is_verified": author.is_verified
        },
        likes_count=post.likes_count,
        dislikes_count=post.dislikes_count,
        comments_count=post.comments_count,
        shares_count=post.shares_count,
        views_count=post.views_count,
        is_verified=post.is_verified,
        created_at=post.created_at,
        updated_at=post.updated_at
    )

@router.get("/", response_model=List[PostResponse])
def get_posts(
    skip: int = 0,
    limit: int = 20,
    poi_id: Optional[int] = None,
    author_id: Optional[int] = None,
    verified_only: bool = False,
    db: Session = Depends(get_db)
):
    """Get posts with filtering options"""
    query = db.query(Post)
    
    if poi_id:
        query = query.filter(Post.poi_id == poi_id)
    if author_id:
        query = query.filter(Post.author_id == author_id)
    if verified_only:
        query = query.filter(Post.is_verified == True)
    
    posts = query.order_by(desc(Post.created_at)).offset(skip).limit(limit).all()
    
    # Enrich with author info
    result = []
    for post in posts:
        author = db.query(User).filter(User.id == post.author_id).first()
        result.append(PostResponse(
            id=post.id,
            title=post.title,
            content=post.content,
            image_url=post.image_url,
            audio_url=post.audio_url,
            poi_id=post.poi_id,
            author={
                "id": author.id,
                "name": author.name,
                "avatar_url": author.avatar_url,
                "is_verified": author.is_verified
            },
            likes_count=post.likes_count,
            dislikes_count=post.dislikes_count,
            comments_count=post.comments_count,
            shares_count=post.shares_count,
            views_count=post.views_count,
            is_verified=post.is_verified,
            created_at=post.created_at,
            updated_at=post.updated_at
        ))
    
    return result

@router.get("/{post_id}", response_model=PostResponse)
def get_post(post_id: int, db: Session = Depends(get_db)):
    """Get a specific post with comments"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Increment view count
    post.views_count = (post.views_count or 0) + 1
    db.commit()
    
    # Get author
    author = db.query(User).filter(User.id == post.author_id).first()
    
    # Get comments (top-level only, replies handled recursively)
    comments = db.query(Comment).filter(
        and_(Comment.post_id == post_id, Comment.parent_id.is_(None))
    ).order_by(desc(Comment.created_at)).all()
    
    # Build comment tree
    def build_comment_tree(comment):
        author = db.query(User).filter(User.id == comment.author_id).first()
        replies = db.query(Comment).filter(Comment.parent_id == comment.id).order_by(
            Comment.created_at
        ).all()
        
        return CommentResponse(
            id=comment.id,
            content=comment.content,
            author={
                "id": author.id,
                "name": author.name,
                "avatar_url": author.avatar_url,
                "is_verified": author.is_verified
            },
            likes_count=comment.likes_count,
            dislikes_count=comment.dislikes_count,
            is_edited=comment.is_edited,
            created_at=comment.created_at,
            updated_at=comment.updated_at,
            replies=[build_comment_tree(reply) for reply in replies]
        )
    
    comment_tree = [build_comment_tree(comment) for comment in comments]
    
    return PostResponse(
        id=post.id,
        title=post.title,
        content=post.content,
        image_url=post.image_url,
        audio_url=post.audio_url,
        poi_id=post.poi_id,
        author={
            "id": author.id,
            "name": author.name,
            "avatar_url": author.avatar_url,
            "is_verified": author.is_verified
        },
        likes_count=post.likes_count,
        dislikes_count=post.dislikes_count,
        comments_count=post.comments_count,
        shares_count=post.shares_count,
        views_count=post.views_count,
        is_verified=post.is_verified,
        created_at=post.created_at,
        updated_at=post.updated_at,
        comments=comment_tree
    )

@router.put("/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: int,
    post_update: PostUpdate,
    db: Session = Depends(get_db)
):
    """Update a post"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    update_data = post_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(post, key, value)
    
    post.updated_at = datetime.utcnow()
    post.is_edited = True
    
    db.commit()
    db.refresh(post)
    
    # Get author info
    author = db.query(User).filter(User.id == post.author_id).first()
    
    return PostResponse(
        id=post.id,
        title=post.title,
        content=post.content,
        image_url=post.image_url,
        audio_url=post.audio_url,
        poi_id=post.poi_id,
        author={
            "id": author.id,
            "name": author.name,
            "avatar_url": author.avatar_url,
            "is_verified": author.is_verified
        },
        likes_count=post.likes_count,
        dislikes_count=post.dislikes_count,
        comments_count=post.comments_count,
        shares_count=post.shares_count,
        views_count=post.views_count,
        is_verified=post.is_verified,
        created_at=post.created_at,
        updated_at=post.updated_at
    )

@router.delete("/{post_id}")
def delete_post(post_id: int, db: Session = Depends(get_db)):
    """Delete a post"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    db.delete(post)
    db.commit()
    return {"message": "Post deleted successfully"}

# Comments endpoints
@router.post("/comments", response_model=CommentResponse)
def create_comment(
    comment: CommentCreate,
    author_id: int,
    db: Session = Depends(get_db)
):
    """Create a comment or reply"""
    # Verify post exists
    post = db.query(Post).filter(Post.id == comment.post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Verify parent comment exists if provided
    if comment.parent_id:
        parent_comment = db.query(Comment).filter(Comment.id == comment.parent_id).first()
        if not parent_comment:
            raise HTTPException(status_code=404, detail="Parent comment not found")
    
    # Create comment
    db_comment = Comment(
        content=comment.content,
        author_id=author_id,
        post_id=comment.post_id,
        parent_id=comment.parent_id
    )
    
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    
    # Update post comment count
    post.comments_count = (post.comments_count or 0) + 1
    db.commit()
    
    # Get author info
    author = db.query(User).filter(User.id == db_comment.author_id).first()
    
    # Send notification to post author (except if commenting on own post)
    if post.author_id != author_id:
        send_notification(
            user_id=post.author_id,
            title="New Comment",
            message=f"{author.name} commented on your post",
            type="comment"
        )
    
    # Send notification to parent comment author (if it's a reply)
    if comment.parent_id and parent_comment.author_id != author_id and parent_comment.author_id != post.author_id:
        send_notification(
            user_id=parent_comment.author_id,
            title="New Reply",
            message=f"{author.name} replied to your comment",
            type="reply"
        )
    
    return CommentResponse(
        id=db_comment.id,
        content=db_comment.content,
        author={
            "id": author.id,
            "name": author.name,
            "avatar_url": author.avatar_url,
            "is_verified": author.is_verified
        },
        likes_count=db_comment.likes_count,
        dislikes_count=db_comment.dislikes_count,
        is_edited=db_comment.is_edited,
        created_at=db_comment.created_at,
        updated_at=db_comment.updated_at,
        replies=[]
    )

@router.put("/comments/{comment_id}", response_model=CommentResponse)
def update_comment(
    comment_id: int,
    comment_update: CommentUpdate,
    db: Session = Depends(get_db)
):
    """Update a comment"""
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    
    comment.content = comment_update.content
    comment.is_edited = True
    comment.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(comment)
    
    # Get author info
    author = db.query(User).filter(User.id == comment.author_id).first()
    
    return CommentResponse(
        id=comment.id,
        content=comment.content,
        author={
            "id": author.id,
            "name": author.name,
            "avatar_url": author.avatar_url,
            "is_verified": author.is_verified
        },
        likes_count=comment.likes_count,
        dislikes_count=comment.dislikes_count,
        is_edited=comment.is_edited,
        created_at=comment.created_at,
        updated_at=comment.updated_at,
        replies=[]
    )

@router.delete("/comments/{comment_id}")
def delete_comment(comment_id: int, db: Session = Depends(get_db)):
    """Delete a comment"""
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    
    # Update post comment count
    post = db.query(Post).filter(Post.id == comment.post_id).first()
    if post:
        post.comments_count = max(0, (post.comments_count or 0) - 1)
    
    db.delete(comment)
    db.commit()
    return {"message": "Comment deleted successfully"}

# Voting endpoints
@router.post("/vote", response_model=VoteResponse)
def vote(
    vote_data: VoteCreate,
    user_id: int,
    db: Session = Depends(get_db)
):
    """Vote on a post or comment"""
    # Validate vote type
    if vote_data.vote_type not in [1, -1]:
        raise HTTPException(status_code=400, detail="Invalid vote type. Use 1 for like, -1 for dislike")
    
    # Check if voting on post or comment
    if vote_data.post_id:
        # Voting on post
        post = db.query(Post).filter(Post.id == vote_data.post_id).first()
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
        
        # Check if user already voted
        existing_vote = db.query(PostVote).filter(
            and_(PostVote.user_id == user_id, PostVote.post_id == vote_data.post_id)
        ).first()
        
        if existing_vote:
            # Update existing vote
            old_vote_type = existing_vote.vote_type
            existing_vote.vote_type = vote_data.vote_type
            existing_vote.updated_at = datetime.utcnow()
        else:
            # Create new vote
            existing_vote = PostVote(
                user_id=user_id,
                post_id=vote_data.post_id,
                vote_type=vote_data.vote_type
            )
            db.add(existing_vote)
            old_vote_type = 0
        
        # Update post counts
        if old_vote_type == 1:  # Was liked
            post.likes_count = max(0, (post.likes_count or 0) - 1)
        elif old_vote_type == -1:  # Was disliked
            post.dislikes_count = max(0, (post.dislikes_count or 0) - 1)
        
        if vote_data.vote_type == 1:  # Now liked
            post.likes_count = (post.likes_count or 0) + 1
        elif vote_data.vote_type == -1:  # Now disliked
            post.dislikes_count = (post.dislikes_count or 0) + 1
        
        db.commit()
        db.refresh(existing_vote)
        return VoteResponse.from_orm(existing_vote)
    
    elif vote_data.comment_id:
        # Voting on comment
        comment = db.query(Comment).filter(Comment.id == vote_data.comment_id).first()
        if not comment:
            raise HTTPException(status_code=404, detail="Comment not found")
        
        # Check if user already voted
        existing_vote = db.query(CommentVote).filter(
            and_(CommentVote.user_id == user_id, CommentVote.comment_id == vote_data.comment_id)
        ).first()
        
        if existing_vote:
            # Update existing vote
            old_vote_type = existing_vote.vote_type
            existing_vote.vote_type = vote_data.vote_type
            existing_vote.updated_at = datetime.utcnow()
        else:
            # Create new vote
            existing_vote = CommentVote(
                user_id=user_id,
                comment_id=vote_data.comment_id,
                vote_type=vote_data.vote_type
            )
            db.add(existing_vote)
            old_vote_type = 0
        
        # Update comment counts
        if old_vote_type == 1:  # Was liked
            comment.likes_count = max(0, (comment.likes_count or 0) - 1)
        elif old_vote_type == -1:  # Was disliked
            comment.dislikes_count = max(0, (comment.dislikes_count or 0) - 1)
        
        if vote_data.vote_type == 1:  # Now liked
            comment.likes_count = (comment.likes_count or 0) + 1
        elif vote_data.vote_type == -1:  # Now disliked
            comment.dislikes_count = (comment.dislikes_count or 0) + 1
        
        db.commit()
        db.refresh(existing_vote)
        return VoteResponse.from_orm(existing_vote)
    
    else:
        raise HTTPException(status_code=400, detail="Must provide either post_id or comment_id")

@router.delete("/vote")
def remove_vote(
    post_id: Optional[int] = None,
    comment_id: Optional[int] = None,
    user_id: int = None,
    db: Session = Depends(get_db)
):
    """Remove a vote"""
    if post_id:
        vote = db.query(PostVote).filter(
            and_(PostVote.user_id == user_id, PostVote.post_id == post_id)
        ).first()
        
        if vote:
            # Update post counts
            post = db.query(Post).filter(Post.id == post_id).first()
            if post:
                if vote.vote_type == 1:
                    post.likes_count = max(0, (post.likes_count or 0) - 1)
                elif vote.vote_type == -1:
                    post.dislikes_count = max(0, (post.dislikes_count or 0) - 1)
            
            db.delete(vote)
            db.commit()
            return {"message": "Vote removed successfully"}
    
    elif comment_id:
        vote = db.query(CommentVote).filter(
            and_(CommentVote.user_id == user_id, CommentVote.comment_id == comment_id)
        ).first()
        
        if vote:
            # Update comment counts
            comment = db.query(Comment).filter(Comment.id == comment_id).first()
            if comment:
                if vote.vote_type == 1:
                    comment.likes_count = max(0, (comment.likes_count or 0) - 1)
                elif vote.vote_type == -1:
                    comment.dislikes_count = max(0, (comment.dislikes_count or 0) - 1)
            
            db.delete(vote)
            db.commit()
            return {"message": "Vote removed successfully"}
    
    return {"message": "No vote found to remove"}