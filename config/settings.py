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
    customer_locked_email: str
    customer_working_email: str
    admin_email: str
    customer_locked_password: str
    customer_working_password: str = field(repr=False)
    admin_password: str = field(repr=False)
    customer_invalid_email: str
    customer_invalid_password: str


settings = Settings(
    base_url=get_required("BASE_URL"),
    api_url=get_required("API_URL"),
    customer_locked_email=get_required("CUSTOMER_LOCKED_EMAIL"),
    customer_working_email=get_required("CUSTOMER_WORKING_EMAIL"),
    admin_email=get_required("ADMIN_EMAIL"),
    customer_locked_password=get_required("CUSTOMER_LOCKED_PASSWORD"),
    customer_working_password=get_required("CUSTOMER_WORKING_PASSWORD"),
    admin_password=get_required("ADMIN_PASSWORD"),
    customer_invalid_email=get_required("CUSTOMER_INVALID_EMAIL"),
    customer_invalid_password=get_required("CUSTOMER_INVALID_PASSWORD"),
)
