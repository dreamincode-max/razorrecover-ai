import os
import sys
from decimal import Decimal
from pathlib import Path
from uuid import uuid4
import httpx
# pyrefly: ignore [missing-import]
import pytest

# Ensure backend root is on sys.path for direct script execution and pytest compatibility
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import settings
from app.tools.razorpay_tools import (
    MockPaymentProvider,
    RazorpayTestProvider,
    get_payment_provider,
    create_payment_link_tool,
    retry_payment_tool,
    get_payment_status_tool
)


def test_payment_provider_factory_resolution():
    """Verify factory resolution for mock, razorpay_test with keys, and razorpay_test fallback."""
    # 1. Default config = "mock"
    settings.PAYMENT_PROVIDER = "mock"
    provider = get_payment_provider()
    assert isinstance(provider, MockPaymentProvider)

    # 2. Config = "razorpay_test" without keys -> falls back cleanly to MockPaymentProvider
    settings.PAYMENT_PROVIDER = "razorpay_test"
    settings.RAZORPAY_KEY_ID = None
    settings.RAZORPAY_KEY_SECRET = None
    provider_fallback = get_payment_provider()
    assert isinstance(provider_fallback, MockPaymentProvider)

    # 3. Config = "razorpay_test" with valid keys -> returns RazorpayTestProvider
    settings.RAZORPAY_KEY_ID = "rzp_test_key123"
    settings.RAZORPAY_KEY_SECRET = "secret_abc123"
    provider_active = get_payment_provider()
    assert isinstance(provider_active, RazorpayTestProvider)
    assert provider_active.key_id == "rzp_test_key123"

    # Reset config to mock
    settings.PAYMENT_PROVIDER = "mock"
    settings.RAZORPAY_KEY_ID = None
    settings.RAZORPAY_KEY_SECRET = None


def test_razorpay_test_provider_httpx_mock_transport():
    """Test RazorpayTestProvider HTTP requests using HTTPX Mock Transport."""
    # Custom HTTPX Mock Transport simulating official Razorpay API responses
    def mock_handler(request: httpx.Request):
        if "payment_links" in str(request.url):
            assert request.headers.get("Authorization") is not None
            return httpx.Response(200, json={
                "id": "plink_test_abc12345",
                "short_url": "https://rzp.io/i/test_abc12345",
                "status": "created",
                "amount": 299900
            })
        elif "payments" in str(request.url):
            return httpx.Response(200, json={
                "id": "pay_test_99999",
                "status": "failed",
                "error_code": "BAD_REQUEST_ERROR",
                "error_description": "Card network timeout"
            })
        return httpx.Response(404)

    test_transport = httpx.MockTransport(mock_handler)
    mock_client = httpx.Client(transport=test_transport)

    provider = RazorpayTestProvider(key_id="rzp_test_key123", key_secret="secret_abc123", client=mock_client)
    pid = uuid4()
    cid = uuid4()
    amount = Decimal("2999.00")

    # 1. Test create_payment_link
    res = provider.create_payment_link(pid, amount, cid, "Test Recovery Link")
    assert res["is_mock"] is False
    assert res["provider_name"] == "razorpay_test"
    assert res["link_id"] == "plink_test_abc12345"
    assert res["payment_link_url"] == "https://rzp.io/i/test_abc12345"
    assert res["amount"] == 2999.0

    # 2. Test get_payment_status
    status_res = provider.get_payment_status(pid)
    assert status_res["is_mock"] is False
    assert status_res["status"] == "FAILED"
    assert status_res["error_code"] == "BAD_REQUEST_ERROR"

    # 3. Test retry_payment
    retry_res = provider.retry_payment(pid, amount, cid)
    assert retry_res["is_mock"] is False
    assert retry_res["provider_name"] == "razorpay_test"
    assert retry_res["status"] == "PROCESSING"
    assert "retry_id" in retry_res


def test_razorpay_test_provider_api_error_fallback():
    """Verify graceful fallback to MockPaymentProvider when Razorpay API returns HTTP errors."""
    def failing_handler(request: httpx.Request):
        return httpx.Response(500, json={"error": "Gateway Error"})

    test_transport = httpx.MockTransport(failing_handler)
    failing_client = httpx.Client(transport=test_transport)
    
    provider = RazorpayTestProvider(key_id="rzp_test_key123", key_secret="secret_abc123", client=failing_client)
    
    # 1. create_payment_link fallback
    res = provider.create_payment_link(uuid4(), Decimal("1000.00"), uuid4(), "Test Link")
    assert res["is_mock"] is True
    assert res["provider_name"] == "mock"
    assert "payment_link_url" in res

    # 2. get_payment_status fallback
    status_res = provider.get_payment_status(uuid4())
    assert status_res["is_mock"] is True
    assert status_res["provider_name"] == "mock"
    assert status_res["status"] == "FAILED"


def test_no_credential_leak_in_tool_output():
    """Ensure secrets and credentials are never exposed in tool return dictionaries or string dumps."""
    settings.PAYMENT_PROVIDER = "razorpay_test"
    settings.RAZORPAY_KEY_ID = "rzp_test_SUPER_SECRET_KEY_ID"
    settings.RAZORPAY_KEY_SECRET = "VERY_CONFIDENTIAL_KEY_SECRET_999"

    pid = uuid4()
    cid = uuid4()
    
    # Test link creation tool
    link_res = create_payment_link_tool(pid, Decimal("2999.00"), cid)
    link_str = str(link_res)
    assert "VERY_CONFIDENTIAL_KEY_SECRET_999" not in link_str
    assert "key_secret" not in link_str
    assert "RAZORPAY_KEY_SECRET" not in link_str

    # Test retry tool
    retry_res = retry_payment_tool(pid, Decimal("2999.00"), cid)
    retry_str = str(retry_res)
    assert "VERY_CONFIDENTIAL_KEY_SECRET_999" not in retry_str
    assert "key_secret" not in retry_str
    assert "RAZORPAY_KEY_SECRET" not in retry_str

    # Test status tool
    status_res = get_payment_status_tool(pid)
    status_str = str(status_res)
    assert "VERY_CONFIDENTIAL_KEY_SECRET_999" not in status_str
    assert "key_secret" not in status_str
    assert "RAZORPAY_KEY_SECRET" not in status_str

    # Clean up settings
    settings.PAYMENT_PROVIDER = "mock"
    settings.RAZORPAY_KEY_ID = None
    settings.RAZORPAY_KEY_SECRET = None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

