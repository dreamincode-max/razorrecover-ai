# pyrefly: ignore [missing-import]
import pytest
# pyrefly: ignore [missing-import]
from fastapi.testclient import TestClient
from app.main import app
from app.services.auth_service import auth_service

client = TestClient(app)

def test_default_admin_login():
    res = client.post("/auth/login", json={"email": "admin@razorrecover.ai", "password": "password123"})
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["user"]["email"] == "admin@razorrecover.ai"

def test_invalid_login_credentials():
    res = client.post("/auth/login", json={"email": "admin@razorrecover.ai", "password": "wrongpassword"})
    assert res.status_code == 401

def test_register_and_login_flow():
    email = "newmerchant@company.com"
    pwd = "MerchantPassword2026!"
    
    # 1. Register
    reg_res = client.post("/auth/register", json={
        "email": email,
        "password": pwd,
        "full_name": "Acme Payments Merchant"
    })
    assert reg_res.status_code == 200
    reg_data = reg_res.json()
    assert reg_data["email"] == email

    # 2. Login with registered credentials
    login_res = client.post("/auth/login", json={"email": email, "password": pwd})
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert "access_token" in token_data

    # 3. Access /auth/me with Bearer token
    token = token_data["access_token"]
    me_res = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == email
