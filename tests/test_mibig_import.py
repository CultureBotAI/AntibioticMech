"""Acceptance tests for the MIBiG producer import."""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from extract_mibig_producers import (  # noqa: E402
    LINK_EVIDENCE_METHODS,
    link_evidence_methods,
    reviewer_ids,
)


def test_review_filter_ignores_the_migration_placeholder():
    entry = {
        "changelog": {
            "releases": [
                {
                    "entries": [
                        {"reviewers": ["AAAAAAAAAAAAAAAAAAAAAAAA"]},
                        {"reviewers": ["EXPERT-2", "EXPERT-1"]},
                    ]
                }
            ]
        }
    }
    assert reviewer_ids(entry, "AAAAAAAAAAAAAAAAAAAAAAAA") == ["EXPERT-1", "EXPERT-2"]


def _entry(*methods, status="active"):
    return {
        "status": status,
        "loci": [{"evidence": [{"method": method} for method in methods]}],
    }


def test_only_experimental_link_methods_admit_an_entry():
    """The gate is an allow-list, so a predicted link yields no methods at all.

    Deleting the membership test would let ``Homology-based prediction`` through,
    which is the whole distinction the gate exists to draw (#203).
    """
    assert link_evidence_methods(_entry("Knock-out studies")) == ["Knock-out studies"]
    assert link_evidence_methods(_entry("Homology-based prediction")) == []
    assert link_evidence_methods(
        _entry("Synthetic-bioinformatic natural product (syn-BNP)")) == []
    assert link_evidence_methods(
        _entry("Homology-based prediction", "Enzymatic assays")) == ["Enzymatic assays"]
    assert link_evidence_methods({}) == []


def test_the_allow_list_names_no_predictive_method():
    """A method added to the tuple without reading it would land here.

    The list is the admission gate; a predicted or synthetic link is not evidence
    that the named organism makes the compound.
    """
    forbidden = {
        "Homology-based prediction",
        "Synthetic-bioinformatic natural product (syn-BNP)",
    }
    assert forbidden.isdisjoint(LINK_EVIDENCE_METHODS)
    assert len(set(LINK_EVIDENCE_METHODS)) == len(LINK_EVIDENCE_METHODS)


def test_committed_mibig_inventory_is_evidenced_and_carries_no_activity_claims(repo_root):
    path = repo_root / "data" / "raw" / "mibig_producers.tsv"
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    assert len(rows) == 1462
    # Every row states which experiment supports its compound-to-producer link,
    # and every stated method is one the extractor's allow-list admits.
    assert all(row["link_evidence"] for row in rows)
    assert {method for row in rows for method in row["link_evidence"].split("|")} <= set(
        LINK_EVIDENCE_METHODS)
    # The changelog reviewer is retained as provenance but is no longer the gate,
    # so most admitted rows carry no expert review -- and none carries the
    # placeholder that made the old gate look stricter than it was.
    #
    # BOTH sides are asserted. Checking only that some row reads "false" would
    # survive an extractor that emitted "false" unconditionally: the row count
    # would hold, and `verify-corpus` would hold too because the inventory and
    # the corpus regenerate together (#207).
    assert any(row["expert_reviewed"] == "false" for row in rows)
    assert sum(row["expert_reviewed"] == "true" for row in rows) == 42
    assert all(bool(row["reviewer_ids"]) == (row["expert_reviewed"] == "true")
               for row in rows)
    assert all("AAAAAAAAAAAAAAAAAAAAAAAA" not in row["reviewer_ids"] for row in rows)
    assert all(row["primary_reference"] for row in rows)
    assert "bioactivity" not in {column.lower() for column in rows[0]}
    assert "mic" not in {column.lower() for column in rows[0]}


def test_only_exact_one_to_one_structure_matches_are_seeded(records):
    claims = {
        (record["identifier"], producer["biosynthetic_gene_cluster"])
        for _, record in records
        for producer in record.get("producer_organisms") or []
        if producer.get("source") == "MIBIG"
    }
    # The three matches the reviewer-field gate found are still here; widening
    # the gate to MIBiG's own link evidence added the rest (#203).
    assert {
        ("CHEBI:60821", "BGC0000432"),
        ("CHEBI:60828", "BGC0000432"),
        ("CHEBI:28001", "BGC0000455"),
    } <= claims
    assert len(claims) == 184
    # BGC0000311 balhimycin shares only a connectivity block with a corpus
    # record, so it must stay out. This does NOT guard the stereochemistry gate,
    # whatever its old comment claimed: balhimycin has no exact key match at all,
    # so deleting that gate would not admit it (#210).
    assert all(bgc != "BGC0000311" for _, bgc in claims)
    # Patulin does have one exact corpus match and is kept out only because
    # MIBiG's SMILES leaves stereochemistry unassigned. Deleting the stereo
    # check admits it, measured: the count above then reads 72, and it fires
    # first. The value of naming patulin is that it survives a count update,
    # which is how the balhimycin line came to guard nothing.
    assert all(bgc != "BGC0000120" for _, bgc in claims)
    # ...and the preconditions, or this is another negative assertion that
    # passes vacuously the day MIBiG drops the entry, resolves its
    # stereochemistry, or the corpus loses the record it matches (#210).
    import csv

    path = Path(__file__).resolve().parents[1] / "data" / "raw" / "mibig_producers.tsv"
    with path.open(newline="", encoding="utf-8") as handle:
        patulin = [row for row in csv.DictReader(handle, delimiter="\t")
                   if row["mibig_accession"] == "BGC0000120"]
    assert patulin, "BGC0000120 left the inventory; this tripwire now guards nothing"
    assert all(row["stereo_complete"] == "false" for row in patulin)
    keys = {row["standard_inchi_key"] for row in patulin}
    matches = [record for _, record in records
               if (record.get("chemical_structure") or {}).get("standard_inchi_key") in keys]
    assert len(matches) == 1, "patulin no longer has exactly one exact corpus match"


