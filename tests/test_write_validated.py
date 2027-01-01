"""The write gate: validation before disk, and byte-identical re-emission.

Re-emitting an unchanged record must produce the same bytes. That is what makes
a bulk rewrite safe to review: a script that touches one field produces a
one-field diff instead of burying it in serializer churn.
"""

from __future__ import annotations

import pytest
import yaml

from antibioticmech.validation.write_validated import (
    ValidationFailedError,
    emit_antibiotic_yaml,
    validate_antibiotic,
    write_validated_antibiotic,
)

# The smallest record the schema accepts. It carries a structure, an
# attestation and a grounding status because the corpus's central claim — a
# record IS a chemical structure — is enforced by the write gate, not merely by
# a corpus-wide test.
MINIMAL = {
    "identifier": "CHEBI:42355",
    "label": "erythromycin A",
    "antimicrobial_class": "ANTIBACTERIAL",
    "curation_status": "SEEDED",
    "grounding_status": "EXACT",
    "chemical_structure": {"standard_inchi_key": "ULGZDMOVFRHVEP-RWJQBGPGSA-N"},
    "source_concepts": [{
        "source": "CHEBI",
        "source_id": "CHEBI:42355",
        "source_label": "erythromycin A",
        "minted_identifier": "antibioticmech:chebi-0000000000",
    }],
}


def test_new_record_order_covers_each_schema_field_once(schema_path):
    from antibioticmech.validation.write_validated import NEW_RECORD_KEY_ORDER

    schema = yaml.safe_load(schema_path.read_text())
    fields = schema["classes"]["AntibioticRecord"]["attributes"]
    assert sorted(NEW_RECORD_KEY_ORDER) == sorted(fields)
    assert NEW_RECORD_KEY_ORDER[-1] == "curation_history"


def test_new_record_has_one_order_across_writers_but_replays_keep_theirs(tmp_path):
    doc = dict(MINIMAL, label="Example")
    reverse = dict(reversed(doc.items()))
    expected = emit_antibiotic_yaml(doc)
    assert emit_antibiotic_yaml(reverse, new_record=True) == expected
    path = tmp_path / "fresh.yaml"
    write_validated_antibiotic(reverse, path, new_record=True)
    assert path.read_text() == expected
    assert list(reverse) == list(reversed(doc))

    # Historical snapshots also have a new destination path.
    snapshot = tmp_path / "snapshot.yaml"
    write_validated_antibiotic(reverse, snapshot)
    assert snapshot.read_text() == emit_antibiotic_yaml(reverse) != expected


def test_a_valid_record_is_written(tmp_path):
    path = tmp_path / "erythromycin.yaml"
    write_validated_antibiotic(dict(MINIMAL), path)
    assert yaml.safe_load(path.read_text())["identifier"] == "CHEBI:42355"


def test_source_concept_evidence_is_validated():
    doc = yaml.safe_load(yaml.safe_dump(MINIMAL))
    doc["source_concepts"][0]["source"] = "CURATOR"
    doc["source_concepts"][0]["evidence"] = [{
        "reference": "DOI:10.1000/widget",
        "snippet": "Compound 1 inhibited Bacillus subtilis.",
        "notes": "Table 1 reports the exact structure and activity.",
    }]

    assert not validate_antibiotic(doc)


def test_a_record_without_a_structure_is_rejected(tmp_path):
    """The corpus's central invariant, enforced where CLAUDE.md says every write
    goes: a name is not a structure, and a structureless record must not reach
    disk even if every other field is present."""
    doc = {k: v for k, v in MINIMAL.items() if k != "chemical_structure"}
    with pytest.raises(ValidationFailedError):
        write_validated_antibiotic(doc, tmp_path / "bad.yaml")

    no_key = dict(MINIMAL) | {"chemical_structure": {"smiles": "CCO"}}
    assert validate_antibiotic(no_key)


def test_activity_measurements_without_units_or_assay_are_rejected(tmp_path):
    """A number without a method is not an observation — a schema rule now, not
    only a corpus test, so it holds for the first curated record too."""
    bare_mic = dict(MINIMAL) | {"activity_spectrum": [
        {"taxon_label": "Escherichia coli", "mic_value": 2.0,
         "evidence": [{"reference": "PMID:1"}]}]}
    complete_mic = dict(MINIMAL) | {"activity_spectrum": [
        {"taxon_label": "Escherichia coli", "mic_value": 2.0, "mic_units": "mg/L",
         "assay": "CLSI broth microdilution", "evidence": [{"reference": "PMID:1"}]}]}
    bare_disk = dict(MINIMAL) | {"activity_spectrum": [
        {"taxon_label": "Escherichia coli", "disk_diffusion_value": 18.0,
         "evidence": [{"reference": "PMID:1"}]}]}
    complete_disk = dict(MINIMAL) | {"activity_spectrum": [
        {
            "taxon_label": "Escherichia coli",
            "disk_diffusion_value": 18.0,
            "disk_diffusion_units": "mm",
            "assay": "Kirby-Bauer disk diffusion",
            "evidence": [{"reference": "PMID:1"}],
        }]}

    assert validate_antibiotic(bare_mic)
    assert not validate_antibiotic(complete_mic)
    assert validate_antibiotic(bare_disk)
    assert not validate_antibiotic(complete_disk)


