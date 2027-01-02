# Curation

## Cross-corpus pathway context

`related_records` uses the governed `CrossCorpusLink` class. It is curator-owned
and survives re-seeding. Each PathwayMech link records the exact record ID,
the full commit in `conf/pathwaymech_pin.json`, and an evidence basis including
organism limits. `TARGETS_PATHWAY_COMPONENT` connects a supported target to
the pathway containing it. `RELATED_PATHWAY_ACTIVITY` is qualified biochemical
context; it does not assert exact pathway identity, drug susceptibility of the
linked organism, or inhibition of every reaction. Do not put either in `xrefs`.

`conf/pathwaymech_index.json` is the byte-identical published index at the
pinned commit; its SHA-256 is checked offline. `scripts/check_pathway_links.py`
runs in QC and refuses unknown records, unsupported relations, empty bases,
and mismatched source revisions. When refreshing, review the complete index
and all existing link bases before updating the pin and record versions.

The first reviewed plan is `curation/pathway_links.yaml`. Apply it with
`python scripts/curate_pathway_links.py` (dry run), then `--apply --only
CHEBI:28915` for the canary, inspect that record, and run `--apply`. The script
uses `write_validated_antibiotic`, appends curation history only when changed,
and refuses to overwrite a differing link or mutate source-owned targets.
Fosfomycin's MurA example is grounded in UniProtKB:P0A749's organism and its
PMID:8994972 / PDB:1UAE structure mapping, retrieved 2026-10-05. The parent
target retains the primary compound-binding citation.

