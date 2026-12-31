"""The documentation strip and both browse indexes must describe the same record."""

import json

from scripts import render_pages


def test_record_content_release_canary(tmp_path, monkeypatch):
    path = render_pages.CORPUS_DIR / "unspecified/example.yaml"
    record = {"identifier": "TEST:1", "label": "Example", "antimicrobial_class": "UNSPECIFIED",
              "grounding_status": "EXACT", "curation_status": "SEEDED",
              "synonyms": [{"synonym_text": "Alias"}], "document_xrefs": ["PMID:1"]}
    retained_map = json.loads(render_pages.CHEMICAL_MAP_ARTIFACT.read_bytes())
    monkeypatch.setattr(render_pages, "load_chemical_map", lambda _ids: retained_map)
    render_pages.build(tmp_path, records=[(path, record)])
    global_row, = json.loads((tmp_path / "browse-index.json").read_bytes())
    scoped_row, = json.loads((tmp_path / "class/unspecified.json").read_bytes())
    assert global_row[10] == scoped_row[7] == "+-+"
    assert 'data-vector="+-+"' in (tmp_path / "class/unspecified.html").read_text()
    assert "+Alias −Reg +Doc" in (tmp_path / "class/unspecified.html").read_text()
    assert 'data-content-filter="documents"' in (tmp_path / "browse.html").read_text()
