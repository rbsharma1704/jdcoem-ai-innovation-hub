"""Brittle Playwright starter script to upgrade into clean Page Object & smart waits (SWE-QA-501)."""
import time
from playwright.sync_api import Page, expect


def test_storefront_brittle_flow(page: Page):
    page.goto("http://127.0.0.1:8001/static/samples/practice_storefront.html")
    # Bad practice: fixed sleep + brittle positional CSS selector! Refactor with get_by_role.
    time.sleep(1)
    page.locator("div:nth-child(2) > button").click()
    assert page.locator("#cartCount").inner_text() == "1"
