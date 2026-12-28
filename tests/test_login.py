"""Three isolated normal-user login checks for the public Sauce Demo site."""

import os
import re
import unittest

from playwright.sync_api import expect, sync_playwright

BASE_URL = "https://www.saucedemo.com/"
INVENTORY_URL = re.compile(r"^https://www\.saucedemo\.com/inventory\.html(?:[?#].*)?$")
DEMO_PASSWORD = "secret_sauce"  # Public sample password displayed on Sauce Demo.
LOCKED_MESSAGE = "Epic sadface: Sorry, this user has been locked out."
INVALID_MESSAGE = "Epic sadface: Username and password do not match any user in this service"


class LoginTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        cls.browser = cls.playwright.chromium.launch(
            headless=os.getenv("HEADED", "0") != "1"
        )
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        # Each case starts without cookies, saved login state, or cart state.
        self.context = self.browser.new_context()
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.page.set_default_timeout(15_000)
        self.page.goto(BASE_URL, wait_until="domcontentloaded", timeout=30_000)
        expect(self.page.get_by_placeholder("Username")).to_be_visible()
        expect(self.page.get_by_placeholder("Password")).to_be_visible()

    def login(self, username, password):
        self.page.get_by_placeholder("Username").fill(username)
        self.page.get_by_placeholder("Password").fill(password)
        self.page.get_by_role("button", name="Login", exact=True).click()

    def assert_refused(self, expected_message):
        expect(self.page.get_by_role("alert")).to_be_visible()
        expect(self.page.get_by_role("alert").get_by_text(
            expected_message, exact=True
        )).to_be_visible()
        expect(self.page).to_have_url(BASE_URL)
        expect(self.page.get_by_role("button", name="Login", exact=True)).to_be_visible()

    def test_standard_user_can_log_in(self):
        """LOGIN-01: valid credentials open the product inventory."""
        self.login("standard_user", DEMO_PASSWORD)
        expect(self.page).to_have_url(INVENTORY_URL)
        expect(self.page.get_by_text("Products", exact=True)).to_be_visible()
        expect(self.page.get_by_role("combobox", name="Sort products")).to_be_visible()
        expect(self.page.get_by_role("alert")).to_have_count(0)

    def test_locked_out_user_is_refused(self):
        """LOGIN-02: correct demo password cannot unlock a locked account."""
        self.login("locked_out_user", DEMO_PASSWORD)
        self.assert_refused(LOCKED_MESSAGE)

    def test_wrong_password_is_refused(self):
        """LOGIN-03: valid demo username with an incorrect password is refused."""
        self.login("standard_user", "incorrect_demo_password")
        self.assert_refused(INVALID_MESSAGE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
