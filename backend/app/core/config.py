from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    frontend_origin: str = "http://localhost:5173"
    ai_provider: str = "demo"
    ai_api_key: str = ""
    ai_model: str = ""
    ai_base_url: str = "https://api.openai.com/v1"
    ai_timeout_seconds: float = 45
    rate_limit_storage_uri: str = "memory://"
    database_url: str = ""
    neon_auth_jwks_url: str = ""
    neon_auth_issuer: str = ""
    neon_auth_audience: str = ""
    max_upload_mb: int = 20
    max_document_chars: int = 80000
    dropbox_app_key: str = ""
    dropbox_app_secret: str = ""
    dropbox_refresh_token: str = ""
    dropbox_root_folder: str = "/sikshasathi-project/student-pdfs"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