The added cross-organism sterol links cite the primary Candida experiments
in [PMID:10991846](https://pubmed.ncbi.nlm.nih.gov/10991846/); the carboxin
activity link cites [PMID:4336692](https://pubmed.ncbi.nlm.nih.gov/4336692/).
Their bases distinguish those experiments from the linked yeast record.

## The decision file

`curation/decisions.tsv` is the curator's half of seeding. One row per source
concept, keyed by that concept's **minted identifier** — the stable
`antibioticmech:<source>-<hash>` CURIE that appears in every record's
`source_concepts` block, including for concepts that ground to ChEBI.

| Column | Meaning |
|---|---|
| `minted_identifier` | The key. Copy it from the record or from `just worklist`. |
| `source` / `source_id` / `source_label` | Context for a human reading the file. |
| `decision` | `GROUND` (use `identifier`), `EXCLUDE` (drop the concept), or `KEEP_MINTED`. |
| `identifier` | The CURIE to ground to. Required for `GROUND`. |
| `curator` / `date` / `rationale` | Who decided, when, and why. |

Decisions are applied at seed time, so a decision changes the corpus only after
`just seed-apply` — and `just verify-corpus` then proves the corpus matches.

A `GROUND` decision is honoured **before** the structure gate, and the grounding
target lends its structure to the concept. That is what makes the decision file
useful on the no-structure queue, the largest backlog: grounding
`ARO:3000636` to `CHEBI:18208` gives the concept ChEBI's identity *and* ChEBI's
structure. If the target has no structure either, the seeder says so on stderr
rather than dropping the decision silently.

## Reading a reseed event

A `RESEEDED_FROM_SOURCES` event lists the seeder-owned fields that changed.
An unchanged record gets no event. The manifest records `retrieved_on`
for each of the configured ChEBI files and ARO's `aro.obo` using its own
UTC modification date. ARO uses the date of `aro.obo`. ChEBI uses the
oldest date among its joined files. The top-level date is the oldest of
these inputs and supplies the fallback for legacy manifests.
Run `just provenance-check` before committing a refresh. It checks the
manifest and individual download dates against `HEAD` locally and against
the workflow's `RECORD_REVIEW_BASE` in CI.
`Curator inputs` reports the separate `source_version` from each applicable
row of `curation/curator_antibiotics.tsv`.

Each value appears alone when first available, with an arrow when it moves,
or with `unchanged` when it stays the same. Missing values are omitted.
The fields and dates describe the difference. To establish whether a rule,
a cached extraction or an upstream change caused it, consult the corresponding
change history. Older events saying “Re-seeded from updated data/raw/
inventories” mark a reseed only. Preserve that original wording even when
the inventories were unchanged.

## Direct primary-literature additions

`curation/curator_antibiotics.tsv` is the curator-owned seed inventory for
compounds that are not yet in ChEBI or ARO but have already been established as
one exact antimicrobial structure in the literature.

One row mints one `CURATOR` source concept and must carry:

- an unambiguous `source_id`, normally the activity/structure paper DOI with a
  compound fragment such as `DOI:10.xxxx/yyyy#compound-1`;
- `smiles`, `standard_inchi`, `standard_inchi_key`, `molecular_formula`, and
  `charge` from a stable structure source such as a database entry or the
  paper's machine-readable supplement;
- one `antimicrobial_class` value;
- one stable `reference`: either a `DOI:10...` CURIE or an `https://` URL;
- optional `evidence_snippet` and `evidence_notes` explaining exactly where the
  structure and antimicrobial activity are asserted.

The seeder writes these rows as `PROPOSED` records whose only upstream source is
`CURATOR`. If the curated structure later appears in ChEBI or ARO, seed-time
folding stops the row from merging into the adopted-source record; delete the
row and curate the generated YAML instead.

## What a REVIEWED record means

A record moves from `SEEDED` to `REVIEWED` when a curator has checked all of:

1. **Identity** — the structure is the compound the label names, and the ChEBI
   grounding (or the reason for a minted identity) is right.
2. **Structure** — SMILES/InChI/InChIKey agree with each other and with the
   formula. For a PubChem-sourced structure, that the CID denotes this compound
   and not a salt, a stereoisomer, or a different member of the family.
3. **Class** — `antimicrobial_class` and `activity_roles` reflect what the
   sources actually assert.
4. **Mechanism** — at least a `mode_of_action`, with `molecular_targets` carrying
   real citations where the target is known.

A record with a curated `causal_graph` is the goal state, not the entry
requirement.

## Correcting or vetoing a seeded mode of action

`mode_of_action` is seeded from ChEBI's mechanism roles, and its note names the
role it came from. To take the field over, write a note beginning `CURATOR:`.

```yaml
mode_of_action: PROTEIN_SYNTHESIS_INHIBITION
mode_of_action_notes: >-
  Assigned from ChEBI role CHEBI:67268 (...). CURATOR: corrected — the integrase
  role belongs to this compound's antiviral activity, PMID:123.
```

The same marker with **no** `mode_of_action` is a veto: it says no mechanism
should be seeded here, and the seeder will leave the field empty rather than
writing its own value back.

```yaml
mode_of_action_notes: >-
  CURATOR: cefdinir is a cephalosporin. CARD cross-references it to an unrelated
  ChEBI entry, so any derived mechanism is wrong. Leave blank.
```

Both survive `just seed-apply`.

**`mode_of_action_target_scope` travels with the value.** It records whether the
target belongs to the microbe (`MICROBIAL_TARGET`) or is one the host has too
(`HOST_SHARED_TARGET`), derived from the same roles as the mechanism.

Claiming the mechanism claims the scope, and `verify-corpus` stops comparing
both from then on — so a `CURATOR:` note is the only thing standing between a
hand edit and a selectivity claim the sources never made. Write one only when
you mean it.

**If you change the mechanism, state the scope.** The seeder derived the scope
for the value it wrote; once you replace that value, the scope describes
something no longer on the record — and the seeder cannot tell your scope from
its own leftover, so it does not guess. It copies your whole block forward
verbatim, an omitted scope included. `just worklist --queue moa-scope` lists the
records where that is still owed. A veto is the exception: with no mechanism
asserted there is nothing for a scope to describe, so it is dropped. It is **not a confidence rating** — `HOST_SHARED_TARGET`
covers linezolid, which is genuinely microbe-selective on a conserved ribosome,
as well as omacetaxine, which is not. It marks where the selectivity question
exists so that `molecular_targets` can answer it.

**The notes decide ownership, not the value.** Setting `mode_of_action` without
writing a note leaves the field the seeder's, and the next run will replace it —
because a bare value is indistinguishable from a hand-falsified one, and
`verify-corpus` has to be able to tell.

**Write the `CURATOR:` token whenever the seeder's sentence is still in the
note.** Appending prose without it does *not* claim the field: the seeder's
marker is still there, so the note reads as the seeder's, your correction is
reverted on the next run and `verify-corpus` reports drift until it is. Replacing
the note wholesale with your own prose does claim the field — but appending is
the natural thing to do, and appending is the case that needs the token.

A note such as “revisit later” with no mechanism stays on
`just worklist --queue mechanism` until you supply a curator-owned value,
record a causal graph or use `CURATOR:` to explicitly leave the value blank.

## Evidence rules

- `AntibioticRecord.evidence` is **optional**: a seeded record inherits
  provenance from ChEBI and CARD, and requiring per-record citations would fill
  2,600 files with boilerplate.
- `MolecularTarget.evidence`, `ResistanceMechanism.evidence`,
  `ActivityObservation.evidence` and `CausalEdge.evidence` are **required**.
  These are asserted mechanism claims, not inherited classifications.
- A CARD-seeded item cites the ARO term and says so in `notes`. Replacing that
  with a primary citation is an upgrade a curator makes deliberately; leaving it
  is honest.
- A BindingDB row becomes a molecular-target assertion only when its assay is
  target-specific positive evidence. Whole-cell `EC50` values, lower bounds
  (`>`/`>=`), rows with no assay, and review-table values remain in the raw
  provenance inventory but are not promoted to target edges. A database linking
  an activity row to a protein page does not establish that the protein was the
  measured target.
- A numeric MIC or disk-diffusion diameter without units is not a measurement.
  The schema keeps units separate and a test fails on a value without them.

## The organismal evidence model

Three of this corpus's axes are claims about organisms rather than about
molecules, and each has a different minimum before it may be written.

**A producer claim** names an organism that biosynthesizes the compound. The
minimum is a taxon with the name that taxon CURIE denotes, plus either a primary
citation or a characterized MIBiG BGC accession. Two distinctions carry weight:

- *Strain is not part of the species name.* MIBiG says "Streptomyces rochei NBRC
  12908" while its taxon id is `NCBITaxon:1928`, which denotes the species. The
  designation goes in `strain`, so `taxon_label` never asserts a rank the CURIE
  does not carry, and so "which species make this?" does not require parsing
  collection numbers.
- *What the citation is FOR matters.* A reference attached to the compound
  supports the producer link; an entry's inherited first legacy reference
  supports only that the entry exists. `ProducerOrganism.evidence` records which,
  in `notes`. A scalar reference could not.
- *A producer must name an organism.* "uncultured bacterium" is a real NCBI
  taxon and a real thing for a source to say, but as a producer claim it answers
  nothing: it states that some microbe makes this. A label that names no genus is
  refused and queued on `just worklist --queue unnamed-producer`, with its
  cluster and citation intact so a curator can restore it. Ordinary names keep
  their status prefixes and brackets. A lower-case rank noun normally sends the
  whole label to review. The sole exception must match the entire line
  `context Genus (epithet | sp.) designation`, with single spaces.

  - The supported contexts are `marine bacterium`, `marine sediment bacterium`,
    `coastal bacterium` and `endophytic fungus`. An initial `Marine` also works.
  - The epithet in this pattern is a single word of at least two lower-case
    ASCII letters. Ordinary names also allow hyphenated epithets.
  - The designation is `strain` or `str.` followed by one alphanumeric ID
    starting with a capital or digit (internal hyphens allowed), or a collection
    code of at least two capitals optionally followed by a number such as
    `17` or `A4`. For example, `coastal bacterium Norvella eu strain R14`
    keeps the context and assigns `R14` to the strain. Only the literal word
    `strain` is dropped. The abbreviation `str.` stays in the designation.

  **Genus spelling.** The entire token must match
  `[A-Z][a-z]{2,}|\[[A-Z][a-z]{2,}\]` (one ASCII capital followed by at least
  two lower-case ASCII letters, optionally enclosed in square brackets).
  After removing the brackets, reject endings `aceae` and `ales`.

  **Reserved words.** These cannot supply a genus, epithet or rank value.
  The sole exception is a single capital F after serovar. Compare each run
  of ASCII letters and digits without regard to case, including inside
  brackets and hyphenated words.
  `aff`, `and`, `as`, `at`, `biovar`, `bv`, `by`, `ca`, `candidatus`, `cf`,
  `clone`, `culture`, `f`, `for`, `forma`, `from`, `in`, `is`, `isolate`,
  `isolated`, `isolation`, `of`, `on`, `or`, `pathovar`, `pv`, `sample`,
  `serogroup`, `serotype`, `serovar`, `sp`, `spp`, `ssp`, `str`, `strain`,
  `subsp`, `subspecies`, `substr`, `substrain`, `subtype`, `the`, `to`,
  `type`, `unassigned`, `uncl`, `unclassified`, `uncult`, `uncultured`,
  `undetermined`, `unid`, `unidentified`, `unk`, `unknown`, `unnamed`,
  `unresolved`, `unspecified`, `var`, `variety`, `voucher`, `with`.

  **Lower-case rank nouns.** The separate context rule above applies only
  to these lower-case forms, which also cannot fill a name position.
  `actinobacterium`, `archaeon`, `bacterium`, `cyanobacterium`, `eukaryote`,
  `fungus`, `organism`, `proteobacterium`.

  **Status prefixes.** Ordinary names may start with `Candidatus`,
  `uncultured`, `unclassified`, `unidentified` or `unknown` in any case.

  **Rank markers.** The literal `sp.` may stand in place of an epithet.
  Each subsequent `subsp.`, `var.`, `f.`, `pv.`, `sp.`, `bv.` or `serovar`
  needs its own value.

  A failed parse keeps the complete label for review, including
  comparisons such as `subsp. cf. Polar` or trailing prose such as
  `strain A2 (From: Pond)` or `strain A2 (Cf. Polar)`. A parenthesized collection
  code such as `NX 17 (QR 39)` stays intact. A known container or top-level
  taxon ID always vetoes publication. The pattern cannot verify a name
  against its ID.

  **Check names and rank at extraction time.** After refreshing MIBiG or
  PHI-base, run `uv run python scripts/inventory_taxonomy.py --taxdump downloads/taxdmp-2026-08-31.zip --dry-run`.
  The reader shared with [BindingDB](../scripts/evaluate_bindingdb_targets.py)
  reads scientific names from `names.dmp` and parent IDs and ranks from
  `nodes.dmp`. The [NCBI download](https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdmp.zip)
  changes over time. Use a copy matching the SHA-256 in
  [the raw manifest](../data/raw/MANIFEST.yaml). If the current download differs,
  use the archived copy from the original extraction. Check the count, then
  omit `--dry-run` to write `data/raw/inventory_taxonomy.tsv`
  and update its manifest entry. Review the resulting refusals and corpus
  diff before accepting a refresh. The separate table keeps the reviewed
  PHI-base rows and their checksums intact.

  With the table present, seeding checks each supplied `taxon_id` for a
  genus in its lineage, including the node itself. It requires a scientific
  name match after folding case and whitespace. Missing IDs, synonyms and
  extra strain text can require review. This check does not resolve the
  separate PHI-base strain ID. Older snapshots without the table retain
  the limited list of known invalid nodes. Neither path needs a network
  connection during quality checks.
- *Cluster evidence is not compound evidence.* Sources grade a gene cluster, not
  a molecule. When the source entry names one compound the two coincide; when it
  names several, the same evidence is recorded against all of them and cannot say
  which the experiment followed. Nor are those compounds necessarily congeners:
  one MIBiG entry lists a tripeptide precursor, an intermediate and a finished
  penicillin under a single enzymatic-assay grading. `link_evidence_scope` records which case a claim is in, and
  99 of the 184 seeded assertions are the weaker one. Read it before trusting
  `link_evidence` about a particular molecule.
- *How the link was established matters, and is separate from who reviewed it.*
  `link_evidence` carries the source's own grading of the compound-to-producer
  link, and it is the reason a seeded producer is in the corpus. `reviewed` says
  only that a human expert looked at the upstream entry, which MIBiG records for
  25 of 3,013 entries; it is provenance, never an admission gate. A gate built on
  the reviewer field reads as conservative and is not — it selects on how the
  source books curation credit, which is why the import once carried 24 entries
  of a licence-compatible slice two orders of magnitude larger (#203).

**A resistance claim** may be asserted at either of two levels, and the level is
the thing to get right. CARD asserts *routes* — "efflux", "target alteration" —
which are organism-independent by construction and correctly carry no taxon. PHI-base
asserts *events in a lineage*: an allele, in a protein, in a strain, with a
phenotype. For those the organism is the claim, so `taxon_id`/`taxon_label`,
`strain`, `alteration`, `protein_accession` and `phenotype_id` are structured
slots and the schema refuses an allele with no organism attached.

Note the deliberate asymmetry with targets. A `MolecularTarget` should be a
family or complex and a UniProt accession is explicitly *not* the target
identity, because the same target exists across organisms. A resistance allele
exists in one protein in one lineage, so on `ResistanceMechanism` the accession
is the most precise honest identifier available. Same identifier type, opposite
rule, for a reason.

PHI-base identifier reviews live in `curation/phibase_grounding_reviews.json`.
They pin both the complete adopted inventory and each reviewed row. The seeder
can withhold `taxon_id`, `strain_taxon_id`, and `protein_accession` when
primary evidence identifies them as reference context rather than experimental
subject identity. It retains the original IDs as explicitly reference-only
provenance, the source organism/strain labels, alteration, phenotype and citation.
An optional `misassigned` list distinguishes a wrong `taxon_id`, `protein_accession` or
`gene_id` from a valid reference identifier. Its entries must also be in
`withhold`; withholding `gene_id` requires this explicit rejection. Rejected
identifiers remain in labeled provenance, never as reference proteins for the
claim. Supported reference crosswalks belong in the review note unless the
exact experimental subject is independently resolved. An optional `subject_strain`
can replace a source background label with the tested derivative's name explicitly
established in primary evidence. It requires withholding any nonempty source
`strain_taxon_id`; an absent source ID stays absent. The original background
label remains in provenance. When primary evidence establishes that the label
is only a background for multiple subjects and does not support one replacement,
`withhold_strain: true` removes it from the subject slot while retaining the
original label in provenance. This is mutually exclusive with `subject_strain`,
requires a nonempty source label, and requires withholding any nonempty source
`strain_taxon_id`; an unexpected seeded strain ID is rejected. It does not
choose a representative derivative, merge source rows, or assert strain absence.
An optional `subject_taxon` object supplies a
verified replacement `taxon_id` (numeric string) and `taxon_label` when primary
evidence establishes a different species. It must explicitly reject the source
`taxon_id` as misassigned and withhold every nonempty source identifier, including
protein, gene and strain IDs; the original organism label remains in provenance.
This prevents reference identifiers from following a claim across species. Each
decision still pins the exact source row and citation. It does not mint a strain
identifier, replace a protein accession, or alter the source phenotype or allele.
No replacement identifier or biological claim is inferred by the review loader.
Unknown fields, stale pins, ambiguous rows and unsupported removals fail closed.
The raw source inventory is unchanged; normal seeding and corpus reproduction
apply the review. Missing subject IDs remain unresolved, not inferred from a
reference organism. This does not constitute whole-record review or a new AST
observation.

CARD evidence-scope qualifications live in `curation/card_evidence_reviews.json`.
They pin the adopted resistance inventory, each source row, and the destination
record identifier and InChIKey. The seeder adds only a `note`, preserving the
original mechanism, determinant, ARO evidence and CARD ownership. Primary
references in that note support the qualification, not an upgrade of the
database assertion. Conflicting functional contexts and derivative-versus-parent
compound limits must remain explicit. This lane cannot assign experimental
proteins, organisms, alleles, genomes or AST observations, or suppress source
claims. Unknown fields, stale pins, ambiguous source ownership and changed
chemical bindings fail closed. Use the normal dry run, validated-writer canary,
seeding, reproduction and rendering checks. Full experimental grounding remains
separate work; a qualification is not a whole-record scientific signoff.
Duplicate JSON keys are rejected at every level. Evidence URLs must be valid
HTTPS locations without embedded credentials; validation makes no network requests.

**An activity claim** is the strictest of the three: an `ActivityObservation`
requires evidence, and a reported MIC or disk-diffusion diameter requires its
units and the assay that produced it. A definition sentence supplies none of
these. "Active against Gram-positive bacteria" names a group, which is a
legitimate `taxon_label` but can never carry an NCBITaxon CURIE; "used to treat
tuberculosis" names an indication, which is a disease and not an organism in an
assay. Neither is an observation.

When an AST source names the assayed isolate's sequencing context, preserve it
as structured provenance: `taxon_id`, `biosample_accession`,
`bioproject_accession`, NCBI Pathogen Detection's own
`pathogen_detection_target_accession`, `assembly_accession` and
`sra_accessions` live on `ActivityObservation` beside the taxon and strain they
identify. Genome and sample accessions are not organism identifiers, so
`taxon_id` still carries only the NCBITaxon CURIE for the written
`taxon_label`. Imported activity rows also carry `source`,
`source_version`, `source_retrieved_on` and `source_observation_id` so a re-run
can replace exactly the observations owned by that upstream lane.

Grouped CRyPTIC observations retain their original assay claims in YAML, while
`activity_membership_collections` references one bounded, content-addressed
`membership-<sha256>.json.gz` sibling per compound and source version. Its
`subjects` registry pairs each `source_isolate_id` (CRyPTIC UNIQUEID) with a
`sequencing_context` containing BioSample, BioProject, and run accessions, or
explicit `null` for no join to the pinned WGS snapshot. Source IDs are not strain
names, TaxIDs, or assemblies. Shared BioSamples do not collapse distinct source
IDs; missing joins do not establish that an isolate was never sequenced.

Each `groups` entry names a `source_observation_id`, binds the entire observation
with `observation_sha256`, and lists `{subject_index, measurement_count}` members.
Indices are zero-based; counts preserve repeated measurements within a group.
The canonical observation checksum covers ASCII-escaped, key-sorted, compact JSON
with a trailing newline. The Python writer is the canonical serializer, including
its distinction between integer and floating-point number representations. The
loader rejects stale observation hashes, incomplete group coverage, duplicate IDs,
dangling or unused indices, partial sequencing contexts, identity/provenance/count
drift, and artifacts above 16 MiB compressed or expanded. YAML descriptors retain
the WGS snapshot checksum and retrieval date separately from the phenotype
inventory checksum. Changing an assay requires regenerating its membership binding.

The reproducible CRyPTIC inputs are `data/raw/cryptic_activity.tsv`,
`cryptic_isolates.tsv.gz`, and `cryptic_memberships.tsv.gz`, pinned in `MANIFEST.yaml`
alongside the exact drug map and WGS snapshot. Stage them with
`just extract-cryptic-memberships --wgs-retrieved-on <actual-date> --output-dir
reports/<new-directory>`; inspect the full-cohort report before repeating with
`--apply` and a new staging directory. This extraction is offline and verifies the
pinned release files. Use the standard dry-run, validated-writer canary, and bulk
seed workflow afterward. Reseeding replaces only the `CRYPTIC` membership slice
and records a curation event; unrelated sources and curated observations survive.
`just verify-corpus` reproduces the references and validates the physical artifacts.
Generated activity pages link each group to a paginated source-isolate view, index
source IDs and paired accessions, and offer lossless registry downloads. The complete
JSON record uses the same relative sibling references as the YAML record.

`just audit-cryptic-memberships --raw-release downloads/cryptic_3.4.0 --pages pages`
checks every member against the adopted inputs, original typed Parquet groups,
paired sequencing contexts, published observation links, and searchable accessions.
Browser QA is repeatable with `node tests/membership_browser.playwright.cjs pages
reports/<new-directory>` when Playwright and Chrome are installed. Set
`PLAYWRIGHT_MODULE` to an existing module path when it is not on Node's module
search path. The loopback-only test blocks external browser requests and checks
pagination, accession search, invalid selections, corrupt-data retry, and readable
desktop/mobile geometry; it saves screenshots and a JSON report. Node unit tests
run under pytest separately; the Playwright check is an explicit local QA step.

Hence `just worklist --queue producer-candidate` and `--queue activity-candidate`
are **queues, not extractions**. Each row carries the matched phrase, what that
phrase actually claims, and the candidate subject; a curator supplies the
citation that turns a candidate into a record. `just report` counts the three
states separately — populated, candidate, and no signal in the definition —
because a synthetic compound with no producer is not a gap in the same sense
that an unread natural product is.

## Semantic invariants

- **`parent_compounds` means strictly broader.** A ChEBI `is_a` parent or an ARO
  drug class belongs there. A related-but-not-broader compound is an xref.
- **An xref is the same structure.** A conjugate acid, a salt, or a stereoisomer
  is a different structure and a different record.
- **Where structures cannot be compared, names still can.** The same-structure
  gate compares InChIKeys, which needs a structure on both sides; a target with
  none used to skip the check and publish unexamined, which is how cefdinir
  carried `CHEBI:131724` — *iclaprim*, an unrelated antibacterial. The gate now
  also refuses a structureless target whose name and synonyms match none of the
  record's. That is refusal on **evidence of difference**, not on absence of
  evidence: a target the inventory does not know at all is still kept, still
  queued, and never refused. Refusals land on
  `just worklist --queue xref-name-conflict` with the reason, so a curator can
  restore the link, move it to `parent_compounds`, or agree it was wrong.
- **A protein target should be taxon-agnostic.** Prefer a family, complex or
  function term (GO, InterPro, ComplexPortal); a UniProt accession is an example
  of the target in one organism, and belongs in `protein_examples` on
  `MolecularTarget` (`source: PRIMARY_LITERATURE`) or `CausalNode`
  (`node_type: GENE_OR_PROTEIN`). Reviewed UniProtKB protein examples and
  explicitly held non-protein or multi-paralog targets are maintained in
  `curation/uniprot_protein_examples.yaml` and applied through
  `scripts/curate_uniprot_protein_examples.py`.
- **A producer organism claim needs a citation or a MIBiG BGC accession.** "This
  compound is made by *Streptomyces*" is a biological claim like any other.
- **Do not read a mode of action off a drug class.** Most macrolides inhibit
  protein synthesis; that is a reason to look, not a citation.

## Working safely

- **Canary before a bulk write.** `just seed` (dry run), then
  `just seed-canary <IDENTIFIER>`, then read the file that was written — not just
  the exit code — before `just seed-apply`.
**An xref means the same structure, and the seeder now enforces it.** Three
kinds of source cross-reference are dropped rather than copied: a namespace that
does not identify a structure at all (a `pdb:` accession is a macromolecular
entry — ampicillin carried `pdb:1H8S`, an anti-ampicillin *antibody* complex);
one whose structure is known and different (polymyxin B2 carried `CHEBI:8309`,
which is polymyxin B1); and one already listed in `parent_compounds`, which
means strictly broader and cannot also mean the same. `pdb-ccd` stays — it
identifies a ligand chemical component.

**Three slots, by what the namespace means.** `patent:` and `wikipedia.en`
identify documents — a patent covers a class of compounds and an article covers
a topic — so they live in `document_xrefs`, not in a field defined as "the same
structure". They are kept, because dropping them was tried and cost more than it
fixed: nearly all of them point at exactly one record. DrugBank, DrugCentral and
KEGG DRUG identify a *drug*: `drugbank:DB00639` legitimately covers butoconazole,
its nitrate and both enantiomers, which this corpus keeps as separate records.
Those live in `drug_xrefs`. What remains in `xrefs` is structure-exact, and the
seeder holds it to that corpus-wide: an accession in a structure-exact namespace
that lands on two different InChIKeys — `cas:69388-84-7` on sulbactam and
sulbactam sodium, `chembl:CHEMBL1999880` on narbomycin and nybomycin — names at
most one of them, and the corpus cannot tell which. It is **withheld** from every
record it spans and listed by `just worklist --queue xref-span-conflict`, so a
curator can put it back on the record it actually names. An earlier version
declared such namespaces "known coarse" and let the accessions through, which
turned a defect into a listed exception nobody triaged (#134, #136, #137).

**Every prefix is declared.** The schema's `prefixes:` block names each
namespace an xref slot may carry, in the casing the seeder writes, and the
`xref_curie` type restricts the three slots to that list — so an undeclared
prefix now fails closed validation instead of passing as a well-shaped string
the schema could not expand (#96).

Where the structure cannot be compared, the xref is **kept** and listed by
`just worklist --queue xref-unverified`. Dropping a source assertion because we
cannot check it would be a worse error than carrying one unchecked; carrying it
silently was the error.

- **Never rename a record file.** Slugs are published URLs. Change the row in
  `data/antibiotics/PATHS.tsv` and re-seed; the integrity tests reject
  disagreement between filename and lockfile.

- **A slug that leaves the corpus stays reserved.** When a record drops out its
  row moves to `data/antibiotics/RETIRED.tsv`, and `assign_slugs` keeps that
  string out of circulation, so a later compound can never inherit a published
  URL that pointed at something else. A returning identifier is removed from the
  ledger and reclaims its own slug. 134 slugs were retired when unreviewed ChEBI
  relations stopped being trusted, 19 of which returned when antivirals entered
  scope, leaving 115; the pages they served are gone, and a
  redirect map for them is still owed (see NEXT_TASKS.md).
- **Never hand-edit a seeded field.** `just verify-corpus` rebuilds the corpus
  from `data/raw/` plus `curation/curator_antibiotics.tsv` and fails on drift —
  for the fields the seeder owns. It deliberately does not police curated
  fields, so it cannot see a *fabricated* mechanism claim; that is what review
  is for. Put source changes in the extractor, curator decisions in
  `decisions.tsv`, and new publication-backed structures in
  `curator_antibiotics.tsv`.
- **A moved record keeps its curation.** A record whose class changes moves
  directory, and the seeder reads its previous location from `PATHS.tsv` before
  writing, so curated fields survive the move and the old file is removed in the
  same step. The seeder saves the previous class and slug in
  `data/antibiotics/MOVED.tsv` before replacing the lockfile. The renderer
  redirects these addresses to the current page for that identifier. A live
  page always takes precedence. An identifier with no current page gets no
  redirect.

  **Check the mechanism when changing class.** The seeder applies
  `role_to_mode_of_action_eukaryotic` only to records filed as `ANTIFUNGAL`
  or `ANTIPROTOZOAL`. For example, myxothiazole’s role `CHEBI:25355`
  supplies `ENERGY_METABOLISM_INHIBITION` with scope `HOST_SHARED_TARGET`
  under `ANTIFUNGAL`. The same role supplies neither under `ANTIBACTERIAL`.
  Compare the seeded value, notes and scope before accepting a move, even
  when the roles are unchanged.

- **`--prune` only on a full run.** The seeder refuses `--prune` together with
  `--only` or `--limit`, because pruning against a partial build deletes records
  the run never attempted.
