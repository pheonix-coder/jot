from typing import List
from sqlalchemy import select, or_, update
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app import models, schemas
from app.services import exceptions


def create_post(
    post_data: schemas.post.PostCreate, user_id: int, db: Session
) -> models.Post:
    post = models.Post(**post_data.model_dump(), user_id=user_id, likes_count=0)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


def get_posts(
    db: Session, limit: int = 10, skip: int = 0, search: str | None = ""
) -> List[models.Post]:
    stmt = (
        select(models.Post)
        .where(
            or_(
                models.Post.title.contains(search), models.Post.content.contains(search)
            )
        )
        .limit(limit)
        .offset(skip)
    )

    result = db.execute(stmt)
    return result.scalars().all()


def get_post_by_id(id: int, db: Session) -> models.Post | None:
    stmt = select(models.Post).where(models.Post.id == id)
    return db.execute(stmt).scalar_one_or_none()


def get_posts_by_user(user_id: int, db: Session) -> List[models.Post]:
    stmt = select(models.Post).where(models.Post.user_id == user_id)
    return db.execute(stmt).scalars().all()

def get_liked_posts_by_user(user_id: int, db: Session) -> List[models.Post]:
    stmt = (
        select(models.Post)
        .join(models.PostLike, models.Post.id == models.PostLike.post_id)
        .where(models.PostLike.user_id == user_id)
    )
    return db.execute(stmt).scalars().all()

def get_bookmarked_posts_by_user(user_id: int, db: Session) -> List[models.Post]:
    stmt = (
        select(models.Post)
        .join(models.Bookmark, models.Post.id == models.Bookmark.post_id)
        .where(models.Bookmark.user_id == user_id)
    )
    return db.execute(stmt).scalars().all()


def delete_post(post: models.Post, db: Session) -> None:
    db.delete(post)
    db.commit()


def update_post(
    post: models.Post, update_data: schemas.post.PostUpdate, db: Session
) -> models.Post:
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(post, field, value)
    db.commit()
    db.refresh(post)
    return post


def create_post_like(post_id: int, user_id: int, db: Session):
    like = models.PostLike(user_id=user_id, post_id=post_id)
    db.add(like)

    try:
        db.execute(
            update(models.Post)
            .where(models.Post.id == post_id)
            .values(likes_count=models.Post.likes_count + 1)
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise exceptions.AlreadyLikedError


def delete_post_like(post_id: int, user_id: int, db: Session):
    stmt = select(models.PostLike).where(
        models.PostLike.post_id == post_id, models.PostLike.user_id == user_id
    )
    like = db.execute(stmt).scalar_one_or_none()

    if not like:
        raise exceptions.NotLikedError

    db.delete(like)
    db.execute(
        update(models.Post)
        .where(models.Post.id == post_id)
        .values(likes_count=models.Post.likes_count - 1)
    )
    db.commit()


def create_bookmark(post_id: int, user_id: int, db: Session):
    bookmark = models.Bookmark(user_id=user_id, post_id=post_id)
    db.add(bookmark)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise exceptions.AlreadyBookmarkedError


def delete_bookmark(post_id: int, user_id: int, db: Session):
    stmt = select(models.Bookmark).where(
        models.Bookmark.post_id == post_id, models.Bookmark.user_id == user_id
    )
    bookmark = db.execute(stmt).scalar_one_or_none()

    if not bookmark:
        raise exceptions.NotBookmarkedError

    db.delete(bookmark)
    db.commit()
