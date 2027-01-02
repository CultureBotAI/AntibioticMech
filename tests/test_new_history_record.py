"""Unit tests for scripts/new_history_record.py and the history validity gate.

Ported from CellStructureMech's tests/test_new_history_record.py; issue numbers
written CellStructureMech#N refer to that repository.

The point of this scaffolder is that a record gets written on a machine with no
claw checkout, so the tests that matter are the ones about it being a genuine
drop-in: same required arguments, same field order, schema-valid output. An
interface that diverges from claw's reproduces the original trap in a new form —
a command that works with claw and fails without it (CellStructureMech#296).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from new_history_record import (  # noqa: E402
    CLAW_PLACEHOLDER,
    KIND_DIRS,
    _link,
    history_link_errors,
    history_validation_errors,
    main,
    session_id,
)
from validate_history import records as gate_records  # noqa: E402
from validate_history_links import record_paths as link_gate_records  # noqa: E402


def _kinds_from_schema() -> set[str]:
    """Parsed, not hand-copied.

    The previous version compared two hardcoded sets, so it could not notice the
    schema growing a kind — and the risk this guards is a KeyError at write time
    for a kind with no directory (CellStructureMech#296 review).
    """
    schema = yaml.safe_load((REPO_ROOT / "src/antibioticmech/schema/history.yaml").read_text())
    return set(schema["enums"]["HistoryTargetKindEnum"]["permissible_values"])

BASE = ["--kind", "record", "--slug", "erythromycin-a",
        "--target-root", "data/antibiotics/antibacterial",
        "--summary", "s", "--details", "d",
        "--timestamp", "2026-08-05T12:00:00Z"]


def _run(tmp_path, *extra):
    main(BASE + ["--history-root", str(tmp_path)] + list(extra))
    written = sorted(tmp_path.rglob("*.yaml"))
    assert len(written) == 1, written
    return yaml.safe_load(written[0].read_text()), written[0]


def test_the_record_lands_under_its_kind_directory(tmp_path):
    """history/<kind-dir>/<slug>/, not history/records/<slug>/ for every kind —
    history/infrastructure/session-history-sidecars/ is a live example. The schema
    does not constrain the path, so the wrong directory validates clean
    (CellStructureMech#296)."""
    main(["--kind", "infrastructure", "--slug", "session-history-sidecars",
          "--path", "docs/x.md", "--summary", "s", "--details", "d",
          "--history-root", str(tmp_path), "--timestamp", "2026-08-05T12:00:00Z"])
    written = next(tmp_path.rglob("*.yaml"))
    assert written.parent.parent.name == "infrastructure"
    assert written.parent.name == "session-history-sidecars"


def test_every_kind_in_the_schema_has_a_directory():
    """A missing entry would KeyError at write time rather than at parse time."""
    assert set(KIND_DIRS) == _kinds_from_schema()


def test_kind_directories_match_claw():
    """Copied from claw's scaffold.py, not inferred — the pluralisation is uneven
    (mappings/reports but schema/other), which is why guessing was wrong."""
    assert KIND_DIRS == {"record": "records", "schema": "schema",
                         "mapping": "mappings", "report": "reports",
                         "infrastructure": "infrastructure", "other": "other"}


def test_no_scratch_file_survives(tmp_path):
    _run(tmp_path)
    assert list(tmp_path.rglob("*scratch*")) == []


def test_writes_a_record_under_the_slug(tmp_path):
    doc, path = _run(tmp_path)
    assert path.parent.name == "erythromycin-a"
    assert doc["target"] == {"kind": "record", "slug": "erythromycin-a",
                             "path": "data/antibiotics/antibacterial/erythromycin-a.yaml"}
    assert (REPO_ROOT / doc["target"]["path"]).is_file()


def test_a_greek_letter_slug_is_kept_verbatim_and_never_merged(tmp_path):
    """Slugs are filename stems from data/antibiotics/PATHS.tsv, and some carry
    Greek letters. claw's slug sanitiser would turn both α-punicalagin and
    β-punicalagin into `punicalagin` — a third, real record — and file three
    records' history in one directory. Kept verbatim, each record has its own."""
    directories = set()
    for slug in ("punicalagin", "α-punicalagin", "β-punicalagin"):
        main(["--kind", "record", "--slug", slug,
              "--target-root", "data/antibiotics/antibacterial",
              "--summary", "s", "--details", "d",
              "--history-root", str(tmp_path), "--timestamp", "2026-08-05T12:00:00Z"])
        written = next((tmp_path / "records" / slug).glob("*.yaml"))
        doc = yaml.safe_load(written.read_text(encoding="utf-8"))
        assert doc["target"]["slug"] == slug
        assert (REPO_ROOT / doc["target"]["path"]).is_file(), doc["target"]["path"]
        assert history_validation_errors(written) == []
        directories.add(written.parent.name)
    assert directories == {"punicalagin", "α-punicalagin", "β-punicalagin"}


def test_the_session_id_matches_the_existing_convention(tmp_path):
    """`2026-08-03T230903Z-claude-code-90a277` (CellStructureMech) — date hyphens
    kept, colons not."""
    doc, path = _run(tmp_path)
    assert doc["session"]["id"].startswith("2026-08-05T120000Z-claude-code-")
    assert path.name == doc["session"]["id"] + ".yaml"


def test_the_id_is_derived_not_random(tmp_path):
    """Identical arguments must produce an identical id, so a re-run is caught
    by the append-only guard rather than writing a second record."""
    a = session_id("2026-08-05T12:00:00Z", "claude-code", "seed")
    b = session_id("2026-08-05T12:00:00Z", "claude-code", "seed")
    assert a == b
    assert a != session_id("2026-08-05T12:00:00Z", "claude-code", "other")


def test_rewriting_the_same_record_is_refused(tmp_path):
    _run(tmp_path)
    with pytest.raises(SystemExit, match="append-only"):
        main(BASE + ["--history-root", str(tmp_path)])


def test_force_overwrites_a_mis_scaffolded_record(tmp_path):
    _run(tmp_path)
    main(BASE + ["--history-root", str(tmp_path), "--force"])


def test_field_order_matches_the_committed_records(tmp_path):
    """A diff against a claw-written record should be empty, not a reshuffle."""
    _, path = _run(tmp_path, "--issue", "205")
    keys = list(yaml.safe_load(path.read_text()).keys())
    assert keys == ["history_version", "target", "session", "links", "events"]


def test_links_without_issues_or_prs_are_omitted(tmp_path):
    doc, _ = _run(tmp_path)
    assert "links" not in doc


@pytest.mark.parametrize("given,expected", [
    ("205", "https://github.com/CultureBotAI/AntibioticMech/issues/205"),
    ("#205", "https://github.com/CultureBotAI/AntibioticMech/issues/205"),
    # Already a URL: passed through, so a caller following claw's habit of
    # writing the full link is not double-expanded.
    ("https://example.org/x", "https://example.org/x"),
])
def test_bare_issue_numbers_become_uris(given, expected):
    """The schema declares these `range: uri`; claw writes "296" through as-is."""
    assert _link(given, "issues") == expected


@pytest.mark.parametrize("option,field,value", [
    ("--issue", "issues", "HTTPS://:443/205"),
    ("--pr", "prs", "hTtP://:80/298"),
    ("--issue", "issues", "##205"),
    ("--pr", "prs", "298x"),
])
def test_writer_does_not_disguise_invalid_links_as_numbers(tmp_path, capsys, option, field, value):
    errors = history_link_errors({"links": {field: [value]}})
    assert len(errors) == 1
    with pytest.raises(SystemExit, match="failed validation"):
        main(BASE + ["--history-root", str(tmp_path), option, value])
    assert errors[0] in capsys.readouterr().err
    assert not list(tmp_path.rglob("*.yaml"))


def test_writer_preserves_mixed_case_links_and_expands_only_numbers(tmp_path):
    issue = "HTTPS://ExAmPlE.org/Issues/205"
    pr = "hTtP://Example.ORG/Pull/298"
    record, path = _run(tmp_path, "--issue", issue, "--pr", pr, "--issue", "205", "--pr", "#298")
    assert record["links"] == {
        "issues": [issue, _link("205", "issues")],
        "prs": [pr, _link("298", "pull")],
    }
    assert record["links"]["prs"][1].endswith("/pull/298")
    assert not history_validation_errors(path)


def test_bare_history_links_fail_explicit_uri_validation():
    instance = {"links": {"issues": ["423"], "prs": ["#529"]}}

    assert history_link_errors(instance) == [
        "links.issues[0] must be an absolute HTTP(S) URL; got '423'",
        "links.prs[0] must be an absolute HTTP(S) URL; got '#529'",
    ]


def test_history_link_validation_rejects_whitespace_in_urls():
    assert history_link_errors({"links": {"urls": ["https://example.org/not valid"]}}) == [
        "links.urls[0] must be an absolute URI; got "
        "'https://example.org/not valid'"
    ]


@pytest.mark.parametrize("option, value", [
    ("--issue", "https://:443/205"),
    ("--pr", "http://:80/298"),
    ("--url", "https://:443/info"),
])
def test_writer_rejects_port_without_hostname(tmp_path, option, value):
    with pytest.raises(SystemExit, match="failed validation"):
        main(BASE + ["--history-root", str(tmp_path), option, value])
    assert not list(tmp_path.rglob("*.yaml"))


@pytest.mark.parametrize("gate", ["validate_history_links.py", "validate_history.py"])
def test_history_gates_reject_port_without_hostname(tmp_path, gate):
    record, path = _run(tmp_path, "--issue", "205")
    record["links"]["issues"][0] = "https://:443/205"
    path.write_text(yaml.safe_dump(record), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / gate), str(path)],
        cwd=REPO_ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 1, result.stdout + result.stderr
    assert "links.issues[0]" in result.stderr


def test_general_history_urls_accept_non_http_absolute_uris():
    assert history_link_errors({"links": {"urls": ["doi:10.1000/example"]}}) == []


def test_the_placeholder_is_claw_s_exact_string(tmp_path):
    """Byte-for-byte, not merely TODO-ish.

    The vendored schema carries `pattern: '^(?!TODO: replace this placeholder)'`
    so a plain linkml-validate catches an unfilled record. A near-miss wording
    slips past the negative lookahead and makes an unfilled record permanently
    committable, which is what the first version of this script did
    (CellStructureMech#296).
    """
    main(["--kind", "record", "--slug", "erythromycin-a", "--target-root", "data/antibiotics/antibacterial",
          "--summary", "s", "--history-root", str(tmp_path),
          "--timestamp", "2026-08-05T12:00:00Z"])
    doc = yaml.safe_load(next(tmp_path.rglob("*.yaml")).read_text())
    assert doc["events"][0]["details"] == CLAW_PLACEHOLDER


def test_a_placeholder_record_fails_the_schema_as_the_readme_promises(tmp_path):
    """history/README: "an unfilled record cannot slip through"."""
    main(["--kind", "record", "--slug", "erythromycin-a", "--target-root", "data/antibiotics/antibacterial",
          "--summary", "s", "--history-root", str(tmp_path),
          "--timestamp", "2026-08-05T12:00:00Z"])
    path = next(tmp_path.rglob("*.yaml"))
    assert history_validation_errors(path), (
        "placeholder record validated; the guard is dead"
    )


def test_a_failed_force_rewrite_does_not_destroy_the_original(tmp_path, monkeypatch):
    """Append-only: validate a scratch file, then move. Writing first and
    unlinking on failure loses the record --force was correcting
    (CellStructureMech#296)."""
    import new_history_record as m
    _, path = _run(tmp_path)
    before = path.read_text()
    real = m.build

    def broken(args, ts):
        rec, out = real(args, ts)
        rec["events"][0]["outcome"] = "NOT_AN_OUTCOME"
        return rec, out

    monkeypatch.setattr(m, "build", broken)
    with pytest.raises(SystemExit, match="failed validation"):
        m.main(BASE + ["--history-root", str(tmp_path), "--force"])
    assert path.read_text() == before
    assert list(tmp_path.rglob("*scratch*")) == []


def test_kind_and_summary_are_required_like_claw():
    """Claw requires both. A fallback that does not is not a drop-in."""
    for missing in (["--summary", "s"], ["--kind", "record"]):
        with pytest.raises(SystemExit):
            main(missing)


def test_the_generated_record_validates_against_the_vendored_schema(tmp_path):
    """main() validates before printing; this pins that the schema call is real."""
    _, path = _run(tmp_path, "--issue", "205", "--pr", "298",
                   "--sections", "a, b", "--model", "claude-opus-5")
    assert history_validation_errors(path) == []


def test_the_committed_records_still_validate():
    """The corpus this writes into, selected the way the qc gate selects it."""
    records = gate_records(REPO_ROOT / "history")
    assert records, "no history records found"
    failures = {str(path): history_validation_errors(path) for path in records}
    failures = {path: errors for path, errors in failures.items() if errors}
    assert failures == {}


def test_sections_sits_between_outcome_and_summary(tmp_path):
    """Schema declaration order, and the order claw writes. history/README's
    headline example passes --sections, so getting this wrong put the DOCUMENTED
    invocation on the divergent path (CellStructureMech#296)."""
    _, path = _run(tmp_path, "--sections", "causal_graphs, grounding")
    event = yaml.safe_load(path.read_text())["events"][0]
    assert list(event.keys()) == ["type", "outcome", "sections", "summary", "details"]
    assert event["sections"] == ["causal_graphs", "grounding"]


def test_the_placeholder_path_still_validates_everything_else(tmp_path):
    """Skipping validation wholesale let `--timestamp nonsense` write a record
    and exit 0. A copy with `details` substituted is validated instead."""
    with pytest.raises(SystemExit, match="failed validation"):
        main(["--kind", "record", "--slug", "erythromycin-a",
              "--target-root", "data/antibiotics/antibacterial", "--summary", "s",
              "--history-root", str(tmp_path), "--timestamp", "nonsense"])
    assert list(tmp_path.rglob("*.yaml")) == []


# --- The default actor name. Not in CellStructureMech: it and HabitatMech both
# carry records named claude-code whose agent_tool is codex, written by callers
# who set the tool and model but not the name.

@pytest.mark.parametrize("extra,reason", [
    (["--agent-tool", "codex"], "contradicts the default"),
    (["--model", "gpt-5"], "not a Claude model"),
    (["--agent-tool", "codex", "--model", "gpt-5"], "contradicts the default"),
    (["--actor-type", "human"], "needs an explicit --actor-name"),
    (["--actor-type", "automation"], "needs an explicit --actor-name"),
    (["--actor-name", "", "--agent-tool", "codex"], "contradicts the default"),
])
def test_a_default_actor_name_that_contradicts_the_session_is_refused(tmp_path, extra, reason):
    with pytest.raises(SystemExit, match=reason):
        main(BASE + ["--history-root", str(tmp_path), *extra])
    assert list(tmp_path.rglob("*.yaml")) == []


def test_an_explicit_actor_name_is_written_into_the_record_and_its_filename(tmp_path):
    doc, path = _run(tmp_path, "--actor-name", "codex", "--agent-tool", "codex",
                     "--model", "gpt-5")
    assert doc["session"]["actors"] == [{"type": "ai_agent", "name": "codex",
                                         "model": "gpt-5", "agent_tool": "codex"}]
    assert "-codex-" in path.name and "claude-code" not in path.name


def test_the_default_actor_name_still_applies_to_a_claude_code_session(tmp_path):
    doc, path = _run(tmp_path, "--model", "claude-opus-5-5", "--agent-tool", "claude-code")
    assert doc["session"]["actors"] == [{"type": "ai_agent", "name": "claude-code",
                                         "model": "claude-opus-5-5",
                                         "agent_tool": "claude-code"}]
    assert "-claude-code-" in path.name


# --- The qc gate (scripts/validate_history.py), which the tests above do not run.

def test_the_gate_selects_yml_records_too(tmp_path):
    """The scaffolder writes .yaml; a hand-saved .yml must not escape validation.
    README.md and other non-YAML files are not records."""
    for name in ("a.yaml", "b.yml", "README.md"):
        (tmp_path / "records" / "x").mkdir(parents=True, exist_ok=True)
        (tmp_path / "records" / "x" / name).write_text("{}\n")
    expected = [tmp_path / "records" / "x" / "a.yaml", tmp_path / "records" / "x" / "b.yml"]
    assert gate_records(tmp_path) == expected
    assert link_gate_records([tmp_path]) == expected


@pytest.mark.parametrize("text", [
    "", "[]\n", "- history_version: 1\n", "just a string\n",
    "history_version: [unclosed\n", "history_version: 1\n",
])
def test_a_file_that_cannot_hold_a_record_is_named(tmp_path, text):
    path = tmp_path / "r.yaml"
    path.write_text(text)
    assert history_validation_errors(path)


def test_the_gate_fails_on_an_empty_record_file(tmp_path):
    """linkml-validate alone prints "No issues found" and exits 0 for it."""
    (tmp_path / "records" / "x").mkdir(parents=True)
    (tmp_path / "records" / "x" / "2026-08-05T120000Z-claude-code-000000.yaml").write_text("")
    result = subprocess.run([sys.executable, "scripts/validate_history.py", str(tmp_path)],
                            cwd=REPO_ROOT, capture_output=True, text=True)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "top level must be one record" in result.stderr


def test_the_gate_fails_on_an_unfilled_record_and_passes_a_filled_one(tmp_path):
    """End to end through the validator, as qc runs it: the exit code is the
    gate, and the placeholder pattern lives in the vendored schema."""
    main(["--kind", "record", "--slug", "erythromycin-a",
          "--target-root", "data/antibiotics/antibacterial", "--summary", "s",
          "--history-root", str(tmp_path), "--timestamp", "2026-08-05T12:00:00Z"])

    def gate():
        return subprocess.run([sys.executable, "scripts/validate_history.py", str(tmp_path)],
                              cwd=REPO_ROOT, capture_output=True, text=True)

    unfilled = gate()
    assert unfilled.returncode != 0, unfilled.stdout + unfilled.stderr
    # Failing for the right reason, not because the validator could not run.
    assert "TODO: replace this placeholder" in unfilled.stdout + unfilled.stderr

    record = next(tmp_path.rglob("*.yaml"))
    doc = yaml.safe_load(record.read_text())
    doc["events"][0]["details"] = "Filled in."
    record.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True))
    filled = gate()
    assert filled.returncode == 0, filled.stdout + filled.stderr


