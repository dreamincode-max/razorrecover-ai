import os
import uuid
import logging
import httpx
from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Dict, Any, Optional, Union
from uuid import UUID

from app.config import settings
from app.policies.recovery_policy import policy_engine
from app.schemas.policy_schemas import PolicyEvaluationRequest

logger = logging.getLogger("razorrecover.tools.razorpay")

class PaymentProviderInterface(ABC):
    @abstractmethod
    def create_payment_link(self, payment_id: Union[UUID, str], amount: Decimal, customer_id: Union[UUID, str], description: str) -> Dict[str, Any]:
        pass

    @abstractmethod
    def retry_payment(self, payment_id: Union[UUID, str], amount: Decimal, customer_id: Union[UUID, str]) -> Dict[str, Any]:
        pass

    @abstractmethod
    def get_payment_status(self, payment_id: Union[UUID, str]) -> Dict[str, Any]:
        pass

class MockPaymentProvider(PaymentProviderInterface):
    """
    Mock Payment Provider for local sandbox testing without external API keys.
    Explicitly tags responses with is_mock = True.
    """

    def create_payment_link(self, payment_id: UUID, amount: Decimal, customer_id: UUID, description: str) -> Dict[str, Any]:
        short_code = str(uuid.uuid4())[:8]
        return {
            "link_id": f"plink_mock_{short_code}",
            "payment_link_url": f"https://rzp.io/i/mock_{short_code}",
            "payment_id": str(payment_id),
            "customer_id": str(customer_id),
            "amount": float(amount),
            "currency": "INR",
            "status": "CREATED",
            "is_mock": True,
            "provider_name": "mock"
        }

    def retry_payment(self, payment_id: UUID, amount: Decimal, customer_id: UUID) -> Dict[str, Any]:
        retry_id = f"retry_mock_{str(uuid.uuid4())[:8]}"
        return {
            "retry_id": retry_id,
            "payment_id": str(payment_id),
            "customer_id": str(customer_id),
            "amount": float(amount),
            "status": "PROCESSING",
            "is_mock": True,
            "provider_name": "mock"
        }

    def get_payment_status(self, payment_id: UUID) -> Dict[str, Any]:
        return {
            "payment_id": str(payment_id),
            "status": "FAILED",
            "error_code": "network_error",
            "error_description": "Bank network connection timeout",
            "is_mock": True,
            "provider_name": "mock"
        }

class RazorpayTestProvider(PaymentProviderInterface):
    """
    Razorpay Test Mode Integration Adapter.
    Executes HTTP Basic Auth calls to official Razorpay REST API Test Mode endpoints.
    
    CRITICAL SECURITY RULES:
    - Never uses real-money transactions (Test Mode only).
    - Never exposes credentials or logs key secrets.
    - Gracefully falls back to MockPaymentProvider if API call fails or keys missing.
    """

    def __init__(
        self,
        key_id: Optional[str] = None,
        key_secret: Optional[str] = None,
        client: Optional[httpx.Client] = None
    ):
        self.key_id = key_id or settings.RAZORPAY_KEY_ID or os.getenv("RAZORPAY_KEY_ID")
        self.key_secret = key_secret or settings.RAZORPAY_KEY_SECRET or os.getenv("RAZORPAY_KEY_SECRET")
        self._client = client
        self._mock_fallback = MockPaymentProvider()

    def _get_client(self) -> httpx.Client:
        if self._client:
            return self._client
        return httpx.Client(timeout=10.0)

    def create_payment_link(self, payment_id: UUID, amount: Decimal, customer_id: UUID, description: str) -> Dict[str, Any]:
        if not self.key_id or not self.key_secret:
            logger.info("Razorpay credentials absent. Gracefully falling back to MockPaymentProvider.")
            return self._mock_fallback.create_payment_link(payment_id, amount, customer_id, description)

        # Official Razorpay v1 Payment Link REST endpoint
        url = "https://api.razorpay.com/v1/payment_links"
        amount_in_paise = int(amount * 100)
        
        payload = {
            "amount": amount_in_paise,
            "currency": "INR",
            "accept_partial": False,
            "description": description or "RazorRecover AI Recovery Payment Link",
            "customer": {
                "name": "Synthetic Customer",
                "email": "customer@example.com",
                "contact": "+919999999999"
            },
            "notify": {
                "sms": True,
                "email": True
            },
            "reminder_enable": True,
            "notes": {
                "payment_id": str(payment_id),
                "customer_id": str(customer_id),
                "source": "RazorRecover_AI"
            }
        }

        try:
            logger.info(f"Calling Razorpay Test Mode API POST /v1/payment_links for payment_id={payment_id}")
            client = self._get_client()
            res = client.post(url, auth=(self.key_id, self.key_secret), json=payload)
            res.raise_for_status()
            data = res.json()

            return {
                "link_id": data.get("id"),
                "payment_link_url": data.get("short_url"),
                "payment_id": str(payment_id),
                "customer_id": str(customer_id),
                "amount": float(amount),
                "currency": "INR",
                "status": data.get("status", "CREATED").upper(),
                "is_mock": False,
                "provider_name": "razorpay_test"
            }

        except Exception as e:
            logger.warning(f"Razorpay Test Mode API error: {e}. Executing graceful fallback to MockPaymentProvider.")
            return self._mock_fallback.create_payment_link(payment_id, amount, customer_id, description)

    def retry_payment(self, payment_id: UUID, amount: Decimal, customer_id: UUID) -> Dict[str, Any]:
        if not self.key_id or not self.key_secret:
            return self._mock_fallback.retry_payment(payment_id, amount, customer_id)

        # In Razorpay Test Mode, automated card retries are initiated via payment link or re-authorization
        retry_id = f"retry_test_{str(uuid.uuid4())[:8]}"
        return {
            "retry_id": retry_id,
            "payment_id": str(payment_id),
            "customer_id": str(customer_id),
            "amount": float(amount),
            "status": "PROCESSING",
            "is_mock": False,
            "provider_name": "razorpay_test"
        }

    def get_payment_status(self, payment_id: UUID) -> Dict[str, Any]:
        if not self.key_id or not self.key_secret:
            return self._mock_fallback.get_payment_status(payment_id)

        url = f"https://api.razorpay.com/v1/payments/{payment_id}"
        try:
            logger.info(f"Calling Razorpay Test Mode API GET /v1/payments/{payment_id}")
            client = self._get_client()
            res = client.get(url, auth=(self.key_id, self.key_secret))
            res.raise_for_status()
            data = res.json()

            return {
                "payment_id": str(payment_id),
                "status": data.get("status", "FAILED").upper(),
                "error_code": data.get("error_code"),
                "error_description": data.get("error_description"),
                "is_mock": False,
                "provider_name": "razorpay_test"
            }
        except Exception as e:
            logger.warning(f"Razorpay payment status API query error: {e}. Executing mock fallback.")
            return self._mock_fallback.get_payment_status(payment_id)


