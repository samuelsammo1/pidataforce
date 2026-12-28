"""Pi Network A2U payouts on Testnet."""
from decimal import Decimal
import httpx
from stellar_sdk import Asset, Keypair, Memo, Network, Server, TransactionBuilder
from app.core.config import settings

PI_API = "https://api.minepi.com/v2"
PI_HORIZON = "https://api.testnet.minepi.com"
PI_NETWORK = "Pi Testnet"

class PiA2UError(Exception):
    pass

def _api_headers():
    if not settings.PI_NETWORK_API_KEY:
        raise PiA2UError("PI_NETWORK_API_KEY is not configured")
    return {"Authorization": f"Key {settings.PI_NETWORK_API_KEY}", "Content-Type": "application/json"}

async def submit_a2u(*, recipient_uid: str, amount: Decimal, memo: str, metadata: dict) -> tuple[str, str]:
    """Create an A2U payment, submit its signed Testnet transaction, then complete it."""
    amount = Decimal(amount)
    if amount <= 0 or amount.as_tuple().exponent < -7:
        raise PiA2UError("Payout must be positive and use no more than 7 decimal places")
    if not settings.PI_APP_WALLET_SECRET or not settings.PI_APP_WALLET_PUBLIC_KEY:
        raise PiA2UError("Testnet app wallet credentials are not configured")
    try:
        keypair = Keypair.from_secret(settings.PI_APP_WALLET_SECRET)
        if keypair.public_key != settings.PI_APP_WALLET_PUBLIC_KEY:
            raise PiA2UError("App wallet public key does not match the configured secret seed")
        headers = _api_headers()
        async with httpx.AsyncClient(timeout=25.0) as client:
            # Pi official backend SDK wraps A2U fields in a top-level "payment" object.
            created = await client.post(
                f"{PI_API}/payments",
                headers=headers,
                json={"payment": {"amount": float(amount), "memo": memo[:120], "metadata": metadata, "uid": recipient_uid}},
            )
            if created.status_code not in (200, 201):
                raise PiA2UError(f"Pi payment creation failed: HTTP {created.status_code}")
            payment = created.json()
            payment_id = payment.get("identifier")
            recipient = payment.get("to_address")
            payment_network = payment.get("network")
            from_address = payment.get("from_address")
            response_amount = payment.get("amount")
            if not payment_id or not recipient or not payment_network or not from_address or response_amount is None:
                raise PiA2UError("Pi A2U response is missing required payment, network, or wallet fields")
            if not str(payment_network).startswith("Pi Testnet"):
                raise PiA2UError("Refusing payout: Pi returned a non-Testnet payment network")
            if from_address != settings.PI_APP_WALLET_PUBLIC_KEY:
                raise PiA2UError("Refusing payout: Pi payment source does not match the configured Testnet app wallet")
            if Decimal(str(response_amount)) != amount:
                raise PiA2UError("Refusing payout: Pi payment amount differs from the approved ledger amount")
            # Pi recommends loading the app account immediately before every transaction.
            horizon = Server(PI_HORIZON)
            account = horizon.load_account(settings.PI_APP_WALLET_PUBLIC_KEY)
            fee = horizon.fetch_base_fee()
            timebounds = horizon.fetch_timebounds(180)
            transaction = (
                TransactionBuilder(
                    source_account=account,
                    network_passphrase=PI_NETWORK,
                    base_fee=fee,
                    v1=True,
                )
                .append_payment_op(destination=recipient, asset=Asset.native(), amount=format(amount, "f"))
                .add_memo(Memo.text(payment_id))
                .set_timeout(180)
                .build()
            )
            transaction.sign(keypair)
            submitted = horizon.submit_transaction(transaction)
            txid = submitted.get("id")
            if not txid:
                raise PiA2UError("Pi Testnet did not return a transaction hash")
            completed = await client.post(
                f"{PI_API}/payments/{payment_id}/complete",
                headers=headers,
                json={"txid": txid},
            )
            if completed.status_code != 200:
                # Transaction is already on-chain. Do not retry the transfer; reconcile this payment.
                raise PiA2UError(f"Transaction {txid} was submitted but Pi completion failed (HTTP {completed.status_code}); reconciliation required")
            final_payment = completed.json()
            state = final_payment.get("status") or {}
            if not state.get("transaction_verified") or not state.get("developer_completed"):
                raise PiA2UError("Pi did not confirm the transaction as verified and developer-completed")
            return payment_id, txid
    except PiA2UError:
        raise
    except Exception as exc:
        # Do not leak secret seed, API key, or raw request headers through exception text.
        raise PiA2UError(f"Pi Testnet payout failed ({type(exc).__name__}); check payout reconciliation before retrying") from None