def _gate(*targets, **kwargs):
    return subprocess.run([sys.executable, "scripts/validate_history.py", *map(str, targets)],
                          cwd=REPO_ROOT, capture_output=True, text=True, **kwargs)


def test_large_history_gate_names_a_late_error_without_a_path_executable(tmp_path):
    doc, path = _run(tmp_path)
    env = {"PATH": str(tmp_path)}
    assert _gate(path, env=env).returncode == 0
    for n in range(512):
        sid = f"2026-08-05T120000Z-claude-code-{n:06x}"
        doc["session"]["id"] = sid
        last = path.with_name(f"{sid}.yaml")
        last.write_text(yaml.safe_dump(doc))
    doc["extra"] = True
    last.write_text(yaml.safe_dump(doc))
    result = _gate(tmp_path, env=env)
    assert result.returncode == 1
    assert str(last) in result.stderr and "extra" in result.stderr
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize("kind,selectors", [
    ("record", ["--slug", "erythromycin-a", "--target-root", "data/antibiotics/antibacterial",
                "--path", "curation/decisions.tsv"]),
    ("record", ["--target-root", "data/antibiotics/antibacterial"]),
    ("schema", ["--target-root", "schema", "--slug", "history"]),
    ("infrastructure", ["--target-root", "scripts", "--slug", "task"]),
    ("other", ["--path", "/outside/file"]),
    ("mapping", ["--path", "sub/../file"]),
])
def test_invalid_target_selectors_do_not_write(tmp_path, kind, selectors):
    with pytest.raises(SystemExit):
        main(["--kind", kind, *selectors, "--history-root", str(tmp_path),
              "--summary", "Summary", "--details", "Done"])
    assert not list(tmp_path.rglob("*.yaml"))


