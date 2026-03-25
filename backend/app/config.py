from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./data/mihome.db"
    poll_interval_seconds: int = 30
    miot_spec_cache_hours: int = 24
    lan_interface: str | None = None
    log_level: str = "INFO"
    thread_pool_size: int = 10

    model_config = {"env_file": ".env", "env_prefix": "MIHOME_"}


settings = Settings()

DATA_DIR = Path("./data")
DATA_DIR.mkdir(exist_ok=True)
