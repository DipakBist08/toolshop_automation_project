import uuid

import pytest
from playwright.sync_api import Page

from config.settings import settings


@pytest.fixture
def new_customer(page: Page) -> dict[str, str]:
    """Register a throwaway customer through the API and return its login details."""
    customer = {
        "first_name": "Test",
        "last_name": "Customer",
        "email": f"qa.{uuid.uuid4().hex[:12]}@example.com",
        "password": f"Aa1!{uuid.uuid4().hex}",
    }
    response = page.request.post(f"{settings.api_url}/users/register", data=customer)
    assert response.ok, (
        f"Could not register a customer: {response.status} {response.text()}"
    )
    return customer
