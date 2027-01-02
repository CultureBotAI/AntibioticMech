# AntibioticMech — individual chemical structures with antimicrobial activity

set positional-arguments := true

schema := "src/antibioticmech/schema/antibioticmech.yaml"
corpus := "data/antibiotics"

default:
    @just --list --unsorted

# Install package + dev tools
install:
    uv sync --extra dev --extra chemical-map

# Generate Pydantic classes from the LinkML schema
gen-schema:
    uv run gen-pydantic {{schema}} > src/antibioticmech/schema/antibioticmech_dataclasses.py

# Show what extraction would produce, without writing (free check before the real run)
extract-inventory-dry:
    uv run python scripts/extract_source_inventory.py --dry-run

# Re-extract data/raw/ from ChEBI and CARD. Only needed when those release;
# the inventories are committed, so seeding, validation and tests all run offline.
extract-inventory *args:
    uv run python scripts/extract_source_inventory.py {{args}}

# Extract experimentally supported MIBiG producer/BGC assertions. RDKit converts upstream
# SMILES to the Standard InChIKey used for the exact corpus join.
extract-mibig *args:
    uv run --extra chemical-map python scripts/extract_mibig_producers.py {{args}}

extract-mibig-dry *args:
    uv run --extra chemical-map python scripts/extract_mibig_producers.py --dry-run {{args}}

# Join Drugs@FDA regulatory tables to exact GSRS/UNII structures.
extract-fda *args:
    uv run --extra chemical-map python scripts/extract_fda_clinical_status.py {{args}}

extract-fda-dry *args:
    uv run --extra chemical-map python scripts/extract_fda_clinical_status.py --dry-run {{args}}

# Evaluate BindingDB's curated-only article export without writing target claims.
evaluate-bindingdb *args:
    uv run --extra chemical-map python scripts/evaluate_bindingdb_targets.py {{args}}

# Extract BindingDB-curated quantitative targets. All four pinned archives are
# explicit arguments so a release refresh cannot silently mix versions.
extract-bindingdb *args:
    uv run --extra chemical-map python scripts/extract_bindingdb_targets.py {{args}}

extract-bindingdb-dry *args:
    uv run --extra chemical-map python scripts/extract_bindingdb_targets.py --dry-run {{args}}

# Extract ChEBI-grounded PHI-base gene--antimicrobial resistance observations.
extract-phibase *args:
    uv run python scripts/extract_phibase_amr.py {{args}}

extract-phibase-dry *args:
    uv run python scripts/extract_phibase_amr.py --dry-run {{args}}

# Census the corpus and audit PHI-base references; offline unless explicitly enabled.
audit-resistance-grounding *args:
    uv run python scripts/audit_resistance_grounding.py {{args}}

# Audit CARD assertions against explicit UniProt reference links (offline by default).
audit-card-grounding *args:
    uv run python scripts/audit_card_grounding.py {{args}}

# Verify HIVDB source-region context without assigning experimental alleles.
audit-hivdb-grounding *args:
    uv run python scripts/audit_hivdb_grounding.py {{args}}

# Bounded citation discovery for ungrounded resistance records; offline by default.
discover-resistance-literature *args:
    uv run python scripts/discover_resistance_literature.py {{args}}

# Expand citation discovery to every record's provenance-bearing names.
discover-resistance-aliases *args:
    uv run python scripts/discover_resistance_aliases.py {{args}}

# Resume citation-only cursor expansion of truncated name searches; offline by default.
expand-resistance-discovery *args:
    uv run python scripts/expand_resistance_discovery.py {{args}}

# Evaluate CRyPTIC phenotypes without attaching name-only drug codes to records.
evaluate-cryptic *args:
    uv run --extra source-ingest python scripts/evaluate_cryptic_activity.py {{args}}

# Recover per-group CRyPTIC source-isolate/sequencing membership without seeding.
evaluate-cryptic-membership *args:
    uv run --extra source-ingest python scripts/evaluate_cryptic_membership.py {{args}}

# Stage normalized membership inputs; --apply requires the staged-cohort review.
extract-cryptic-memberships *args:
    uv run --extra source-ingest python scripts/extract_cryptic_memberships.py {{args}}

# Independently check production membership, optionally against raw files and pages.
audit-cryptic-memberships *args:
    uv run --extra source-ingest python scripts/audit_cryptic_memberships.py {{args}}

# Evaluate Stanford HIVDB hivfacts drugs without seeding resistance assertions.
evaluate-hivdb *args:
    uv run python scripts/evaluate_hivdb_hivfacts.py {{args}}

# Compare AMRFinderPlus families/classes with the committed ARO resistance slice.
evaluate-amrfinder *args:
    uv run python scripts/evaluate_amrfinderplus.py {{args}}

# Download count-checked AST measurements or linked isolate metadata with a checksum manifest.
fetch-ncbi-ast *args:
    uv run python scripts/fetch_ncbi_ast.py {{args}}

