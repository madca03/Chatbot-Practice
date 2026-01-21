"""Backend configuration using Pydantic BaseSettings"""
from typing import List
from urllib.parse import quote_plus
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Agno configuration
    agno_api_key: str = ""
    agno_provider: str = "openrouter"
    agno_model: str = "gpt-4"
    agno_max_completion_tokens: int = 4096
    agno_instructions: str = "Always respond in English only. Do not use any other languages."
    linkup_api_key: str = ""

    # OpenRouter configuration
    openrouter_api_key: str = ""
    openrouter_model: str = ""

    # Z.ai (OpenAI-compatible provider) configuration
    zai_api_key: str = ""
    zai_model: str = "glm-4.7"
    zai_base_url: str = "https://api.z.ai/api/paas/v4/"

    # CORS configuration
    allowed_origins: str = "http://localhost:5173,http://localhost:3000"

    # Logging
    log_level: str = "INFO"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # Debug Mode
    debug_mode: bool = False

    # PostgreSQL Database Configuration
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "postgres"
    postgres_password: str = ""
    postgres_db: str = "chatbot_db"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Convert DEBUG_MODE string to boolean
        if isinstance(self.debug_mode, str):
            self.debug_mode = self.debug_mode.lower() in ("true", "1", "yes")
        # Set agno_api_key from OPENROUTER_API_KEY if available
        if self.openrouter_api_key:
            self.agno_api_key = self.openrouter_api_key
        # Set agno_model from OPENROUTER_MODEL if available
        if self.openrouter_model:
            self.agno_model = self.openrouter_model
    
    @property
    def cors_origins(self) -> List[str]:
        """Parse comma-separated origins into list"""
        return [origin.strip() for origin in self.allowed_origins.split(",")]

    @property
    def database_url(self) -> str:
        """Build PostgreSQL database URL with URL-encoded password"""
        encoded_password = quote_plus(self.postgres_password)
        return f"postgresql+asyncpg://{self.postgres_user}:{encoded_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()
