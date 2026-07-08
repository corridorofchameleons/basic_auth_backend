from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from functools import lru_cache

load_dotenv()

class AppSettings(BaseSettings):
    secret_key: str = 'super-secret-key'
    algorithm: str = 'HS256'
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    database_url: str = 'sqlite:///./test.db'

    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "ignore"
    }

@lru_cache
def get_settings() -> AppSettings:
    return AppSettings()
