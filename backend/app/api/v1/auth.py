
"""Pi Network authentication endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.auth import PiAuthRequest, PiAuthResponse
from app.services.pi_auth import verify_pi_access_token
from app.crud.user import user_crud
from app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/verify", response_model=PiAuthResponse)
async def authenticate_with_pi(
    payload: PiAuthRequest,
    db: Session = Depends(get_db),
):
    """Verify Pi identity and create a PiDataForce session."""

    pi_identity = await verify_pi_access_token(payload.access_token)

    user = user_crud.get_or_create_from_pi(
        db=db,
        pi_uid=pi_identity["pi_uid"],
        username=pi_identity["username"],
    )

    session_token = create_access_token(user.id)

    return PiAuthResponse(
        access_token=session_token,
        token_type="bearer",
        user_id=user.id,
        pi_uid=user.pi_uid,
        username=user.username,
    )
