from fastapi import APIRouter, Depends, HTTPException, status
from typing import Sequence
from sqlalchemy.orm import Session

from app import schemas
from app.core.db import get_db
from app.core.auth import get_current_user
from app.services import post_service, exceptions

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.get("/")
def get_posts(
    db: Session = Depends(get_db),
    limit: int = 10,
    skip: int = 0,
    search: str | None = "",
) -> Sequence[schemas.post.PostOut]:
    return post_service.get_posts(db, limit, skip, search)


@router.get("/{id}")
def get_post_by_id(id: int, db: Session = Depends(get_db)) -> schemas.post.PostOut:
    post = post_service.get_post_by_id(id, db)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    return post


@router.post("/")
def create_post(
    post: schemas.post.PostCreate,
    db: Session = Depends(get_db),
    current_user: schemas.user.UserOut = Depends(get_current_user),
) -> schemas.post.PostOut:
    return post_service.create_post(post, current_user.id, db)


@router.delete("/{id}")
def delete_post(
    id: int,
    db: Session = Depends(get_db),
    current_user: schemas.user.UserOut = Depends(get_current_user),
):
    post = post_service.get_post_by_id(id, db)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    if post.user_id != current_user.id:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized"
        )
    post_service.delete_post(post, db)
    return {"message": "Post deleted successfully"}


@router.put("/{id}")
def update_post(
    id: int,
    post_update: schemas.post.PostUpdate,
    db: Session = Depends(get_db),
    current_user: schemas.user.UserOut = Depends(get_current_user),
) -> schemas.post.PostOut:
    post = post_service.get_post_by_id(id, db)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    if post.user_id != current_user.id:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized"
        )
    return post_service.update_post(post, post_update, db)


@router.post("/{id}/likes")
def like_post(
    id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)
):
    post = post_service.get_post_by_id(id, db)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    try:
        post_service.create_post_like(id, current_user.id, db)
    except exceptions.AlreadyLikedError:
        raise HTTPException(status_code=400, detail="Already liked")
    return {"message": "Post liked"}


@router.delete("/{id}/likes")
def unlike_post(
    id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)
):
    post = post_service.get_post_by_id(id, db)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    try:
        post_service.delete_post_like(id, current_user.id, db)
    except exceptions.NotLikedError:
        raise HTTPException(status_code=400, detail="Post not liked")
    return {"message": "Post unliked"}


@router.post("/{id}/bookmarks")
def create_bookmark(
    id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)
):
    post = post_service.get_post_by_id(id, db)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    try:
        post_service.create_bookmark(id, current_user.id, db)
    except exceptions.AlreadyBookmarkedError:
        raise HTTPException(status_code=400, detail="Already bookmarked")
    return {"message": "Post bookmarked"}


@router.delete("/{id}/bookmarks")
def delete_bookmark(
    id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)
):
    post = post_service.get_post_by_id(id, db)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    try:
        post_service.delete_bookmark(id, current_user.id, db)
    except exceptions.NotBookmarkedError:
        raise HTTPException(status_code=400, detail="Post not bookmarked")
    return {"message": "Deleted post bookmark"}
