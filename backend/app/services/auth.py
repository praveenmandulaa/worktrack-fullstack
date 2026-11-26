
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.repositories.user import UserRepository
from app.schemas.auth import UserRegister

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)


class AuthService:

    def __init__(self, db: Session):

        self.db = db
        self.repository = UserRepository(db)

    def register(self, data: UserRegister):

        email = str(data.email).strip().lower()

        existing = self.repository.get_by_email(email)

        if existing:

            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        try:

            user = self.repository.create({
                "name": data.name,
                "email": email,
                "password_hash": hash_password(
                    data.password
                ),
                "role": "employee"
            })

            self.db.commit()
            self.db.refresh(user)

            return user

        except IntegrityError as exc:

            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            ) from exc

    def login(self, email: str, password: str):

        email = email.strip().lower()

        user = self.repository.get_by_email(email)

        if not user or not verify_password(
            password,
            user.password_hash
        ):

            raise HTTPException(
                status_code=401,
                detail="Invalid email or password",
                headers={
                    "WWW-Authenticate": "Bearer"
                }
            )

        if not user.is_active:

            raise HTTPException(
                status_code=403,
                detail="Account is inactive"
            )

        token = create_access_token(user.id)

        return {
            "access_token": token,
            "token_type": "bearer"
        }
