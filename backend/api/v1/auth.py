from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models import user
from config.database import get_db
from schemas.user import UserCreate
from services.auth_service import create_user, authenticate_user, create_access_token

router = APIRouter()

@router.post("/signup", response_model=user.User)
def signup(user: UserCreate, db: Session = Depends(get_db)):
    db_user = create_user(db, user)
    return db_user

@router.post("/login")
def login(form_data: user.OAuth2PasswordRequestForm, db: Session = Depends(get_db)):
    authenticated_user = authenticate_user(db, form_data.username, form_data.password)
    if not authenticated_user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(
        data={"sub": authenticated_user.email}
    )
    return {"access_token": access_token, "token_type": "bearer"}