def test_the_four_copies_of_the_vocabulary_cannot_drift_apart():
    """One vocabulary, copied into four files, asserted to agree.

    The extractor gates on MIBiG's raw strings, the seeder maps them to schema
    values, the schema declares what a record may hold, and the site maps them
    back to the source's wording for a reader. Adding a term to any one alone
    silently drops producer evidence, writes a value closed-schema validation
    rejects, or reworks the wording on a published page, so the agreement is the
    thing worth asserting -- not any one list's contents.
    """
    import yaml

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from seed_from_sources import MIBIG_LINK_EVIDENCE_METHODS

    assert set(MIBIG_LINK_EVIDENCE_METHODS) == set(LINK_EVIDENCE_METHODS)

    schema = yaml.safe_load(
        (Path(__file__).resolve().parents[1] / "src" / "antibioticmech" / "schema"
         / "antibioticmech.yaml").read_text(encoding="utf-8"))
    permissible = set(schema["enums"]["LinkEvidenceMethodEnum"]["permissible_values"])
    assert set(MIBIG_LINK_EVIDENCE_METHODS.values()) == permissible
    # Distinct, or two source terms could be collapsed onto one value and the
    # orphaned value deleted, leaving both set equalities true while the corpus
    # recorded one method where the source recorded two (#229).
    assert len(set(MIBIG_LINK_EVIDENCE_METHODS.values())) == len(MIBIG_LINK_EVIDENCE_METHODS)
    # Each schema value quotes the MIBiG term it stands for, so the mapping can
    # be checked against the source without reading the seeder.
    for raw, value in MIBIG_LINK_EVIDENCE_METHODS.items():
        described = schema["enums"]["LinkEvidenceMethodEnum"]["permissible_values"][value]
        assert raw in described["description"], (value, raw)

    # The site shows the source's wording, so its label map is a fourth copy of
    # the same vocabulary and drifts the same way. It must render each value as
    # the exact term the source used, or the page quietly reworded the evidence.
    from render_pages import LINK_EVIDENCE_LABELS

    assert {v: k for k, v in MIBIG_LINK_EVIDENCE_METHODS.items()} == LINK_EVIDENCE_LABELS


def test_an_unmapped_method_raises_rather_than_yielding_no_evidence():
    """Dropping it would publish a weaker claim instead of an unhandled one."""
    import pytest

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from seed_from_sources import mibig_link_evidence

    assert mibig_link_evidence("Knock-out studies") == ["KNOCK_OUT_STUDIES"]
    # Sorted and deduplicated, so a re-seed of unchanged data stays byte-identical
    # however the source happened to order or repeat the methods.
    assert mibig_link_evidence("Knock-out studies|Enzymatic assays|Knock-out studies") == [
        "ENZYMATIC_ASSAYS", "KNOCK_OUT_STUDIES"]
    with pytest.raises(KeyError):
        mibig_link_evidence("Some method MIBiG added in 4.1")


def test_link_evidence_scope_reads_the_source_entry_not_the_surviving_rows(records):
    """COMPOUND_SPECIFIC must mean the ENTRY named one compound.

    Counting inventory rows per accession instead would misread 11 rows today:
    an entry whose other compounds had no usable structure leaves one row behind
    and would masquerade as a single-compound entry, publishing shared cluster
    evidence as though it singled this molecule out (#206).
    """
    import csv

    path = Path(__file__).resolve().parents[1] / "data" / "raw" / "mibig_producers.tsv"
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    by_accession = {row["mibig_accession"]: row["entry_compound_count"] for row in rows}
    surviving: dict[str, int] = {}
    for row in rows:
        surviving[row["mibig_accession"]] = surviving.get(row["mibig_accession"], 0) + 1
    # The two readings really do disagree, or this test guards nothing.
    divergent = {a for a, n in by_accession.items() if (n == "1") != (surviving[a] == 1)}
    assert len(divergent) == 11

    # None of the 11 reaches a corpus record today, so scanning the corpus alone
    # cannot tell the two implementations apart: switching the seeder to count
    # surviving rows leaves all 64 published scopes byte-identical. The defect
    # has to be exercised directly, on a row from the divergent set.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from seed_from_sources import attach_mibig_producers

    fixture = next(row for row in rows
                   if row["mibig_accession"] in divergent
                   and row["stereo_complete"] == "true")
    assert surviving[fixture["mibig_accession"]] == 1
    assert fixture["entry_compound_count"] != "1"
    seeded = {"CHEBI:X": {
        "identifier": "CHEBI:X", "label": "t", "curation_history": [],
        "chemical_structure": {"standard_inchi_key": fixture["standard_inchi_key"]}}}
    attach_mibig_producers(seeded, "4.0.1")
    produced = seeded["CHEBI:X"].get("producer_organisms")
    assert produced, "the lane matched nothing; the fixture is wrong, not the code"
    assert produced[0]["link_evidence_scope"] == "CLUSTER_INHERITED", (
        f"{fixture['mibig_accession']} is the only surviving row of an entry naming "
        f"{fixture['entry_compound_count']} compounds; its evidence is inherited")

    seen = 0
    for _, record in records:
        for producer in record.get("producer_organisms") or []:
            if producer.get("source") != "MIBIG":
                continue
            seen += 1
            expected = ("COMPOUND_SPECIFIC"
                        if by_accession[producer["biosynthetic_gene_cluster"]] == "1"
                        else "CLUSTER_INHERITED")
            assert producer.get("link_evidence_scope") == expected, record["identifier"]
    assert seen == 184


