"""Documentation claims that are checkable, checked.

A stale command or a script path that no longer exists is the kind of error a
reader hits before anyone else does.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = REPO_ROOT / ".claude" / "skills"


def _skill_docs() -> list[str]:
    if not SKILLS_DIR.is_dir():
        return []
    return [
        str(entry.relative_to(REPO_ROOT))
        for directory in sorted(path for path in SKILLS_DIR.iterdir() if path.is_dir())
        for entry in sorted(directory.iterdir())
        if entry.is_file() and entry.name.lower() == "skill.md"
    ]


DOC_FILES = ["README.md", "history/README.md", "CLAUDE.md", "pyproject.toml", "docs/HARMONIZATION.md",
             "docs/TEXT_MAP_INPUTS.md", "conf/embedding-runtime/README.md",
             "docs/CURATION.md", "docs/NCBI_AST_INVENTORY.md", "NEXT_TASKS.md",
             # Skills are instructions an agent will follow literally, so a
             # command that does not exist is worse here than in prose.
             *_skill_docs()]

SCRIPT_REF = re.compile(r"scripts/[a-z_]+\.py")
JUST_REF = re.compile(r"just ([a-z][a-z-]*)")


def test_ncbi_ast_inventory_guide_pins_the_current_reviewed_cohort(repo_root):
    review = json.loads((repo_root / "curation/ncbi_ast_biosample_review.json").read_text())
    guide = (repo_root / "docs/NCBI_AST_INVENTORY.md").read_text()
    assert f"`{review['activity_report_sha256']}`" in guide, (
        "Refresh the inventory guide's example cohort and logical checksum when its review changes"
    )


def test_every_skill_declares_the_frontmatter_the_loader_needs(repo_root):
    """A skill with a missing name or description is invisible to the model that
    would have used it."""
    import yaml

    for path in sorted((repo_root / ".claude" / "skills").glob("*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        assert text.startswith("---\n"), path
        front = yaml.safe_load(text.split("---")[1])
        assert front.get("name") == path.parent.name, path
        assert front.get("description", "").strip(), path


def test_every_referenced_script_exists(repo_root):
    missing = set()
    for name in DOC_FILES:
        path = repo_root / name
        for ref in SCRIPT_REF.findall(path.read_text(encoding="utf-8")):
            if not (repo_root / ref).exists():
                missing.add(f"{name}: {ref}")
    assert missing == set(), sorted(missing)


# Recipe parameters may have defaults such as device="cpu". Only the final colon ends the header.
# `:=` (a variable assignment) and `set …` are excluded, or `just corpus` would
# look like a valid target because `corpus := "data/antibiotics"` exists.
RECIPE = re.compile(r"^([a-z][a-z0-9-]*)(?:[ \t]+[^:\n]*)?:(?!=)[ \t]*$", re.MULTILINE)


def test_every_referenced_just_target_exists(repo_root):
    """Parsed from the justfile rather than from `just --summary`: CI runners do
    not have `just` installed, and a test that needs a tool the gate does not
    install is a test that fails for the wrong reason."""
    justfile = (repo_root / "justfile").read_text(encoding="utf-8")
    targets = set(RECIPE.findall(justfile))
    assert not ({"corpus", "schema", "set"} & targets)
    missing = set()
    for name in DOC_FILES:
        for ref in JUST_REF.findall((repo_root / name).read_text(encoding="utf-8")):
            if ref not in targets:
                missing.add(f"{name}: just {ref}")
    assert missing == set(), sorted(missing)


def test_the_readme_statistics_block_is_current(repo_root):
    result = subprocess.run([sys.executable, "scripts/check_docs.py", "--check"],
                            cwd=repo_root, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_the_source_queue_is_consistent_with_the_repository(repo_root):
    """The queue ranks sources we might adopt. Left unchecked it drifts into
    wishful thinking — a source marked ADOPTED that nothing reads, or a licence
    left unverified under data the corpus redistributes."""
    result = subprocess.run([sys.executable, "scripts/check_source_queue.py"],
                            cwd=repo_root, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_no_document_quotes_a_stale_record_count(repo_root):
    """Figures drift here faster than prose does — the corpus went 2,603 to
    2,469 to 2,923 inside one working session as a trust filter tightened and a
    scope decision widened. A document asserting a record count that is no longer
    true is the most common way this repository misleads a reader."""
    import glob
    import re

    actual = len(glob.glob(str(repo_root / "data" / "antibiotics" / "*" / "*.yaml")))
    if not actual:
        import pytest
        pytest.skip("no corpus")

    pattern = re.compile(r"([\d,]{3,})\s+(?:of\s+the\s+)?records\b")
    canonical_block = re.compile(
        r"<!-- canonical:begin [^\n]+ -->.*?<!-- canonical:end [^\n]+ -->",
        re.DOTALL,
    )
    stale = []
    for name in DOC_FILES + ["ATTRIBUTION.md"]:
        path = repo_root / name
        if not path.exists():
            continue
        text = canonical_block.sub("", path.read_text(encoding="utf-8"))
        for match in pattern.finditer(text):
            value = int(match.group(1).replace(",", ""))
            # A count is either the corpus total or a documented subset; only a
            # claim about the whole corpus can be checked mechanically.
            if 2000 < value < 10000 and value != actual:
                stale.append(f"{name}: {match.group(0)!r} but the corpus holds {actual}")
    assert stale == [], stale


# Every numeric claim in prose that can be re-derived, with the derivation that
# produces it. Keyed by the phrase as it appears, so the assertion message names
# the exact words to edit.
#
# This exists because the stale-figure defect recurred FIVE times (#68 and its
# predecessors): a commit updates one count and leaves its neighbour standing —
# "translate 33 of them" two lines above a corrected "416". Prose is where a
# reader forms their model of the corpus, and a wrong number there is a claim
# the repo makes and does not keep. Gating paths and just targets never caught
# these, because the rot is in the digits, not the identifiers.
#
# To add a claim: write the sentence with a {} where the number goes.
NUMERIC_CLAIMS = [
    ("docs/HARMONIZATION.md", "translate {} of them", "mapped_roles"),
    ("NEXT_TASKS.md", "{} curated roles now map", "mapped_roles"),
    ("NEXT_TASKS.md", "the {}-role map", "mapped_roles"),
    ("docs/HARMONIZATION.md", "`MICROBIAL_TARGET` ({} records)", "microbial_target"),
    ("docs/HARMONIZATION.md", "`HOST_SHARED_TARGET` ({})", "host_shared_target"),
    # The file a curator reads to choose the next data source. Registered here,
    # not left to the tripwire below: only this table checks that a figure is
    # right FOR ITS CLAIM rather than merely equal to some quantity somewhere.
    ("curation/source_queue.tsv", "maps {} of them", "mapped_roles"),
    # Producer figures. Both halves are derivable, so the tripwire accepts them
    # swapped; only this table checks a number against ITS OWN claim (#230).
    ("docs/CURATION.md", "99 of the {} seeded assertions", "mibig_producer_items"),
    ("docs/CURATION.md", "{} of the 184 seeded assertions", "cluster_inherited"),
    # The adoption record. Its shape carries no corpus noun, so the tripwire
    # cannot see it at all and only this table can (#230).
    ("curation/source_queue.tsv", "of which it publishes {}", "mibig_producer_items"),
    ("docs/HARMONIZATION.md", "{} records carry a producer", "producer_records"),
    ("docs/HARMONIZATION.md", "{} records carry one from the MIBiG import",
     "mibig_producer_records"),
    ("NEXT_TASKS.md", "the {} minted records", "minted_records"),
    ("NEXT_TASKS.md", "Start with the {} records that already have target or resistance evidence",
     "target_or_resistance_records"),
    ("NEXT_TASKS.md", "{} antiviral records still carry an empty `resistance_mechanisms`",
     "antiviral_without_resistance"),
    ("curation/source_queue.tsv", "supplies {} product-level APPROVED assertions",
     "fda_clinical_assertions"),
    ("curation/source_queue.tsv", "{} exact structure records", "fda_clinical_records"),
    ("curation/source_queue.tsv", "{} antiviral records still carry empty resistance_mechanisms",
     "antiviral_without_resistance"),
]


def _derived(repo_root, records):
    import yaml

    conf = yaml.safe_load((repo_root / "conf" / "sources.yaml").read_text(encoding="utf-8"))
    base = conf.get("role_to_mode_of_action") or {}
    euk = conf.get("role_to_mode_of_action_eukaryotic") or {}

    # These prose claims describe the reach of ChEBI's role map, not the total
    # after curators add mechanisms. Rebuild the source-derived view so signing
    # off a record does not rewrite the historical/source-coverage count.
    sys.path.insert(0, str(repo_root / "scripts"))
    from curation_worklist import seeded_mechanism_view

    seeded = seeded_mechanism_view()
    moa_records = sum(bool(item.get("mode_of_action")) for item in seeded.values())
    scopes = {
        scope: sum(item.get("mode_of_action_target_scope") == scope
                   for item in seeded.values())
        for scope in ("MICROBIAL_TARGET", "HOST_SHARED_TARGET")
    }

    records = [doc for _, doc in records]
    producers = [p for r in records for p in (r.get("producer_organisms") or [])]
    mibig = [p for p in producers if p.get("source") == "MIBIG"]
    fda = [
        item
        for r in records
        for item in (r.get("clinical_status_assertions") or [])
        if item.get("source") == "DRUGS_AT_FDA"
    ]

    return {"mapped_roles": len(set(base) | set(euk)), "moa_records": moa_records,
            "microbial_target": scopes["MICROBIAL_TARGET"],
            "host_shared_target": scopes["HOST_SHARED_TARGET"],
            "minted_records": sum(
                1 for r in records if r.get("grounding_status") == "MINTED"),
            "target_or_resistance_records": sum(
                1 for r in records if r.get("molecular_targets") or r.get("resistance_mechanisms")),
            "antiviral_without_resistance": sum(
                1 for r in records
                if r.get("antimicrobial_class") == "ANTIVIRAL"
                and not r.get("resistance_mechanisms")),
            "fda_clinical_assertions": len(fda),
            "fda_clinical_records": sum(
                1 for r in records
                if any(item.get("source") == "DRUGS_AT_FDA"
                       for item in (r.get("clinical_status_assertions") or []))),
            "producer_records": sum(1 for r in records if r.get("producer_organisms")),
            "mibig_producer_items": len(mibig),
            "mibig_producer_records": sum(
                1 for r in records
                if any(p.get("source") == "MIBIG" for p in (r.get("producer_organisms") or []))),
            "cluster_inherited": sum(
                1 for p in mibig if p.get("link_evidence_scope") == "CLUSTER_INHERITED")}


def test_numeric_claims_in_prose_match_the_corpus(repo_root, records):
    """Re-derives each figure from conf/ and the records themselves.

    A number in prose is an assertion about the data. Deriving it here means the
    docs cannot drift from the corpus silently: the commit that changes the map
    or the seeding either updates the sentence or fails the gate.
    """
    derived = _derived(repo_root, records)
    wrong, absent = [], []
    for name, template, key in NUMERIC_CLAIMS:
        path = repo_root / name
        text = path.read_text(encoding="utf-8")
        # Wrap prose freely. Each TSV cell is an independent claim boundary.
        parts = re.split(r"[\t\n]", text) if path.suffix == ".tsv" else [text]
        text = "\n".join(re.sub(r"\s+", " ", part) for part in parts)
        expected = template.format(derived[key])
        if expected in text:
            continue
        pattern = re.escape(template).replace(r"\{\}", r"(\d+)")
        found = re.findall(pattern, text)
        if found:
            wrong.append(f"{name}: {template.format(found[0])!r} -> should be {expected!r}")
        else:
            # The sentence was reworded. That is fine, but the entry here is now
            # dead and must be updated or dropped, or it guards nothing.
            absent.append(f"{name}: no longer contains {template!r}")
    assert wrong == [], wrong
    assert absent == [], absent


def test_the_declared_class_hierarchy_governs_every_count(repo_root):
    """A hierarchy only the site honours is not a hierarchy.

    `AntimicrobialClassEnum` declares `ANTIMYCOBACTERIAL is_a ANTIBACTERIAL` —
    mycobacteria are bacteria — while filing is exclusive, so those records are
    NOT also under ANTIBACTERIAL. Every count that answers "which compounds act
    on bacteria?" therefore has to add the subclass back. Before this, the
    report and the README both said 1037 for a true 1115, and only the site's
    cross-links knew better.

    Asserts the roll-up itself, and that the two generated surfaces show it.
    """
    import subprocess
    import sys

    sys.path.insert(0, str(repo_root / "scripts"))
    sys.path.insert(0, str(repo_root / "src"))
    from seed_from_sources import class_parents, rollup_by_class

    parents = class_parents()
    assert parents, "the schema declares no class hierarchy; this test guards nothing"

    import yaml
    counts: dict[str, int] = {}
    seeded_counts: dict[str, int] = {}
    proposed_counts: dict[str, int] = {}
    reviewed_counts: dict[str, int] = {}
    for path in (repo_root / "data" / "antibiotics").rglob("*.yaml"):
        record = yaml.safe_load(path.read_text(encoding="utf-8"))
        cls = record.get("antimicrobial_class")
        if cls:
            counts[cls] = counts.get(cls, 0) + 1
            if record.get("curation_status") == "SEEDED":
                seeded_counts[cls] = seeded_counts.get(cls, 0) + 1
            if record.get("curation_status") == "PROPOSED":
                proposed_counts[cls] = proposed_counts.get(cls, 0) + 1
            if record.get("curation_status") == "REVIEWED":
                reviewed_counts[cls] = reviewed_counts.get(cls, 0) + 1

    inclusive = rollup_by_class(counts)
    seeded_inclusive = rollup_by_class(seeded_counts)
    proposed_inclusive = rollup_by_class(proposed_counts)
    reviewed_inclusive = rollup_by_class(reviewed_counts)
    for child, parent in parents.items():
        if not counts.get(child):
            continue
        assert inclusive[parent] == counts[parent] + counts[child], (child, parent)

        # `just report` must print the inclusive figure, not the filed one.
        out = subprocess.run([sys.executable, str(repo_root / "scripts" / "antibiotic_report.py")],
                             capture_output=True, text=True, cwd=repo_root).stdout
        assert f"{parent:26s} {inclusive[parent]:>6d}   (incl. subclasses)" in out, out[:600]

        # The README table must carry it too, with the subclass marked as included.
        readme = (repo_root / "README.md").read_text(encoding="utf-8")
        assert f"| {parent} *(incl. subclasses)* | {inclusive[parent]} |" in readme
        assert f"↳ {child}" in readme and f"subclass of {parent}" in readme
        # every column rolls up, not only Records
        expected_columns = (
            f"| {inclusive[parent]} | {seeded_inclusive[parent]} | "
            f"{proposed_inclusive[parent]} | "
            f"{reviewed_inclusive[parent]} |"
        )
        assert expected_columns in readme, "the status columns did not roll up with Records"
        assert "already counted in X's own row" in readme


def test_seed_and_tsv_class_rows_label_hierarchy_and_count_scope(repo_root, tmp_path):
    import csv
    import sys

    sys.path.insert(0, str(repo_root / "scripts"))
    from antibiotic_report import load_corpus, summarize, write_class_tsv
    from seed_from_sources import class_count_rows, format_class_count_rows

    counts = {
        "ANTIBACTERIAL": 2,
        "ANTIMYCOBACTERIAL": 1,
        "ANTIFUNGAL": 3,
    }
    rows = class_count_rows(counts)
    antibacterial = next(
        row for row in rows if row["antimicrobial_class"] == "ANTIBACTERIAL"
    )
    narrower = next(
        row for row in rows if row["antimicrobial_class"] == "ANTIMYCOBACTERIAL"
    )
    assert antibacterial["records_direct"] == 2
    assert antibacterial["records_including_subclasses"] == 3
    assert narrower["parent_class"] == "ANTIBACTERIAL"
    assert rows.index(narrower) == rows.index(antibacterial) + 1
    rendered = "\n".join(format_class_count_rows(counts))
    assert "inclusive=     3 direct=     2" in rendered
    assert "subclass of ANTIBACTERIAL; included in parent total" in rendered

    destination = tmp_path / "classes.tsv"
    stats = summarize(load_corpus())
    write_class_tsv(stats, destination)
    with destination.open(encoding="utf-8", newline="") as stream:
        tsv_rows = {
            row["antimicrobial_class"]: row
            for row in csv.DictReader(stream, delimiter="\t")
        }
    parent = tsv_rows["ANTIBACTERIAL"]
    child = tsv_rows["ANTIMYCOBACTERIAL"]
    assert parent["parent_class"] == ""
    assert child["parent_class"] == "ANTIBACTERIAL"
    assert int(parent["records_direct"]) + int(child["records_direct"]) == int(
        parent["records_including_subclasses"]
    )
    assert int(parent["seeded_direct"]) + int(child["seeded_direct"]) == int(
        parent["seeded_including_subclasses"]
    )


def test_every_derived_figure_follows_the_count_it_sits_beside(repo_root):
    """Compares each figure against a value derived INDEPENDENTLY from the
    corpus, not against a relation the bug already satisfies.

    The first version asserted only `grounded <= records`. The defect it was
    written for was 798 grounded beside 1115 records — and 798 <= 1115, so it
    passed with the bug reintroduced. A guard has to know the right answer, not
    merely a property the wrong answer also has.
    """
    import re
    import sys

    import yaml

    sys.path.insert(0, str(repo_root / "scripts"))
    sys.path.insert(0, str(repo_root / "src"))
    from seed_from_sources import CLASS_DIRS, rollup_by_class

    counts: dict[str, int] = {}
    grounded: dict[str, int] = {}
    for path in (repo_root / "data" / "antibiotics").rglob("*.yaml"):
        record = yaml.safe_load(path.read_text(encoding="utf-8"))
        cls = record.get("antimicrobial_class")
        if not cls:
            continue
        counts[cls] = counts.get(cls, 0) + 1
        if record.get("grounding_status") == "EXACT":
            grounded[cls] = grounded.get(cls, 0) + 1

    total = sum(counts.values())
    inclusive = rollup_by_class(counts)
    grounded_incl = rollup_by_class({c: grounded.get(c, 0) for c in counts})
    dir_of = {d: e for e, d in CLASS_DIRS.items()}

    def rows(page):
        html = (repo_root / "pages" / f"{page}.html").read_text(encoding="utf-8")
        for row in re.findall(r"<tr[^>]*>.*?</tr>", html, re.S):
            slug = re.search(r"class/([a-z-]+)\.html", row)
            if not slug:
                continue
            yield slug.group(1), [int(n) for n in
                                  re.findall(r'class="num">(\d+)</td>', row)], row

    seen = 0
    for slug, nums, row in rows("index"):
        expected = inclusive[dir_of[slug]]
        assert nums[0] == expected, f"index {slug}: shows {nums[0]}, corpus says {expected}"
        bar = re.search(r"width:(\d+)%", row)
        assert bar and int(bar.group(1)) == round(100 * expected / total), (slug, row[:120])
        seen += 1
    assert seen >= 2, "index listed no classes; this test guards nothing"

    for slug, nums, _row in rows("browse"):
        enum = dir_of[slug]
        assert nums[0] == inclusive[enum], f"browse {slug} records"
        assert nums[1] == grounded_incl[enum], (
            f"browse {slug} grounded: shows {nums[1]}, corpus says {grounded_incl[enum]}")


def test_a_subclass_row_is_placed_and_labelled_under_its_own_parent(repo_root):
    """Sorted by directory name, the indented row landed after "antifungal", so
    the note saying it is "already counted in the row above it" pointed at the
    wrong row — the page asserted antimycobacterials were antifungals.

    Also asserts the relationship is in the row TEXT. An indent plus an
    aria-hidden glyph conveys nothing to a screen reader, and is wrong the
    moment the order changes again.
    """
    import re
    import sys

    sys.path.insert(0, str(repo_root / "scripts"))
    sys.path.insert(0, str(repo_root / "src"))
    from seed_from_sources import CLASS_DIRS, class_parents

    parents = {CLASS_DIRS[c]: CLASS_DIRS[p] for c, p in class_parents().items()
               if c in CLASS_DIRS and p in CLASS_DIRS}
    assert parents, "no hierarchy declared; this test guards nothing"

    for page in ("index", "browse"):
        html = (repo_root / "pages" / page).with_suffix(".html").read_text(encoding="utf-8")
        order, texts = [], {}
        for row in re.findall(r"<tr[^>]*>.*?</tr>", html, re.S):
            slug = re.search(r"class/([a-z-]+)\.html", row)
            if slug:
                order.append(slug.group(1))
                texts[slug.group(1)] = row
        for child, parent in parents.items():
            if child not in order or parent not in order:
                continue
            assert order.index(child) == order.index(parent) + 1, (
                f"{page}: {child} is not immediately after {parent} — the "
                f'"counted in the row above" note points at {order[order.index(child) - 1]}')
            assert f"subclass of {parent}" in texts[child].lower(), (
                f"{page}: {child}'s row does not say it is a subclass in its text")


# Files scanned for numeric claims about the corpus. Not only .md: the stale
# "33 roles / 433 records" that prompted this lived in a TSV, and the registry
# above is six ENTRIES across two distinct files — so the hole was wider than
# "six markdown files" suggested, and included the file a curator reads to
# choose the next data source.
# The dated corpus audit records an earlier snapshot. Scan current guides
# automatically, including new ones, without exempting individual old counts.
CLAIM_FILES = [
    "README.md", "NEXT_TASKS.md", "CLAUDE.md", "ATTRIBUTION.md",
    "curation/source_queue.tsv", "history/README.md",
    *(f"docs/{p.name}" for p in sorted((REPO_ROOT / "docs").glob("*.md"))
      if p.name != "YAML_CORPUS_AUDIT_2026-08-30.md"),
]

# A number followed by a corpus noun. Deliberately narrow: this is a tripwire for
# claims about how much the corpus holds, not a general numeral checker.
CLAIM_SHAPE = (
    r"(?<![\d,.])(\d[\d,]{1,6})(?:\*\*)?\s+"
    # "32 of them", "265 of the 286 records" — the original stale figure had no
    # noun after the number at all, so requiring one let half the defect this
    # test was written for re-land undetected.
    r"(?:of\s+(?:them\b|the\s+\d[\d,]*\s+)|"
    r"(?:records?|roles?|compounds?|structures?|concepts?|antibiotics|antimicrobials|molecules|classes)\b)"
)

# Claims that are NOT statements about the corpus as it stands, each with the
# reason it is exempt. A bare allowlist of numbers would go stale silently; these
# are matched as whole phrases so a changed sentence stops being exempt.
CLAIM_EXEMPTIONS = {
    # Narrative about something that HAPPENED, not a current quantity.
    "115 record pages disappeared": "history: a past incident, not a live count",
}


def test_no_unregistered_numeric_claim_about_the_corpus(repo_root, records):
    """A tripwire for figures nobody registered.

    `NUMERIC_CLAIMS` only catches a claim someone remembered to add to it, which
    is exactly how `curation/source_queue.tsv` came to say the map covers "33
    roles" giving "433 records a mode of action" while the corpus held 32 and
    417 — in the file a curator reads to choose the next data source, unguarded
    because the registry lists markdown by name.

    This asserts the complement: every number-plus-corpus-noun in the scanned
    files must equal something the corpus can actually produce, or be exempt
    with a stated reason.

    WHAT IT CANNOT DO, stated because the first version of this docstring
    oversold it. Membership is tested against the UNION of the derived
    quantities, so a wrong figure that happens to equal an unrelated one passes:
    "giving 2,923 records a mode of action" is wrong and would survive, because
    2,923 is the record total. This is a TRIPWIRE for figures that match nothing,
    not a verifier. Checking a figure against the quantity its sentence actually
    asserts needs NUMERIC_CLAIMS above, which is why the mapped-role source_queue
    claim is registered there rather than left to this.
    """
    import re
    import sys

    import yaml

    sys.path.insert(0, str(repo_root / "scripts"))
    sys.path.insert(0, str(repo_root / "src"))

    records = [doc for _, doc in records]
    conf = yaml.safe_load((repo_root / "conf" / "sources.yaml").read_text(encoding="utf-8"))

    from collections import Counter
    classes = Counter(r["antimicrobial_class"] for r in records)
    scopes = Counter(r.get("mode_of_action_target_scope")
                     for r in records if r.get("mode_of_action"))

    derivable = {len(records), len(classes)}
    # The bold corroboration count in README groups records by their sources.
    derivable.update(Counter(frozenset(c["source"] for c in r["source_concepts"])
                             for r in records).values())
    derivable |= set(classes.values()) | set(scopes.values())
    derivable.add(sum(1 for r in records if r.get("mode_of_action")))
    from curation_worklist import seeded_mechanism_view
    seeded_view = seeded_mechanism_view()
    derivable.add(sum(bool(item.get("mode_of_action")) for item in seeded_view.values()))
    for scope in ("MICROBIAL_TARGET", "HOST_SHARED_TARGET"):
        derivable.add(sum(item.get("mode_of_action_target_scope") == scope
                          for item in seeded_view.values()))
    derivable.add(len(set(conf.get("role_to_mode_of_action") or {})
                      | set(conf.get("role_to_mode_of_action_eukaryotic") or {})))
    for field in ("molecular_targets", "resistance_mechanisms", "producer_organisms",
                  "activity_spectrum", "causal_graphs", "evidence", "discussions"):
        derivable.add(sum(1 for r in records if r.get(field)))
    for status in ("EXACT", "MINTED"):
        derivable.add(sum(1 for r in records if r.get("grounding_status") == status))
    # Records carrying CARD-SOURCED mechanism evidence — the README's own
    # definition, which is narrower than "has any mechanism item".
    card_marker = "CARD/ARO asserts"

    def card_sourced(record):
        for field in ("molecular_targets", "resistance_mechanisms"):
            for item in (record.get(field) or []):
                for evidence in (item.get("evidence") or []):
                    if card_marker in str(evidence.get("notes") or ""):
                        return True
        return False

    derivable.add(sum(1 for r in records if card_sourced(r)))
    derivable.add(sum(1 for r in records
                      if r.get("molecular_targets") or r.get("resistance_mechanisms")))
    derivable.add(sum(1 for r in records
                      if "belongs to an" in str(r.get("mode_of_action_notes") or "")))
    # Records in a class that carry no general antibacterial role — the
    # "76 of the 78" claim about antimycobacterials.
    for klass in classes:
        derivable.add(sum(1 for r in records if r["antimicrobial_class"] == klass
                          and "CHEBI:33282" not in (r.get("activity_roles") or [])))
    # Inventory sizes, and the structureless concepts the worklist reports.
    for name in ("aro_antibiotics", "chebi_antimicrobials", "chebi_role_names",
                 "aro_resistance_edges", "aro_target_edges"):
        path = repo_root / "data" / "raw" / f"{name}.tsv"
        if path.exists():
            derivable.add(sum(1 for _ in path.open(encoding="utf-8")) - 1)
    from curation_worklist import no_structure_queue, producer_candidate_queue
    derivable.add(len(no_structure_queue()))
    # The producer-candidate queue's size, quoted in docs/HARMONIZATION.md.
    derivable.add(len(producer_candidate_queue(records)))
    # ...and the subset whose phrase is followed by a parseable binomial.
    derivable.add(sum(1 for row in producer_candidate_queue(records)
                      if "(no binomial)" not in row["hint"]))
    # Seeded producer assertions by whether their link evidence singles out the
    # compound. docs/CURATION.md quotes the inherited share, and a reseed that
    # moves it must move the sentence too (#206).
    producers = [item for r in records for item in (r.get("producer_organisms") or [])
                 if item.get("source") == "MIBIG"]
    derivable.add(len(producers))
    derivable.add(sum(1 for r in records if r.get("producer_organisms")))
    derivable.add(sum(1 for r in records if any(
        item.get("source") == "MIBIG" for item in (r.get("producer_organisms") or []))))
    for scope in ("COMPOUND_SPECIFIC", "CLUSTER_INHERITED"):
        derivable.add(sum(1 for item in producers
                          if item.get("link_evidence_scope") == scope))

    unregistered: list[str] = []
    used_exemptions: set[str] = set()
    for name in CLAIM_FILES:
        path = repo_root / name
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for match in re.finditer(CLAIM_SHAPE, text):
            # The surrounding line, so an exemption is tied to ITS sentence. The
            # first version compared only the matched "57 records", so
            # `phrase in ex` exempted that number in ANY sentence in ANY scanned
            # file — the opposite of the phrase-matching it claimed.
            line_start = text.rfind("\n", 0, match.start()) + 1
            line_end = text.find("\n", match.end())
            line = re.sub(r"\s+", " ", text[line_start:line_end if line_end != -1 else None])
            if any(ex in line for ex in CLAIM_EXEMPTIONS):
                used_exemptions.update(ex for ex in CLAIM_EXEMPTIONS if ex in line)
                continue
            value = int(match.group(1).replace(",", ""))
            if value not in derivable:
                phrase = re.sub(r"\s+", " ", match.group(0))
                unregistered.append(
                    f"{name}: {phrase!r} in {line.strip()[:90]!r} — "
                    f"no derived quantity equals {value}")
    assert unregistered == [], unregistered

    # A dead exemption is a rule nobody can see is gone, the way a dead
    # NUMERIC_CLAIMS row would be.
    dead = sorted(set(CLAIM_EXEMPTIONS) - used_exemptions)
    assert dead == [], f"exemptions that match nothing any more: {dead}"


def test_generated_corpus_stats_name_the_counts_they_compute(repo_root):
    """Curated targets must not be mislabeled as resistance evidence."""
    import sys

    sys.path.insert(0, str(repo_root / "scripts"))
    from check_docs import corpus_stats, render_block

    block = render_block(corpus_stats())
    assert "With target or resistance evidence" in block
    assert "With resistance evidence" not in block
    assert "carry a mode of action" in block


def test_the_published_page_shows_the_method_wording_and_the_scope(repo_root):
    """A map test cannot see the template.

    Reverting the producer cell to the raw enum values and re-rendering leaves
    the map assertion and `render_pages --check` both green, so the wording
    regression the enum conversion introduced in #211 could re-land unseen.
    This reads the committed page.
    """
    page = (repo_root / "pages" / "antibacterial" / "erythromycin-a.html").read_text(
        encoding="utf-8")
    assert "Knock-out studies" in page
    assert "Gene expression correlated with compound production" in page
    assert "KNOCK_OUT_STUDIES" not in page
    # And the scope reaches the reader. Deleting the pill from the template and
    # re-rendering left the whole suite green, including this test, because it
    # asserted only the wording -- so the PR's headline deliverable could be
    # dropped from the site by one edit (#206).
    assert "cluster inherited" in page
    specific = (repo_root / "pages" / "antibacterial" / "vancomycin.html").read_text(
        encoding="utf-8")
    assert "compound specific" in specific


def test_numeric_claim_boundaries(tmp_path, monkeypatch):
    import pytest

    module = sys.modules[__name__]
    monkeypatch.setattr(module, "_derived", lambda *args: {"total": 42})
    for name, contents, matches in [
        ("queue.tsv", "a\t42\nrecords\tb", False),
        ("queue.tsv", "a\t42\trecords", False),
        ("queue.tsv", "a\t42 records\nb\tother", True),
        ("guide.md", "42\n   records", True),
    ]:
        (tmp_path / name).write_text(contents, encoding="utf-8")
        monkeypatch.setattr(module, "NUMERIC_CLAIMS", [(name, "{} records", "total")])
        if matches:
            test_numeric_claims_in_prose_match_the_corpus(tmp_path, [])
        else:
            with pytest.raises(AssertionError, match="no longer contains"):
                test_numeric_claims_in_prose_match_the_corpus(tmp_path, [])


def test_derived_uses_supplied_records_and_source_mechanisms(repo_root, monkeypatch):
    sys.path.insert(0, str(repo_root / "scripts"))
    import curation_worklist

    monkeypatch.setattr(curation_worklist, "seeded_mechanism_view", lambda: {})
    supplied = [(Path("example.yaml"), {"mode_of_action": "curated",
                                        "producer_organisms": [{"source": "MIBIG"}]})]
    counts = _derived(repo_root, supplied)
    assert counts["moa_records"] == 0
    assert counts["producer_records"] == counts["mibig_producer_items"] == 1


def test_producer_table_description_is_unique_and_explains_shared_evidence(repo_root):
    from jinja2 import Environment, FileSystemLoader

    env = Environment(loader=FileSystemLoader(repo_root / "src/antibioticmech/templates"),
                      autoescape=True)
    producer = {"taxon_id": "NCBITaxon:123", "taxon_label": "Example species",
                "link_evidence": ["EXAMPLE"], "link_evidence_labels": ["Example"],
                "link_evidence_scope": "CLUSTER_INHERITED"}
    page = env.get_template("record.html").render(
        r={"label": "Example", "producer_organisms": [producer]}, root="../", stats={})
    assert "cluster inherited" in page
    table = re.search(r'<table[^>]*aria-describedby="([^"]+)"[^>]*>\s*'
                      r'<caption>(.*?)</caption>', page, re.S)
    assert table
    description, caption = table.groups()
    assert caption.startswith("Producer organisms")
    assert "An empty cell in Cluster link evidence does not mean weaker support." in caption
    assert "Evidence" in caption and "curator-authored" in caption
    assert page.count("weaker support") == 1
    assert page.count(f'id="{description}"') == 1
    explanation = re.search(rf'<p[^>]*id="{re.escape(description)}"[^>]*>(.*?)</p>', page, re.S)
    assert explanation and "the evidence is marked inherited" in explanation.group(1)


def test_antiseptic_fallback_explains_the_role_priorities(repo_root):
    import yaml

    config = (repo_root / "conf/sources.yaml").read_text(encoding="utf-8")
    roles = yaml.safe_load(config)["role_to_class"]
    note = config.split("# ARO GROUP-NAMING TERM", 1)[1].split("\naro_group_terms:", 1)[0]
    assert "nothing turns on" not in note
    for role in ("CHEBI:33282", "CHEBI:48219"):
        row = roles[role]
        assert f"{row['class']} (priority {row['priority']})" in note


def test_reseed_guide_explains_per_download_dates_for_chebi_and_aro(repo_root):
    guide = (repo_root / "docs/CURATION.md").read_text(encoding="utf-8")
    section = guide.split("## Reading a reseed event\n", 1)[1].split("\n## ", 1)[0]
    paragraph = " ".join(section.strip().split("\n\n", 1)[0].split())
    assert "MIBiG" not in paragraph and "FDA" not in paragraph
    assert "all manifested downloads" not in paragraph.replace("*", "")
    for term in ("ChEBI files", "ARO", "`aro.obo`", "`retrieved_on`", "UTC", "oldest date",
                 "legacy manifests"):
        assert term in paragraph


def test_history_guide_checks_both_kinds_of_reference(repo_root, monkeypatch):
    import pytest

    guide = "history/README.md"
    assert guide in DOC_FILES
    read_text = Path.read_text
    for broken, check in [
        ("scripts/missing_history_script.py", test_every_referenced_script_exists),
        ("just missing-history-recipe", test_every_referenced_just_target_exists),
    ]:
        def inject(path, *args, reference=broken, **kwargs):
            return reference if path == repo_root / guide else read_text(path, *args, **kwargs)

        with monkeypatch.context() as patch:
            patch.setattr(Path, "read_text", inject)
            with pytest.raises(AssertionError, match=re.escape(f"{guide}: {broken}")):
                check(repo_root)


def test_numeric_tripwire_covers_current_guides_and_formatted_totals():
    for guide in ("docs/ACTIVITY_COLLECTIONS.md", "docs/NCBI_AST_INVENTORY.md", "history/README.md"):
        assert guide in CLAIM_FILES
    assert "docs/YAML_CORPUS_AUDIT_2026-08-30.md" not in CLAIM_FILES
    assert not re.search(CLAIM_SHAPE, "144 antibiotic labels")
    for phrase in ("**433** records", "2,999 antibiotics", "99 antimicrobials",
                   "12 classes", "5,000 molecules"):
        assert re.search(CLAIM_SHAPE, phrase).group(1) == phrase.replace("*", "").split()[0]


def test_refiling_guide_explains_the_conditional_mechanism(repo_root):
    import yaml

    sys.path.insert(0, str(repo_root / "scripts"))
    from seed_from_sources import mode_of_action_from_roles

    conf = yaml.safe_load((repo_root / "conf/sources.yaml").read_text())
    role = "CHEBI:25355"  # myxothiazole
    assert mode_of_action_from_roles([role], conf, {}, "ANTIBACTERIAL") is None
    value, _, scope = mode_of_action_from_roles([role], conf, {}, "ANTIFUNGAL")
    guide = (repo_root / "docs/CURATION.md").read_text()
    section = guide.split("**A moved record keeps its curation.**")[1].split("- **", 1)[0]
    for term in ("role_to_mode_of_action_eukaryotic", role, value, scope, "ANTIPROTOZOAL"):
        assert term in section
