from typing import Sequence
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import schemas
from app.core.db import get_db
from app.core.auth import get_current_user
from app.services import user_service, post_service

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me")
def get_current_user(
    current_user: schemas.user.UserOut = Depends(get_current_user),
) -> schemas.user.UserOut:
    return current_user


@router.post("/")
def register_user(
    user: schemas.user.UserCreate, db: Session = Depends(get_db)
) -> schemas.user.UserOut:
    return user_service.create_user(user, db)


@router.get("/{username}")
def get_user(username: str, db: Session = Depends(get_db)) -> schemas.user.UserOut:
    user = user_service.get_user_by_username(username, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return user


@router.get("/{username}/posts")
def get_posts_by_user(
    username: str, db: Session = Depends(get_db)
) -> Sequence[schemas.post.PostOut]:
    user = user_service.get_user_by_username(username, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    posts = post_service.get_posts_by_user(user.id, db)
    return posts


@router.get("/me/likes")
def get_bookmarked_posts_by_user(
    db: Session = Depends(get_db),
    current_user: schemas.user.UserOut = Depends(get_current_user),
) -> Sequence[schemas.post.PostOut]:
    posts = post_service.get_liked_posts_by_user(current_user.id, db)
    return posts


@router.get("/me/bookmarks")
def get_bookmarked_posts_by_user(
    db: Session = Depends(get_db),
    current_user: schemas.user.UserOut = Depends(get_current_user),
) -> Sequence[schemas.post.PostOut]:
    posts = post_service.get_bookmarked_posts_by_user(current_user.id, db)
    return posts
