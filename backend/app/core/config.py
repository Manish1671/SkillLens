from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def normalize_database_url(url: str) -> str:
    """Accept Render/Railway postgres URLs and SQLAlchemy's psycopg driver form."""
    if url.startswith("postgresql+psycopg://"):
        normalized = url
    elif url.startswith("postgres://"):
        normalized = "postgresql+psycopg://" + url[len("postgres://") :]
    elif url.startswith("postgresql://"):
        normalized = "postgresql+psycopg://" + url[len("postgresql://") :]
    else:
        normalized = url
    hosted = "neon.tech" in normalized or "render.com" in normalized
    if hosted and "sslmode=" not in normalized:
        join = "&" if "?" in normalized else "?"
        normalized = f"{normalized}{join}sslmode=require"
    return normalized


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    log_level: str = "INFO"
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    port: int | None = None
    database_url: str = "postgresql+psycopg://skilllens:skilllens@localhost:5432/skilllens"
    test_database_url: str = (
        "postgresql+psycopg://skilllens:skilllens@localhost:5432/skilllens_test"
    )

    jwt_secret_key: str = "dev-only-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    access_cookie_name: str = "skilllens_access_token"
    refresh_cookie_name: str = "skilllens_refresh_token"
    cookie_samesite: str = "lax"
    cookie_path: str = "/"

    cors_origins: str = ""

    # Optional. Raises the GitHub profile sync limit from 60 to 5,000 requests an hour.
    github_token: str = ""

    # Optional. Turns on the AI interviewer, which costs money per answer.
    anthropic_api_key: str = ""
    ai_model: str = "claude-opus-5-6"
    ai_daily_per_learner: int = 20
    ai_daily_total: int = 200

    # Optional. The site's own address, for links in emails. Render sets the second one.
    public_url: str = ""
    render_external_url: str = ""
    # Optional. Emails go out through Brevo's web API, or SMTP where the host allows it.
    email_from: str = ""
    brevo_api_key: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    # Optional. Lets a scheduler call /api/jobs/digest.
    jobs_secret: str = ""

    @field_validator("database_url", "test_database_url", mode="before")
    @classmethod
    def _normalize_db_urls(cls, value: object) -> object:
        if isinstance(value, str) and value:
            return normalize_database_url(value)
        return value

    @property
    def listen_port(self) -> int:
        return self.port if self.port is not None else self.backend_port

    @property
    def cookie_secure(self) -> bool:
        return self.app_env == "production"

    @property
    def site_url(self) -> str:
        """Where links in emails point. Never taken from a request, which could be forged."""
        local = "" if self.app_env == "production" else "http://localhost:3000"
        return (self.public_url or self.render_external_url or local).rstrip("/")

    @property
    def email_enabled(self) -> bool:
        return bool(self.email_from and self.site_url and (self.brevo_api_key or self.smtp_host))

    @property
    def cors_origin_list(self) -> list[str]:
        if not self.cors_origins.strip():
            return []
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
