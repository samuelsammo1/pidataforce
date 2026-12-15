"""CRUD operations for User model."""

from typing import Optional

from sqlalchemy.orm import Session

from app.models.user import User


class UserCRUD:
    """Database operations for PiDataForce users."""

    def get_by_pi_uid(self, db: Session, pi_uid: str) -> Optional[User]:
        """Find a user by verified Pi UID."""
        return db.query(User).filter(User.pi_uid == pi_uid).first()

    def create_from_pi(
        self,
        db: Session,
        pi_uid: str,
        username: Optional[str] = None,
    ) -> User:
        """Create a user from a verified Pi identity."""
        user = User(
            pi_uid=pi_uid,
            username=username,
        )

        try:
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
        except Exception:
            db.rollback()

            # Another request may have created this UID concurrently.
            existing_user = self.get_by_pi_uid(db, pi_uid)
            if existing_user:
                return existing_user

            raise

    def get_or_create_from_pi(
        self,
        db: Session,
        pi_uid: str,
        username: Optional[str] = None,
    ) -> User:
        """Retrieve an existing Pi user or create one."""
        user = self.get_by_pi_uid(db, pi_uid)

        if user:
            if username and user.username != username:
                user.username = username
                db.commit()
                db.refresh(user)

            return user

        return self.create_from_pi(db, pi_uid, username)


user_crud = UserCRUD()