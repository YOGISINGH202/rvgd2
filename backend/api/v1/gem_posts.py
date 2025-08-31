# backend/api/v1/gem_posts.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from ...models.gem_post import GemPost
from ...models.post_comment import PostComment
from ...schemas.gem_post import (
    GemPostCreate, GemPostUpdate, GemPost, GemPostWithDistance,
    PostCommentCreate, PostComment
)
from ...config.database import get_db
from ...services.gem_post_service import (
    get_post, get_posts_for_gem, create_post, vote_post, 
    create_comment, get_comments_for_post, delete_post
)
from ...services.geolocation_service import get_posts_for_gem_in_radius
from ...services.file_storage_service import upload_file_to_s3

router = APIRouter(prefix="/gem-posts", tags=["gem_posts"])

@router.post("/", response_model=GemPost)
async def create_gem_post(
    gem_id: int = Form(...),
    caption: Optional[str] = Form(None),
    user_id: int = Form(...),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    """
    Create a new post for a gem
    """
    try:
        # Upload image if provided
        image_url = None
        if image:
            try:
                file_extension = os.path.splitext(image.filename)[1]
                unique_filename = f"posts/{uuid.uuid4()}{file_extension}"
                image_url = await upload_file_to_s3(image, unique_filename)
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Failed to upload image: {str(e)}")
        
        # Create post object
        post_data = GemPostCreate(
            gem_id=gem_id,
            caption=caption
        )
        
        db_post = create_post(db, post_data, user_id, image_url)
        
        # Add user information
        post_dict = db_post.__dict__.copy()
        if db_post.user:
            post_dict['user_name'] = db_post.user.name if hasattr(db_post.user, 'name') else db_post.user.email
        else:
            post_dict['user_name'] = "Anonymous"
            
        # Add gem information
        if db_post.gem:
            post_dict['gem_title'] = db_post.gem.title
            post_dict['gem_location'] = f"{db_post.gem.latitude}, {db_post.gem.longitude}" if db_post.gem.latitude and db_post.gem.longitude else "Location not available"
        
        return GemPost(**post_dict)
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/gem/{gem_id}", response_model=List[GemPost])
def read_posts_for_gem(
    gem_id: int,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    max_distance_km: float = 15.0,
    db: Session = Depends(get_db)
):
    """
    Get all posts for a specific gem, optionally filtered by location
    """
    if latitude is not None and longitude is not None:
        posts = get_posts_for_gem_in_radius(db, gem_id, latitude, longitude, max_distance_km)
    else:
        posts = get_posts_for_gem(db, gem_id)
    
    # Add user information to posts
    result = []
    for post in posts:
        post_dict = post.__dict__.copy()
        if post.user:
            post_dict['user_name'] = post.user.name if hasattr(post.user, 'name') else post.user.email
        else:
            post_dict['user_name'] = "Anonymous"
            
        # Add gem information
        if post.gem:
            post_dict['gem_title'] = post.gem.title
            post_dict['gem_location'] = f"{post.gem.latitude}, {post.gem.longitude}" if post.gem.latitude and post.gem.longitude else "Location not available"
        
        # Add comments
        comments = get_comments_for_post(db, post.id)
        comment_list = []
        for comment in comments:
            comment_dict = comment.__dict__.copy()
            if comment.user:
                comment_dict['user_name'] = comment.user.name if hasattr(comment.user, 'name') else comment.user.email
            else:
                comment_dict['user_name'] = "Anonymous"
            comment_list.append(PostComment(**comment_dict))
        
        post_dict['comments'] = comment_list
        result.append(GemPost(**post_dict))
    
    return result

@router.patch("/{post_id}/vote", response_model=GemPost)
def vote_gem_post(
    post_id: int,
    db: Session = Depends(get_db)
):
    """
    Vote for a gem post
    """
    db_post = vote_post(db, post_id)
    if db_post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Add user information
    post_dict = db_post.__dict__.copy()
    if db_post.user:
        post_dict['user_name'] = db_post.user.name if hasattr(db_post.user, 'name') else db_post.user.email
    else:
        post_dict['user_name'] = "Anonymous"
        
    return GemPost(**post_dict)

@router.post("/{post_id}/comments", response_model=PostComment)
def create_post_comment(
    post_id: int,
    comment: PostCommentCreate,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Add a comment to a post
    """
    db_comment = create_comment(db, comment, post_id, user_id)
    return db_comment

@router.get("/{post_id}/comments", response_model=List[PostComment])
def read_post_comments(
    post_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all comments for a post
    """
    comments = get_comments_for_post(db, post_id)
    
    # Add user information
    result = []
    for comment in comments:
        comment_dict = comment.__dict__.copy()
        if comment.user:
            comment_dict['user_name'] = comment.user.name if hasattr(comment.user, 'name') else comment.user.email
        else:
            comment_dict['user_name'] = "Anonymous"
        result.append(PostComment(**comment_dict))
    
    return result

@router.delete("/{post_id}")
def delete_gem_post(
    post_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a gem post
    """
    success = delete_post(db, post_id)
    if not success:
        raise HTTPException(status_code=404, detail="Post not found")
    
    return {"message": "Post deleted successfully"}