def test_explicit_infrastructure_path_reaches_the_gate(tmp_path):
    main(["--kind", "infrastructure", "--path", "scripts/run_qc.py",
          "--history-root", str(tmp_path), "--summary", "Summary", "--details", "Done"])
    path = next(tmp_path.rglob("*.yaml"))
    assert yaml.safe_load(path.read_text())["target"]["path"] == "scripts/run_qc.py"
    assert _gate(path).returncode == 0


@pytest.mark.parametrize("option,value", [
    ("--slug", "."), ("--slug", "..."), ("--slug", "a/b"), ("--slug", "a\\b"),
    ("--actor-name", "a/b"), ("--actor-name", "a\\b"), ("--actor-name", ".."),
])
def test_unsafe_history_components_are_refused(tmp_path, option, value):
    with pytest.raises(SystemExit):
        main(["--kind", "other", "--path", "docs/example.md", "--summary", "Summary",
              "--details", "Done", "--history-root", str(tmp_path), option, value])
    assert not list(tmp_path.rglob("*.yaml"))


def test_actor_token_uses_a_safe_filename_and_preserves_the_display_name(tmp_path):
    doc, path = _run(tmp_path, "--actor-name", "Claude Code")
    assert doc["session"]["actors"][0]["name"] == "Claude Code"
    assert "-claude-code-" in path.name


