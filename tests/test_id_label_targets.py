"""Exercise the installed OAK adapter and the real QC target on invented inputs."""

import csv
import sys

import pytest
import yaml

from scripts import run_qc
from scripts import validate_id_label_correspondence as validator

CONFIG = validator.REPO_ROOT / "conf/id_label_targets.yaml"


@pytest.fixture
def record(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(validator, "REPO_ROOT", tmp_path)
    raw = tmp_path / "data/raw"
    raw.mkdir(parents=True)
    (raw / "chebi_antimicrobials.tsv").write_text("chebi_id\tname\nCHEBI:1\tFirst\n")
    (raw / "aro_antibiotics.tsv").write_text(
        "aro_id\tname\tdrug_class_id\tdrug_class_label\n"
        "ARO:2\tSecond\tARO:3\tGroup\nARO:4\tFourth\t\t\n"
    )
    path = tmp_path / "data/antibiotics/example/demo.yaml"
    path.parent.mkdir(parents=True)
    path.write_text(yaml.safe_dump({
        "source_concepts": [
            {"source_id": "CHEBI:1", "source_label": "First"},
            {"source_id": "ARO:2", "source_label": "Second"},
            {"source_id": "DOI:10.0000/example", "source_label": "Curator name"},
        ],
        "structural_class_id": "ARO:3",
        "structural_class": "Group",
    }))
    return path


def test_checks_both_sources_and_class(record, capsys):
    assert validator.run(CONFIG, None) == 0
    summary = capsys.readouterr().out
    assert "OK_CANONICAL: 3" in summary
    assert "SKIPPED_NO_ADAPTER: 1" in summary


@pytest.mark.parametrize("old, new, verdict", [
    ("First", "Second", "MISMATCH"),
    ("Second", "First", "MISMATCH"),
    ("Group", "Wrong", "MISMATCH"),
    ("CHEBI:1", "CHEBI:9", "ID_NOT_FOUND"),
])
def test_drift_fails_qc_and_reports_the_location(record, old, new, verdict, tmp_path):
    record.write_text(record.read_text().replace(old, new))
    assert validator.run(CONFIG, None) == 2
    report = tmp_path / "drift.tsv"
    assert validator.run(CONFIG, report) == 0
    with report.open() as stream:
        row, = csv.DictReader(stream, delimiter="\t")
    assert row["verdict"] == verdict
    assert row["file"] == "data/antibiotics/example/demo.yaml"
    assert row["locator"].endswith(("source_id", "structural_class_id"))


@pytest.mark.parametrize("rows", ["", "CHEBI:1\tFirst\nCHEBI:1\tOther\n"])
def test_empty_or_ambiguous_inventory_fails(record, tmp_path, capsys, rows):
    (tmp_path / "data/raw/chebi_antimicrobials.tsv").write_text("chebi_id\tname\n" + rows)
    assert validator.run(CONFIG, None) == 2
    assert "ADAPTER_ERROR" in capsys.readouterr().out


def test_qc_enforces_before_reporting(monkeypatch):
    calls = []

    def run(command, **kwargs):
        calls.append(command)
        return run_qc.subprocess.CompletedProcess(command, 2 if len(calls) == 1 else 0)

    command = [sys.executable, "scripts/validate_id_label_correspondence.py"]
    checks = [item for item in run_qc.COMMANDS if item[1] == command]
    assert len(checks) == 1
    monkeypatch.setattr(run_qc, "COMMANDS", checks)
    monkeypatch.setattr(run_qc.subprocess, "run", run)
    assert run_qc.main() == 2
    assert calls == [command, [*command, "--report", "reports/id_label_drift.tsv"]]
