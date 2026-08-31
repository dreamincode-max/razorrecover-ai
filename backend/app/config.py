from typing import List, Optional
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "RazorRecover AI"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # ── Environment ─────────────────────────────────────────────────────────
    # Set to "production" on deployment platforms to enable hardened settings.
    ENVIRONMENT: str = "development"

    # ── CORS ────────────────────────────────────────────────────────────────
    # The primary deployed frontend URL (e.g. https://razorrecover.vercel.app)
    FRONTEND_URL: Optional[str] = None

    # Comma-separated list of any additional allowed origins (optional)
    # e.g. "https://staging.razorrecover.vercel.app,https://preview.razorrecover.vercel.app"
    ADDITIONAL_CORS_ORIGINS: str = ""

    @property
    def CORS_ORIGINS(self) -> List[str]:
        """Dynamically build the allowed origins list."""
        origins: List[str] = [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ]
        if self.FRONTEND_URL:
            origins.append(self.FRONTEND_URL.rstrip("/"))
        if self.ADDITIONAL_CORS_ORIGINS:
            for origin in self.ADDITIONAL_CORS_ORIGINS.split(","):
                stripped = origin.strip().rstrip("/")
                if stripped and stripped not in origins:
                    origins.append(stripped)
        return origins

    # ── Auth / JWT ───────────────────────────────────────────────────────────
    # Generate with: openssl rand -hex 32
    # NEVER commit the real value. This default is for local development ONLY.
    JWT_SECRET_KEY: str = "REPLACE_ME_WITH_openssl_rand_hex_32"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 8  # 8 hours

    # ── AI Provider ─────────────────────────────────────────────────────────
    # Supported values: mock | cloudflare | openai | xai
    AI_PROVIDER: str = "mock"

    # Cloudflare Workers AI
    CLOUDFLARE_ACCOUNT_ID: Optional[str] = None
    CLOUDFLARE_API_TOKEN: Optional[str] = None
    CLOUDFLARE_MODEL: str = "@cf/meta/llama-3-8b-instruct"
    CLOUDFLARE_MODEL_NAME: str = "@cf/meta/llama-3-8b-instruct"

    # OpenAI
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_MODEL_NAME: str = "gpt-4o-mini"

    # xAI (Grok)
    XAI_API_KEY: Optional[str] = None
    XAI_MODEL: str = "grok-2-mini"
    XAI_MODEL_NAME: str = "grok-2-mini"

    # ── Payment Provider ─────────────────────────────────────────────────────
    # Supported values: mock | razorpay_test
    # ⚠️  DO NOT set razorpay_live here. Test mode only.
    PAYMENT_PROVIDER: str = "mock"

    # Razorpay TEST mode credentials only (keys must start with rzp_test_)
    # Never use rzp_live_* keys.
    RAZORPAY_KEY_ID: Optional[str] = None
    RAZORPAY_KEY_SECRET: Optional[str] = None

    @field_validator("RAZORPAY_KEY_ID", mode="before")
    @classmethod
    def validate_razorpay_key(cls, v: Optional[str]) -> Optional[str]:
        """Prevent accidental use of live Razorpay credentials."""
        if v and v.startswith("rzp_live_"):
            raise ValueError(
                "RAZORPAY_KEY_ID must use test mode only (rzp_test_*). "
                "Live keys (rzp_live_*) are not permitted."
            )
        return v

    # ── Database / Supabase ──────────────────────────────────────────────────
    SUPABASE_URL: Optional[str] = None

    # Use the anon key for public client access (safe for frontend-facing reads)
    SUPABASE_ANON_KEY: Optional[str] = None

    # Use the service role key for privileged server-side operations
    # ⚠️  Never expose this key to the frontend or commit it to source control.
    SUPABASE_SERVICE_ROLE_KEY: Optional[str] = None

    # Direct PostgreSQL connection string (optional, for raw SQL / migrations)
    # Format: postgresql://user:password@host:5432/dbname
    DATABASE_URL: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
