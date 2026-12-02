"""Actions shared by the browser scenarios."""

from playwright.sync_api import Page, expect
from pytest_bdd import parsers, when

from .utils import fill_testid

LANGUAGES = {
    "en": "Language: EN",
    "es": "Lengua: ES",
    "fr": "Langue: FR",
}


@when(parsers.cfparse('I enter "{value}" in {testid}'))
def enter_value(value: str, testid: str, page: Page):
    fill_testid(page, testid, value)


@when(parsers.cfparse("I choose to {testid}"))
def choose(testid: str, page: Page):
    page.get_by_test_id(testid).click()


@when(parsers.cfparse('I open the "{name}" tab'))
def open_tab(name: str, page: Page):
    page.get_by_role("tab", name=name).click()


@when(parsers.cfparse('I open the "{field}" calendar'))
def open_calendar(field: str, page: Page):
    # The screenshot step resizes the viewport. Doing it first keeps the
    # popper from sliding between the click and the capture.
    page.set_viewport_size({"width": 1280, "height": 720})
    editor = page.get_by_test_id(f"filter {field}").locator(".date-range .trigger")
    editor.scroll_into_view_if_needed()
    editor.click()
    panel = page.locator(".date-range .panel").first
    expect(panel).to_be_visible()
    # The panel can shift once after opening. A still box is the one the
    # screenshot will see.
    page.wait_for_timeout(500)
    page.wait_for_function(
        """() => {
            const node = document.querySelector('.date-range .panel');
            if (!node) return false;
            const box = node.getBoundingClientRect();
            if (box.width < 100 || box.height < 100) return false;
            const current = [
                box.x, box.y, box.width, box.height, window.scrollY,
            ].join(',');
            const settled = window.__calendarBox === current;
            window.__calendarBox = current;
            return settled;
        }"""
    )


@when(parsers.cfparse('I choose the language "{code}"'))
def choose_language(code: str, page: Page):
    page.get_by_test_id("language").click()
    page.get_by_text(LANGUAGES[code], exact=True).click()


@when(parsers.cfparse('I search for "{value}"'))
def search_for(value: str, page: Page):
    fill_testid(page, "search Name", value)


@when(parsers.cfparse('I toggle "{testid}"'))
def toggle(testid: str, page: Page):
    with page.expect_response(
        lambda response: response.request.method == "PATCH" and response.ok
    ):
        page.get_by_test_id(testid).click()
