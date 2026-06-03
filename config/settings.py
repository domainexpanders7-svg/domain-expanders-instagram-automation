import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, AliasChoices

class Settings(BaseSettings):
    # Supabase Configuration
    supabase_url: str = Field(
        default="https://mock.supabase.co",
        validation_alias="SUPABASE_URL"
    )
    supabase_anon_key: str = Field(
        default="mock_anon_key",
        validation_alias="SUPABASE_ANON_KEY"
    )
    supabase_service_role_key: str = Field(
        default="mock_service_role_key",
        validation_alias=AliasChoices("SUPABASE_SERVICE_ROLE_KEY", "Supabase_Service_Role_Key")
    )
    supabase_db_password: str = Field(
        default="mock_db_password",
        validation_alias="SUPABASE_DB_PASSWORD"
    )

    # API Keys
    groq_api_key: str = Field(
        default="mock_groq_key",
        validation_alias="GROQ_API_KEY"
    )
    gemini_api_key: str = Field(
        default="mock_gemini_key",
        validation_alias="GEMINI_API_KEY"
    )

    # Instagram Configurations (for future use)
    instagram_business_account_id: str = Field(
        default="mock_ig_id",
        validation_alias="INSTAGRAM_BUSINESS_ACCOUNT_ID"
    )
    instagram_access_token: str = Field(
        default="mock_ig_token",
        validation_alias="INSTAGRAM_ACCESS_TOKEN"
    )

    # Log Settings
    system_log_level: str = Field(
        default="INFO",
        validation_alias="SYSTEM_LOG_LEVEL"
    )

    # Business/Algo Parameters
    duplicate_threshold: float = Field(
        default=0.85,
        validation_alias="DUPLICATE_THRESHOLD"
    )

    # Feature Flags
    use_gemini: bool = Field(
        default=False,
        validation_alias="USE_GEMINI"
    )

    # Read from .env file if it exists
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

# Instantiate a single global settings object
settings = Settings()
