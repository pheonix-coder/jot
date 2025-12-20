from sqlalchemy import select

from app import models, schemas
from app.core.auth import create_access_token
from app.core.security import verify_password


def login(username, password, db) -> schemas.auth.Token | None:
    stmt = select(models.User).where(models.User.username == username)
    user = db.execute(stmt).scalar_one_or_none()

    if not user or not verify_password(password, user.password):
        return None

    access_token = create_access_token(data={"user_id": user.id})
    return schemas.auth.Token(access_token=access_token, token_type="bearer")
