"""CRUD operations for Reward model."""

from typing import Optional, List, Any, Dict
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.reward import Reward


class RewardCRUD:
    """CRUD operations for Reward model."""

    async def get(self, db: Session, id: str) -> Optional[Reward]:
        """Get a reward by ID."""
        return db.get(Reward, id)

    async def get_multi(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Reward]:
        """Get multiple rewards."""
        return (
            db.query(Reward)
            .offset(skip)
            .limit(limit)
            .all()
        )

    async def create(
        self,
        db: Session,
        obj_in: Dict[str, Any],
    ) -> Reward:
        """Create a new reward."""
        obj = Reward(**obj_in)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    async def update(
        self,
        db: Session,
        db_obj: Reward,
        obj_in: Dict[str, Any],
    ) -> Reward:
        """Update a reward."""
        for field, value in obj_in.items():
            setattr(db_obj, field, value)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    async def remove(self, db: Session, id: str) -> Reward:
        """Delete a reward."""
        obj = db.get(Reward, id)
        if obj:
            db.delete(obj)
            db.commit()
        return obj


reward_crud = RewardCRUD()