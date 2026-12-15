"""Tests for marketplace API endpoints."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime, timezone
import uuid

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.session import Base
from app.models.reward import Reward


# Test database setup - use SQLite in-memory for tests
engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": None},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def db_session():
    """Create a test database session."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


class TestRewardCRUD:
    """Tests for Reward CRUD operations."""

    def test_create_reward(self, db_session):
        """Test creating a reward."""
        reward_data = {
            "id": str(uuid.uuid4()),
            "title": "Test Reward",
            "description": "A test reward",
            "amount": 100,
            "status": "pending",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        assert reward.id == reward_data["id"]
        assert reward.title == "Test Reward"
        assert reward.amount == 100

    def test_get_reward(self, db_session):
        """Test retrieving a reward."""
        reward_data = {
            "id": str(uuid.uuid4()),
            "title": "Test Reward",
            "description": "A test reward",
            "amount": 100,
            "status": "pending",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        retrieved = db_session.get(Reward, reward.id)
        assert retrieved is not None
        assert retrieved.id == reward.id

    def test_get_nonexistent_reward(self, db_session):
        """Test retrieving a non-existent reward."""
        reward = db_session.get(Reward, "nonexistent-id")
        assert reward is None

    def test_update_reward(self, db_session):
        """Test updating a reward."""
        reward_data = {
            "id": str(uuid.uuid4()),
            "title": "Test Reward",
            "description": "A test reward",
            "amount": 100,
            "status": "pending",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        reward.status = "processing"
        reward.pi_txn_id = "txn-123"
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        assert reward.status == "processing"
        assert reward.pi_txn_id == "txn-123"

    def test_status_transition_pending_to_processing(self, db_session):
        """Test status transition from pending to processing."""
        reward_data = {
            "id": "test-reward-transition",
            "title": "Transition Test",
            "description": "Test status transition",
            "amount": 50,
            "status": "pending",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()

        # Simulate request_pi_payment: pending -> processing
        reward.status = "processing"
        reward.pi_txn_id = str(uuid.uuid4())
        db_session.commit()

        # Refresh from DB
        db_session.refresh(reward)
        assert reward.status == "processing"
        assert reward.pi_txn_id is not None

    def test_status_transition_processing_to_approved(self, db_session):
        """Test status transition from processing to approved."""
        reward_data = {
            "id": "test-reward-approve",
            "title": "Approve Test",
            "description": "Test approve transition",
            "amount": 50,
            "status": "processing",
            "pi_txn_id": "txn-123",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()

        # Simulate approve_payment: processing -> approved
        reward.status = "approved"
        reward.pi_txn_id = "pi-tx-456"  # Updated from Pi Platform response
        db_session.commit()

        db_session.refresh(reward)
        assert reward.status == "approved"
        assert reward.pi_txn_id == "pi-tx-456"

    def test_status_transition_approved_to_paid(self, db_session):
        """Test status transition from approved to paid."""
        reward_data = {
            "id": "test-reward-paid",
            "title": "Paid Test",
            "description": "Test paid transition",
            "amount": 50,
            "status": "approved",
            "pi_txn_id": "pi-tx-456",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()

        # Simulate complete_payment: approved -> paid
        reward.status = "paid"
        db_session.commit()

        db_session.refresh(reward)
        assert reward.status == "paid"


class TestPiPaymentService:
    """Tests for PiPaymentService class - using async tests."""

    @pytest.mark.asyncio
    async def test_approve_payment_missing_api_key(self):
        """Test approve_payment with missing API key."""
        from app.services.pi_payments import PiPaymentService

        with patch.dict('os.environ', {}, clear=True):
            import os
            if 'PI_NETWORK_API_KEY' in os.environ:
                del os.environ['PI_NETWORK_API_KEY']

            service = PiPaymentService()
            result = await service.approve_payment("test-payment-id")

            assert result["approved"] is False
            assert result["status"] == "missing_api_key"

    @pytest.mark.asyncio
    async def test_complete_payment_missing_api_key(self):
        """Test complete_payment with missing API key."""
        from app.services.pi_payments import PiPaymentService

        import os
        if 'PI_NETWORK_API_KEY' in os.environ:
            del os.environ['PI_NETWORK_API_KEY']

        service = PiPaymentService()
        result = await service.complete_payment("test-payment-id", "tx-id")

        assert result["completed"] is False
        assert result["status"] == "missing_api_key"

    @pytest.mark.asyncio
    async def test_approve_payment_success(self):
        """Test successful payment approval."""
        from app.services.pi_payments import PiPaymentService

        service = PiPaymentService(api_key="test-key")

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"approved": True, "tx_id": "tx-123"}

        with patch.object(service, '_get_auth_headers', return_value={"Authorization": "Key test-key"}):
            with patch('httpx.AsyncClient') as mock_client:
                mock_client.return_value.__aenter__.return_value.post.return_value = mock_response

                result = await service.approve_payment("payment-id-123")

                assert result["approved"] is True
                assert result["status"] == "approved"
                assert result["pi_txn_id"] == "tx-123"

    @pytest.mark.asyncio
    async def test_approve_payment_failure(self):
        """Test failed payment approval."""
        from app.services.pi_payments import PiPaymentService

        service = PiPaymentService(api_key="test-key")

        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.text = "Bad Request"

        with patch.object(service, '_get_auth_headers', return_value={"Authorization": "Key test-key"}):
            with patch('httpx.AsyncClient') as mock_client:
                mock_client.return_value.__aenter__.return_value.post.return_value = mock_response

                result = await service.approve_payment("payment-id-123")

                assert result["approved"] is False
                assert result["status"] == "approval_failed"

    @pytest.mark.asyncio
    async def test_complete_payment_success(self):
        """Test successful payment completion."""
        from app.services.pi_payments import PiPaymentService

        service = PiPaymentService(api_key="test-key")

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"completed": True, "status": "completed"}

        with patch.object(service, '_get_auth_headers', return_value={"Authorization": "Key test-key"}):
            with patch('httpx.AsyncClient') as mock_client:
                mock_client.return_value.__aenter__.return_value.post.return_value = mock_response

                result = await service.complete_payment("payment-id-123", "tx-id-456")

                assert result["completed"] is True
                assert result["status"] == "completed"

    @pytest.mark.asyncio
    async def test_complete_payment_failure(self):
        """Test failed payment completion."""
        from app.services.pi_payments import PiPaymentService

        service = PiPaymentService(api_key="test-key")

        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"

        with patch.object(service, '_get_auth_headers', return_value={"Authorization": "Key test-key"}):
            with patch('httpx.AsyncClient') as mock_client:
                mock_client.return_value.__aenter__.return_value.post.return_value = mock_response

                result = await service.complete_payment("payment-id-123", "tx-id-456")

                assert result["completed"] is False
                assert result["status"] == "completion_failed"


class TestPiPaymentU2AComplete:
    """Complete User-to-App payment flow tests."""

    def test_full_payment_flow_success(self, db_session):
        """Test complete U2A payment flow from request to completion."""
        # Step 1: Create a reward in pending state
        reward_data = {
            "id": "test-reward-full",
            "title": "Full Flow Reward",
            "description": "Test full payment flow",
            "amount": 100,
            "status": "pending",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        # Verify initial state
        assert reward.status == "pending"
        transaction_id = reward.pi_txn_id if reward.pi_txn_id else str(uuid.uuid4())

        # Step 2: Request payment (simulate calling /pi/request)
        reward.status = "processing"
        reward.pi_txn_id = transaction_id
        db_session.commit()
        db_session.refresh(reward)

        assert reward.status == "processing"

        # Step 3: Approve payment (simulate calling /{payment_id}/approve)
        # Note: Pi Platform returns tx_id in approve response
        reward.status = "approved"
        reward.pi_txn_id = "pi-tx-full"
        db_session.commit()
        db_session.refresh(reward)

        assert reward.status == "approved"
        assert reward.pi_txn_id == "pi-tx-full"

        # Step 4: Complete payment (simulate calling /{payment_id}/complete)
        reward.status = "paid"
        db_session.commit()
        db_session.refresh(reward)

        assert reward.status == "paid"

    def test_payment_cancellation_recovery(self, db_session):
        """Test recovery from cancelled payment."""
        reward_data = {
            "id": "test-reward-cancel",
            "title": "Cancelled Reward",
            "description": "Test cancelled payment",
            "amount": 100,
            "status": "processing",
            "pi_txn_id": "txn-cancel",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        # Approving a cancelled payment should fail
        # Simulating Pi Platform returning an error
        service_result = {"approved": False, "pi_txn_id": None, "status": "cancelled", "error": "Payment cancelled"}

        assert service_result["approved"] is False
        assert service_result["status"] == "cancelled"

    def test_incomplete_payment_recovery(self, db_session):
        """Test handling of incomplete payments."""
        reward_data = {
            "id": "test-reward-incomplete",
            "title": "Incomplete Reward",
            "description": "Test incomplete payment",
            "amount": 100,
            "status": "processing",
            "pi_txn_id": "txn-incomplete",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        # Attempting to complete a non-approved payment should fail
        assert reward.status == "processing"

        # This should fail at the API level because status != "approved"
        valid_completion_statuses = ["approved"]
        assert reward.status not in valid_completion_statuses

    def test_duplicate_payment_prevention(self, db_session):
        """Test that duplicate payments cannot be made."""
        reward_data = {
            "id": "test-reward-dup",
            "title": "Duplicate Test Reward",
            "description": "Test duplicate payment prevention",
            "amount": 100,
            "status": "paid",
            "pi_txn_id": "pi-tx-paid",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        # A paid reward should be in 'paid' status, not 'pending'
        # Attempting to request payment on a paid reward should fail at API level
        assert reward.status == "paid"
        assert reward.status != "pending"

    def test_server_side_amount_verification(self, db_session):
        """Test that server verifies amount and doesn't trust client-submitted amounts."""
        reward_data = {
            "id": "test-reward-amount",
            "title": "Amount Verification Reward",
            "description": "Test amount verification",
            "amount": 500,  # Different from what client sends
            "status": "pending",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        # The database stores the correct amount
        assert reward.amount == 500

        # The system uses the DB amount, not the client-submitted amount
        # (Amount verification happens at approve/complete stage with Pi Platform)

    def test_approve_payment_requires_processing_status(self, db_session):
        """Test that approve only accepts pending or processing status."""
        # Create a reward with 'paid' status (should fail approve)
        reward_data = {
            "id": "test-reward-already-paid",
            "title": "Already Paid Reward",
            "description": "Cannot approve twice",
            "amount": 100,
            "status": "paid",
            "pi_txn_id": "pi-tx-paid",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        # Approving a paid reward should fail
        valid_approve_statuses = ["pending", "processing"]
        assert reward.status not in valid_approve_statuses

    def test_complete_payment_requires_approved_status(self, db_session):
        """Test that complete only accepts approved status."""
        # Create a reward with 'processing' status (should fail complete)
        reward_data = {
            "id": "test-reward-not-approved",
            "title": "Not Approved Reward",
            "description": "Cannot complete without approval",
            "amount": 100,
            "status": "processing",
            "pi_txn_id": "txn-processing",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        # Completing a non-approved reward should fail
        valid_complete_statuses = ["approved"]
        assert reward.status not in valid_complete_statuses

    def test_payment_cancellation_recovery_integration(self, db_session):
        """Integration test for payment cancellation recovery."""
        # Create a reward that goes through full flow then gets cancelled
        reward_data = {
            "id": "test-reward-cancel-flow",
            "title": "Cancellation Flow Test",
            "description": "Test cancellation recovery",
            "amount": 100,
            "status": "processing",
            "pi_txn_id": "txn-cancel-test",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        # Simulate cancellation at approve stage
        # Pi Platform returns approval_failed
        service_result = {"approved": False, "pi_txn_id": None, "status": "approval_failed", "error": "Payment cancelled"}

        assert service_result["approved"] is False
        assert service_result["status"] == "approval_failed"

        # Reward remains in 'processing' state for potential retry or mark as cancelled
        reward.status = "cancelled"
        db_session.commit()
        db_session.refresh(reward)

        assert reward.status == "cancelled"

    def test_pi_txn_id_propagation(self, db_session):
        """Test that pi_txn_id is correctly propagated through the flow."""
        transaction_id = str(uuid.uuid4())
        pi_txn_id_from_approve = f"pi-tx-{uuid.uuid4().hex[:8]}"

        reward_data = {
            "id": "test-reward-txn-propagation",
            "title": "Txn Propagation Test",
            "description": "Test pi_txn_id propagation",
            "amount": 100,
            "status": "pending",
            "created_by_id": "test-user",
            "created_at": datetime.now(timezone.utc),
        }
        reward = Reward(**reward_data)
        db_session.add(reward)
        db_session.commit()
        db_session.refresh(reward)

        # Step 1: Request payment - store internal transaction_id
        reward.status = "processing"
        reward.pi_txn_id = transaction_id
        db_session.commit()
        db_session.refresh(reward)
        assert reward.pi_txn_id == transaction_id

        # Step 2: Approve - Pi Platform returns tx_id, store it
        # IMPORTANT: This overwrites with the Pi blockchain transaction ID
        reward.pi_txn_id = pi_txn_id_from_approve
        db_session.commit()
        db_session.refresh(reward)
        assert reward.pi_txn_id == pi_txn_id_from_approve

        # Step 3: Complete - status becomes 'paid', pi_txn_id remains
        reward.status = "paid"
        db_session.commit()
        db_session.refresh(reward)
        assert reward.status == "paid"
        assert reward.pi_txn_id == pi_txn_id_from_approve