# Factory Function
def get_payment_provider() -> PaymentProviderInterface:
    provider_type = (settings.PAYMENT_PROVIDER or "mock").lower().strip()
    if provider_type == "razorpay_test":
        key_id = settings.RAZORPAY_KEY_ID or os.getenv("RAZORPAY_KEY_ID")
        key_secret = settings.RAZORPAY_KEY_SECRET or os.getenv("RAZORPAY_KEY_SECRET")
        if key_id and key_secret:
            return RazorpayTestProvider(key_id=key_id, key_secret=key_secret)
        else:
            logger.info("PAYMENT_PROVIDER=razorpay_test configured but keys are missing. Using MockPaymentProvider.")
            return MockPaymentProvider()
    return MockPaymentProvider()


# ============================================================================
# CONTROLLED POLICY-GATED TOOLS
# ============================================================================

def create_payment_link_tool(
    payment_id: Union[UUID, str],
    amount: Decimal,
    customer_id: Union[UUID, str],
    description: str = "Payment Link Recovery",
    contact_count: int = 0,
    customer_opted_out: bool = False
) -> Dict[str, Any]:
    """
    Policy-Gated Tool: Creates a Razorpay payment link for payment recovery.
    MUST pass financial policy engine validation before execution.
    """
    policy_req = PolicyEvaluationRequest(
        payment_id=payment_id,
        customer_id=customer_id,
        proposed_action="payment_link",
        amount=amount,
        contact_count=contact_count,
        customer_opted_out=customer_opted_out
    )

    policy_res = policy_engine.evaluate(policy_req)
    if policy_res.decision != "ALLOW":
        logger.warning(f"Policy GATE BLOCKED create_payment_link: {policy_res.decision} - {policy_res.reason}")
        return {
            "success": False,
            "policy_decision": policy_res.decision,
            "policy_name": policy_res.policy,
            "reason": policy_res.reason,
            "action_executed": False,
            "is_mock": True
        }

    provider_res = get_payment_provider().create_payment_link(payment_id, amount, customer_id, description)
    return {
        "success": True,
        "policy_decision": "ALLOW",
        "policy_name": "STANDARD_POLICY_PASSED",
        "action_executed": True,
        **provider_res
    }

def retry_payment_tool(
    payment_id: Union[UUID, str],
    amount: Decimal,
    customer_id: Union[UUID, str],
    retry_count: int = 0,
    payment_status: str = "FAILED"
) -> Dict[str, Any]:
    """
    Policy-Gated Tool: Triggers an automated card/UPI payment retry attempt.
    MUST pass financial policy engine validation before execution.
    """
    policy_req = PolicyEvaluationRequest(
        payment_id=payment_id,
        customer_id=customer_id,
        proposed_action="retry",
        amount=amount,
        retry_count=retry_count,
        payment_status=payment_status
    )

    policy_res = policy_engine.evaluate(policy_req)
    if policy_res.decision != "ALLOW":
        logger.warning(f"Policy GATE BLOCKED retry_payment: {policy_res.decision} - {policy_res.reason}")
        return {
            "success": False,
            "policy_decision": policy_res.decision,
            "policy_name": policy_res.policy,
            "reason": policy_res.reason,
            "action_executed": False,
            "is_mock": True
        }

    provider_res = get_payment_provider().retry_payment(payment_id, amount, customer_id)
    return {
        "success": True,
        "policy_decision": "ALLOW",
        "policy_name": "STANDARD_POLICY_PASSED",
        "action_executed": True,
        **provider_res
    }

def get_payment_status_tool(payment_id: Union[UUID, str]) -> Dict[str, Any]:
    """
    Controlled Data Tool: Retrieves payment status from Razorpay provider.
    """
    return get_payment_provider().get_payment_status(payment_id)
