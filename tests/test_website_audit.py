"""Regressions for published-site issue reports #1051–#1065."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import render_pages as site  # noqa: E402


def environment():
    return Environment(loader=FileSystemLoader(site.TEMPLATES_DIR),
                       autoescape=select_autoescape(["html"]))


def test_classification_uses_snapshot_labels_and_an_explicit_unknown_fallback():
    role = site.resolve_curie("CHEBI:33282", {}, "../")
    parent = site.resolve_curie("ARO:0000016", {}, "../")
    unknown = site.resolve_curie("CHEBI:999999999", {}, "../")
    macro = environment().get_template("macros.html").module.labeled_term
    assert role["label"] == "antibacterial agent"
    assert parent["label"] == "aminoglycoside antibiotic"
    for term in (role, parent, unknown):
        html = str(macro(term))
        assert html.count(f'>{term["id"]}<') == 1
    assert "Label unavailable" in str(macro(unknown))


def test_supported_sources_link_and_unsafe_or_unresolved_values_stay_text():
    link = environment().get_template("macros.html").module.reference_link
    cases = [
        ("PMID:123", "", "https://pubmed.ncbi.nlm.nih.gov/123"),
        ("doi:10.1000/example", "", "https://doi.org/10.1000/example"),
        ("NCBITaxon:562", "", "wwwtax.cgi?id=562"),
        ("BGC0000115", "MIBiG", "/go/BGC0000115"),
        ("GO:0008150", "", "/GO:0008150"),
        ("SAMN123", "BioSample", "/biosample/SAMN123"),
    ]
    for value, namespace, destination in cases:
        assert destination in str(link(value, namespace))
    assert "<a " not in str(link("javascript:alert(1)"))
    assert "<a " not in str(link("unknown:123"))
    assert "&lt;script&gt;" in str(link("<script>"))


def test_activity_inline_evidence_and_taxa_are_navigable():
    table = environment().get_template("activity_table.html").module.activity_table
    html = str(table([{"taxon_label": "Escherichia coli", "taxon_id": "NCBITaxon:562",
                       "evidence": [{"reference": "PMID:123", "snippet": "<raw>"}]}]))
    assert 'wwwtax.cgi?id=562' in html
    assert 'href="https://pubmed.ncbi.nlm.nih.gov/123"' in html
    assert "&lt;raw&gt;" in html


def test_dynamic_evidence_and_membership_resolvers_are_safe():
    script = site.TEMPLATES_DIR / "activity_browser.js"
    program = f"""
      const {{referenceURL}} = require({json.dumps(str(script))});
      const assert = require('node:assert/strict');
      assert.equal(referenceURL('SRR123', 'run_accession'), 'https://www.ncbi.nlm.nih.gov/sra/?term=SRR123');
      assert.equal(referenceURL('PRJEB123', 'bioproject_accession'), 'https://www.ncbi.nlm.nih.gov/bioproject/PRJEB123');
      assert.equal(referenceURL('SAMN123', 'biosample_accession'), 'https://www.ncbi.nlm.nih.gov/biosample/SAMN123');
      assert.equal(referenceURL('PMID:123', 'reference'), 'https://pubmed.ncbi.nlm.nih.gov/123');
      assert.equal(referenceURL('javascript:alert(1)', 'reference'), null);
      assert.equal(referenceURL('<script>', 'snippet'), null);
    """
    subprocess.run(["node", "-e", program], check=True)


def test_landing_and_shared_frame_skip_navigation():
    env = environment()
    for name in ("index.html", "catalogue-tree.html", "not_found.html"):
        html = env.get_template(name).render(
            stats={"total": 1}, classes=[], groundings=[], mechanism=[], root=""
        )
        link = 'href="#main-content">Skip to main content</a>'
        assert html.count(link) == 1 and html.index(link) < html.index("<nav")
        assert html.count('<main id="main-content" tabindex="-1">') == 1


def test_not_found_uses_absolute_site_navigation_for_unknown_nested_routes():
    html = environment().get_template("not_found.html").render(root=site.SITE_BASE, stats={})
    assert f'href="{site.SITE_BASE}index.html"' in html
    assert f'href="{site.SITE_BASE}browse.html"' in html


def test_map_has_one_main_landmark_and_reachable_search_pagination():
    html = environment().get_template("chemical_map.html").render(
        root="", stats={"total": 25}, quality={"trustworthiness_at_10": .9,
        "neighbor_overlap_at_10": .8}, model_version="fixture")
    assert html.count("<main") == 1
    assert 'id="map-show-more"' in html
    assert 'id="map-search-count"' in html


def test_landing_explains_workflow_status_without_asserting_human_review():
    html = environment().get_template("index.html").render(
        stats={"total": 10, "seeded": 8, "reviewed": 2, "seeded_pct": 80},
        classes=[], groundings=[], mechanism=[], root="")
    assert "have had no human review" not in html
    assert "do not establish human review" in html
    assert "agent-assisted" in html
    assert "by antimicrobial class" in html


def test_plain_catalogue_search_can_expand_and_reset_in_sort_order():
    controls = environment().get_template("content_controls.js").render()
    before = """
      const assert = require('node:assert/strict');
      const form = new EventTarget(), button = new EventTarget();
      const document = {querySelectorAll: () => [],
        getElementById: id => id === 'content-more' ? button : null};
      const location = {search: '?q=example'};
    """
    after = """
      const hits = Array.from({length:553}, (_, i) => 553 - i);
      let displayed;
      function apply() { displayed = contentPage(hits); }
      apply();
      assert.deepEqual(displayed, hits.slice(0, 500));
      assert.equal(button.hidden, false);
      button.dispatchEvent(new Event('click'));
      assert.deepEqual(displayed, hits);
      assert.equal(button.hidden, true);
      selected.set('aliases', 'present');
      form.dispatchEvent(new Event('change'));
      apply();
      assert.equal(button.hidden, false);
      assert.equal(displayed.length, 500);
      button.dispatchEvent(new Event('click'));
      form.dispatchEvent(new Event('reset'));
      apply();
      assert.equal(selected.size, 0);
      assert.deepEqual(displayed, hits.slice(0, 500));
      assert.equal(button.hidden, false);
      assert.equal(contentPage(hits.slice(0, 500)).length, 500);
      assert.equal(button.hidden, true);
    """
    subprocess.run(["node", "-e", before + controls + after], check=True)


def test_sequence_map_preserves_failed_load_and_distinguishes_empty_results():
    page = environment().get_template("sequence_map.html").render(root="", stats={}, seq_map={})
    script = page.split('id="seq-search-count"', 1)[1].split("<script>", 1)[1].split("</script>", 1)[0]
    subprocess.run(["node", str(Path(__file__).with_name("map_browser.test.cjs")), "sequence"],
                   input=script, text=True, check=True)


def _render_sample_site(output, monkeypatch):
    # Reuse the retained map for a small site without changing corpus inputs.
    retained = json.loads(site.CHEMICAL_MAP_ARTIFACT.read_bytes())
    monkeypatch.setattr(site, "load_chemical_map", lambda ids: retained)
    records = [
        (site.CORPUS_DIR / folder / f"{folder}.yaml",
         {"identifier": f"TEST:{folder}", "label": folder, "antimicrobial_class": name})
        for name, folder in site.CLASS_DIRS.items() if (site.CORPUS_DIR / folder).is_dir()
    ]
    site.build(output, records=records)
    return [path.parent.name for path, _ in records]


def test_copied_assets_survive_repeated_rendering_while_stale_pages_are_pruned(tmp_path, monkeypatch):
    assets = {**getattr(site, "TEMPLATE_ASSETS", {}), "extra.css": "style.css"}
    monkeypatch.setattr(site, "TEMPLATE_ASSETS", assets, raising=False)
    _render_sample_site(tmp_path, monkeypatch)
    stale = tmp_path / "stale.html"
    stale.write_text("stale")
    _render_sample_site(tmp_path, monkeypatch)
    assert not stale.exists()
    for name, source in assets.items():
        assert (tmp_path / name).read_bytes() == (site.TEMPLATES_DIR / source).read_bytes()
    for name in ("record-facets.css", "record-facets.js"):
        assert (tmp_path / name).read_bytes() == (site.CONTENT_DIR / name).read_bytes()
    assert (tmp_path / "data/chemical-structure-map.json").is_file()


def test_taxon_handoff_uses_identifiers_or_a_single_encoded_label():
    from urllib.parse import parse_qs, urlsplit

    template = environment().get_template("record.html")
    published = {"NCBITaxon:562"}
    label = "Example & partner"
    for producer, route, query in [
        ({"taxon_id": "NCBITaxon:562", "taxon_label": label}, "taxon", {"id": ["NCBITaxon:562"]}),
        ({"taxon_id": "NCBITaxon:562"}, "taxon", {"id": ["NCBITaxon:562"]}),
        ({"taxon_id": "NCBITaxon:5053", "taxon_label": label}, "browse", {"q": [label]}),
        ({"taxon_label": label}, "browse", {"q": [label]}),
    ]:
        page = template.render(
            r={"label": "Test", "producer_organisms": [producer]}, stats={}, published_taxon_ids=published
        )
        base = "https://culturebotai.github.io/TaxonMech/pages/"
        assert page.count(base) == 1
        link = urlsplit(base + page.split(base)[1].split('"')[0])
        assert link.path == f"/TaxonMech/pages/{route}.html"
        assert parse_qs(link.query) == query
    id_only = template.render(
        r={"label": "Test", "producer_organisms": [{"taxon_id": "NCBITaxon:5053"}]},
        stats={},
        published_taxon_ids=published,
    )
    assert "/TaxonMech/pages/" not in id_only
    assert "wwwtax.cgi?id=5053" in id_only
    empty = template.render(r={"label": "Test"}, stats={})
    assert "/TaxonMech/pages/" not in empty


def test_renderer_checks_the_published_taxon_list_before_linking(tmp_path, monkeypatch):
    published_list = tmp_path / "published.txt"
    published_list.write_text("# Test snapshot\nNCBITaxon:405948\n")
    monkeypatch.setattr(site, "TAXONMECH_IDS_PATH", published_list)
    retained = json.loads(site.CHEMICAL_MAP_ARTIFACT.read_bytes())
    monkeypatch.setattr(site, "load_chemical_map", lambda ids: retained)
    records = []
    for number in ("405948", "5053"):
        path = site.CORPUS_DIR / "antibacterial" / f"{number}.yaml"
        record = {
            "identifier": f"TEST:{number}",
            "label": f"Example {number}",
            "antimicrobial_class": "ANTIBACTERIAL",
            "producer_organisms": [{"taxon_id": f"NCBITaxon:{number}", "taxon_label": "A & B"}],
        }
        records.append((path, record))
    site.build(tmp_path / "site", records=records)
    published = (tmp_path / "site/antibacterial/405948.html").read_text()
    missing = (tmp_path / "site/antibacterial/5053.html").read_text()
    assert "/TaxonMech/pages/taxon.html?id=NCBITaxon%3A405948" in published
    assert "/TaxonMech/pages/browse.html?q=A%20%26%20B" in missing
    assert ">Search TaxonMech</a>" in missing
    assert "/TaxonMech/pages/taxon.html" not in missing
    assert "wwwtax.cgi?id=5053" in missing


def test_taxon_refresh_intersects_first_producers_with_exact_detail_routes():
    from refresh_taxonmech_links import producer_ids, published_ids

    records = [
        (Path("a.yaml"), {"producer_organisms": [{"taxon_id": "NCBITaxon:1"}, {"taxon_id": "NCBITaxon:2"}]}),
        (Path("b.yaml"), {"producer_organisms": [{"taxon_id": "NCBITaxon:3"}]}),
        (Path("c.yaml"), {"producer_organisms": [{"taxon_label": "Label only"}]}),
    ]
    rows = [
        {"identifier": "NCBITaxon:1", "page": "taxon.html?id=NCBITaxon:1"},
        {"identifier": "NCBITaxon:2", "page": "taxon.html?id=NCBITaxon:2"},
        {"identifier": "NCBITaxon:3", "page": "taxon.html?id=NCBITaxon:1"},
    ]
    assert producer_ids(records) == {"NCBITaxon:1", "NCBITaxon:3"}
    assert published_ids(rows, producer_ids(records)) == {"NCBITaxon:1"}


def test_published_sibling_links_use_verified_routes():
    from html.parser import HTMLParser
    from urllib.parse import unquote, urlsplit

    published = set(site.TAXONMECH_IDS_PATH.read_text().splitlines())
    routes = re.compile(
        r"(?:CultureMech|MediaIngredientMech|CommunityMech|TraitMech|proteintraitsmech|"
        r"CellStructureMech|HabitatMech|NaturalProductMech|TaxonMech)/"
        r"|MediaIngredientMech/browser\.html\?q=[^&#\s]+"
        r"|(?:NaturalProductMech|TaxonMech)/pages/browse\.html\?q=[^&#\s]+"
        r"|PathwayMech/pages/records/[\w.-]+\.html"
        r"|TaxonMech/pages/taxon\.html\?id=(NCBITaxon%3A\d+)"
    )
    seen = set()

    class Links(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag != "a":
                return
            href = dict(attrs).get("href") or ""
            url = urlsplit(href)
            if url.hostname not in (None, "culturebotai.github.io"):
                return
            if not url.path.startswith("/"):
                return
            project = url.path.lstrip("/").partition("/")[0]
            if not project.lower().endswith("mech") or project == "AntibioticMech":
                return
            match = routes.fullmatch(href.removeprefix("https://culturebotai.github.io/"))
            assert match, (path, href)
            if match[1]:
                assert unquote(match[1]) in published, (path, href)
            seen.add(url.path)

    for path in site.PAGES_DIR.rglob("*.html"):
        parser = Links()
        parser.feed(path.read_text(encoding="utf-8"))
        parser.close()
    assert "/TaxonMech/pages/taxon.html" in seen
    assert "/MediaIngredientMech/browser.html" in seen


def test_ingredient_exploration_preserves_a_name_as_one_query_value():
    from urllib.parse import parse_qs, urlsplit

    label = "Alpha & beta"
    page = environment().get_template("record.html").render(r={"label": label}, stats={})
    section = page.split("Explore across X-Mech:", 1)[1].split("</p>", 1)[0]
    link = urlsplit(section.split('href="')[1].split('"')[0])
    assert link.netloc == "culturebotai.github.io"
    assert link.path == "/MediaIngredientMech/browser.html"
    assert parse_qs(link.query) == {"q": [label]}
    assert ">Search MediaIngredientMech</a> (Alpha &amp; beta)" in section
    assert ">Search NaturalProductMech</a>" in section


def test_record_reference_locations_link_known_ids_and_escape_unknowns():
    record = {
        "label": "Example", "definition": "Definition", "definition_source": "PMID:123",
        "molecular_targets": [{
            "target_label": "Target", "taxon_label": "Example species",
            "taxon_id": "NCBITaxon:562",
            "measurements": [{"reference": "DOI:10.1000/example"}],
            "protein_examples": [{"uniprot_id": "UniProtKB:P12345", "taxon_id": "NCBITaxon:987"}],
            "evidence": [{"reference": "PDB:1XYZ"}, {"reference": "UniProtKB:Q12345"},
                         {"reference": "unknown:<raw>"}],
        }],
    }
    page = environment().get_template("record.html").render(r=record, root="../", stats={})
    for value, url in [
        ("PMID:123", "https://pubmed.ncbi.nlm.nih.gov/123"),
        ("DOI:10.1000/example", "https://doi.org/10.1000/example"),
        ("NCBITaxon:562", "https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id=562"),
        ("NCBITaxon:987", "https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id=987"),
        ("UniProtKB:P12345", "https://www.uniprot.org/uniprotkb/P12345"),
        ("UniProtKB:Q12345", "https://www.uniprot.org/uniprotkb/Q12345"),
        ("PDB:1XYZ", "https://www.rcsb.org/structure/1XYZ"),
    ]:
        assert f'<a href="{url}">{value}</a>' in page
    assert "unknown:&lt;raw&gt;</span>" in page and "<raw>" not in page


def test_landing_class_buttons_and_table_have_identical_destinations(tmp_path, monkeypatch):
    folders = _render_sample_site(tmp_path, monkeypatch)
    page = (tmp_path / "index.html").read_text()
    buttons = re.findall(r'class="btn" href="(class/[^"]+\.html)"', page)
    table = re.findall(r'<a href="(class/[^"]+\.html)"', page)
    assert len(folders) > 4
    assert buttons == table
    assert sorted(table) == sorted(f"class/{folder}.html" for folder in folders)


def test_family_footer_is_shared_and_preserves_the_license(tmp_path, monkeypatch):
    folders = _render_sample_site(tmp_path, monkeypatch)
    pages = [tmp_path / "index.html", tmp_path / folders[0] / f"{folders[0]}.html"]
    navigation = []
    for path in pages:
        footer = path.read_text().split('<footer class="site">')[1].split("</footer>")[0]
        assert 'LICENSE-DATA">CC BY 4.0</a>' in footer
        assert 'LICENSE-CODE">BSD-3-Clause</a>' in footer
        for name in ["CultureMech", "MediaIngredientMech", "CommunityMech", "TraitMech",
                     "proteintraitsmech", "CellStructureMech", "HabitatMech",
                     "NaturalProductMech", "TaxonMech", "mechs"]:
            assert footer.count(f'href="https://culturebotai.github.io/{name}/"') == 1
        navigation.append(footer.split('<p class="fam">', 1)[1])
    assert navigation[0] == navigation[1]


def test_all_class_descriptions_reach_browse_and_class_pages(tmp_path, monkeypatch):
    folders = _render_sample_site(tmp_path, monkeypatch)
    assert "antiviral" in folders
    browse = (tmp_path / "browse.html").read_text()
    for folder in folders:
        description = site.CLASS_BLURB.get(folder, "").strip()
        assert description, folder
        row = browse.split(f'href="class/{folder}.html"', 1)[1].split("</tr>", 1)[0]
        assert description in row
        page = (tmp_path / "class" / f"{folder}.html").read_text()
        assert description in page.split('class="lede">', 1)[1].split("</p>", 1)[0]
