import pytest
from playwright.sync_api import Page, expect

from config.settings import settings
from src.pages.account_page import AccountPage
from src.pages.user_login_page import LoginPage


@pytest.mark.smoke
@pytest.mark.ui
@pytest.mark.p1
@pytest.mark.tc("TC-UI-LOGIN-001")
def test_valid_customer_can_login(page: Page):
    login_page = LoginPage(page)
    account_page = AccountPage(page)

    login_page.open()
    login_page.login(
        settings.customer_working_email, settings.customer_working_password
    )
    expect(page).to_have_url("/account")
    expect(account_page.page_title).to_have_text("My account")
    expect(account_page.account_dropdown).to_be_visible()


@pytest.mark.ui
@pytest.mark.p1
@pytest.mark.tc("TC-UI-LOGIN-002")
def test_locked_customer_cannot_login(page: Page):
    login_page = LoginPage(page)

    # The account starts unlocked: 3 wrong passwords lock it.
    # If an earlier run already locked it, these attempts are refused as well.
    for _ in range(3):
        login_page.open()
        login_page.login(settings.customer_locked_email, "WrongPass123!")
        expect(login_page.login_error).to_be_visible()

    # Now even the correct password is refused
    login_page.open()
    login_page.login(settings.customer_locked_email, settings.customer_locked_password)
    expect(login_page.account_locked_error).to_have_text(
        "Account locked, too many failed attempts. Please contact the administrator."
    )


@pytest.mark.ui
@pytest.mark.smoke
@pytest.mark.p2
@pytest.mark.tc("TC-UI-LOGIN-003")
def test_invalid_customer_cannot_login(page: Page):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login("nobody.7f3a91@example.com", "WrongPass123!")
    expect(login_page.invalid_login_error).to_be_visible()


@pytest.mark.ui
@pytest.mark.p1
@pytest.mark.tc("TC-UI-LOGIN-004")
def test_wrong_password_is_refused(page: Page, new_customer):
    login_page = LoginPage(page)

    login_page.open()
    login_page.login(new_customer["email"], "WrongPass123!")
    expect(login_page.invalid_login_error).to_be_visible()
    expect(page).to_have_url("/auth/login")


@pytest.mark.ui
@pytest.mark.p2
@pytest.mark.tc("TC-UI-LOGIN-005")
def test_empty_email_shows_error(page: Page):
    login_page = LoginPage(page)

    login_page.open()
    login_page.login("", settings.customer_working_password)
    expect(login_page.email_error).to_have_text("Email is required")


@pytest.mark.ui
@pytest.mark.p2
@pytest.mark.tc("TC-UI-LOGIN-006")
def test_empty_password_shows_error(page: Page):
    login_page = LoginPage(page)

    login_page.open()
    login_page.login(settings.customer_working_email, "")
    expect(login_page.password_error).to_have_text("Password is required")


@pytest.mark.ui
@pytest.mark.p2
@pytest.mark.tc("TC-UI-LOGIN-008")
def test_invalid_email_format_shows_error(page: Page):
    login_page = LoginPage(page)

    login_page.open()
    login_page.login("not-an-email", settings.customer_working_password)
    expect(login_page.email_error).to_have_text("Email format is invalid")


@pytest.mark.ui
@pytest.mark.p2
@pytest.mark.tc("TC-UI-LOGIN-009")
def test_empty_form_shows_both_errors(page: Page):
    login_page = LoginPage(page)

    login_page.open()
    login_page.login("", "")
    expect(login_page.email_error).to_have_text("Email is required")
    expect(login_page.password_error).to_have_text("Password is required")


@pytest.mark.ui
@pytest.mark.p2
@pytest.mark.tc("TC-UI-LOGIN-010")
def test_too_short_password_shows_error(page: Page):
    login_page = LoginPage(page)

    login_page.open()
    login_page.login("nobody.7f3a91@example.com", "ab")
    expect(login_page.password_error).to_have_text("Password length is invalid")


