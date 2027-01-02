#!/usr/bin/env python3
"""Prove data/antibiotics/ is exactly what the seed inventories produce.

Schema validation checks each record's *shape*. It cannot see that a record was
hand-edited into a plausible but unsourced claim, that a structure was swapped,
or that a file survived a source concept's removal. This rebuilds the corpus in
memory from the committed inventories and compares it byte-for-byte with what is
on disk.

    python scripts/verify_corpus.py            # whole corpus
    python scripts/verify_corpus.py --summary  # counts only

Exit status is 1 on any drift. The seeded fields are the ones compared; curated
fields a seeder never writes in full (causal_graphs, curator-owned
activity_spectrum rows, curator-owned producer_organisms, curator-owned
genotype_resistance_score_rules, clinical_status, discussions, datasets, curator
evidence, and curation_history beyond the seed event) are deliberately NOT
compared, so curation is possible without the check going permanently red. The
source-owned slices of mixed fields are compared separately below.
Curator-owned items are covered by validation and by tests/test_corpus_integrity.py
instead.

`mode_of_action` is NOT one of them. The seeder writes it from ChEBI's mechanism
roles, and it IS compared — together with its notes — for as long as the notes
leave it the seeder's. See `curator_owns_mode_of_action` for who owns what.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from seed_from_sources import (  # noqa: E402
    CONF_PATH,
    RAW_DIR,
    SEEDED_FIELDS,
    assign_slugs,
    attach_aro_mechanism,
    attach_bindingdb_targets,
    attach_cryptic_activity,
    attach_cryptic_memberships,
    attach_fda_clinical_status,
    attach_hivdb_score_rules,
    attach_mibig_producers,
    attach_ncbi_ast_activity,
    attach_phibase_resistance,
    bindingdb_sourced_target_view,
    build_concepts,
    card_sourced_view,
    cryptic_membership_view,
    cryptic_sourced_activity_view,
    curator_owns_mode_of_action,
    download_date,
    fda_sourced_clinical_view,
    flag_structure_collisions,
    hivdb_sourced_score_rule_view,
    load_decisions,
    merge,
    mibig_sourced_producer_view,
    ncbi_ast_sourced_activity_view,
    phibase_sourced_resistance_view,
    read_lockfile,
    record_path,
    seeded_mode_of_action,
    seeded_structural_view,
)

from antibioticmech.activity_collections import load_record  # noqa: E402

# The seeded field list is imported from the seeder so there is one definition
# of what it owns. `molecular_targets` and `resistance_mechanisms` are compared
# separately, because a curator may add items to those lists beside the
# CARD-derived ones; only the CARD-derived view has to reproduce.
#
# `discussions` is deliberately not compared for the same reason: the seeder
# writes structure-collision todos into a list a curator also writes to.
CARD_FIELDS = ["molecular_targets", "resistance_mechanisms"]


def rebuild(*, ncbi_ast_inventory: Path | None = None) -> dict[str, dict]:
    conf = yaml.safe_load(CONF_PATH.read_text(encoding="utf-8"))
    manifest = yaml.safe_load((RAW_DIR / "MANIFEST.yaml").read_text(encoding="utf-8"))
    concepts, chebi_rows = build_concepts(conf, manifest)
    records, _ = merge(concepts, chebi_rows, conf, load_decisions(),
                       manifest.get("retrieved_on", ""))
    attach_aro_mechanism(records, download_date(manifest, "aro.obo"))
    attach_phibase_resistance(records)
    attach_bindingdb_targets(records)
    attach_cryptic_activity(records)
    attach_cryptic_memberships(records)
    attach_ncbi_ast_activity(records, inventory=ncbi_ast_inventory)
    attach_hivdb_score_rules(records)
    attach_mibig_producers(
        records,
        str(manifest.get("sources", {}).get("mibig", {}).get("version", "")),
    )
    attach_fda_clinical_status(records)
    flag_structure_collisions(records, manifest.get("retrieved_on", ""))
    return records


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--summary", action="store_true", help="Print counts, not each difference.")
    parser.add_argument("--max-report", type=int, default=20,
                        help="Stop listing individual differences after N (default 20).")
    args = parser.parse_args()

    expected = rebuild()
    lockfile = read_lockfile()
    slugs = assign_slugs(expected, lockfile)

    corpus_dir = REPO_ROOT / "data" / "antibiotics"
    on_disk = {p for p in corpus_dir.rglob("*.yaml")}
    wanted = {record_path(expected[i], slugs[i]): i for i in expected}

    missing = sorted(set(wanted) - on_disk)
    extra = sorted(on_disk - set(wanted))
    drifted: list[tuple[Path, str]] = []

    for path, identifier in sorted(wanted.items(), key=lambda kv: str(kv[0])):
        if path not in on_disk:
            continue
        actual = load_record(path)
        want = expected[identifier]
        for field in SEEDED_FIELDS:
            if want.get(field) != actual.get(field):
                drifted.append((path, field))
        for field in CARD_FIELDS:
            if card_sourced_view(want, field) != card_sourced_view(actual, field):
                drifted.append((path, field))
        if phibase_sourced_resistance_view(want) != phibase_sourced_resistance_view(actual):
            drifted.append((path, "resistance_mechanisms"))
        if bindingdb_sourced_target_view(want) != bindingdb_sourced_target_view(actual):
            drifted.append((path, "molecular_targets"))
        if cryptic_sourced_activity_view(want) != cryptic_sourced_activity_view(actual):
            drifted.append((path, "activity_spectrum"))
        if cryptic_membership_view(want) != cryptic_membership_view(actual):
            drifted.append((path, "activity_membership_collections"))
        if ncbi_ast_sourced_activity_view(want) != ncbi_ast_sourced_activity_view(actual):
            drifted.append((path, "activity_spectrum"))
        if hivdb_sourced_score_rule_view(want) != hivdb_sourced_score_rule_view(actual):
            drifted.append((path, "genotype_resistance_score_rules"))
        if mibig_sourced_producer_view(want) != mibig_sourced_producer_view(actual):
            drifted.append((path, "producer_organisms"))
        if fda_sourced_clinical_view(want) != fda_sourced_clinical_view(actual):
            drifted.append((path, "clinical_status_assertions"))
        # Which structures are asserted, not what a curator concluded about them.
        if seeded_structural_view(want) != seeded_structural_view(actual):
            drifted.append((path, "structural_observations"))
        actual_clinical = actual.get("clinical_status_assertions") or []
        if (
            any(item.get("source") == "DRUGS_AT_FDA" for item in actual_clinical)
            and not any(item.get("source") != "DRUGS_AT_FDA" for item in actual_clinical)
            and actual.get("clinical_status") != want.get("clinical_status")
        ):
            drifted.append((path, "clinical_status"))
        # mode_of_action the same way: a value that CLAIMS to be seeded — it
        # carries the seeder's note marker — must be what the seeder produces.
        # A curator's own value carries no marker and is theirs to set, so the
        # comparison is keyed on the on-disk side. Without this a hand-edit
        # falsifying a seeded mechanism passed every gate. As with the CARD
        # items, a curator can always take ownership by rewriting the notes;
        # that is a deliberate escape hatch, not a hole.
        if not curator_owns_mode_of_action(actual):
            if seeded_mode_of_action(actual) != seeded_mode_of_action(want):
                drifted.append((path, "mode_of_action"))
            # The note carries the provenance and the cross-activity caveat,
            # which this PR argues is the difference between a useful record and
            # a contradictory one. Uncompared, it could be deleted or its cited
            # role swapped with nothing noticing.
            if actual.get("mode_of_action_notes") != want.get("mode_of_action_notes"):
                drifted.append((path, "mode_of_action_notes"))
            # The target scope is derived from the same roles as the value, so a
            # hand edit that flipped HOST_SHARED_TARGET to MICROBIAL_TARGET would
            # assert selectivity the sources never claimed — the exact failure
            # this field exists to prevent, committed through the field itself.
            #
            # WHAT THIS DOES AND DOES NOT CATCH. It catches a bare edit: flip
            # linezolid's scope and leave the notes alone and this reports drift.
            # It does NOT catch an edit that also claims the field — append one
            # `CURATOR:` sentence and the whole block above is skipped, exit 0.
            # That is the same escape hatch `mode_of_action` has, and it is
            # deliberate: a curator's judgement outranks a ChEBI role. But it
            # means the guarantee is "a hand edit that does not claim the field",
            # not "a hand edit". A commit message on this branch said the latter,
            # which was wrong — see #83.
            if (actual.get("mode_of_action_target_scope")
                    != want.get("mode_of_action_target_scope")):
                drifted.append((path, "mode_of_action_target_scope"))

    unlocked = sorted(set(expected) - set(lockfile))
    stale_lock = sorted(set(lockfile) - set(expected))

    problems = len(missing) + len(extra) + len(drifted) + len(unlocked) + len(stale_lock)
    print(f"records expected: {len(expected)}   on disk: {len(on_disk)}")
    print(f"missing: {len(missing)}   unexpected: {len(extra)}   drifted fields: {len(drifted)}")
    print(f"identifiers absent from PATHS.tsv: {len(unlocked)}   stale lockfile rows: {len(stale_lock)}")

    if problems and not args.summary:
        for path in missing[: args.max_report]:
            print(f"  MISSING   {path.relative_to(REPO_ROOT)}")
        for path in extra[: args.max_report]:
            print(f"  UNEXPECTED {path.relative_to(REPO_ROOT)}")
        for path, field in drifted[: args.max_report]:
            print(f"  DRIFT     {path.relative_to(REPO_ROOT)}: {field}")
        for identifier in unlocked[: args.max_report]:
            print(f"  UNLOCKED  {identifier}")
        for identifier in stale_lock[: args.max_report]:
            print(f"  STALE     {identifier} in PATHS.tsv but not produced")

    if problems:
        print("\ncorpus does not reproduce from data/raw/ plus curator inputs. Fix the "
              "extractor, the seeder, or curation/*.tsv — not the record.", file=sys.stderr)
        return 1
    print("\ncorpus reproduces exactly from data/raw/ plus curator inputs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