# Snapshot NCBI taxonomy lineages for the exact AST report plus the CRyPTIC complex.
fetch-ncbi-ast-taxonomy *args:
    uv run python scripts/ncbi_ast_taxonomy.py {{args}}

# Check repeated genome-target exports against original BioSample antibiograms.
review-ncbi-ast-biosamples *args:
    uv run python scripts/ncbi_ast_biosamples.py {{args}}

# Rebuild the BioSample review and validate all consolidated observations without seeding.
audit-ncbi-ast-biosamples *args:
    uv run python scripts/audit_ncbi_ast_biosamples.py {{args}}

# Exercise full AST record writes and rendering in a private reports/ directory.
audit-ncbi-ast-publication *args:
    uv run python scripts/audit_ncbi_ast_publication.py {{args}}

# Evaluate an NCBI Pathogen Detection AST export and optional curated structure crosswalk.
evaluate-ncbi-ast *args:
    uv run python scripts/evaluate_ncbi_ast.py {{args}}

# Compare rebuilt AST reports with the adopted CRyPTIC phenotype/sample membership.
audit-ncbi-ast-overlap *args:
    uv run --extra source-ingest python scripts/audit_ncbi_ast_overlap.py {{args}}

# Apply the pinned assay review before an AST inventory is eligible for seeding.
review-ncbi-ast *args:
    uv run python scripts/review_ncbi_ast_activity.py {{args}}

# Evaluate BacDive v2 fetch exports without attaching name-only antibiotics to records.
evaluate-bacdive *args:
    uv run python scripts/evaluate_bacdive_activity.py {{args}}

# Find exact-ligand PDB entries that overlap established BindingDB UniProt targets.
evaluate-rcsb-pdb *args:
    uv run python scripts/evaluate_rcsb_pdb.py {{args}}

# Free check: print the PubChem URL for the first molecule needing a structure
extract-pubchem-dry:
    uv run python scripts/enrich_pubchem_structures.py --dry-run

# One real PubChem call — the canary before the batch. `just extract-pubchem-canary ARO:0000018`
extract-pubchem-canary *args:
    uv run python scripts/enrich_pubchem_structures.py --only "$@"

# Fetch structures for every ARO molecule ChEBI does not cover (~270 calls)
extract-pubchem *args:
    uv run python scripts/enrich_pubchem_structures.py {{args}}

# Dry-run the seed: harmonize the inventories and report the record counts that
# WOULD be written, per class. No files touched.
seed:
    uv run python scripts/seed_from_sources.py

# Seed exactly one record end to end and validate it — the canary to run before
# any bulk write. `just seed-canary CHEBI:48923`
seed-canary *args:
    uv run python scripts/seed_from_sources.py --apply --only "$@"

# Write every record under data/antibiotics/<class>/<slug>.yaml.
# Run `just seed` and `just seed-canary` first.
seed-apply *args:
    uv run python scripts/seed_from_sources.py --apply {{args}}

# Validate a single record against the schema
validate file:
    uv run linkml-validate -s {{schema}} --target-class AntibioticRecord {{file}}

# Validate every record. Delegates to validate-strict (closed mode: unknown
# fields are errors, not silently accepted as in linkml-validate's open mode).
validate-all *args:
    @just validate-strict {{args}}

# Strict in-process validation in closed mode. Emits
# reports/instance_validation_failures.tsv and exits 1 on any ERROR.
validate-strict *args:
    uv run python scripts/validate_strict.py {{args}}

# Check source concept and structural class names against the local ChEBI and ARO inventories.
# Use --report reports/id_label_drift.tsv for a non-blocking baseline.
validate-id-labels *args:
    uv run python scripts/validate_id_label_correspondence.py {{args}}

# Verify data/antibiotics/ is exactly what data/raw/ produces. Schema validation
# checks each record's shape but not its content; without this a hand-edited or
# drifted record passes every other check.
verify-corpus *args:
    uv run python scripts/verify_corpus.py {{args}}

# The curation backlog: source concepts with no structure, records with no
# mechanism, and minted identities that still need a grounding decision.
worklist *args:
    uv run python scripts/curation_worklist.py {{args}}

# Every unsigned record, ordered by its next evidence-review gate. The TSV is
# a restartable checkpoint; literature references in it are discovery leads.
review-queue *args:
    uv run python scripts/curation_worklist.py --queue review-readiness {{args}}

# Score causal graph completeness and evidence quality, poorest records first.
causal-graph-quality *args:
    uv run python scripts/score_causal_graph_quality.py {{args}}

# The prioritized data-source queue: what to adopt next, and what is still
# unverified about it. `.claude/skills/source-queue` triages it.
source-queue:
    uv run python scripts/check_source_queue.py

# Corpus report: records per class, structure coverage, source corroboration,
# and the mechanism/resistance coverage that curation is filling in.
report *args:
    uv run python scripts/antibiotic_report.py {{args}}

