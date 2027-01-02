# AntibioticMech

Knowledge base of **individual chemical structures with antimicrobial activity**,
harmonized from ChEBI and CARD's Antibiotic Resistance Ontology, grounded in
chemistry, and built to carry the *mechanism* — what the compound hits, how
microbes resist it, and the evidence for both.

AntibioticMech is the antimicrobial-compound counterpart of
[TraitMech](https://github.com/CultureBotAI/TraitMech) (traits),
[CultureMech](https://github.com/CultureBotAI/CultureMech) (growth media),
[MediaIngredientMech](https://github.com/CultureBotAI/MediaIngredientMech)
(ingredients), [HabitatMech](https://github.com/CultureBotAI/HabitatMech)
(habitats) and [CommunityMech](https://github.com/CultureBotAI/CommunityMech)
(communities), and follows the curation pattern established by
[dismech](https://github.com/monarch-initiative/dismech): one YAML per entity,
ontology-grounded, evidence-backed, schema-validated, curated incrementally.

**[Browse the corpus online →](https://culturebotai.github.io/AntibioticMech/)**
— every record, browsable by antimicrobial class, with structures, sources,
CARD targets and resistance determinants.

The catalogue and class lists can filter records by alternative names, drug registry identifiers, and patent or article references. Each result shows which of these sections its detail page contains. [Catalogue content fields](docs/record-content.md)

## One record is one chemical structure

That constraint is the design. "Macrolide antibiotic" is not a record — it is a
`structural_class` on the records it covers. Erythromycin A is a record, keyed
by `CHEBI:42355`, carrying its SMILES, InChI and InChIKey.

A record with no InChIKey is never written. Without a structure there is nothing
to assert identity on, and a name is not a structure: `antibiotic mixture`,
`ampicillin-sulbactam` and `aminonucleoside antibiotic` are all real upstream
concepts and none of them is one compound. They go to the curation worklist
instead of quietly becoming records.

## The problem it solves

Each source names and scopes antimicrobials differently:

| Source | How it describes erythromycin |
|---|---|
| ChEBI | `CHEBI:48923` "erythromycin" — a *class*, with no structure of its own |
| ChEBI | `CHEBI:42355` "erythromycin A" — the structure, with SMILES/InChI |
| CARD/ARO | `ARO:0000006` "erythromycin" — a macrolide, with 110 resistance determinants and a ribosomal target |
| PubChem | CID 12560 — the structure CARD's cross-reference actually points at |

Those become *source concepts*. Each resolves to an identifier — a ChEBI CURIE
where the entry has a structure, otherwise a minted, content-hashed
`antibioticmech:` CURIE — and concepts resolving to the same structure merge
into one `AntibioticRecord` carrying all their attestations.

That merge is the product.
`data/antibiotics/antibacterial/erythromycin-a.yaml` is one record grounded in
`CHEBI:42355` that keeps ChEBI's structure and definition, CARD's macrolide
classification, CARD's 110 resistance determinants, and the trail showing how a
class-level ChEBI term and an ARO molecule ended up in the same place.

## Current corpus

<!-- BEGIN GENERATED CORPUS STATS -->

| Class | Records | SEEDED | PROPOSED | REVIEWED | With target or resistance evidence |
|---|---:|---:|---:|---:|---:|
| ANTIBACTERIAL *(incl. subclasses)* | 1274 | 1027 | 139 | 108 | 366 |
| &nbsp;&nbsp;↳ ANTIMYCOBACTERIAL *(subclass of ANTIBACTERIAL)* | 78 | 72 | 0 | 6 | 16 |
| ANTIFUNGAL | 617 | 581 | 10 | 26 | 95 |
| ANTIPROTOZOAL | 258 | 245 | 8 | 5 | 7 |
| ANTIVIRAL | 473 | 446 | 0 | 27 | 34 |
| BIOCIDE | 31 | 31 | 0 | 0 | 3 |
| ANTIMICROBIAL_UNSPECIFIED | 472 | 464 | 0 | 8 | 13 |
| **TOTAL** | **3125** | **2794** | **157** | **174** | **518** |

A row marked *(subclass of X)* is already counted in X's own row — mycobacteria are bacteria, and filing is exclusive, so a compound filed ANTIMYCOBACTERIAL is not filed ANTIBACTERIAL as well. TOTAL counts each record once, so the Records column does not sum to it.

Identity: **2782** records (89%) are grounded in a ChEBI term; **343** keep a minted `antibioticmech:` CURIE because no ChEBI entry with a structure covers them.

Corroboration: **281** records carry source concepts from both ChEBI and CARD/ARO; **2341** come from ChEBI alone and **287** from CARD alone.

Mechanism layer: **378** records carry a molecular target and **321** carry source-imported or curated resistance determinants or associations; **566** carry a mode of action; **97** carry a curated causal graph. That last number is the work.

<!-- END GENERATED CORPUS STATS -->

## Quick start

Use Python 3.13, pinned in `.python-version`, for development and GitHub CI.
CI runs each check on this single minor to avoid duplicate jobs; package
compatibility metadata remains in `pyproject.toml`.

```bash
just install                       # uv sync --extra dev
just seed                          # dry run: what would be written, per class
just seed-canary CHEBI:42355       # write exactly one record and validate it
just seed-apply                    # write the corpus
just qc                            # every local and CI quality gate
just report                        # corpus, grounding and curation statistics
just worklist                      # what curation owes, ranked
just chemical-map                 # regenerate the structure-only map + site
just chemical-map-check           # verify the committed map without writing
```

Nothing above touches the network. The inventories in `data/raw/` are committed,
so seeding, validation, rendering and the whole test suite run offline.

## Text map

[Search by name or ID](https://culturebotai.github.io/AntibioticMech/pages/text-map/)
and open a compound from a point or a result. Neighbours have similar descriptions.
The page gives the projection date, coverage and changes since then. New records
are searchable even before they have a point. The
[historical description map](https://culturebotai.github.io/AntibioticMech/pages/map.html)
keeps its original coordinates. See the [refresh guide](docs/TEXT_MAP_INPUTS.md).

## Chemical structure map

The generated site includes a
**[Chemical structure map](https://culturebotai.github.io/AntibioticMech/pages/chemical-map.html)**
covering all 3,125 records. Its coordinates and nearest neighbors use only the
exact stored chemical structure:

```text
distance = 0.90 × (1 - Tanimoto(chiral Morgan count radius 2))
         + 0.10 × (1 - Tanimoto(chiral Morgan count radius 4))
```

UMAP projects the complete precomputed distance matrix with
`n_neighbors=15`, `min_dist=0.05`, and `random_state=42`. Labels,
antimicrobial classes, mechanisms, targets, and curation metadata can filter or
color the view but never affect fingerprints, distance, neighbors, or position.
Local neighborhoods are the meaningful part of the projection; axes and
map-wide spacing are not quantitative chemical distances.

The build parses stored SMILES first and falls back to the record's standard
InChI when required. It preserves charge, stereochemistry, counterions, and
fragments rather than silently neutralizing or desalting a structure. The
committed artifact records parser provenance, dependency/configuration
versions, quality metrics, duplicate InChIKey groups, and multi-fragment counts.

`just chemical-map-check` performs the fast CI staleness and quality check.
`just chemical-map-recompute-check` additionally reruns the full exact
fingerprint, pairwise-distance, and UMAP build and requires byte-identical
output in the pinned local environment.

## Schema

`src/antibioticmech/schema/antibioticmech.yaml` defines:

- **AntibioticRecord** — root class, one per YAML file: `identifier`, `label`,
  `definition`, `synonyms`, `parent_compounds`, `xrefs`, `drug_xrefs`,
`document_xrefs`, `antimicrobial_class`,
  `activity_roles`, `structural_class`, `chemical_structure`, `source_concepts`,
  `grounding_status`, `curation_status`, `curation_history`.
- **ChemicalStructure** — SMILES, standard InChI, InChIKey, formula, charge,
  masses, and where they came from. The InChIKey is the identity check.
- **MolecularTarget / ResistanceMechanism / ActivityObservation** — the
  mechanism layer. Every one of them **requires evidence**: classification is
  inherited from ChEBI and CARD, but a mechanism claim is asserted and must say
  who asserted it.
- **CausalGraph / CausalNode / CausalEdge** — evidence-backed mechanism graphs
  (uptake → target engagement → growth inhibition or death), the same shape
  TraitMech uses for trait mechanisms.
- **Discussion / Dataset** — from `mech_shared.yaml`, vendored byte-identical
  across the Mech repositories and sha-pinned by `tests/test_schema.py`.

## Sources

| Source | What it contributes | Scope |
|---|---|---|
| [ChEBI](https://www.ebi.ac.uk/chebi/) | Identity, structures, definitions, synonyms, cross-references, antimicrobial roles | 3-star (manually curated) entries only |
| [CARD/ARO](https://card.mcmaster.ca/) | Individual antibiotic molecules, drug classes, resistance determinants, drug targets | `ARO:1000003` antibiotic molecule subtree |
| [PubChem](https://pubchem.ncbi.nlm.nih.gov/) | Structures for ARO molecules ChEBI does not cover | Only the CIDs CARD cross-references |

Scope follows ChEBI's own reading of "antimicrobial": compounds acting on
bacteria, mycobacteria, fungi, protozoa **and viruses**, plus the biocides used
against them. Antibiotic pesticides are excluded by an explicit, revisitable
decision in `conf/sources.yaml` — insecticides, acaricides and nematicides act
on metazoa.

Antivirals sit differently in the mechanism layer: their target is a viral
protein or a replication step, and CARD's resistance determinants do not apply,
so an antiviral record carries no CARD mechanism evidence. The schema's
mode-of-action and target vocabularies cover both kinds.

## What is generated, and what is curated

**Generated** (never hand-edit): `data/antibiotics/**`, `data/raw/**`,
`data/antibiotics/PATHS.tsv`,
`data/embeddings/chemical-structure-map.json`, `data/text_map/**`, `pages/**`, and the
statistics block in this README. `just verify-corpus` rebuilds the corpus from
`data/raw/` plus `curation/curator_antibiotics.tsv` and rejects
drift **in the fields the seeder owns** — identity, label, definition, synonyms,
parents, the three xref slots, class, roles, structural class, structure, source concepts,
grounding status, and the CARD-derived mechanism items.

It does **not** compare curated fields, by design, or curation would make the
check permanently red. So it will not catch a *fabricated* claim: a hand-added
`molecular_target` citing an invented PMID, or a hand flip of `curation_status`
to `REVIEWED`, passes every gate. Those are what review is for, not the
reproduction check.

**Curated**: `curation/decisions.tsv` (grounding and exclusion decisions, keyed
by a source concept's minted identifier), `curation/curator_antibiotics.tsv`
(new one-structure records from stable structure references and primary-paper
activity evidence), and the mechanism fields on a record — `mode_of_action`,
`molecular_targets` beyond CARD's, `activity_spectrum`, `producer_organisms`
beyond the MIBiG-marked slice, `causal_graphs`, `discussions`. `verify-corpus`
does not compare those mechanism fields, so curation and reproducibility coexist
— with source-owned exceptions: BindingDB-marked target, PHI-base-marked
resistance, MIBiG-marked producer, and Drugs@FDA-marked clinical assertions are
compared to their
committed inventories, and a `mode_of_action` still carrying the seeder's note marker is the
seeder's, and is compared along with its notes and target scope, because a bare
hand edit of a seeded mechanism is drift rather than curation. Writing a
`CURATOR:` note claims the field and ends the comparison.

## Contributing

See the [native merge queue guide](docs/MERGE_QUEUE.md) for PR checks,
queue validation, and recovery when a queued change fails.

## Licence

Project-authored data, records, annotations, mappings, data exports and narrative
documentation are licensed under [CC BY 4.0](LICENSE-DATA). Project-authored
code, scripts, tests, schemas and website templates are licensed under
[BSD-3-Clause](LICENSE-CODE). See [LICENSE](LICENSE) for scope and attribution.

Third-party material retains its own licenses and notices. Preserve upstream
attribution and source-specific terms when redistributing a record or subset.
Previously released material remains available under its original license.

Attribution is per-record and machine-readable: `source_concepts` name the
upstream concepts that ground each record's chemical identity, and source-owned
claims mark their own `producer_organisms`, `molecular_targets`,
`resistance_mechanisms`, `activity_spectrum`, or
`clinical_status_assertions` item with a `source`. A consumer taking a subset
can derive precisely which sources that subset depends on.
`data/raw/MANIFEST.yaml` records what was retrieved and when.
