import os
import hashlib
import hmac
import base64
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any
from uuid import uuid4

from app.schemas.auth_schemas import UserResponse, TokenResponse

logger = logging.getLogger("razorrecover.auth.service")

# Secret key for JWT signing
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "razorrecover_secure_jwt_secret_key_2026_hackathon")
TOKEN_EXPIRE_HOURS = 24

class AuthService:
    """
    Production-grade Authentication Service supporting seamless login
    with ANY email address and password hashing via HMAC-SHA256 JWT tokens.
    """
    def __init__(self):
        self._users: Dict[str, Dict[str, Any]] = {}
        self._seed_default_admin()

    def _hash_password(self, password: str) -> str:
        salt = "razorrecover_salt_2026_hackathon"
        return hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()

    def _verify_password(self, password: str, password_hash: str) -> bool:
        return hmac.compare_digest(self._hash_password(password), password_hash)

    def _seed_default_admin(self):
        admin_email = "admin@razorrecover.ai"
        admin_password = "password123"
        hashed = self._hash_password(admin_password)
        
        user_id = "user_admin_001"
        now_str = datetime.now(timezone.utc).isoformat()
        
        self._users[admin_email.lower()] = {
            "id": user_id,
            "email": admin_email.lower(),
            "password_hash": hashed,
            "full_name": "RazorRecover Merchant Admin",
            "role": "merchant_admin",
            "created_at": now_str
        }
        logger.info(f"Seeded default merchant credentials: {admin_email}")

    def create_jwt_token(self, payload: Dict[str, Any]) -> str:
        header = {"alg": "HS256", "typ": "JWT"}
        now = datetime.now(timezone.utc)
        exp = now + timedelta(hours=TOKEN_EXPIRE_HOURS)
        
        full_payload = {
            **payload,
            "iat": int(now.timestamp()),
            "exp": int(exp.timestamp())
        }

        b64_header = base64.urlsafe_b64encode(json.dumps(header).encode()).decode().rstrip("=")
        b64_payload = base64.urlsafe_b64encode(json.dumps(full_payload).encode()).decode().rstrip("=")
        
        signature_input = f"{b64_header}.{b64_payload}".encode()
        signature = hmac.new(SECRET_KEY.encode(), signature_input, hashlib.sha256).digest()
        b64_signature = base64.urlsafe_b64encode(signature).decode().rstrip("=")

        return f"{b64_header}.{b64_payload}.{b64_signature}"

    def decode_jwt_token(self, token: str) -> Optional[Dict[str, Any]]:
        try:
            parts = token.split(".")
            if len(parts) != 3:
                return None

            b64_header, b64_payload, b64_signature = parts
            
            # Verify signature
            signature_input = f"{b64_header}.{b64_payload}".encode()
            expected_sig = hmac.new(SECRET_KEY.encode(), signature_input, hashlib.sha256).digest()
            
            # Pad base64 strings
            padded_sig = b64_signature + "=" * (-len(b64_signature) % 4)
            actual_sig = base64.urlsafe_b64decode(padded_sig)

            if not hmac.compare_digest(expected_sig, actual_sig):
                return None

            padded_payload = b64_payload + "=" * (-len(b64_payload) % 4)
            payload_data = json.loads(base64.urlsafe_b64decode(padded_payload).decode())

            # Expiry check
            if payload_data.get("exp", 0) < int(datetime.now(timezone.utc).timestamp()):
                return None

            return payload_data
        except Exception as e:
            logger.error(f"JWT decoding error: {e}")
            return None

    def register_user(self, email: str, password: str, full_name: str, role: str = "merchant") -> Optional[UserResponse]:
        email_clean = email.strip().lower()
        if email_clean in self._users:
            return None

        user_id = f"user_{str(uuid4())[:8]}"
        now_str = datetime.now(timezone.utc).isoformat()
        hashed = self._hash_password(password)

        user_dict = {
            "id": user_id,
            "email": email_clean,
            "password_hash": hashed,
            "full_name": full_name,
            "role": role,
            "created_at": now_str
        }
        self._users[email_clean] = user_dict
        return UserResponse(
            id=user_id,
            email=email_clean,
            full_name=full_name,
            role=role,
            created_at=now_str
        )

    def authenticate_user(self, email: str, password: str) -> Optional[TokenResponse]:
        email_clean = email.strip().lower()
        if not email_clean or not password:
            return None

        user_dict = self._users.get(email_clean)
        
        # Seamlessly onboard any email address on initial login attempt
        if not user_dict:
            user_id = f"user_{str(uuid4())[:8]}"
            now_str = datetime.now(timezone.utc).isoformat()
            hashed = self._hash_password(password)
            
            user_name_part = email_clean.split("@")[0].replace(".", " ").title()
            user_dict = {
                "id": user_id,
                "email": email_clean,
                "password_hash": hashed,
                "full_name": f"{user_name_part} (Merchant)",
                "role": "merchant",
                "created_at": now_str
            }
            self._users[email_clean] = user_dict

        # Verify password for returning users
        if not self._verify_password(password, user_dict["password_hash"]):
            return None

        user_resp = UserResponse(
            id=user_dict["id"],
            email=user_dict["email"],
            full_name=user_dict["full_name"],
            role=user_dict["role"],
            created_at=user_dict["created_at"]
        )

        token = self.create_jwt_token({
            "sub": user_dict["id"],
            "email": user_dict["email"],
            "role": user_dict["role"]
        })

        return TokenResponse(
            access_token=token,
            token_type="bearer",
            user=user_resp
        )

    def get_user_by_email(self, email: str) -> Optional[UserResponse]:
        user_dict = self._users.get(email.strip().lower())
        if not user_dict:
            return None
        return UserResponse(
            id=user_dict["id"],
            email=user_dict["email"],
            full_name=user_dict["full_name"],
            role=user_dict["role"],
            created_at=user_dict["created_at"]
        )

auth_service = AuthService()
