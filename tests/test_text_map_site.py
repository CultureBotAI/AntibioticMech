"""Publication joins the frozen projection to current antibiotic IDs without inference."""

import json
from pathlib import Path
from urllib.parse import unquote

import pytest
from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("enabled", [True, False])
def test_landing_card_and_navigation_follow_publication(enabled):
    env = Environment(loader=FileSystemLoader(ROOT / "src/antibioticmech/templates"))
    context = dict(stats={"total": 100, "extracted_at": "fixture"}, classes=[], text_map_enabled=enabled)
    landing = env.get_template("index.html").render(root="", **context)
    navigation = env.get_template("base.html").render(root="../", **context)
    assert ('href="text-map/"' in landing) == enabled
    assert ('class="btn" href="text-map/"' in landing) == enabled
    assert ('href="../text-map/"' in navigation) == enabled
    for page in (landing, navigation):
        assert 'chemical-map.html"' in page and 'map.html">Historical description map' in page


def sample(i):
    return dict(
        identifier=f"A:{i}", label=f"record {i}", page=f"a/{i}.html", category="TEST", text_sha256=str(i)
    )


def test_current_labels_links_and_exact_coverage_boundary():
    from antibioticmech.text_map_site import reconcile

    saved = [dict(sample(i), x=i, y=-i) for i in range(20)]
    current = [sample(i) for i in range(1, 21)]
    current[0].update(label="new label", page="new/route.html", text_sha256="changed")
    rendered = reconcile(saved, current)
    assert rendered["changed"] == 1 and rendered["removed"] == 1
    assert rendered["added"] == [current[-1]]
    assert rendered["points"] == [dict(row, x=i, y=-i) for i, row in enumerate(current[:-1], 1)]
    with pytest.raises(ValueError, match="coverage"):
        reconcile(saved, current[1:])


def test_saved_map_checks_and_disabled_mode(tmp_path):
    from antibioticmech.text_map_site import load_snapshot

    (tmp_path / "conf").mkdir()
    switch = tmp_path / "conf/text_map.yaml"
    switch.write_text("enabled: false\n")
    assert load_snapshot(tmp_path) is None
    switch.write_text("enabled: true\n")
    with pytest.raises(FileNotFoundError):
        load_snapshot(tmp_path)


def test_published_snapshot_and_all_live_routes():
    from antibioticmech.text_map_inputs import iter_inputs
    from antibioticmech.text_map_site import load_snapshot, reconcile

    snapshot = load_snapshot(ROOT)
    if snapshot is None:
        assert 'href="text-map/"' not in (ROOT / "pages/index.html").read_text()
        return
    saved, date = snapshot
    page = (ROOT / "pages/text-map/index.html").read_text()
    assert date in page and "overflow-wrap" in page and "pageshow" in page
    assert page.count('id="points"') == 1
    skip = '<a class="skip-link" href="#main-content">Skip to main content</a>'
    assert page.count(skip) == 1 and page.index(skip) == page.index("<a ")
    assert page.count('<main id="main-content" tabindex="-1">') == 1
    assert '<a href="../browse.html">Browse compounds by class</a>' in page
    payload = json.loads(page.split('id="points">', 1)[1].split("</script>", 1)[0])
    live = list(iter_inputs())
    expected = reconcile(saved, live)
    assert payload == [
        [p["identifier"], p["label"], p["page"], p["category"], p["x"], p["y"]] for p in expected["points"]
    ]
    additions = json.loads(page.split('id="additions">', 1)[1].split("</script>", 1)[0])
    assert additions == [[p["identifier"], p["label"], p["page"], p["category"]] for p in expected["added"]]
    for row in live:
        target = ROOT / "pages" / unquote(row["page"])
        assert target.is_file()
        assert (
            f'<code class="curie">{row["identifier"]}</code>'
            in target.read_text().split("</h1>", 1)[1].split("</p>", 1)[0]
        )


@pytest.mark.parametrize("fault", ["damage", "encoder", "viewer"])
def test_corrupt_or_incompatible_snapshot_is_rejected(tmp_path, fault):
    import shutil

    from antibioticmech.text_map_site import load_snapshot
    from scripts import embedding_pipeline as pipeline

    (tmp_path / "conf").mkdir()
    (tmp_path / "conf/text_map.yaml").write_text("enabled: true\n")
    source = pipeline.current_bundle(ROOT / "data/text_map")
    target = tmp_path / "data/text_map"
    copy = target / source.name
    shutil.copytree(source, copy)
    manifest = json.loads((copy / "manifest.json").read_text())
    if fault == "damage":
        (copy / "points.json").write_text("[]")
    elif fault == "viewer":
        (copy / "index.html").write_text("wrong viewer")
        manifest["files"]["index.html"] = pipeline.digest_file(copy / "index.html")
    else:
        manifest["encoder"]["revision"] = "1" * 40
        manifest["encoder_profile_sha256"] = pipeline.profile_id(manifest["encoder"])
    (copy / "manifest.json").write_bytes(pipeline.canonical(manifest))
    bundle = pipeline.manifest_identity(manifest)
    copy.rename(target / bundle)
    pipeline.atomic_json(
        target / "current.json",
        {"bundle": bundle, "manifest_sha256": pipeline.digest_file(target / bundle / "manifest.json")},
    )
    with pytest.raises(ValueError):
        load_snapshot(tmp_path)
