from playwright.sync_api import Page


class AccountPage:
    """Page object model for the account page."""

    def __init__(self, page: Page):
        self.page = page
        self.myaccount_menu_text = page.locator('[data-test="nav-my-account"]')

        self.account_dropdown = page.locator('[data-test="nav-menu"]')
        self.page_title = page.locator('[data-test="page-title"]')
        self.sign_out_button = page.locator('[data-test="nav-sign-out"]')
        self.myaccount = page.locator('[data-test="nav-my-account"]')

        self.myfavorites = page.locator('[data-test="nav-my-favorites"]')

        self.myprofile = page.locator('[data-test="nav-my-profile"]')

        self.first_name_input = page.locator('[data-test="first-name"]')
        self.last_name_input = page.locator('[data-test="last-name"]')
        self.page.locator('[data-test="email"]')
        self.phone_number_input = page.locator('[data-test="phone"]')
        self.street_address_input = page.locator('[data-test="street"]')

        self.city_input = page.locator('[data-test="city"]')

        self.country_dropdown = page.locator('[data-test="country"]')
        self.update_profile_button = page.locator('[data-test="update-profile-submit"]')
        self.current_password_input = page.locator('[data-test="current-password"]')

    def sign_out(self) -> None:
        self.account_dropdown.click()
        self.sign_out_button.click()
