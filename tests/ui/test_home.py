import pytest
from playwright.sync_api import Page, expect

from config.settings import settings
from src.pages.home_page import HomePage


@pytest.mark.smoke
@pytest.mark.ui
@pytest.mark.p1
@pytest.mark.tc("TC-UI-HOME-001")
def test_home_page(page: Page):
    home_page = HomePage(page)

    page.goto(settings.base_url)
    expect(home_page.home_button).to_have_text("Home")
