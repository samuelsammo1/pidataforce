"""Marketplace API endpoints."""

import uuid
from datetime import datetime, timezone
from typing import Optional, List, Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status, Body
from pydantic import BaseModel

from app.core.deps import get_db, get_current_user
from app.crud.reward import reward_crud
from app.schemas.marketplace import (
    PiPaymentRequest,
    PiPaymentRequestResponse,
    PiPaymentApproveRequest,
    PiPaymentApproveResponse,
    PiPaymentCompleteRequest,
    PiPaymentCompleteResponse,
    RewardCreate,
    RewardRead,
)
from app.services.pi_payments import PiPaymentService

router = APIRouter()


@router.post("/pi/request", response_model=PiPaymentRequestResponse)
async def request_pi_payment(
    payload: PiPaymentRequest,
    db = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """Request a Pi payment for a reward.

    This endpoint is called when a user wants to claim a reward.
    It creates a payment transaction and returns a transaction_id to the frontend.
    """
    # Find reward by ID
    reward = await reward_crud.get(db, id=payload.reward_id)
    if not reward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reward not found",
        )

    # Verify user owns this reward
    if reward.created_by_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to request this reward",
        )

    # Verify reward is in pending state
    if reward.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Reward is in {reward.status} state, cannot request",
        )

    # Generate a transaction ID (UUID) that will be used to track this payment
    # This is our backend's identifier, different from Pi SDK's paymentId
    transaction_id = str(uuid.uuid4())

    # Update reward status to processing and store the transaction_id
    reward.status = "processing"
    reward.pi_txn_id = transaction_id
    await reward_crud.update(db, db_obj=reward, obj_in={"status": "processing", "pi_txn_id": transaction_id})

    return PiPaymentRequestResponse(
        transaction_id=transaction_id,
        status="processing",
    )


@router.post("/{payment_id}/approve", response_model=PiPaymentApproveResponse)
async def approve_pi_payment(
    payment_id: str,
    payload: PiPaymentApproveRequest,
    db = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """Approve a Pi payment using the Pi Platform API.

    This endpoint is called when onReadyForServerApproval callback is triggered.
    It finds the reward by reward_id, calls Pi Platform to approve the payment,
    and updates the reward status.
    """
    # Find reward by ID
    reward = await reward_crud.get(db, id=payload.reward_id)
    if not reward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reward not found",
        )

    # Verify user owns this reward
    if reward.created_by_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to approve this reward",
        )

    # Verify reward is in pending/processing state (waiting for approval)
    if reward.status not in ("pending", "processing"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Reward is in {reward.status} state, cannot approve",
        )

    # Call Pi Platform approve endpoint
    pi_service = PiPaymentService()
    result = await pi_service.approve_payment(payment_id)

    if not result.get("approved"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.get("error", "Failed to approve payment"),
        )

    # Update reward status to approved
    reward.status = "approved"
    reward.pi_txn_id = result.get("pi_txn_id")
    await reward_crud.update(db, db_obj=reward, obj_in={"status": "approved", "pi_txn_id": result.get("pi_txn_id")})

    return PiPaymentApproveResponse(
        approved=True,
        pi_txn_id=result.get("pi_txn_id"),
        status="approved",
    )


@router.post("/{payment_id}/complete", response_model=PiPaymentCompleteResponse)
async def complete_pi_payment(
    payment_id: str,
    payload: PiPaymentCompleteRequest,
    db = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """Complete a Pi payment using the Pi Platform API.

    This endpoint is called when onReadyForServerCompletion callback is triggered.
    It finds the reward by reward_id, calls Pi Platform to complete the payment,
    and marks the reward as paid.
    """
    # Find reward by ID
    reward = await reward_crud.get(db, id=payload.reward_id)
    if not reward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reward not found",
        )

    # Verify user owns this reward
    if reward.created_by_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to complete this reward",
        )

    # Verify reward is in approved state
    if reward.status != "approved":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Reward is in {reward.status} state, cannot complete",
        )

    # Call Pi Platform complete endpoint
    pi_service = PiPaymentService()
    result = await pi_service.complete_payment(payment_id, payload.tx_id)

    if not result.get("completed"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.get("error", "Failed to complete payment"),
        )

    # Update reward status to paid
    reward.status = "paid"
    await reward_crud.update(db, db_obj=reward, obj_in={"status": "paid"})

    return PiPaymentCompleteResponse(
        completed=True,
        status="completed",
    )