def test_gate_checks_the_canonical_history_layout(tmp_path, monkeypatch):
    import validate_history

    doc, path = _run(tmp_path)

    def check(candidate):
        monkeypatch.setattr(sys, "argv", ["validate_history.py", str(candidate)])
        return validate_history.main()

    assert check(path) == 0
    for misplaced in [tmp_path / "other" / path.parent.name / path.name,
                      tmp_path / "records" / "wrong" / path.name, path.with_name("wrong.yaml")]:
        misplaced.parent.mkdir(parents=True, exist_ok=True)
        misplaced.write_text(path.read_text())
        assert check(misplaced) == 1
    doc["session"]["id"] += "-different"
    path.write_text(yaml.safe_dump(doc))
    assert check(path) == 1


@pytest.mark.parametrize("slug,directory", [
    ("invented-example", "antibacterial"), ("erythromycin-a", "unspecified"),
])
def test_record_target_must_match_the_lockfile(tmp_path, slug, directory):
    with pytest.raises(SystemExit):
        _run(tmp_path, "--slug", slug, "--target-root", f"data/antibiotics/{directory}")
    assert not list(tmp_path.rglob("*.yaml"))


def test_locked_record_target_must_exist_for_an_edit(tmp_path, monkeypatch):
    import seed_from_sources as seed

    missing = REPO_ROOT / "data/antibiotics/antibacterial/missing-example.yaml"
    monkeypatch.setattr(seed, "read_lockfile_paths", lambda: {"TEST:1": missing})
    with pytest.raises(SystemExit, match="does not exist"):
        _run(tmp_path, "--slug", missing.stem)