def test_a_producer_naming_no_organism_is_refused_and_queued(records, monkeypatch):
    """"uncultured bacterium" answers no question a producer claim asks.

    A genus is the minimum, and an uncultivated symbiont that HAS one stays: the
    refusal must not swallow "uncultured Candidatus Entotheonella sp.", which is
    a real organism identity the corpus should carry.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import seed_from_sources as seed
    from curation_worklist import unnamed_producer_queue
    from seed_from_sources import names_an_organism

    # Change only the label, leaving the evidence and exact structure match intact.
    for label, expected in [("uncultured bacterium", 0), ("Example species", 1)]:
        candidate = _producer_candidate(taxon_label=label)
        record = {"chemical_structure": {"standard_inchi_key": "key"}}
        with monkeypatch.context() as patch:
            patch.setattr(seed, "load_tsv", lambda path, row=candidate: [row])
            counts = seed.attach_mibig_producers({"TEST:1": record}, "test")
        assert counts["matched"] == 1
        assert len(record.get("producer_organisms", [])) == expected
        assert counts["refused_producers"] == 1 - expected

    assert not names_an_organism("uncultured bacterium")
    assert not names_an_organism("Uncultured bacterium")
    assert not names_an_organism("uncultured organism")
    assert not names_an_organism("fungal sp. No.14919")
    assert not names_an_organism("Chloroflexi bacterium TSY")
    assert names_an_organism("Streptomyces sp.")
    assert names_an_organism("Saccharopolyspora erythraea")
    # A culture-status or placement prefix does not stop a name being a name.
    # Reading only the first token refused all four of these, which would have
    # dropped four real genera the day one of them matched a structure (#217).
    assert names_an_organism("uncultured Candidatus Entotheonella sp.")
    assert names_an_organism("uncultured Prochloron sp.")
    assert names_an_organism("[Oscillatoria] sp. PCC 6506")
    # Every label the committed inventory offers is classified deliberately.
    # A predicate that drifted would show up here as a changed refusal set,
    # rather than as producers quietly missing from a later corpus.
    import csv

    path = Path(__file__).resolve().parents[1] / "data" / "raw" / "mibig_producers.tsv"
    with path.open(newline="", encoding="utf-8") as handle:
        labels = {row["taxon_label"] for row in csv.DictReader(handle, delimiter="\t")}
    assert {label for label in labels if not names_an_organism(label)} == {
        # A capitalized taxon that is a PHYLUM, which a genus-shaped test alone
        # accepted. The rank noun beside it is the source saying so.
        "Chloroflexi bacterium TSY",
        "Uncultured bacterium",
        "fungal sp. No.14919",
        "uncultured bacterium",
        "uncultured bacterium AB1650",
        "uncultured bacterium BAC AB649/1850",
        "uncultured bacterium psy1",
        "uncultured organism",
        # The trailing marker also fails the name check. Its container ID
        # already sent this row to the queue.
        "Nocardia arthritidis AUSMDU00012717 Unclassified.",
        # Ambiguous names and designations already refused by the full-label
        # parser. None of these rows passes the structure join below.
        "Agrobacterium fabrum str. C58",
        "Bacillus anthracis str. Ames",
        "Bacillus subtilis subsp. subtilis str. 168",
        "Escherichia coli str. K-12 substr. MG1655",
        "Metschnikowia aff. pulcherrima",
        "Micromonospora carbonacea africana",
        "Moorena bouillonii bAprat14",
        "Nostoc sp. 'Peltigera membranacea cyanobiont'",
        "Pseudanabaena sp. dqh15",
        "Pseudomonas syringae pv. tomato str. DC3000",
        "Sorangium cellulosum So ce56",
        "Stigmatella aurantiaca Sg a15",
    }

    published = {record["identifier"] for _, record in records
                 for producer in record.get("producer_organisms") or []
                 if producer["taxon_id"] == "NCBITaxon:77133"}
    assert published == set()
    # Refused, not lost: the cluster and its citation stay reachable.
    queued = unnamed_producer_queue([record for _, record in records])
    assert len(queued) == 5
    assert {(row["key"], row["source_id"]) for row in queued} == {
        ("CHEBI:156313", "BGC0001336"),
        ("CHEBI:156314", "BGC0001336"),
        ("antibioticmech:curator-c5ee6affaf", "BGC0001875"),
        ("antibioticmech:curator-bd79c24607", "BGC0000223"),
        ("CHEBI:204430", "BGC0000274"),
    }


def test_closed_validation_rejects_a_link_evidence_value_outside_the_vocabulary(repo_root):
    """The slot promised experimental support; now the schema enforces it.

    Before #211 the range was a bare string, so a homology prediction, invented
    text, and an empty list all validated clean -- the promise rested entirely on
    the extractor, and a hand edit or a future lane could break it silently.
    """
    import yaml

    from antibioticmech.validation.write_validated import validate_antibiotic

    path = repo_root / "data" / "antibiotics" / "antibacterial" / "erythromycin-a.yaml"

    def errors(**changes):
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        doc["producer_organisms"][0].update(changes)
        return validate_antibiotic(doc)

    assert errors() == []
    assert errors(link_evidence=["HOMOLOGY_BASED_PREDICTION"])
    assert errors(link_evidence=["TOTALLY_MADE_UP"])
    # MIBiG's own wording is not the corpus vocabulary either, so a lane that
    # forgot to map would fail loudly rather than write prose into the slot.
    assert errors(link_evidence=["Knock-out studies"])
    assert errors(link_evidence_scope="PROBABLY_FINE")


@pytest.mark.parametrize("evidence", [{}, {"link_evidence": None}])
def test_producer_without_methods_neither_needs_nor_accepts_a_scope(evidence):
    from antibioticmech.validation.write_validated import validate_antibiotic

    producer = {"taxon_id": "NCBITaxon:1", "taxon_label": "Example organism", **evidence}
    assert not validate_antibiotic(producer, target_class="ProducerOrganism")
    producer["link_evidence_scope"] = "COMPOUND_SPECIFIC"
    assert validate_antibiotic(producer, target_class="ProducerOrganism")


@pytest.mark.parametrize("scope", [{}, {"link_evidence_scope": "COMPOUND_SPECIFIC"}])
def test_empty_link_evidence_is_invalid_even_with_scope(scope):
    from antibioticmech.validation.write_validated import validate_antibiotic

    producer = {"taxon_id": "NCBITaxon:1", "taxon_label": "Example organism",
                "link_evidence": [], **scope}
    errors = validate_antibiotic(producer, target_class="ProducerOrganism")
    assert any(error.source.validator == "minItems" for error in errors)


def test_evidence_without_a_scope_is_rejected_by_the_schema_rule(repo_root):
    """Deleting the rule must not be a green-gate no-op.

    Verified the gap it closes: with the rule stripped, a producer carrying
    methods and no scope validated clean, and nothing else asserted the pairing
    for a producer that is not MIBiG's (#228).
    """
    import yaml

    from antibioticmech.validation.write_validated import validate_antibiotic

    path = repo_root / "data" / "antibiotics" / "antibacterial" / "erythromycin-a.yaml"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    doc["producer_organisms"][0].pop("link_evidence_scope")
    assert validate_antibiotic(doc)

    # And for a curator-authored producer, which no corpus-integrity test covers
    # because those filter on the MIBiG source marker.
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    doc["producer_organisms"] = [{
        "taxon_id": "NCBITaxon:1", "taxon_label": "Example organism",
        "link_evidence": ["KNOCK_OUT_STUDIES"],
    }]
    assert validate_antibiotic(doc)


def test_the_extractor_counts_source_compounds_including_unusable_ones(tmp_path):
    """Exercises `extract` itself, on a synthetic archive.

    Every other assertion about this column reads the committed inventory, so
    narrowing the count to compounds the extractor could use would stay
    invisible until the next extraction. This builds an entry with three
    compounds of which one has a usable structure, and asserts the surviving row
    still reports three -- the exact shape that would otherwise publish shared
    cluster evidence as compound-specific (#241).
    """
    import io
    import json
    import tarfile

    from extract_mibig_producers import extract

    entry = {
        "accession": "BGC9999999",
        "status": "active",
        "version": "1",
        "quality": "high",
        "loci": [{"evidence": [{"method": "Knock-out studies"}]}],
        "taxonomy": {"ncbiTaxId": 1902, "name": "Streptomyces coelicolor A3(2)"},
        "legacy_references": ["pubmed:1"],
        "compounds": [
            {"name": "no structure at all"},
            {"name": "usable", "structure": "CCO"},
            {"name": "unparseable", "structure": "not a smiles"},
        ],
    }
    payload = json.dumps(entry).encode("utf-8")
    archive = tmp_path / "mibig.tar"
    with tarfile.open(archive, "w") as handle:
        info = tarfile.TarInfo("BGC9999999.json")
        info.size = len(payload)
        handle.addfile(info, io.BytesIO(payload))

    rows, counts = extract(
        archive, {"mibig": {"reviewer_placeholder": "AAAAAAAAAAAAAAAAAAAAAAAA"}})

    assert len(rows) == 1, rows
    assert rows[0]["compound_name"] == "usable"
    assert rows[0]["entry_compound_count"] == "3"
    assert counts["entries_admitted"] == 1


def test_the_inventory_counts_an_entry_s_compounds_not_its_usable_ones(repo_root):
    """The count must survive compounds the extractor could not use.

    Narrowing it to structure-bearing compounds would reproduce the defect #206
    fixed, in the one file the scope test never reads: the inventory would then
    agree with its own row count everywhere and every scope would read
    COMPOUND_SPECIFIC. No test calls the extractor, so this asserts the property
    on the committed inventory instead.
    """
    import csv
    from collections import Counter

    path = repo_root / "data" / "raw" / "mibig_producers.tsv"
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    surviving = Counter(row["mibig_accession"] for row in rows)
    declared = {row["mibig_accession"]: int(row["entry_compound_count"]) for row in rows}
    # Constant within an accession, and never fewer than the rows that survived.
    for row in rows:
        assert int(row["entry_compound_count"]) == declared[row["mibig_accession"]]
        assert declared[row["mibig_accession"]] >= surviving[row["mibig_accession"]]
        assert int(row["compound_index"]) <= declared[row["mibig_accession"]]
    # And it genuinely exceeds the surviving count somewhere, or it is just the
    # row count wearing another name.
    assert sum(1 for a, n in declared.items() if n > surviving[a]) == 22


def test_a_taxon_that_is_a_container_rather_than_an_organism_is_refused():
    """The identifier and the name must agree about what is being claimed.

    BGC0001875 has both a container ID and a trailing marker. Check the
    container independently with a complete label as well (#221).
    """
    import csv

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from seed_from_sources import (
        _NON_ORGANISM_TAXA,
        REFUSED_UNNAMED_PRODUCERS,
        attach_mibig_producers,
        format_mibig_counts,
        names_an_organism,
        producer_refusal_reason,
    )

    # The whole list, not only the entry today's inventory happens to exercise.
    # Removing any of the other thirteen passed every test, because only 12908
    # appears in the data.
    assert set(_NON_ORGANISM_TAXA) == {
        "1", "2", "2157", "2759", "4751", "10239", "12908", "28384",
        "29278", "32630", "32644", "81077", "131567", "408169",
    }

    path = Path(__file__).resolve().parents[1] / "data" / "raw" / "mibig_producers.tsv"
    with path.open(newline="", encoding="utf-8") as handle:
        row = next(r for r in csv.DictReader(handle, delimiter="\t")
                   if r["mibig_accession"] == "BGC0001875")
    assert row["taxon_id"] == "12908"
    label = "Zorvia nivalis strain A2"
    assert names_an_organism(label)
    assert producer_refusal_reason(row["taxon_id"], label)
    assert producer_refusal_reason("405948", label) is None

    seeded = {"CHEBI:X": {
        "identifier": "CHEBI:X", "label": "t", "curation_history": [],
        "chemical_structure": {"standard_inchi_key": row["standard_inchi_key"]}}}
    counts = attach_mibig_producers(seeded, "4.0.1")

    assert "producer_organisms" not in seeded["CHEBI:X"]
    assert counts["refused_producers"] == 1
    assert "refused_producers=1" in format_mibig_counts(counts).split()
    assert any("unclassified sequences" in reason
               for _, _, reason in REFUSED_UNNAMED_PRODUCERS)
    assert producer_refusal_reason(row["taxon_id"], row["taxon_label"])
    assert producer_refusal_reason("405948", "Saccharopolyspora erythraea") is None


def test_the_worklist_reports_exactly_what_the_seeder_refused():
    """Parity over the inventory, not over the corpus.

    The queue restated the seeder's rule and drifted once (#226). A corpus-level
    check cannot catch the next drift: the rows exercising the newer refusal
    reason match no record, so a queue missing that reason entirely produces an
    identical two-row output. Reverting the queue to the old label-only rule
    passed all 16 tests here.

    So every refusable inventory row is given a record to match, and the two are
    then compared. They disagree the moment either stops calling the shared rule.
    """
    import csv

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from curation_worklist import unnamed_producer_queue
    from seed_from_sources import (
        REFUSED_UNNAMED_PRODUCERS,
        attach_mibig_producers,
        producer_refusal_reason,
    )

    path = Path(__file__).resolve().parents[1] / "data" / "raw" / "mibig_producers.tsv"
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    refusable = [row for row in rows
                 if row["link_evidence"] and row["stereo_complete"] == "true"
                 and producer_refusal_reason(row["taxon_id"], row["taxon_label"])]
    assert refusable, "no inventory row is refusable; this test guards nothing"

    # One synthetic record per refusable structure, so every one is reachable.
    corpus = [{"identifier": f"TEST:{index}", "label": f"t{index}",
               "curation_history": [],
               "chemical_structure": {"standard_inchi_key": key}}
              for index, key in enumerate(
                  dict.fromkeys(row["standard_inchi_key"] for row in refusable))]
    seeded = {record["identifier"]: dict(record) for record in corpus}
    attach_mibig_producers(seeded, "4.0.1")
    from_seeder = {(identifier, accession)
                   for identifier, accession, _ in REFUSED_UNNAMED_PRODUCERS}
    from_queue = {(row["key"], row["source_id"]) for row in unnamed_producer_queue(corpus)}
    assert from_seeder == from_queue, from_seeder ^ from_queue


def test_every_seeded_producer_says_which_experiment_supports_it(records):
    """A widened gate must not widen into unevidenced claims.

    Each seeded producer carries the MIBiG methods that admitted its entry, and
    `reviewed` is asserted only where MIBiG records a real expert reviewer -- it
    is no longer a blanket true, which is what made the old flag misleading.
    """
    # The corpus speaks the schema's vocabulary, not MIBiG's wording; the map
    # between them is asserted by test_the_three_vocabularies_cannot_drift_apart.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from seed_from_sources import MIBIG_LINK_EVIDENCE_METHODS

    allowed = set(MIBIG_LINK_EVIDENCE_METHODS.values())
    problems = []
    for _, record in records:
        for producer in record.get("producer_organisms") or []:
            if producer.get("source") != "MIBIG":
                continue
            methods = producer.get("link_evidence") or []
            if not methods or not set(methods) <= allowed:
                problems.append((record["identifier"], methods))
            if "reviewed" in producer and producer["reviewed"] is not True:
                problems.append((record["identifier"], "reviewed present but not true"))
    assert problems == [], problems[:10]
    # And the flag reaches the corpus at all. Without this the extractor could
    # stop emitting expert review entirely and every assertion above would still
    # hold, because absent satisfies "present implies true" (#207).
    reviewed = sum(1 for _, record in records
                   for producer in record.get("producer_organisms") or []
                   if producer.get("source") == "MIBIG" and producer.get("reviewed") is True)
    assert reviewed == 10, reviewed


def test_reseed_replaces_only_the_mibig_owned_producer_slice():
    from seed_from_sources import merge_with_existing

    old_mibig = {
        "taxon_id": "NCBITaxon:1",
        "taxon_label": "old",
        "source": "MIBIG",
        "reviewed": True,
    }
    new_mibig = {
        "taxon_id": "NCBITaxon:2",
        "taxon_label": "new",
        "source": "MIBIG",
        "reviewed": True,
    }
    curated = {
        "taxon_id": "NCBITaxon:3",
        "taxon_label": "curator assertion",
        "reference": "PMID:1",
    }
    base = {
        "identifier": "CHEBI:1",
        "label": "example",
        "antimicrobial_class": "ANTIBACTERIAL",
        "curation_status": "SEEDED",
        "grounding_status": "EXACT",
        "curation_history": [],
    }
    fresh = dict(base) | {"producer_organisms": [new_mibig]}
    existing = dict(base) | {"producer_organisms": [old_mibig, curated]}
    assert merge_with_existing(fresh, existing)["producer_organisms"] == [new_mibig, curated]


def test_context_rank_nouns_do_not_hide_a_named_organism():
    from seed_from_sources import names_an_organism, split_organism_strain

    for name, strain in [
        ("endophytic fungus Aspergillus nidulans", "FGSC A4"),
        ("marine bacterium Streptomyces sp.", "ABC"),
    ]:
        label = f"{name} {strain}"
        assert names_an_organism(label)
        assert split_organism_strain(label) == (name, strain)
    assert not names_an_organism("Chloroflexi bacterium TSY")
    assert not names_an_organism("uncultured bacterium")


def test_name_and_strain_checks_skip_higher_ranks():
    from seed_from_sources import names_an_organism, split_organism_strain

    for rank in ("Fooaceae", "Fooales"):
        label = f"{rank} alpha A1"
        assert not names_an_organism(label)
        assert split_organism_strain(label) == (label, None)
        name = f"{rank} alpha Example speciesname"
        assert names_an_organism(name)
        assert split_organism_strain(f"{name} A1") == (name, "A1")


def _producer_candidate(**overrides):
    return {
        "mibig_accession": "BGC1", "compound_index": "1", "entry_compound_count": "1",
        "compound_name": "example", "entry_version": "1", "entry_quality": "high",
        "link_evidence": "Knock-out studies", "stereo_complete": "true",
        "standard_inchi_key": "key", "taxon_label": "Example species", "taxon_id": "123",
        "primary_reference": "PMID:1", "reference_basis": "first_mibig_legacy_reference",
        **overrides,
    }


@pytest.mark.parametrize("stored_id", ["123", "456"])
def test_imported_producer_does_not_resolve_a_refusal(monkeypatch, stored_id):
    import seed_from_sources as seed
    from curation_worklist import unnamed_producer_queue

    refused = _producer_candidate(taxon_id="123", taxon_label="Zorvia nivalis str. ABC")
    rows = [refused]
    if stored_id != refused["taxon_id"]:
        rows.append(_producer_candidate(taxon_id=stored_id, compound_index="2"))
    monkeypatch.setattr(seed, "load_tsv", lambda path: rows)
    record = {"identifier": "one", "label": "one", "chemical_structure": {"standard_inchi_key": "key"}}
    expected = unnamed_producer_queue([record])
    assert len(expected) == 1 and refused["taxon_label"] in expected[0]["hint"]

    # An old import or an accepted second taxon can share the refused cluster.
    producer = {"source": "MIBIG", "biosynthetic_gene_cluster": "BGC1",
                "taxon_id": f"NCBITaxon:{stored_id}", "reviewed": True}
    record["producer_organisms"] = [producer]
    assert unnamed_producer_queue([record]) == expected
    record["producer_organisms"].append({"biosynthetic_gene_cluster": "BGC1"})
    assert unnamed_producer_queue([record]) == []


def test_producer_rows_share_structure_checks_and_deduplicate_before_refusal(monkeypatch):
    import seed_from_sources as seed
    from curation_worklist import unnamed_producer_queue

    unnamed = _producer_candidate(taxon_label="uncultured bacterium")
    mismatch = _producer_candidate(mibig_accession="BGC2", taxon_id="12908")
    rows = [
        dict(unnamed, compound_index="2"), _producer_candidate(),
        mismatch, dict(mismatch),
        dict(unnamed, mibig_accession="BGC3", link_evidence=""),
        dict(unnamed, mibig_accession="BGC4", stereo_complete="false"),
        dict(unnamed, mibig_accession="BGC5", standard_inchi_key="shared"),
        dict(unnamed, mibig_accession="BGC6", standard_inchi_key="absent"),
    ]
    monkeypatch.setattr(seed, "load_tsv", lambda path: rows)
    records = {name: {"identifier": name, "label": name,
                      "chemical_structure": {"standard_inchi_key": key}}
               for name, key in [("one", "key"), ("two", "shared"), ("three", "shared")]}
    queue = unnamed_producer_queue(list(records.values()))
    counts = seed.attach_mibig_producers(records, "test")
    assert counts == dict(
        matched=4,
        published=1,
        refused_producers=1,
        rejected_no_link_evidence=1,
        ambiguous_stereochemistry=1,
        ambiguous_corpus_identity=1,
        out_of_scope=1,
    )
    # Only the named row with a container ID was refused.
    assert seed.format_mibig_counts(counts) == (
        "MIBiG producers: matched=4 refused_producers=1 published=1 ambiguous=2 out_of_scope=1"
    )
    assert [row["queue"] for row in queue] == ["unnamed-producer"]
    refused = [(key, acc) for key, acc, _ in seed.REFUSED_UNNAMED_PRODUCERS]
    assert [(row["key"], row["source_id"]) for row in queue] == refused == [("one", "BGC2")]
    records["one"]["producer_organisms"].append({"biosynthetic_gene_cluster": "BGC2"})
    assert unnamed_producer_queue(list(records.values())) == []


@pytest.mark.parametrize(
    "label",
    [
        "uncultured bacterium strain Alpha",
        "uncultured bacterium str. Ames",
        "uncultured bacterium Str. Amber",
        "uncultured bacterium sTR. Amber",
        "uncultured bacterium isolate Delta",
        "Marine sediment bacterium XY1",
        "uncultured bacterium Strain Alpha",
        "uncultured organism Isolate: Delta",
        "uncultured bacterium Ames",
        "uncultured bacterium Amber 12",
        "uncultured bacterium Amber clone 12",
        "uncultured bacterium Amber type strain 12",
        "uncultured bacterium Amber from soil",
        "uncultured bacterium Amber serovar 12",
        "uncultured bacterium Amber subsp. minor",
        "uncultured bacterium Amber biovar 12",
        "uncultured bacterium Amber sample 12",
        "uncultured bacterium Amber in soil",
        "bacterium Lincoln",
        "uncultured bacterium Violet type strain R14",
        "uncultured bacterium Violet from a pond",
        "uncultured bacterium Violet serovar 97",
        "uncultured bacterium Violet type-strain R14",
        "uncultured bacterium Violet collected from a pond",
        "uncultured bacterium Violet recovered from sediment",
        "marine bacterium Violet type-strain R14",
        "marine bacterium Violet type strain R14",
        "marine bacterium Violet collected from a pond",
        "marine bacterium Violet serovar 97",
        "marine bacterium Violet sample strain 12",
        "marine bacterium Violet uncultured strain 12",
        "marine bacterium Violet biovar ABC",
        "marine bacterium Violet strain R14",
        "marine bacterium Example alpha",
        "marine bacterium Example alpha strain R14-",
        "marine bacterium Example alpha strain X1 from a pond",
        "marine bacterium Example alpha strain 12 extra",
        "river bacterium Norvella eu strain R14",
        "coastal bacterium Norvella eu serovar Dark R14",
        "uncultured bacterium Violet alpha strain R14",
        "Violet type-strain R14",
        "marine bacterium Fooaceae alpha strain R14",
        "marine bacterium Strain alpha strain R14",
        "marine bacterium Type alpha strain R14",
        "marine bacterium Sample sp. AB 12",
        "marine bacterium From eu strain R14",
        "Norvella aurora strain  R14",
        "marine bacterium Example cf. [Veluna] aurora strain T7",
        "Norvella cf. [Veluna] aurora strain T7",
        "Norvella aff. [Veluna] aurora strain T7",
        "Norvella cf. aurora RX 88",
        "Norvella spp. NX 88",
        "Norvella sp. nov. NX 77",
        "Norvella aurora NX 17 from a pond",
        "Norvella aurora strain",
        "Norvella aurora subsp.",
        "marine bacterium Unnamed sp. strain T7",
        "coastal bacterium Zorvia ssp strain K2",
        "Zorvia unnamed strain K2",
        "[Ssp] nivalis strain X8",
        "Zorvia forma strain K2",
        "Zorvia unassigned strain K2",
        "Zorvia nivalis subsp. cf. Polar X8",
        "Zorvia nivalis subsp. strain X8",
        "Zorvia nivalis subsp. alba var. Ssp. X8",
        "Zorvia nivalis serovar [Unnamed] X8",
        "Zorvia nivalis serovar f strain X8",
        "Zorvia nivalis subsp. F strain X8",
        "Zorvia nivalis var. type-strain X8",
        "Zorvia nivalis subsp. (aff.) X8",
        "Zorvia nivalis strain A2 (from Pond)",
        "Zorvia nivalis strain A2 From Pond",
        "Zorvia nivalis strain A2 (cf. Polar)",
        "Zorvia nivalis strain A2 (From: Pond)",
        "Zorvia nivalis strain A2 (Cf. Polar)",
        "uncultured  bacterium Violet collected from a pond ",
    ],
)
def test_context_and_designations_cannot_supply_a_genus(monkeypatch, label):
    import seed_from_sources as seed
    from curation_worklist import unnamed_producer_queue

    row = _producer_candidate(taxon_id="77133", taxon_label=label)
    monkeypatch.setattr(seed, "load_tsv", lambda path: [row])
    record = {"identifier": "one", "label": "one", "chemical_structure": {"standard_inchi_key": "key"}}
    queue = unnamed_producer_queue([record])
    counts = seed.attach_mibig_producers({"one": record}, "test")
    assert counts["matched"] == 1
    assert counts["published"] == 0
    assert counts["refused_producers"] == 1
    assert not seed.names_an_organism(label)
    assert "producer_organisms" not in record
    assert [(item["queue"], item["source_id"]) for item in queue] == [("unnamed-producer", "BGC1")]
    assert repr(label) in queue[0]["hint"]
    assert seed.split_organism_strain(label) == (label, None)


def test_reserved_words_cannot_fill_any_name_slot(monkeypatch):
    import seed_from_sources as seed
    from curation_worklist import unnamed_producer_queue

    labels = set()
    for word in seed._NAME_MARKERS:
        for prefix in ("", "marine bacterium "):
            labels.add(f"{prefix}{word.capitalize()} alba strain X8")
            labels.add(f"{prefix}Zorvia {word} strain X8")
        for rank in seed._RANK_MARKERS:
            labels.add(f"Zorvia nivalis {rank} {word.upper()}. X8")

    rows = [_producer_candidate(mibig_accession=f"BGC{i}", taxon_label=label)
            for i, label in enumerate(sorted(labels))]
    monkeypatch.setattr(seed, "load_tsv", lambda path: rows)
    record = {"identifier": "one", "label": "one", "chemical_structure": {"standard_inchi_key": "key"}}
    queued = {item["source_id"] for item in unnamed_producer_queue([record])}
    counts = seed.attach_mibig_producers({"one": record}, "test")
    refused = {acc for _, acc, _ in seed.REFUSED_UNNAMED_PRODUCERS}
    assert queued == refused
    for row in rows:
        label = row["taxon_label"]
        assert row["mibig_accession"] in refused, label
        assert seed.split_organism_strain(label) == (label, None)
    assert counts["refused_producers"] == len(labels)
    assert "producer_organisms" not in record


def test_producer_guide_points_to_the_existing_taxdump_reader(repo_root):
    guide = (repo_root / "docs" / "CURATION.md").read_text(encoding="utf-8")
    producers = guide.split("**A producer claim**", 1)[1].split("*Cluster evidence", 1)[0]
    reader = "scripts/evaluate_bindingdb_targets.py"
    assert reader in producers and (repo_root / reader).is_file()
    assert "names.dmp" in producers and "nodes.dmp" in producers


def test_producer_rule_matches_curation_guide(repo_root):
    import seed_from_sources as seed

    guide = (repo_root / "docs" / "CURATION.md").read_text(encoding="utf-8")

    def terms(heading):
        _, marker, body = guide.partition(f"**{heading}.**")
        assert marker, heading
        return re.findall(r"`([^`]+)`", body.split("\n\n", 1)[0])

    assert terms("Genus spelling") == [seed._GENUS_TOKEN.pattern, *seed._HIGHER_RANK_SUFFIXES]
    assert terms("Reserved words") == sorted(seed._NAME_MARKERS)
    assert terms("Lower-case rank nouns") == sorted(seed._RANK_NOUNS)
    assert {s.lower() for s in terms("Status prefixes")} == seed._STATUS_PREFIXES
    assert terms("Rank markers") == ["sp.", *seed._RANK_MARKERS]
    assert seed._is_genus("Zuv") and seed._is_genus("[Zuv]")
    for token in ("Zu", "[Zu]", "zuv", "ZuV", "Zúv", "[Zuv", "Zuv]", "Zuvaceae", "[Zuvales]"):
        assert not seed._is_genus(token), token


@pytest.mark.parametrize("word", ["type", "from", "serovar", "isolate", "subsp", "in"])
def test_designation_or_context_is_not_a_species_epithet(word):
    from seed_from_sources import split_organism_strain

    label = f"Example {word} 12"
    assert split_organism_strain(label) == (label, None)


@pytest.mark.parametrize(("name", "strain"), [
    ("Marine sediment bacterium Example species", "Alpha"),
    ("Example xy", "12"),
    ("marine bacterium Example xy", "12"),
    ("marine bacterium Example alpha", "12"),
    ("Norvella eu", "R14"),
    ("coastal bacterium Norvella eu", "R14"),
    ("Norvella alba-striata", "39"),
    ("Zorvia nivalis subsp. alba", "X8"),
    ("Zorvia nivalis serovar F", "X8"),
    ("Zorvia nivalis serovar Glacier", "NX 17 (QR 39)"),
])
def test_genus_between_context_and_strain_is_kept(monkeypatch, name, strain):
    import seed_from_sources as seed
    from curation_worklist import unnamed_producer_queue

    label = f"{name} strain {strain}"
    row = _producer_candidate(taxon_label=label)
    monkeypatch.setattr(seed, "load_tsv", lambda path: [row])
    record = {"identifier": "one", "label": "one", "chemical_structure": {"standard_inchi_key": "key"}}
    assert unnamed_producer_queue([record]) == []
    assert seed.names_an_organism(label)
    assert seed.split_organism_strain(label) == (name, strain)
    counts = seed.attach_mibig_producers({"one": record}, "test")
    assert counts["published"] == 1
    (producer,) = record["producer_organisms"]
    assert (producer["taxon_label"], producer["strain"]) == (name, strain)


@pytest.mark.parametrize(("name", "code"), [
    ("endophytic fungus Norvella aurora", "NX A4"),
    ("marine bacterium Norvella sp.", "ABC"),
    ("coastal bacterium Norvella sp.", "NW 13"),
    ("Norvella aurora subsp. alba", "NX 17"),
    ("Norvella aurora serovar Dark", "R14"),
    ("uncultured [Norvella] sp.", "R59"),
    ("Norvella sp.", "NQ 781/3"),
    ("Norvella sp.", "No.123"),
    ("Norvella aurora", "NX 17 (QR 39)"),
])
def test_collection_code_after_complete_name(name, code):
    from seed_from_sources import producer_refusal_reason, split_organism_strain

    label = f"{name} {code}"
    assert producer_refusal_reason("77133", label) is None
    assert split_organism_strain(label) == (name, code)
    assert producer_refusal_reason("12908", label)  # Container IDs still veto the name.


def test_strain_abbreviation_does_not_hide_a_preceding_genus(monkeypatch):
    import seed_from_sources as seed
    from curation_worklist import unnamed_producer_queue

    label = "Marine sediment bacterium [Example] species str. Amber"
    row = _producer_candidate(taxon_label=label)
    monkeypatch.setattr(seed, "load_tsv", lambda path: [row])
    record = {"identifier": "one", "label": "one", "chemical_structure": {"standard_inchi_key": "key"}}
    assert unnamed_producer_queue([record]) == []
    counts = seed.attach_mibig_producers({"one": record}, "test")
    assert counts["published"] == 1
    (producer,) = record["producer_organisms"]
    assert producer["biosynthetic_gene_cluster"] == row["mibig_accession"]
    assert (producer["taxon_label"], producer["strain"]) == (
        "Marine sediment bacterium [Example] species", "str. Amber")


@pytest.mark.parametrize("wrong_file", [False, True], ids=["missing", "mismatch"])
def test_taxdump_cli_refuses_before_writing(tmp_path, wrong_file):
    import shutil
    import subprocess

    script = tmp_path / "scripts/inventory_taxonomy.py"
    script.parent.mkdir()
    shutil.copyfile(Path(__file__).resolve().parents[1] / "scripts" / script.name, script)
    raw = tmp_path / "data/raw"
    raw.mkdir(parents=True)
    (tmp_path / "conf").mkdir()
    (tmp_path / "conf/sources.yaml").write_text("bindingdb: {taxdump_archive_name: pinned.zip}")
    digest = "ab" * 32
    url = "https://example.org/taxdmp.zip"
    manifest = raw / "MANIFEST.yaml"
    manifest.write_text(f"downloads:\n  pinned.zip:\n    sha256: {digest}\n    url: {url}\n")
    archive = tmp_path / "input.zip"
    if wrong_file:
        archive.write_bytes(b"not the pinned archive")
    before = manifest.read_bytes()

    result = subprocess.run([sys.executable, str(script), "--taxdump", str(archive)],
                            capture_output=True, text=True, cwd=tmp_path)

    assert result.returncode != 0
    assert not result.stdout and "Traceback" not in result.stderr
    assert "pinned.zip" in result.stderr and digest in result.stderr
    assert url in result.stderr and "docs/CURATION.md" in result.stderr
    assert list(raw.iterdir()) == [manifest] and manifest.read_bytes() == before


def test_taxdump_checks_name_and_genus_ancestry_before_seeding(tmp_path, monkeypatch):
    import hashlib
    import zipfile

    import inventory_taxonomy as taxonomy
    import seed_from_sources as seed
    import yaml
    from curation_worklist import unnamed_producer_queue
    from evaluate_bindingdb_targets import resolve_taxa

    archive = tmp_path / "taxdump.zip"
    with zipfile.ZipFile(archive, "w") as out:
        out.writestr("names.dmp", "123\t|\tExample species\t|\t\t|\tscientific name\t|\n"
                     "123\t|\tOther name\t|\t\t|\tsynonym\t|\n"
                     "124\t|\tExample species\t|\t\t|\tscientific name\t|\n")
        out.writestr("nodes.dmp", "123\t|\t10\t|\tspecies\t|\n10\t|\t124\t|\tgenus\t|\n"
                     "124\t|\t1\t|\tfamily\t|\n1\t|\t1\t|\tno rank\t|\n")
    # BindingDB still resolves synonyms, then reports the scientific name.
    resolved, names, parents = resolve_taxa(archive, {"Other name"})
    assert resolved["other name"] == {123}
    assert names == {123: "Example species"} and parents[123] == 10

    raw = tmp_path / "data/raw"
    raw.mkdir(parents=True)
    (tmp_path / "conf").mkdir()
    (tmp_path / "conf/sources.yaml").write_text("bindingdb: {taxdump_archive_name: taxdump.zip}")
    (raw / "mibig_producers.tsv").write_text("taxon_id\ttaxon_label\n123\tExample species\n"
                                             "124\tExample species\n")
    (raw / "phibase_amr.tsv").write_text("taxon_id\ttaxon_label\n999\tUnknown name\n")
    manifest = raw / "MANIFEST.yaml"
    manifest.write_text("downloads: {taxdump.zip: {sha256: wrong}}")
    with pytest.raises(ValueError, match="SHA-256"):
        taxonomy.extract(tmp_path, archive, dry_run=False)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    manifest.write_text(f"downloads: {{taxdump.zip: {{sha256: {digest}}}}}")
    output = raw / "inventory_taxonomy.tsv"
    taxonomy.extract(tmp_path, archive, dry_run=True)
    assert not output.exists()
    taxonomy.extract(tmp_path, archive, dry_run=False)
    entry = yaml.safe_load(manifest.read_text())["inventories"][output.name]
    assert entry["sha256"] == hashlib.sha256(output.read_bytes()).hexdigest()
    monkeypatch.setattr(seed, "RAW_DIR", raw)
    assert seed.inventory_taxonomy() == {
        "123": ("Example species", "genus_or_below"),
        "124": ("Example species", "no_genus"),
        "999": ("", "unknown"),
    }
    previous = seed.load_tsv
    for taxid, label, allowed in [("123", "Example species", True), ("123", "Other name", False),
                                  ("124", "Example species", False), ("999", "Unknown name", False),
                                  ("567", "New species", False)]:
        row = _producer_candidate(taxon_id=taxid, taxon_label=label)
        with monkeypatch.context() as patch:
            patch.setattr(seed, "load_tsv", lambda path, item=row: [item]
                          if path.name == "mibig_producers.tsv" else previous(path))
            record = {"identifier": "one", "label": "one",
                      "chemical_structure": {"standard_inchi_key": "key"}}
            assert bool(unnamed_producer_queue([record])) != allowed
            counts = seed.attach_mibig_producers({"one": record}, "test")
            assert counts["published"] == allowed
