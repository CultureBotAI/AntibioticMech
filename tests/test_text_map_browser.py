"""Keyboard and browser history on the rendered text map, without a web server."""

import os
from urllib.parse import unquote, urljoin, urlsplit

import pytest


@pytest.mark.parametrize("width", [390, 1280])
def test_text_map_keyboard_back(repo_root, width):
    playwright = pytest.importorskip("playwright.sync_api")
    site = repo_root / "pages"
    if not (site / "text-map/index.html").exists():
        pytest.skip("Text map disabled")

    def serve(route):
        url = urlsplit(route.request.url)
        path = (site / unquote(url.path).lstrip("/")).resolve()
        if url.hostname != "map.invalid" or not path.is_relative_to(site) or not path.is_file():
            return route.abort()
        route.fulfill(path=path)

    with (
        playwright.sync_playwright() as engine,
        engine.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE")) as browser,
    ):
        page = browser.new_page(viewport={"width": width, "height": 844})
        page.route("**/*", serve)
        page.goto("https://map.invalid/text-map/index.html")
        search = page.locator("#search")
        links = page.locator("#matches a")
        count = page.locator("#match-count")
        search.press_sequentially("mycin")
        # Currently 421 matches. Adding a compound must not break this test.
        total = count.inner_text().split(" of ")[1]
        assert count.inner_text() == f"1–6 of {total}"
        for _ in range(7):
            page.keyboard.press("Tab")
        assert page.locator("#next:focus").count()
        page.keyboard.press("Enter")
        assert count.inner_text() == f"7–12 of {total}"
        assert links.first.evaluate("a => a === document.activeElement")

        # Returning to the second link as well rules out always focusing the first.
        for index in (0, 1):
            if index:
                page.keyboard.press("Tab")
            link = links.nth(index)
            target = urljoin(page.url, link.get_attribute("href"))
            page.keyboard.press("Enter")
            page.wait_for_url(target)
            page.go_back()
            playwright.expect(link).to_be_focused()
            assert search.input_value() == "mycin"
            assert count.inner_text() == f"7–12 of {total}"
            assert urljoin(page.url, link.get_attribute("href")) == target

        page.locator("#prev").press("Space")
        assert links.first.evaluate("a => a === document.activeElement")
        assert count.inner_text() == f"1–6 of {total}"
        page.locator("#next").press("Enter")
        # Without a selected link the history entry still remembers the page.
        page.reload()
        assert count.inner_text() == f"7–12 of {total}"
        search.fill("mycin")
        assert count.inner_text() == f"7–12 of {total}"
        search.fill("cin")
        assert count.inner_text().startswith("1–6 of ")