# Render the browsable site under pages/ from the corpus. Committed and served
# from the branch root, so it can go stale exactly as records can; `--check` fails when it has.
render *args:
    uv run python scripts/render_pages.py {{args}}

# Fail if pages/ is out of step with the corpus
render-check:
    uv run python scripts/render_pages.py --check

# Recompute the exact structure-only chemical embedding, then publish it.
chemical-map:
    uv run --extra chemical-map python scripts/generate_chemical_map.py
    uv run python scripts/render_pages.py

# Fast deterministic staleness, coverage, and scientific-quality check.
chemical-map-check:
    uv run --extra chemical-map python scripts/generate_chemical_map.py --check

# Expensive local reproducibility audit: rerun fingerprints, distances, and UMAP.
chemical-map-recompute-check:
    uv run --extra chemical-map python scripts/generate_chemical_map.py --check --recompute

# Verify every committed inventory is covered by MANIFEST.yaml and matches it
provenance-check:
    uv run python scripts/check_provenance.py

# Refresh the generated current-corpus block in README.md
docs-stats:
    uv run python scripts/check_docs.py --write

# Fail if README.md's current-corpus block is out of step with the corpus
docs-check:
    uv run python scripts/check_docs.py --check

# Run the test suite
test *args:
    uv run pytest {{args}}

# Deep research for one compound. Dry-run by default; pass --apply for one
# real canary after `just deep-research-canary <provider>`.
research-antibiotic provider target *args="":
    uv run python scripts/research_antibiotic.py \
      --provider {{provider}} --target {{target}} {{args}}

research-entity provider target *args="":
    @just research-antibiotic {{provider}} {{target}} {{args}}

# Search publication APIs for candidate reports of newly discovered antibiotics.
# PubMed and Semantic Scholar work without keys at their public limits;
# Google Scholar uses SerpAPI and requires SERPAPI_API_KEY.
search-publications *args:
    uv run python scripts/search_publications.py {{args}}

# Non-billing configuration/capability checks.
deep-research-canary provider="all" *args="":
    uv run python scripts/deep_research_contract.py {{provider}} \
      --client-command "uvx --python 3.13 --prerelease=allow --from deep-research-client[cyberian] deep-research-client" \
      {{args}}

# Lint
lint *args:
    uv run ruff check {{args}} .

# Auto-fix lint findings
lint-fix:
    uv run ruff check --fix .

# Export document text and paths only. Use --limit or --record for a preview.
text-map-inputs *args:
    uv run python scripts/text_map_inputs.py "$@"

# Recalculate the full projection with the pinned model and a reusable local cache.
refresh-text-map device="cpu":
    #!/usr/bin/env bash
    set -euo pipefail
    export TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
    export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    work=.temp/text-map
    mkdir -p "$work"
    pipeline=(uv run --project conf/embedding-runtime --frozen python scripts/embedding_pipeline.py)
    inputs=(--input "$work/input.jsonl" --cache "$work/vectors.sqlite")
    uv run --locked python scripts/text_map_inputs.py --output "$work/input.jsonl"
    "${pipeline[@]}" embed "${inputs[@]}" --device "$1" --batch-size 16 --profile-output "$work/profile.json"
    "${pipeline[@]}" project "${inputs[@]}" --profile "$work/profile.json" --output data/text_map
    "${pipeline[@]}" check "${inputs[@]}" --output data/text_map

# Preview the documents without loading a model.
embed-dry:
    uv run --locked python scripts/embed_records.py --dry-run

# Retired. Preview with just text-map-inputs --limit 20.
embed-canary *args:
    uv run --locked python scripts/embed_records.py --limit 20 "$@"

# Retired. Use just refresh-text-map.
embed *args:
    uv run --locked python scripts/embed_records.py "$@"

# Retired. Use just refresh-text-map.
embed-map *args:
    uv run --locked python scripts/embed_map.py "$@"

# The authoritative quality gate used both locally and in CI.
qc:
    uv run --extra chemical-map python scripts/run_qc.py

# Validate retained structured review bundles and their route/profile contract.
review-check:
    uv run python scripts/record_review.py check
    uv run pytest -q tests/test_record_review_contract.py

# Validate an assessed review before immutable persistence.
review-validate +paths:
    uv run python scripts/record_review.py validate {{paths}}

# Save authoritative YAML and derived Markdown without staging or committing.
review-save content:
    uv run python scripts/save_record_review.py "$1"

# --- curation history: the schema is vendored from culturebotai-claw ---

# See history/README.md. "$@" not {{args}} — see `set positional-arguments`.
# Scaffold a repository-level history record (history/<kind>/<slug>/...).
new-history *args:
    uv run python scripts/new_history_record.py "$@"

# Works with no claw checkout, same as CI. `*args`, not `target="history"`:
# tests/test_docs.py cannot see a recipe whose parameter has a default.
# Validate one history record, or a directory of them (default history/), against the vendored schema.
validate-history *args:
    uv run python scripts/validate_history.py "$@"
