"""Project settings, read from environment variables or the .env file."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def get_required(name: str) -> str:
    """Return an environment variable, or stop with a clear error."""
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(
            f"Missing setting: {name}. Add it to .env or to the CI settings."
        )
    return value


@dataclass(frozen=True)
class Settings:
    base_url: str
    api_url: str
    customer_email: str
    admin_email: str
    customer_password: str = field(repr=False)
    admin_password: str = field(repr=False)


settings = Settings(
    base_url=get_required("BASE_URL"),
    api_url=get_required("API_URL"),
    customer_email=get_required("CUSTOMER_EMAIL"),
    admin_email=get_required("ADMIN_EMAIL"),
    customer_password=get_required("CUSTOMER_PASSWORD"),
    admin_password=get_required("ADMIN_PASSWORD"),
)