def test_record_target_accepts_a_real_edit_and_explicit_creation(tmp_path):
    _, edited = _run(tmp_path / "edit")
    _, created = _run(tmp_path / "create", "--slug", "new-example", "--event", "CREATE")
    assert _gate(edited).returncode == _gate(created).returncode == 0
    with pytest.raises(SystemExit):
        _run(tmp_path / "wrong", "--event", "CREATE",
             "--target-root", "data/antibiotics/unspecified")


@pytest.mark.parametrize("name,tool,model", [
    ("claude-code", "codex", "gpt-5"), ("claude-code", "claude-code", "gpt-5"),
    ("codex", "claude-code", "gpt-5"), ("codex", "codex", "claude-opus-5"),
])
def test_explicit_harness_conflicts_fail_for_writer_and_gate(tmp_path, name, tool, model):
    doc, path = _run(tmp_path / "valid")
    doc["session"]["actors"][0].update(name=name, agent_tool=tool, model=model)
    path.write_text(yaml.safe_dump(doc))
    assert history_validation_errors(path, check_layout=True)
    with pytest.raises(SystemExit):
        _run(tmp_path / "bad", "--actor-name", name, "--agent-tool", tool, "--model", model)


@pytest.mark.parametrize("args", [
    ["--actor-name", "codex", "--agent-tool", "codex", "--model", "gpt-5"],
    ["--actor-name", "claude-code", "--agent-tool", "claude-code", "--model", "claude-opus-5"],
    ["--actor-name", "reviewer", "--actor-type", "human"],
])
def test_consistent_history_actors_pass_both_checks(tmp_path, args):
    _, path = _run(tmp_path, *args)
    assert history_validation_errors(path, check_layout=True) == []


