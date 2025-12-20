from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.core.security import hash_password


def create_user(user: schemas.user.UserCreate, db: Session) -> models.User:
    hashed_password = hash_password(user.password)
    user.password = hashed_password

    new_user = models.User(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def get_user_by_id(user_id: int, db: Session) -> models.User | None:
    stmt = select(models.User).where(models.User.id == user_id)
    return db.execute(stmt).scalar_one_or_none()


def get_user_by_username(username: str, db: Session) -> models.User | None:
    stmt = select(models.User).where(models.User.username == username)
    return db.execute(stmt).scalar_one_or_none()
