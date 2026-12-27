from playwright.sync_api import Page


class HomePage:
    """Locators and methods for the home page."""

    def __init__(self, page: Page):
        self.page = page
        self.home_button = page.locator('[data-test="nav-home"]')
