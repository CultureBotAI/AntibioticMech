"""Check the AntibioticMech documentation-facets pilot, 2026-12-12.

Inputs are compound YAML, optional rendered pages and a local preview URL. Outputs
are documentation coverage counts and per-record agreement with published sections.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from functools import partial
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[2]
FIELDS = (
    ("synonyms", "Also called"),
    ("drug_xrefs", "Drug registries"),
    ("document_xrefs", "Patents and articles"),
)


def check_legacy_class(chrome, site):
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    from playwright.sync_api import expect

    # Direct template callers can still paginate and search their pre-facet rows (#1378).
    templates = ROOT / "src/antibioticmech/templates"
    env = Environment(loader=FileSystemLoader(templates), autoescape=select_autoescape(["html"]))
    rows = [[name, name.lower(), "example", "EXACT", "REVIEWED", "ChEBI"] for name in ("One", "Two")]
    first = {"label": "One", "slug": "one", "structural_class": "example", "grounding": "EXACT",
             "status": "REVIEWED", "sources": ["ChEBI"]}
    html = env.get_template("class.html").render(label="Examples", total=2, slug="example", root="../",
                                                  stats={}, records=[first], index_url="example.json")
    page = chrome.new_page()
    page.route("**/class/example.html", lambda route: route.fulfill(content_type="text/html", body=html))
    page.route("**/class/example.json", lambda route: route.fulfill(json=rows))
    page.goto(urljoin(site, "class/example.html"))
    expect(page.locator("#tbl tbody a")).to_have_text("One")
    page.locator("#q").fill("two")
    expect(page.locator("#tbl tbody a")).to_have_text("Two")
    expect(page.locator("#count")).to_contain_text("1 of 2 match")
    expect(page.locator(".vector-text, .mech-content-strip, [data-content-filter]")).to_have_count(0)
    page.get_by_role("button", name="Reset filters").click()
    expect(page.locator("#tbl tbody a")).to_have_text("One")
    page.close()


def check_partial_inline_class(chrome, site, states):
    from playwright.sync_api import expect

    counts = Counter(category for category, _ in states)
    category = min((name for name in counts if counts[name] >= 3), key=counts.get)
    page = chrome.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))

    def damage_inline_rows(route):
        response = route.fetch()
        replacements = iter(['', ' data-vector="invalid"', ' data-vector="?--"'])
        html, changed = re.subn(r' data-vector="[+?/-]+"', lambda _: next(replacements),
                                response.text(), count=3)
        assert changed == 3
        route.fulfill(response=response, body=html)

    page.route(f"**/class/{category}.html", damage_inline_rows)
    pending = []
    page.route(f"**/class/{category}.json", lambda route: pending.append(route), times=1)
    page.goto(urljoin(site, f"class/{category}.html"))
    rows = page.locator("#tbl tbody tr")
    expect(rows).to_have_count(counts[category])
    for i in (0, 1):
        expect(rows.nth(i)).to_contain_text("Content assessment unavailable")
        expect(rows.nth(i).locator('[data-state]')).to_have_count(0)
    expect(rows.nth(2).locator('[data-state="unassessed"]')).to_have_count(1)
    name = rows.first.locator('a').inner_text()
    page.locator("#q").fill(name)
    expect(rows.get_by_role('link', name=name, exact=True)).to_be_visible()
    expect(page.locator('#count')).to_contain_text('match')
    page.get_by_role('button', name='Reset filters').click()
    expect(page.locator('#count')).to_be_empty()
    controls = page.get_by_role('group', name='Record content')
    aliases = controls.get_by_label('Alternative names')
    aliases.select_option('present')
    expect(page.locator('#count')).to_have_text('Loading class index…')
    page.get_by_role('button', name='Reset filters').click()
    expect(rows).to_have_count(counts[category])
    expect(page.locator('#count')).to_be_empty()
    aliases.select_option('present')
    expect(page.locator('#count')).to_have_text('Loading class index…')
    assert len(pending) == 1
    pending.pop().fulfill(status=503)
    expect(page.get_by_role('button', name='Retry')).to_be_visible()
    expect(rows).to_have_count(0)
    page.get_by_role('button', name='Retry').click()
    expected = sum(v[0] == '+' for (c, _), v in states.items() if c == category)
    expect(page.locator('#count')).to_contain_text(f'{expected} of {counts[category]} match')
    expect(rows).to_have_count(expected)
    assert not errors, errors
    page.close()


def check_browser(site, states, screenshot_dir):
    from playwright.sync_api import expect, sync_playwright

    mixed = {key for key, v in states.items() if v[0] == "+" and v[1] == "-"}
    category = Counter(c for c, _ in mixed).most_common(1)[0][0]
    subset = {item for item in mixed if item[0] == category}
    assert len(mixed) > 500 and len(subset) > 500
    constraints = "?content-aliases=present&content-registry=missing"

    def keys(rows):
        paths = rows.locator("td:first-child a").evaluate_all("links => links.map(a => a.pathname)")
        return [(unquote(p.split("/")[-2]), unquote(Path(p).stem)) for p in paths]

    with sync_playwright() as pw:
        chrome = pw.chromium.launch(channel="chrome")
        check_legacy_class(chrome, site)
        check_partial_inline_class(chrome, site, states)
        for width in (1280, 390, 320):
            page = chrome.new_page(viewport={"width": width, "height": 844})
            errors = []
            page.on("pageerror", lambda err, errors=errors: errors.append(str(err)))
            page.goto(site)
            form = page.get_by_role("group", name="Record content")
            form.get_by_label("Alternative names").select_option("present")
            form.get_by_label("Drug registry identifiers").select_option("missing")
            rows = page.locator("#browse-tbl tbody tr")
            expect(page.locator("#browse-count")).to_contain_text(
                f"{len(mixed)} of {len(states)} compounds match"
            )
            expect(rows).to_have_count(500)
            for i, key in enumerate(keys(rows)[:5]):
                cells = rows.nth(i).locator("[data-feature]")
                assert (
                    cells.evaluate_all("a=>a.map(c=>c.dataset.state==='present'?'+':'-').join('')")
                    == states[key]
                )
            if screenshot_dir:
                screenshot_dir.mkdir(parents=True, exist_ok=True)
                rows.first.scroll_into_view_if_needed()
                page.screenshot(path=screenshot_dir / f"antibiotic-cards-{width}.png")
            more = page.get_by_role("button", name="Show more matching records")
            while more.is_visible():
                more.click()
            assert set(keys(rows)) == mixed
            if width == 1280:
                page.locator("#q").fill("a")
                expect(rows).to_have_count(500)
                expect(page.locator("#browse-count")).to_contain_text("first 500 shown")
                more.click()
                expect(rows).to_have_count(1000)
                page.locator("#q").fill("")
                expect(rows).to_have_count(500)
            page.select_option("#facet-sort", "name-desc")
            expect(rows).to_have_count(500)
            assert rows.locator("td:first-child a").evaluate_all(
                "rows => rows.every((a,i) => !i || rows[i-1].textContent.localeCompare(a.textContent) >= 0)"
            )
            key = keys(rows)[0]
            page.locator("#q").fill(key[1])
            link = rows.locator(f'td:first-child a[href="{key[0]}/{key[1]}.html"]')
            browse_url = page.url
            link.click()
            detail_path = f'/{key[0]}/{key[1]}.html'
            page.wait_for_url(lambda url, wanted=detail_path: unquote(urlsplit(url).path).endswith(wanted),
                              timeout=6000)
            expect(page.locator('main h1')).to_be_visible()
            assert (key[0], key[1]) == (page.url.split('/')[-2], unquote(Path(page.url).stem)), page.url
            page.go_back()
            assert page.url == browse_url, (page.url, browse_url)
            expect(form.get_by_label("Drug registry identifiers")).to_have_value("missing")
            page.reload()
            expect(page.locator("#q")).to_have_value(key[1])
            expect(link).to_be_visible()
            page.goto(site + "?content-documents=unassessed")
            expect(rows).to_have_count(0)
            expect(page.locator("#browse-count")).to_contain_text(f"0 of {len(states)} compounds match")
            expect(form.get_by_label("Patent or article references")).to_have_value("unassessed")
            page.get_by_role("button", name="Reset filters").press("Enter")
            expect(page.locator("#browse-results")).to_be_hidden()
            assert "content-" not in page.url
            page.goto(urljoin(site, f"class/{category}-2.html") + constraints)
            scoped = page.locator("#tbl tbody tr")
            expect(page.locator("#count")).to_contain_text(f"{len(subset)} of ")
            while more.is_visible():
                more.click()
            assert set(keys(scoped)) == subset
            if width == 1280:
                page.locator("#q").fill("no-matching-entry-in-the-catalogue")
                page.locator('[name="content-aliases"]').select_option("")
                page.locator('[name="content-registry"]').select_option("")
                expect(page.locator("#count")).to_contain_text("0 of ")
                expect(page.locator("#class-unfiltered-count")).to_be_hidden()
                expect(page.locator(".pager:visible")).to_have_count(0)
                page.get_by_role("button", name="Reset filters").click()
                expect(page.locator("#class-unfiltered-count")).to_be_visible()
            assert not errors, errors
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            print(width, len(mixed), "global mixed matches;", len(subset), "class matches")
            page.close()
        failed = chrome.new_page()
        failed.route("**/browse-index.json", lambda r: r.fulfill(json=[]), times=1)
        failed.goto(site + constraints)
        expect(failed.get_by_role("button", name="Retry")).to_be_visible()
        expect(failed.locator("#browse-results")).to_be_hidden()
        failed.get_by_role("button", name="Retry").click()
        expect(failed.locator("#browse-count")).to_contain_text(f"{len(mixed)} of ")
        failed.route("**/record-facets.js", lambda r: r.abort())
        failed.reload()
        expect(failed.locator("#content-unavailable")).to_be_visible()
        expect(failed.locator("#browse-results")).to_be_hidden()
        failed.get_by_role("button", name="Reset filters").click()
        expect(failed.locator('#browse-count')).to_be_empty()
        assert "content-" not in failed.url
        # An index that declares a content profile must reject rows without their vectors.
        failed.unroute("**/record-facets.js")
        def drop_vectors(route):
            rows = route.fetch().json()
            route.fulfill(json=[row[:7] for row in rows])
        failed.route(f"**/class/{category}.json", drop_vectors)
        failed.goto(urljoin(site, f"class/{category}-2.html") + constraints)
        expect(failed.get_by_role("button", name="Retry")).to_be_visible()
        expect(failed.locator("#tbl tbody tr")).to_have_count(0)
        failed.goto(urljoin(site, f"class/{category}-2.html?q=catalogue-test"))
        expect(failed.get_by_role("button", name="Retry")).to_be_visible()
        expect(failed.locator("#class-unfiltered-count")).to_be_hidden()
        expect(failed.locator(".pager:visible")).to_have_count(0)
        for address, status, listing in (
            (site, "#browse-count", "#browse-tbl tbody tr"),
            (urljoin(site, f"class/{category}.html"), "#count", "#tbl tbody tr"),
        ):
            for fault in ("invalid JSON", "unsupported version", "missing control", "unknown bookmark"):
                damaged = chrome.new_page()
                errors = []
                damaged.on("pageerror", errors.append)
                if fault != "unknown bookmark":
                    def change_document(fault, route):
                        response = route.fetch()
                        html = response.text()
                        if fault == "missing control":
                            html, changes = re.subn(r'<label><span>Alternative names</span>.*?</label>',
                                                    '', html, count=1, flags=re.S)
                        else:
                            payload = '{' if fault == "invalid JSON" else '{"version":99,"features":[]}'
                            pattern = r'(<script id="record-content-profile"[^>]*>).*?(</script>)'
                            html, changes = re.subn(pattern, lambda m: m[1] + payload + m[2],
                                                    html, count=1, flags=re.S)
                        assert changes == 1
                        route.fulfill(response=response, body=html)
                    damaged.route(address + "*", partial(change_document, fault))
                clean = address + "?ref=reader&content-layout=table"
                state = "future" if fault == "unknown bookmark" else "present"
                signed = clean + "&content-aliases=" + state
                damaged.goto(signed)
                expect(damaged.locator(status)).to_contain_text("Content-filtered results unavailable")
                expect(damaged.locator(listing + ":visible")).to_have_count(0)
                expect(damaged).to_have_url(signed)
                damaged.get_by_role("button", name="Reset filters").click()
                expect(damaged).to_have_url(clean)
                expect(damaged.locator(status)).to_be_empty()
                damaged.locator("#q").fill("no-documentary-matches-for-this-query")
                expect(damaged.locator(status)).to_contain_text("0 of ")
                assert not errors, errors
                damaged.close()
        offline = chrome.new_page(java_script_enabled=False)
        offline.goto(urljoin(site, f"class/{category}.html"))
        expect(offline.locator("tr[data-vector] .vector-text").first).to_be_visible()
        chrome.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=Path)
    parser.add_argument("--site", help="Preview browse.html URL for Chrome checks")
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    states = {}
    for path in sorted((ROOT / "data/antibiotics").rglob("*.yaml")):
        doc = yaml.load(path.read_bytes(), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
        key = (path.parent.name, path.stem)
        assert key not in states
        states[key] = "".join("+" if doc.get(field) else "-" for field, _ in FIELDS)
    for i, (field, _title) in enumerate(FIELDS):
        print(field, dict(Counter(v[i] for v in states.values())))
    print("Records", len(states))
    if args.pages:
        global_rows = json.loads((args.pages / "browse-index.json").read_bytes())
        assert {(r[2], r[1]): r[10] for r in global_rows} == states
        scoped = {}
        for path in (args.pages / "class").glob("*.json"):
            for row in json.loads(path.read_bytes()):
                scoped[(path.stem, row[1])] = row[7]
        assert scoped == states
        for (category, slug), vector in states.items():
            detail = (args.pages / category / (slug + ".html")).read_text()
            assert "".join("+" if f"<h2>{title}</h2>" in detail else "-" for _, title in FIELDS) == vector
        print(f"All {len(states):,} records agree across source, both browse indexes, and detail HTML.")
        if args.site:
            check_browser(args.site, states, args.screenshots)


if __name__ == "__main__":
    main()
