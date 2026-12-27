"""Pi Network Testnet App-to-User payouts using the documented three-step flow."""
from decimal import Decimal
import httpx
from stellar_sdk import Asset, Keypair, Memo, Server, TransactionBuilder
from app.core.config import settings
PI_API = "https://api.minepi.com/v2"
PI_HORIZON = "https://api.testnet.minepi.com"
NETWORK_PASSPHRASE = "Pi Testnet"
class PiA2UError(Exception): pass
def _headers():
    if not settings.PI_NETWORK_API_KEY: raise PiA2UError("PI_NETWORK_API_KEY is not configured")
    return {"Authorization": f"Key {settings.PI_NETWORK_API_KEY}", "Content-Type": "application/json"}
def _wallet():
    secret, public = settings.PI_APP_WALLET_SECRET, settings.PI_APP_WALLET_PUBLIC_KEY
    if not secret or not public: raise PiA2UError("Testnet app wallet credentials are not configured")
    keypair = Keypair.from_secret(secret)
    if keypair.public_key != public: raise PiA2UError("App wallet public key does not match its secret seed")
    return keypair
def _api(method, path, body=None):
    try: response = httpx.request(method, f"{PI_API}{path}", headers=_headers(), json=body, timeout=30)
    except httpx.RequestError as exc: raise PiA2UError(f"Pi API request failed: {type(exc).__name__}") from exc
    if response.status_code not in (200, 201): raise PiA2UError(f"Pi API returned HTTP {response.status_code}: {response.text[:250]}")
    return response.json()
def create_and_submit_a2u(*, uid: str, amount: Decimal, memo: str, metadata: dict) -> tuple[str, str]:
    amount = Decimal(amount)
    if amount <= 0 or amount.as_tuple().exponent < -7: raise PiA2UError("Amount must be positive and have at most 7 decimal places")
    _wallet()
    created = _api("POST", "/payments", {"payment": {"amount": float(amount), "memo": memo[:120], "metadata": metadata, "uid": uid}})
    payment_id, recipient = created.get("identifier"), created.get("to_address")
    if not payment_id or not recipient: raise PiA2UError("Pi API did not return payment identifier and recipient address")
    server, keypair = Server(PI_HORIZON), _wallet()
    account = server.load_account(keypair.public_key)
    tx = (TransactionBuilder(source_account=account, network_passphrase=NETWORK_PASSPHRASE, base_fee=server.fetch_base_fee())
          .append_payment_op(destination=recipient, asset=Asset.native(), amount=format(amount, "f"))
          .add_memo(Memo.text(payment_id)).set_timeout(180).build())
    tx.sign(keypair)
    submitted = server.submit_transaction(tx)
    txid = submitted.get("id")
    if not txid: raise PiA2UError("Pi Testnet did not return a transaction hash")
    completed = _api("POST", f"/payments/{payment_id}/complete", {"txid": txid})
    flags = completed.get("status") or {}
    if not flags.get("transaction_verified") or not flags.get("developer_completed"): raise PiA2UError(f"Pi did not confirm completed payout (txid {txid}); reconcile before retrying")
    return payment_id, txid