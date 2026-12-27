"""Pi Testnet App-to-User payout service.

The Server API key and wallet secret are server-only environment variables.
Never expose either value to the browser or logs.
"""
from decimal import Decimal
import logging
import httpx
from stellar_sdk import Asset, Keypair, Memo, Network, Server, TransactionBuilder
from app.core.config import settings

logger = logging.getLogger(__name__)
PI_API = "https://api.minepi.com/v2"
PI_HORIZON = "https://api.testnet.minepi.com"

class PiA2UError(Exception):
    pass

class PiA2UService:
    def __init__(self):
        self.api_key = settings.PI_NETWORK_API_KEY
        self.secret = settings.PI_APP_WALLET_SECRET
        self.public_key = settings.PI_APP_WALLET_PUBLIC_KEY
        if not all((self.api_key, self.secret, self.public_key)):
            raise PiA2UError("Pi Testnet payout credentials are not configured")
        self.keypair = Keypair.from_secret(self.secret)
        if self.keypair.public_key != self.public_key:
            raise PiA2UError("Configured Pi app wallet public key does not match its secret")

    def _headers(self):
        return {"Authorization": f"Key {self.api_key}", "Content-Type": "application/json"}

    async def pay(self, *, uid: str, amount: Decimal, memo: str, metadata: dict) -> tuple[str, str]:
        amount = Decimal(amount)
        if amount <= 0 or amount.as_tuple().exponent < -7:
            raise PiA2UError("Payout amount must be positive and support at most 7 decimal places")
        # Create the payment with Pi first; its identifier is the mandatory on-chain memo.
        async with httpx.AsyncClient(timeout=25.0) as client:
            response = await client.post(
                f"{PI_API}/payments",
                headers=self._headers(),
                json={"amount": float(amount), "memo": memo[:120], "metadata": metadata, "uid": uid},
            )
            if response.status_code not in (200, 201):
                raise PiA2UError(f"Pi payment creation failed ({response.status_code}): {response.text[:300]}")
            data = response.json()
            payment_id = data.get("identifier") or data.get("payment", {}).get("identifier")
            recipient = data.get("recipient") or data.get("to_address")
            if not payment_id or not recipient:
                raise PiA2UError("Pi API did not return a payment identifier and recipient wallet")
            # Always reload the app account immediately before building a transaction.
            server = Server(PI_HORIZON)
            account = server.load_account(self.public_key)
            fee = server.fetch_base_fee()
            timebounds = server.fetch_timebounds(180)
            tx = (
                TransactionBuilder(
                    source_account=account,
                    network_passphrase="Pi Testnet",
                    base_fee=fee,
                    v1=True,
                )
                .append_payment_op(destination=recipient, asset=Asset.native(), amount=format(amount, "f"))
                .add_memo(Memo.text(payment_id))
                .set_timeout(180)
                .build()
            )
            tx.sign(self.keypair)
            submitted = server.submit_transaction(tx)
            txid = submitted.get("id")
            if not txid:
                raise PiA2UError("Pi Testnet did not return a transaction hash")
            completed = await client.post(
                f"{PI_API}/payments/{payment_id}/complete",
                headers=self._headers(),
                json={"txid": txid},
            )
            if completed.status_code != 200:
                # Keep the payment ID and txid in our DB for safe reconciliation; never resend blindly.
                raise PiA2UError(f"Blockchain transaction submitted ({txid}) but Pi completion failed ({completed.status_code})")
            return payment_id, txid
