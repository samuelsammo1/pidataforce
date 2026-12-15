"""Pi Network payment service for approval and verification via Platform API."""

import logging
import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from decimal import Decimal, InvalidOperation

import httpx
from pydantic import BaseModel

from app.core.config import settings

logger = logging.getLogger(__name__)

PI_PLATFORM_API_BASE = "https://api.minepi.com/v2"


class PiPaymentVerifyRequest(BaseModel):
    """Request body for verifying a Pi payment."""
    transaction_id: str
    amount: Decimal
    contributor_uid: str
    memo: Optional[str] = None


class PiPaymentVerifyResponse(BaseModel):
    """Response from verifying a Pi payment."""
    approved: bool
    status: str
    tx_id: Optional[str] = None
    amount: Optional[Decimal] = None
    error: Optional[str] = None


class PiPaymentService:
    """Service for handling Pi Network payments via the Platform API."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.PI_NETWORK_API_KEY

    def _get_auth_headers(self) -> Dict[str, str]:
        """Get authorization headers for Pi Platform API."""
        if not self.api_key:
            raise ValueError("PI_NETWORK_API_KEY not configured")
        return {
            "Authorization": f"Key {self.api_key}",
            "Content-Type": "application/json",
        }

    async def verify_payment(
        self,
        transaction_id: str,
        expected_amount: Decimal,
        contributor_uid: str,
    ) -> PiPaymentVerifyResponse:
        """Verify a Pi payment using the app_to_user endpoint."""
        if not self.api_key:
            return PiPaymentVerifyResponse(
                approved=False,
                status="missing_api_key",
                error="PI_NETWORK_API_KEY not configured",
            )

        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                response = await client.get(
                    f"{PI_PLATFORM_API_BASE}/app_to_user/{transaction_id}",
                    headers=self._get_auth_headers(),
                )

                if response.status_code == 404:
                    return PiPaymentVerifyResponse(
                        approved=False,
                        status="transaction_not_found",
                        error="Transaction not found",
                    )

                if response.status_code != 200:
                    return PiPaymentVerifyResponse(
                        approved=False,
                        status="verification_failed",
                        error=f"Pi Platform error: {response.status_code}",
                    )

                data = response.json()

                try:
                    actual_amount = Decimal(str(data.get("amount", 0)))
                    expected_amount = Decimal(str(expected_amount))
                except (InvalidOperation, TypeError, ValueError):
                    return PiPaymentVerifyResponse(
                        approved=False,
                        status="invalid_amount",
                        error="Invalid payment amount returned by Pi Platform",
                    )

                if actual_amount < expected_amount:
                    return PiPaymentVerifyResponse(
                        approved=False,
                        status="insufficient_amount",
                        error="Payment amount less than expected",
                    )
                return PiPaymentVerifyResponse(
                    approved=True,
                    status="approved",
                    tx_id=data.get("tx_id"),
                    amount=actual_amount,
                )

            except Exception as e:
                logger.exception("Error verifying Pi payment")
                return PiPaymentVerifyResponse(
                    approved=False,
                    status="error",
                    error=str(e),
                )

    async def approve_payment(self, payment_id: str) -> Dict[str, Any]:
        """Approve a Pi payment using the /v2/payments/{paymentId}/approve endpoint.

        Args:
            payment_id: The payment ID from Pi SDK's onReadyForServerApproval callback

        Returns:
            Dict with approved flag, pi_txn_id, and status
        """
        if not self.api_key:
            return {
                "approved": False,
                "pi_txn_id": None,
                "status": "missing_api_key",
                "error": "PI_NETWORK_API_KEY not configured",
            }

        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                response = await client.post(
                    f"{PI_PLATFORM_API_BASE}/payments/{payment_id}/approve",
                    headers=self._get_auth_headers(),
                    json={},
                )

                if response.status_code != 200:
                    return {
                        "approved": False,
                        "pi_txn_id": None,
                        "status": "approval_failed",
                        "error": f"Pi Platform error: {response.status_code} - {response.text}",
                    }

                data = response.json()
                # Pi Platform returns tx_id for the blockchain transaction
                pi_txn_id = data.get("tx_id") or data.get("transaction_id")
                return {
                    "approved": True,
                    "pi_txn_id": pi_txn_id,
                    "status": "approved",
                }

            except Exception as e:
                logger.exception("Error approving Pi payment")
                return {
                    "approved": False,
                    "pi_txn_id": None,
                    "status": "error",
                    "error": str(e),
                }

    async def complete_payment(self, payment_id: str, tx_id: str) -> Dict[str, Any]:
        """Complete a Pi payment using the /v2/payments/{paymentId}/complete endpoint.

        Args:
            payment_id: The payment ID from Pi SDK's onReadyForServerCompletion callback
            tx_id: The blockchain transaction ID

        Returns:
            Dict with completed flag, status
        """
        if not self.api_key:
            return {
                "completed": False,
                "status": "missing_api_key",
                "error": "PI_NETWORK_API_KEY not configured",
            }

        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                response = await client.post(
                    f"{PI_PLATFORM_API_BASE}/payments/{payment_id}/complete",
                    headers=self._get_auth_headers(),
                    json={"txid": tx_id},
                )

                if response.status_code != 200:
                    return {
                        "completed": False,
                        "status": "completion_failed",
                        "error": f"Pi Platform error: {response.status_code} - {response.text}",
                    }

                data = response.json()
                return {
                    "completed": True,
                    "status": "completed",
                }

            except Exception as e:
                logger.exception("Error completing Pi payment")
                return {
                    "completed": False,
                    "status": "error",
                    "error": str(e),
                }