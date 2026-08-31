# pyrefly: ignore [missing-import]
from fastapi import APIRouter, HTTPException, status, Header
from typing import Optional

from app.schemas.auth_schemas import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.services.auth_service import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=TokenResponse, summary="Merchant Email & Password Login")
def login(request: LoginRequest):
    """
    Authenticates merchant user via email and password.
    Returns JWT session token and user profile details.
    """
    token_resp = auth_service.authenticate_user(email=request.email, password=request.password)
    if not token_resp:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password credentials."
        )
    return token_resp

@router.post("/register", response_model=UserResponse, summary="Register New Merchant User")
def register(request: RegisterRequest):
    """
    Registers a new merchant user profile with hashed password.
    """
    user_resp = auth_service.register_user(
        email=request.email,
        password=request.password,
        full_name=request.full_name,
        role=request.role or "merchant"
    )
    if not user_resp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists."
        )
    return user_resp

@router.get("/me", response_model=UserResponse, summary="Get Current Authenticated User Profile")
def get_current_user(authorization: Optional[str] = Header(None)):
    """
    Validates JWT token from Bearer authorization header and returns current user details.
    """
    if not authorization or not authorization.startswith("Bearer "):
        # Fallback default admin user for guest hackathon mode
        admin_user = auth_service.get_user_by_email("admin@razorrecover.ai")
        if admin_user:
            return admin_user
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or malformed Authorization Bearer header."
        )

    token = authorization.split(" ")[1]
    payload = auth_service.decode_jwt_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session token."
        )

    email = payload.get("email")
    user = auth_service.get_user_by_email(email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found."
        )
    return user

@router.post("/logout", summary="Logout Merchant Session")
def logout():
    """
    Logs out current session.
    """
    return {"status": "success", "message": "Successfully logged out merchant session."}
