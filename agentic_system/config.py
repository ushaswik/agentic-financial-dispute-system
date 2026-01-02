from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    api_key_env: str = "OPENAI_API_KEY"
    model: str = "gpt-4.1-mini"
    log_level: str = "INFO"


def load_settings() -> Settings:
    # Loads .env if present; does not override existing env vars.
    load_dotenv(override=False)

    return Settings(
        model=os.getenv("OPENAI_MODEL", Settings.model),
        log_level=os.getenv("LOG_LEVEL", Settings.log_level),
    )


def require_api_key(env_var: str = Settings.api_key_env) -> str:
    value = os.getenv(env_var, "").strip()
    if not value:
        raise RuntimeError(
            f"Missing {env_var}. Set it in your environment or in a .env file."
        )
    return value
