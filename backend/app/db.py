import logging
from typing import Optional
from app.config import settings

logger = logging.getLogger("razorrecover.db")

class DatabaseClient:
    """
    Wrapper for Supabase DB client with graceful fallback capabilities.
    """
    def __init__(self):
        self._supabase_client = None
        self._initialized = False
        self._init_client()

    def _init_client(self):
        if settings.SUPABASE_URL and (settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_ANON_KEY):
            try:
                from supabase import create_client, Client
                key = settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_ANON_KEY
                self._supabase_client: Client = create_client(settings.SUPABASE_URL, key)
                self._initialized = True
                logger.info("Supabase client successfully initialized.")
            except Exception as e:
                logger.warning(f"Failed to initialize Supabase client: {e}. Falling back to in-memory mode.")
        else:
            logger.info("Supabase credentials not fully provided. DB service running in fallback/in-memory mode.")

    @property
    def client(self):
        return self._supabase_client

    @property
    def is_connected(self) -> bool:
        return self._initialized

db_client = DatabaseClient()