def test_activity_observation_accepts_sample_and_genome_accessions(tmp_path):
    doc = dict(MINIMAL) | {"activity_spectrum": [
        {
            "taxon_label": "Escherichia coli",
            "activity": "RESISTANT",
            "mic_value": 2.0,
            "mic_units": "mg/L",
            "disk_diffusion_value": 18.0,
            "disk_diffusion_units": "mm",
            "disk_diffusion_qualifier": ">=",
            "assay": "broth microdilution",
            "measurement_count": 7,
            "isolate_count": 7,
            "site_count": 2,
            "strain": "AR-0001",
            "biosample_accession": "SAMN11953777",
            "bioproject_accession": "PRJNA123456",
            "pathogen_detection_target_accession": "PDT000001234.1",
            "assembly_accession": "GCF_000005845.2",
            "sra_accessions": ["SRR123456", "SRX123456"],
            "isolation_type": "clinical",
            "isolation_location": "USA",
            "collection_date": "2020",
            "source_create_date": "2020-01-31",
            "host_label": "Homo sapiens",
            "isolation_source": "blood",
            "source": "NCBI_AST",
            "source_version": "2026-09-26",
            "source_retrieved_on": "2026-09-26",
            "source_observation_id": "SAMN11953777|cefepime",
            "evidence": [{"reference": "PMID:1"}],
        }
    ]}
    assert not validate_antibiotic(doc)

    doc["activity_spectrum"][0]["biosample_accession"] = "SAMEA123456"
    assert not validate_antibiotic(doc)


@pytest.mark.parametrize(
    "count_field",
    ["isolate_count", "measurement_count", "site_count"],
)
def test_activity_observation_rejects_nonpositive_group_counts(count_field):
    doc = dict(MINIMAL) | {"activity_spectrum": [
        {
            "taxon_label": "Escherichia coli",
            "activity": "RESISTANT",
            "assay": "broth microdilution",
            "evidence": [{"reference": "PMID:1"}],
            count_field: 1,
        },
    ]}
    assert not validate_antibiotic(doc)

    doc["activity_spectrum"][0][count_field] = 0
    messages = [err.message for err in validate_antibiotic(doc)]

    assert any(count_field in message for message in messages)


def test_activity_observation_rejects_malformed_sample_accessions(tmp_path):
    doc = dict(MINIMAL) | {"activity_spectrum": [
        {
            "taxon_label": "Escherichia coli",
            "assay": "broth microdilution",
            "biosample_accession": "BioSample:SAMN11953777",
            "pathogen_detection_target_accession": "GCF_003123125.1",
            "assembly_accession": "SAMN11953777",
            "evidence": [{"reference": "PMID:1"}],
        }
    ]}
    messages = [err.message for err in validate_antibiotic(doc)]
    assert any("biosample_accession" in message for message in messages)
    assert any("pathogen_detection_target_accession" in message for message in messages)
    assert any("assembly_accession" in message for message in messages)


def test_an_unknown_field_is_rejected_and_nothing_is_written(tmp_path):
    """Closed-mode validation. In LinkML's default open mode this record passes
    and a typo becomes a silently ignored field."""
    path = tmp_path / "bad.yaml"
    doc = dict(MINIMAL) | {"antimicrobal_class": "ANTIBACTERIAL"}
    with pytest.raises(ValidationFailedError):
        write_validated_antibiotic(doc, path)
    assert not path.exists()


def test_a_missing_required_field_is_rejected(tmp_path):
    doc = {k: v for k, v in MINIMAL.items() if k != "curation_status"}
    with pytest.raises(ValidationFailedError):
        write_validated_antibiotic(doc, tmp_path / "bad.yaml")


def test_a_bad_enum_value_is_rejected(tmp_path):
    doc = dict(MINIMAL) | {"antimicrobial_class": "ANTIBIOTIC"}
    with pytest.raises(ValidationFailedError):
        write_validated_antibiotic(doc, tmp_path / "bad.yaml")


def test_a_malformed_curie_is_rejected(tmp_path):
    doc = dict(MINIMAL) | {"xrefs": ["not a curie"]}
    assert validate_antibiotic(doc)


def test_a_malformed_inchikey_is_rejected(tmp_path):
    doc = dict(MINIMAL) | {"chemical_structure": {"standard_inchi_key": "NOTAKEY"}}
    assert validate_antibiotic(doc)


def test_every_committed_record_re_emits_byte_identically(records):
    """Corpus-wide. A record hand-edited into a shape safe_dump would not emit
    breaks this: reformat through the helper rather than loosening the test."""
    drifted = []
    for path, record in records:
        if emit_antibiotic_yaml(record) != path.read_text(encoding="utf-8"):
            drifted.append(path.name)
    assert drifted == [], drifted[:20]
