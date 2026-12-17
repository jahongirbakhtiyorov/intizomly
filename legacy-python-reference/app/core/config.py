from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    bot_token: str = ""
    database_url: str = ""              # Railway: reference the Postgres service DATABASE_URL
    webhook_base_url: str = ""          # https://<your-app>.up.railway.app
    webhook_secret: str = ""            # letters/digits/_/- only; used in URL and Telegram secret header
    mini_app_url: str = ""              # defaults to webhook_base_url
    allowed_telegram_ids: str = ""      # comma-separated; empty = everyone (set it: personal-use app)
    init_data_max_age_seconds: int = 86400
    default_timezone: str = "Asia/Tashkent"
    default_currency: str = "UZS"
    cors_origins: str = ""

    @property
    def db_url(self) -> str:
        u = self.database_url.strip()
        for prefix in ("postgres://", "postgresql://"):
            if u.startswith(prefix):
                return "postgresql+asyncpg://" + u[len(prefix):]
        return u

    @property
    def app_url(self) -> str:
        return (self.mini_app_url or self.webhook_base_url).rstrip("/")

    @property
    def allowed_ids(self) -> set[int]:
        return {int(x) for x in self.allowed_telegram_ids.split(",") if x.strip().isdigit()}


settings = Settings()
