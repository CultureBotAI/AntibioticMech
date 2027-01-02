"""The ARO fallback, and the curated adjudication that keeps it honest.

A CARD concept without a mapped class, role, override or group term
defaults to ANTIBACTERIAL. CARD can name other targets in its definition.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT / "src"))


def _conf():
    return yaml.safe_load((REPO_ROOT / "conf" / "sources.yaml").read_text(encoding="utf-8"))


def test_every_override_names_a_real_aro_concept_and_a_real_class():
    """A dead entry adjudicates nothing and would sit unnoticed; a misspelled
    class would fail validation only once a record happened to reach it."""
    conf = _conf()
    overrides = conf["aro_definition_overrides"]
    assert overrides, "no overrides declared; this test guards nothing"

    with (REPO_ROOT / "data" / "raw" / "aro_antibiotics.tsv").open(encoding="utf-8") as fh:
        known = {row["aro_id"] for row in csv.DictReader(fh, delimiter="\t")}
    dead = sorted(set(overrides) - known)
    assert dead == [], f"overrides for ARO concepts not in the inventory: {dead}"

    schema = yaml.safe_load(
        (REPO_ROOT / "src" / "antibioticmech" / "schema" / "antibioticmech.yaml")
        .read_text(encoding="utf-8"))
    permitted = set(schema["enums"]["AntimicrobialClassEnum"]["permissible_values"])
    assert set(overrides.values()) <= permitted, sorted(set(overrides.values()) - permitted)


def test_the_override_outranks_the_blanket_fallback_but_not_real_evidence():
    """Precedence, asserted rather than described. A curated ARO drug class and
    a ChEBI role are both stronger evidence than an adjudicated definition, and
    must keep winning."""
    from seed_from_sources import classify

    conf = _conf()
    aro_id = "ARO:3009169"                      # triflumizole, adjudicated ANTIFUNGAL

    # No roles, no group-naming drug class: the adjudication decides.
    assert classify([], conf, from_aro=True, aro_ids=(aro_id,)) == "ANTIFUNGAL"

    # An unadjudicated ARO concept still gets the fallback.
    assert classify([], conf, from_aro=True, aro_ids=("ARO:9999999",)) == "ANTIBACTERIAL"

    # A group-naming drug class outranks the adjudication.
    polyene = next(iter(conf["aro_class_to_class"]))
    assert classify([], conf, from_aro=True, aro_class_ids=(polyene,),
                    aro_ids=(aro_id,)) == conf["aro_class_to_class"][polyene]

    # A ChEBI role outranks it too.
    role = next(iter(conf["role_to_class"]))
    assert classify([role], conf, from_aro=True, aro_ids=(aro_id,)) == \
        conf["role_to_class"][role]["class"]

    # Nothing from ARO at all is still UNSPECIFIED, not ANTIBACTERIAL.
    assert classify([], conf, from_aro=False) == "ANTIMICROBIAL_UNSPECIFIED"


def test_no_compound_is_filed_under_two_classes(records):
    """The GENERAL invariant, not the one label that made it visible.

    An earlier version asserted `triflumizole == {"ANTIFUNGAL"}` — a fact about
    the corrected corpus that survives neutering the fix everywhere else, and
    that says nothing about the next compound to arrive under two classes.
    """
    by_label: dict[str, set] = {}
    for _path, record in records:
        by_label.setdefault(record["label"], set()).add(record["antimicrobial_class"])
    split = {label: sorted(classes) for label, classes in by_label.items() if len(classes) > 1}
    assert split == {}, split


def test_the_queue_surfaces_what_is_unadjudicated_and_drops_what_is_not(records):
    """Detection is automatic; assertion is curated. The queue must therefore
    show a candidate no curator has ruled on, and must go quiet once one has —
    otherwise it becomes noise a curator learns to ignore."""
    from curation_worklist import aro_class_queue

    conf = _conf()
    docs = [r for _p, r in records]
    queued = {row["key"] for row in aro_class_queue(docs, conf)}

    adjudicated = {r["identifier"] for r in docs
                   if any(c.get("source_id") in conf["aro_definition_overrides"]
                          for c in (r.get("source_concepts") or []))}
    assert adjudicated, "no record carries an adjudicated ARO concept"
    assert not (queued & adjudicated), sorted(queued & adjudicated)

    # Proof the queue would have CAUGHT them, rather than being quiet for its own
    # reasons: replay the pre-fix state — the adjudicated records back under
    # ANTIBACTERIAL with no override — and require every one to surface.
    # (Stripping the override alone proves nothing: the records on disk now
    # carry the corrected class, so there is no disagreement left to detect.)
    stripped = dict(conf, aro_definition_overrides={}, aro_group_terms={})
    replayed = [dict(r, antimicrobial_class="ANTIBACTERIAL") if r["identifier"] in adjudicated
                else r for r in docs]
    caught = {row["key"] for row in aro_class_queue(replayed, stripped)}
    missed = sorted(adjudicated - caught)
    # ophiobolin A is expected to be caught too: the queue flags it, and a
    # curator then rules that "fungal phytotoxins" names a source, not a target.
    assert missed == [], f"the queue would not have surfaced: {missed}"


def test_each_classification_mechanism_is_load_bearing():
    """Every mechanism this PR adds must change an answer, or it is decoration.

    Three of the four original tests survived replacing the override lookup with
    an empty dict, which is the hollow-guard pattern this repo keeps repeating.
    Each assertion below names the record that would regress.
    """
    from seed_from_sources import classify

    conf = _conf()
    empty_overrides = dict(conf, aro_definition_overrides={})
    empty_parents = dict(conf, aro_group_terms={})
    no_biocide = dict(conf, aro_group_terms={
        k: v for k, v in conf["aro_group_terms"].items() if k != "ARO:3005386"})

    # The definition override decides triflumizole (ARO:3009169); without it the
    # blanket fallback files it ANTIBACTERIAL, contradicting CHEBI:81784.
    assert classify([], conf, from_aro=True, aro_ids=("ARO:3009169",)) == "ANTIFUNGAL"
    assert classify([], empty_overrides, from_aro=True,
                    aro_ids=("ARO:3009169",)) == "ANTIBACTERIAL"

    # The group term decides myxothiazole (parent ARO:3009165), whose definition
    # is pure mechanism and names no group at all.
    assert classify([], conf, from_aro=True, aro_ids=("ARO:3009170",),
                    aro_parent_ids=("ARO:3009165",)) == "ANTIFUNGAL"
    assert classify([], empty_parents, from_aro=True, aro_ids=("ARO:3009170",),
                    aro_parent_ids=("ARO:3009165",)) == "ANTIBACTERIAL"

    # The antiseptic drug class decides thiacalixarene derivatives.
    assert classify([], conf, from_aro=True, aro_class_ids=("ARO:3005386",)) == "BIOCIDE"
    assert classify([], no_biocide, from_aro=True,
                    aro_class_ids=("ARO:3005386",)) == "ANTIBACTERIAL"


def test_a_parent_term_never_overrides_a_chebi_role():
    """Pyrimethamine is the record that decides this map's precedence.

    It is an antimalarial, and CARD files it under "antifungal without defined
    classification". Consulting parents at step 1 — where drug classes sit —
    refiled it ANTIFUNGAL and overrode its correct antiprotozoal role, which is
    the #47 error in a new place. Parents belong below the roles.
    """
    from seed_from_sources import classify

    conf = _conf()
    antiprotozoal = next(r for r, e in conf["role_to_class"].items()
                         if e["class"] == "ANTIPROTOZOAL")
    assert classify([antiprotozoal], conf, from_aro=True, aro_ids=("ARO:3009163",),
                    aro_parent_ids=("ARO:3009165",)) == "ANTIPROTOZOAL"
    # And with no role, the parent is exactly what decides.
    assert classify([], conf, from_aro=True, aro_ids=("ARO:3009163",),
                    aro_parent_ids=("ARO:3009165",)) == "ANTIFUNGAL"


def test_pyrimethamine_is_still_an_antiprotozoal(records):
    """The corpus-level statement of the same thing."""
    filed = {r["antimicrobial_class"] for _p, r in records if r["label"] == "pyrimethamine"}
    assert filed == {"ANTIPROTOZOAL"}, filed


def test_queue_considers_every_record_decided_by_the_fallback(records, monkeypatch):
    import curation_worklist as worklist

    # Make the text filter accept everything to measure just the classifier.
    monkeypatch.setattr(worklist, "DEFINITION_GROUP_HINTS", {"ANY": ".*"})
    docs = [r for _, r in records]
    considered = {row["key"] for row in worklist.aro_class_queue(docs, _conf())}
    cohort = [r for r in docs if r["identifier"] in considered]
    assert len(cohort) == 324
    assert sum(bool(r.get("activity_roles")) for r in cohort) == 69
    assert sum(not r.get("activity_roles") for r in cohort) == 255


def test_the_aro_class_queue_is_not_silently_empty(records):
    """A detector that detects nothing passes every gate.

    Relaxing the match to `filed in named` quieted two records that had become
    correct — and hid nitazoxanide with them, leaving the queue at zero while
    conf still said nitazoxanide was in it. Nothing asserted the LIVE queue: the
    other queue test replays a synthetic pre-fix state, so it stayed green.

    This pins the real contents. If the queue legitimately empties because every
    candidate has been adjudicated, this test should be updated deliberately —
    which is the point.
    """
    import sys
    from pathlib import Path as _P

    sys.path.insert(0, str(_P(__file__).resolve().parent.parent / "scripts"))
    from curation_worklist import aro_class_queue

    queued = {row["label"] for row in aro_class_queue([r for _p, r in records], _conf())}
    assert queued == {"brefeldin A", "clindamycin", "nitazoxanide"}, queued


def test_aro_queue_uses_card_and_only_roles_that_decide_the_class(records):
    from curation_worklist import aro_class_queue

    conf = _conf()
    drug = next(r for _, r in records if r["identifier"] == "CHEBI:48080")
    assert "antifungal" not in drug["definition"].lower()
    assert drug["activity_roles"] == ["CHEBI:33281"]
    row, = aro_class_queue([drug], conf)
    assert row["source_id"] == "ARO:3009176" and "ANTIFUNGAL" in row["hint"]
    assert aro_class_queue([dict(drug, activity_roles=["CHEBI:33282"])], conf) == []
    assert aro_class_queue([dict(drug, activity_roles=[])], conf) == [row]


def test_build_record_uses_the_parent_override_and_mapped_role():
    from seed_from_sources import build_concepts, build_record

    conf = _conf()
    concepts, _ = build_concepts(conf)
    for ids, expected in [
        (["ARO:3009170"], "ANTIFUNGAL"),  # myxothiazole, via a parent
        (["ARO:3009159"], "ANTIFUNGAL"),  # bifonazole, via the definition override
        (["CHEBI:8452", "ARO:3007532"], "ANTIBACTERIAL"),  # 3,6-diaminoacridine
    ]:
        group = [c for c in concepts if c.source_id in ids]
        assert len(group) == len(ids)
        record = build_record(ids[0], "EXACT" if len(group) > 1 else "MINTED", group, conf, "test")
        assert record["antimicrobial_class"] == expected
