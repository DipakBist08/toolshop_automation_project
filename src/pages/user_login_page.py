import re

from playwright.sync_api import Page


class LoginPage:
    """Page object model for the login page."""

    def __init__(self, page: Page):
        self.page = page
        self.open_signin_page = page.locator('[data-test="nav-sign-in"]')

        self.email_input = page.locator('[data-test="email"]')
        self.password_input = page.get_by_placeholder("Your password")
        self.view_password_button = (
            page.locator('[data-test="login-form"]')
            .get_by_role("button")
            .filter(has_text=re.compile(r"^$"))
        )

        self.hide_password_button = (
            page.locator('[data-test="login-form"]')
            .get_by_role("button")
            .filter(has_text=re.compile(r"^$"))
        )

        self.login_button = page.locator('[data-test="login-submit"]')

        self.login_error = page.locator('[data-test="login-error"]')
        self.account_locked_error = page.get_by_text(
            "Account locked, too many failed attempts"
        )

        self.invalid_login_error = page.get_by_text("Invalid email or password")

        self.email_error = page.locator('[data-test="email-error"]')
        self.password_error = page.locator('[data-test="password-error"]')

        self.register_link = page.locator('[data-test="register-link"]')
        self.forgot_password_link = page.locator('[data-test="forgot-password-link"]')

    def open(self) -> None:
        self.page.goto("/auth/login")

    def login(self, email: str, password: str) -> None:
        self.open_signin_page.click()
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.login_button.click()

    def login_with_enter_key(self, email: str, password: str) -> None:
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.password_input.press("Enter")