@pytest.mark.parametrize("field,value", [
    ("details", ""), ("details", "  \n "), ("details", "\n " + CLAW_PLACEHOLDER),
    ("summary", " \t"), ("summary", "  " + CLAW_PLACEHOLDER),
])
def test_history_text_must_be_substantive_in_every_event(tmp_path, field, value):
    doc, path = _run(tmp_path / "valid")
    doc["events"].append({**doc["events"][0], field: value})
    path.write_text(yaml.safe_dump(doc))
    assert history_validation_errors(path, check_layout=True)
    with pytest.raises(SystemExit):
        _run(tmp_path / "invalid", f"--{field}", value)
    assert not list((tmp_path / "invalid").rglob("*.yaml"))


def test_meaningful_history_text_is_trimmed(tmp_path):
    doc, path = _run(tmp_path, "--summary", " Summary ", "--details", " \n Done.  ")
    assert doc["events"][0]["summary"] == "Summary"
    assert doc["events"][0]["details"] == "Done."
    assert history_validation_errors(path, check_layout=True) == []


@pytest.mark.parametrize("case,expected", [
    ("unknown-field", 1), ("wrong-enum", 1), ("bad-link", 1), ("blank", 1),
    ("padded", 1), ("empty", 1), ("blank-summary", 1), ("missing", 2),
    ("extra-argument", 2), ("valid", 0),
])
def test_history_gate_exit_codes(tmp_path, case, expected):
    doc, path = _run(tmp_path, "--issue", "205")
    event = doc["events"][0]
    targets = [path]
    if case == "unknown-field":
        event["extraneous"] = True
    elif case == "wrong-enum":
        event["type"] = "INVALID"
    elif case == "bad-link":
        doc["links"]["issues"] = ["205"]
    elif case == "blank":
        event["details"] = "  \n "
    elif case == "padded":
        event["details"] = "\n  " + CLAW_PLACEHOLDER
    elif case == "empty":
        event["details"] = ""
    elif case == "blank-summary":
        event["summary"] = "  "
    elif case == "missing":
        targets = [tmp_path / "absent.yaml"]
    elif case == "extra-argument":
        targets.append(path)
    path.write_text(yaml.safe_dump(doc))
    result = _gate(*targets)
    assert result.returncode == expected, result.stdout + result.stderr
    assert "Traceback" not in result.stderr
    if expected == 1:
        assert str(path) in result.stderr


def test_default_gate_requires_the_entire_history_directory(tmp_path):
    import shutil

    # Exercise the real no-argument entry point in a separate repository layout.
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    for name in ("new_history_record.py", "validate_history.py"):
        shutil.copyfile(REPO_ROOT / "scripts" / name, scripts / name)
    (tmp_path / "src").symlink_to(REPO_ROOT / "src", target_is_directory=True)
    root = tmp_path / "history"
    _, path = _run(root)

    def gate(*args):
        return subprocess.run(
            [sys.executable, "scripts/validate_history.py", *args],
            cwd=tmp_path,
            capture_output=True,
            text=True,
        )

    control = gate()
    assert control.returncode == 0 and "1 history record" in control.stdout
    archived = root / "archive" / path.relative_to(root)
    archived.parent.mkdir(parents=True)
    path.rename(archived)
    for result in (gate(), gate(archived.relative_to(tmp_path))):
        assert result.returncode == 1
        assert archived.name in result.stderr and "directory" in result.stderr