@pytest.mark.ui
@pytest.mark.p3
@pytest.mark.tc("TC-UI-LOGIN-011")
def test_too_long_password_shows_error(page: Page):
    login_page = LoginPage(page)

    login_page.open()
    login_page.login("nobody.7f3a91@example.com", "Aa1!" * 30)
    expect(login_page.password_error).to_have_text("Password length is invalid")


@pytest.mark.ui
@pytest.mark.p2
@pytest.mark.tc("TC-UI-LOGIN-012")
def test_customer_can_login_with_enter_key(page: Page):
    login_page = LoginPage(page)
    account_page = AccountPage(page)

    login_page.open()
    login_page.login_with_enter_key(
        settings.customer_working_email, settings.customer_working_password
    )
    expect(account_page.account_dropdown).to_be_visible()


@pytest.mark.ui
@pytest.mark.p3
@pytest.mark.tc("TC-UI-LOGIN-013")
def test_email_is_not_case_sensitive(page: Page):
    login_page = LoginPage(page)
    account_page = AccountPage(page)

    login_page.open()
    login_page.login(
        settings.customer_working_email.upper(), settings.customer_working_password
    )
    expect(account_page.account_dropdown).to_be_visible()


@pytest.mark.ui
@pytest.mark.p2
@pytest.mark.tc("TC-UI-LOGIN-014")
def test_password_is_case_sensitive(page: Page, new_customer):
    login_page = LoginPage(page)

    login_page.open()
    login_page.login(new_customer["email"], new_customer["password"].swapcase())
    expect(login_page.invalid_login_error).to_be_visible()


@pytest.mark.ui
@pytest.mark.p2
@pytest.mark.tc("TC-UI-LOGIN-015")
def test_customer_can_login_after_two_wrong_passwords(page: Page, new_customer):
    login_page = LoginPage(page)
    account_page = AccountPage(page)

    # The account locks at 3 wrong passwords, so 2 must not lock it
    for _ in range(2):
        login_page.open()
        login_page.login(new_customer["email"], "WrongPass123!")
        expect(login_page.invalid_login_error).to_be_visible()

    login_page.open()
    login_page.login(new_customer["email"], new_customer["password"])
    expect(account_page.account_dropdown).to_be_visible()


@pytest.mark.ui
@pytest.mark.p3
@pytest.mark.tc("TC-UI-LOGIN-016")
def test_password_can_be_shown_and_hidden(page: Page):
    login_page = LoginPage(page)

    login_page.open()
    login_page.password_input.fill("WrongPass123!")
    expect(login_page.password_input).to_have_attribute("type", "password")

    login_page.view_password_button.click()
    expect(login_page.password_input).to_have_attribute("type", "text")

    login_page.hide_password_button.click()
    expect(login_page.password_input).to_have_attribute("type", "password")


@pytest.mark.ui
@pytest.mark.p3
@pytest.mark.tc("TC-UI-LOGIN-017")
def test_register_link_opens_registration_page(page: Page):
    login_page = LoginPage(page)

    login_page.open()
    login_page.register_link.click()
    expect(page).to_have_url("/auth/register")


@pytest.mark.ui
@pytest.mark.p3
@pytest.mark.tc("TC-UI-LOGIN-018")
def test_forgot_password_link_opens_reset_page(page: Page):
    login_page = LoginPage(page)

    login_page.open()
    login_page.forgot_password_link.click()
    expect(page).to_have_url("/auth/forgot-password")


@pytest.mark.ui
@pytest.mark.p1
@pytest.mark.tc("TC-UI-LOGIN-019")
def test_account_page_needs_login(page: Page):
    login_page = LoginPage(page)

    page.goto("/account")
    expect(page).to_have_url("/auth/login")
    expect(login_page.login_button).to_be_visible()


@pytest.mark.ui
@pytest.mark.p2
@pytest.mark.tc("TC-UI-LOGIN-020")
def test_customer_stays_logged_in_after_refresh(page: Page):
    login_page = LoginPage(page)
    account_page = AccountPage(page)

    login_page.open()
    login_page.login(
        settings.customer_working_email, settings.customer_working_password
    )
    expect(account_page.account_dropdown).to_be_visible()

    page.reload()
    expect(page).to_have_url("/account")
    expect(account_page.account_dropdown).to_be_visible()
