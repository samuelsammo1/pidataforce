"""Pydantic schemas for marketplace API."""

from datetime import datetime, timezone
from typing import Optional, List, Any, Dict
from decimal import Decimal
from pydantic import BaseModel, Field
class RewardCreate(BaseModel):
    """Schema for creating a reward."""
    title: str
    description: Optional[str] = None
    amount: Decimal = Field(gt=0, max_digits=20, decimal_places=8)

    class Config:
        from_attributes = True


class RewardRead(BaseModel):
    """Schema for reading a reward."""
    id: str
    title: str
    description: Optional[str] = None
    amount: Decimal = Field(gt=0, max_digits=20, decimal_places=8)
    status: str
    pi_txn_id: Optional[str] = None
    created_by_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class PiPaymentRequest(BaseModel):
    """Request body for requesting a Pi payment."""
    reward_id: str
    amount: Decimal = Field(gt=0, max_digits=20, decimal_places=8)

    class Config:
        from_attributes = True


class PiPaymentRequestResponse(BaseModel):
    """Response from requesting a Pi payment."""
    transaction_id: str
    status: str


class PiPaymentApproveRequest(BaseModel):
    """Request body for approving a Pi payment."""
    payment_id: str
    reward_id: str


class PiPaymentApproveResponse(BaseModel):
    """Response from approving a Pi payment."""
    approved: bool
    pi_txn_id: Optional[str] = None
    status: str


class PiPaymentCompleteRequest(BaseModel):
    """Request body for completing a Pi payment."""
    payment_id: str
    tx_id: str
    reward_id: str


class PiPaymentCompleteResponse(BaseModel):
    """Response from completing a Pi payment."""
    completed: bool
    status: str