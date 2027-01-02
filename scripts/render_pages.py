#!/usr/bin/env python3
"""Render the browsable site under pages/ from data/antibiotics/.

A corpus of 2,600+ YAML files, each carrying dozens to hundreds of nested
resistance and target claims, is not readable by anyone who is not already
running the tooling — which makes the curation backlog (what has structure but
no mechanism, what is grounded but unreviewed) invisible to exactly the people
best placed to work on it. The site publishes the records themselves.

Generated, committed, and served from `main` at the repo root, matching the
sibling Mech repos (HabitatMech, CultureMech, ...). Regenerate with
`just render`; CI checks the output is in step with the corpus, the same way
`verify-corpus` does for the records themselves.

Record pages mirror the corpus directories. MOVED.tsv holds old class/slug
addresses. Only an identifier with a live page can receive a redirect.

Slugs are corpus-wide unique — assign_slugs keeps a single `taken` set across
every class — so a flat layout would work too. Mirroring is chosen because a
reader holding a YAML path can guess the URL and back, and because a record
that changes class then changes its URL in exactly one place.

Usage:
    python3 scripts/render_pages.py
    python3 scripts/render_pages.py --out /tmp/site --check
"""

from __future__ import annotations

import argparse
import csv
import filecmp
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

REPO_ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = REPO_ROOT / "data" / "antibiotics"
TEMPLATES_DIR = REPO_ROOT / "src" / "antibioticmech" / "templates"
PAGES_DIR = REPO_ROOT / "pages"
TAXONMECH_IDS_PATH = REPO_ROOT / "conf" / "taxonmech_published_ids.txt"
SCHEMA_PATH = REPO_ROOT / "src" / "antibioticmech" / "schema" / "antibioticmech.yaml"
CHEMICAL_MAP_ARTIFACT = REPO_ROOT / "data" / "embeddings" / "chemical-structure-map.json"

# Enum value -> the directory the corpus files it under. IMPORTED, not copied:
# the seeder owns the corpus layout, and a second copy here would drift the
# first time a class is added — which is exactly what happened when ANTIVIRAL
# had to be threaded through four separate enumerations by hand.
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from activity_pages import render_activity_pages  # noqa: E402
from mechanism_graph import graph_svg  # noqa: E402
from seed_from_sources import (  # noqa: E402
    CLASS_DIRS,
    CONF_PATH,
    class_parents,
    download_date,
    rollup_by_class,
)

from antibioticmech.activity_collections import load_record  # noqa: E402
from antibioticmech.record_content.facets import Facets, verify  # noqa: E402
from antibioticmech.text_map_site import prepare_text_map  # noqa: E402

# Output names and their template sources. Each copy registers itself for pruning.
TEMPLATE_ASSETS = {
    "style.css": "style.css",
    "theme-toggle.js": "theme-toggle.js",
    "chemical-map.js": "chemical_map.js",
    "activity-browser.js": "activity_browser.js",
    "membership-browser.js": "membership_browser.js",
}
CONTENT_DIR = TEMPLATES_DIR.parent / "record_content"
CONTENT_PROFILE = {"version": 1, "features": [
    {"key": "aliases", "short": "Alias", "label": "Alternative names"},
    {"key": "registry", "short": "Reg", "label": "Drug registry identifiers"},
    {"key": "documents", "short": "Doc", "label": "Patent or article references"},
]}
CONTENT = Facets(CONTENT_PROFILE)

MANIFEST_PATH = REPO_ROOT / "data" / "raw" / "MANIFEST.yaml"

# Where the site is served from; the sitemap needs absolute URLs.
SITE_BASE = "https://culturebotai.github.io/AntibioticMech/pages/"

# Rows per class page. antibacterial alone is 977 records; a single 977-row
# table is the heaviest page on the site for no reason — the filter already
# searches the whole class via the JSON index, same trade HabitatMech makes
# for its category pages.
CLASS_PAGE_SIZE = 300

# Folder names under data/antibiotics/ (== antimicrobial_class, lowercased,
# except ANTIMICROBIAL_UNSPECIFIED and OTHER which both file under
# "unspecified" — see the seeder). Display label + one-line description for
# the browse/index pages.
CLASS_LABEL = {
    "antibacterial": "Antibacterial",
    "antimycobacterial": "Antimycobacterial",
    "antifungal": "Antifungal",
    "antiprotozoal": "Antiprotozoal",
    "antiviral": "Antiviral",
    "biocide": "Biocide",
    "unspecified": "Unspecified",
}
CLASS_BLURB = {
    "antibacterial": "Active against bacteria — antibacterial drugs and agents.",
    "antimycobacterial": "Antitubercular, antimycobacterial and leprostatic agents.",
    "antifungal": "Antifungal agents, drugs and agrochemical fungicides.",
    "antiprotozoal": "Antimalarial, antileishmanial, trypanocidal, coccidiostat and antitrichomonal agents.",
    "antiviral": "Active against viruses, including inhibitors of viral enzymes.",
    "biocide": "Disinfectants and antimicrobial food or cosmetic preservatives.",
    "unspecified": "Asserted as an antimicrobial agent without a named microbial target group, "
                   "or in scope by curation but fitting no other class.",
}

GROUNDING_MEANING = {
    "EXACT": "The identifier is an ontology term asserted by ChEBI or ARO themselves.",
    "MINTED": "No defensible ontology identity; the record keeps a content-hashed antibioticmech: CURIE.",
    "REVIEW_NEEDED": "Grounding has not been decided yet.",
}


def _has_chebi_and_aro(doc: dict) -> bool:
    """Return whether both providers support this record's identity."""
    sources = {
        concept.get("source")
        for concept in (doc.get("source_concepts") or [])
        if isinstance(concept, dict)
    }
    return {"CHEBI", "ARO"}.issubset(sources)

# Mechanism-layer fields curation fills in over time, in the order the index
# page's coverage table shows them. Mirrors scripts/antibiotic_report.py's
# `mechanism` counters so the site and `just report` cannot disagree.
MECHANISM_FIELDS = [
    ("molecular_targets", "Molecular targets"),
    ("resistance_mechanisms", "Resistance mechanisms"),
    ("mode_of_action", "Mode of action"),
    ("causal_graphs", "Causal graphs"),
    ("activity_spectrum", "Activity spectrum"),
    ("producer_organisms", "Producer organisms"),
    ("discussions", "Discussions"),
    ("datasets", "Datasets"),
]

# The site shows each source's own wording. Lower-casing the enum name instead
# turned "Knock-out studies" into "knock out studies" and dropped the word that
# says WHAT correlated, on the 58 pages carrying a MIBiG producer. The schema
# quotes these terms in its permissible-value descriptions so the mapping stays
# checkable. The regression arrived with the enum conversion in #211 and was
# caught in review; #213 is the separate, and real, complaint that an empty
# cell made curator-authored producers look weaker.
LINK_EVIDENCE_LABELS = {
    "HETEROLOGOUS_EXPRESSION": "Heterologous expression",
    "KNOCK_OUT_STUDIES": "Knock-out studies",
    "ENZYMATIC_ASSAYS": "Enzymatic assays",
    "GENE_EXPRESSION_CORRELATED_WITH_PRODUCTION":
        "Gene expression correlated with compound production",
    "GENOMIC_METABOLOMIC_CORRELATION": "Correlation of genomic and metabolomic data",
    "IN_VITRO_EXPRESSION": "In vitro expression",
}


# CURIE prefixes this site resolves to an external page. The expansions come
# from the schema's `prefixes:` block, which #96 aligned with the casing the
# seeder writes, so one declaration serves validation, expansion and this site.
#
# Only the namespaces an xref slot may carry, plus the few `resolve_curie`
# labels on purpose. Taking every http prefix in the block minted 404 links on
# 260 pages -- the corpus's own w3id namespace resolves nowhere -- and on 1,935
# more for three print registries with no public resolver at all, which are
# shown as bare CURIEs instead.
# The LINCS host is unavailable and the GlyGen prefix points to GlyTouCan (#263).
NO_RESOLVER = {"reaxys", "beilstein", "gmelin", "lincs.smallmolecule", "glygen"}
# A base plus an id is not always a URL: these registries key their pages by
# id but serve them under a file suffix, which a trailing placeholder cannot
# express. Verified against each host.
URL_SUFFIX = {"ppdb": ".htm", "vsdb": ".htm", "bpdb": ".htm", "pesticides": ".html",
              "chemspider": ".html"}
ALSO_RESOLVED = {"NCBITaxon", "PHIPO", "UniProtKB"}


def _xref_url_templates() -> dict[str, str]:
    schema = yaml.safe_load(SCHEMA_PATH.read_text(encoding="utf-8"))
    alternation = re.match(r"\^\((.*)\):", schema["types"]["xref_curie"]["pattern"]).group(1)
    wanted = {p.replace("\\", "") for p in alternation.split("|")} | ALSO_RESOLVED
    return {prefix: base + "{}" + URL_SUFFIX.get(prefix, "")
            for prefix, base in (schema.get("prefixes") or {}).items()
            if prefix in wanted and prefix not in NO_RESOLVER and str(base).startswith("http")}


XREF_URL_TEMPLATES = _xref_url_templates()


def load_records() -> list[tuple[Path, dict]]:
    out = []
    for path in sorted(CORPUS_DIR.rglob("*.yaml")):
        doc = load_record(path)
        if isinstance(doc, dict):
            out.append((path, doc))
    return out


def load_chemical_map(record_ids: set[str]) -> dict:
    try:
        artifact = json.loads(CHEMICAL_MAP_ARTIFACT.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(
            f"missing {CHEMICAL_MAP_ARTIFACT.relative_to(REPO_ROOT)}; "
            "regenerate with `just chemical-map`"
        ) from None
    except json.JSONDecodeError as error:
        raise SystemExit(f"{CHEMICAL_MAP_ARTIFACT}: invalid JSON: {error}") from error
    rows = artifact.get("records") if isinstance(artifact, dict) else None
    if not isinstance(rows, list):
        raise SystemExit(f"{CHEMICAL_MAP_ARTIFACT}: records must be a list")
    map_ids = {
        row.get("identifier")
        for row in rows
        if isinstance(row, dict) and isinstance(row.get("identifier"), str)
    }
    if map_ids != record_ids or len(rows) != len(record_ids):
        raise SystemExit(
            f"{CHEMICAL_MAP_ARTIFACT}: identifiers do not match the live corpus; "
            "regenerate with `just chemical-map`"
        )
    return artifact


def extracted_at() -> str:
    if MANIFEST_PATH.exists():
        manifest = yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))
        if isinstance(manifest, dict) and manifest.get("retrieved_on"):
            conf = yaml.safe_load(CONF_PATH.read_text(encoding="utf-8"))
            dates = [download_date(manifest, name) for name in [*conf["chebi"]["files"], "aro.obo"]]
            first, last = min(dates), max(dates)
            return first if first == last else f"{first} to {last}"
    return "an unrecorded date"


def external_iri(identifier: str) -> str | None:
    prefix, _, local = identifier.partition(":")
    template = XREF_URL_TEMPLATES.get(prefix)
    return template.format(local) if template else None


@lru_cache(maxsize=1)
def term_labels() -> dict[str, str]:
    """Labels from the committed source inventories, never guessed from CURIEs."""
    labels: dict[str, set[str]] = defaultdict(set)
    sources = [
        ("chebi_antimicrobials.tsv", "chebi_id", "name"),
        ("aro_antibiotics.tsv", "aro_id", "name"),
        ("aro_antibiotics.tsv", "drug_class_id", "drug_class_label"),
        ("chebi_role_names.tsv", "role_id", "name"),
    ]
    for filename, id_key, label_key in sources:
        path = MANIFEST_PATH.parent / filename
        if path.exists():
            with path.open(encoding="utf-8", newline="") as source:
                for row in csv.DictReader(source, delimiter="\t"):
                    if row.get(id_key) and row.get(label_key):
                        labels[row[id_key]].add(row[label_key])
    return {key: next(iter(values)) for key, values in labels.items() if len(values) == 1}


def resolve_curie(curie: str, index: dict[str, dict], root: str) -> dict:
    """Turn a CURIE into a link: internal if it is a record in this corpus,
    external if its prefix is one this site resolves,
    otherwise a bare, unlinked CURIE."""
    entry = index.get(curie)
    if entry:
        href = f"{root}{entry['class_dir']}/{entry['slug']}.html"
        return {"id": curie, "label": entry["label"], "href": href}
    href = external_iri(curie)
    return {"id": curie, "label": term_labels().get(curie), "href": href}


def _resolve_protein_examples(
    examples: list[dict], index: dict[str, dict], root: str
) -> list[dict]:
    return [
        {
            **p,
            "resolved_uniprot_id": (
                resolve_curie(p["uniprot_id"], index, root) if p.get("uniprot_id") else None
            ),
            "resolved_taxon_id": (
                resolve_curie(p["taxon_id"], index, root) if p.get("taxon_id") else None
            ),
        }
        for p in examples
    ]


def build_record(path: Path, doc: dict, index: dict[str, dict], root: str) -> dict:
    class_dir = path.parent.name

    groups: dict[str, list[dict]] = defaultdict(list)
    for m in doc.get("resistance_mechanisms") or []:
        groups[m.get("mechanism_type") or "UNKNOWN"].append(
            {
                "label": m.get("label", ""),
                "aro_id": resolve_curie(m["aro_id"], index, root) if m.get("aro_id") else None,
                "gene_families": m.get("gene_families") or [],
                # Organismal context (#94). A route-level CARD determinant has
                # none of this; a PHI-base allele association is defined by it.
                #
                # Each CURIE is resolved beside the thing it denotes. Printing
                # "strain PH-1 NCBITaxon:5518" put a strain designation next to
                # a SPECIES id and re-asserted on the page the confusion the
                # record had just stopped asserting (#179).
                "taxon_label": m.get("taxon_label"),
                "taxon_id": (resolve_curie(m["taxon_id"], index, root)
                             if m.get("taxon_id") else None),
                "strain": m.get("strain"),
                "strain_taxon_id": (resolve_curie(m["strain_taxon_id"], index, root)
                                    if m.get("strain_taxon_id") else None),
                "protein_accession": (resolve_curie(m["protein_accession"], index, root)
                                      if m.get("protein_accession") else None),
                "phenotype_id": (resolve_curie(m["phenotype_id"], index, root)
                                 if m.get("phenotype_id") else None),
                "gene_id": m.get("gene_id"),
                "assay": m.get("assay"),
                "note": m.get("note"),
                "evidence": m.get("evidence") or [],
            }
        )
    # Largest group first, so the compound with 90 CARD-asserted determinants
    # opens on the group a reader is most likely looking for, not alphabetical
    # noise (#erythromycin-a has 90 across 3 mechanism types).
    resistance_groups = [
        {"mechanism_type": name, "rows": sorted(rows, key=lambda r: r["label"])}
        for name, rows in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    ]

    molecular_targets = [
        {
            "target_label": t.get("target_label", ""),
            "target_type": t.get("target_type"),
            "target_relation": t.get("target_relation"),
            "target_id": resolve_curie(t["target_id"], index, root) if t.get("target_id") else None,
            "taxon_id": t.get("taxon_id"),
            "taxon_label": t.get("taxon_label"),
            "strain": t.get("strain"),
            "experimental_context": t.get("experimental_context"),
            "evidence_status": t.get("evidence_status"),
            "source": t.get("source"),
            "source_version": t.get("source_version"),
            "source_retrieved_on": t.get("source_retrieved_on"),
            "measurements": t.get("measurements") or [],
            "protein_examples": _resolve_protein_examples(
                t.get("protein_examples") or [], index, root
            ),
            "evidence": t.get("evidence") or [],
        }
        for t in (doc.get("molecular_targets") or [])
    ]

    curation_history = [
        {**event, "date": (event.get("timestamp") or "")[:10]}
        for event in (doc.get("curation_history") or [])
    ]

    related_records = []
    for link in doc.get("related_records") or []:
        row = dict(link)
        if row.get("corpus") == "PathwayMech":
            slug = row["identifier"].replace(":", "_").replace("/", "_")
            row["url"] = f"https://culturebotai.github.io/PathwayMech/pages/records/{slug}.html"
        related_records.append(row)
    identifier = doc["identifier"]
    return {
        "identifier": identifier,
        "label": doc["label"],
        "iri": external_iri(identifier),
        "class_slug": class_dir,
        "antimicrobial_class": doc.get("antimicrobial_class", "?"),
        "grounding_status": doc.get("grounding_status", "?"),
        "curation_status": doc.get("curation_status", "?"),
        "definition": doc.get("definition"),
        "definition_source": doc.get("definition_source"),
        "structural_class": doc.get("structural_class"),
        "structural_class_id": (
            resolve_curie(doc["structural_class_id"], index, root)
            if doc.get("structural_class_id")
            else None
        ),
        "parent_compounds": [resolve_curie(c, index, root) for c in (doc.get("parent_compounds") or [])],
        "xrefs": [resolve_curie(c, index, root) for c in (doc.get("xrefs") or [])],
        "drug_xrefs": [resolve_curie(c, index, root) for c in (doc.get("drug_xrefs") or [])],
        "document_xrefs": [resolve_curie(c, index, root)
                           for c in (doc.get("document_xrefs") or [])],
        "activity_roles": [resolve_curie(c, index, root) for c in (doc.get("activity_roles") or [])],
        "structure": doc.get("chemical_structure") or None,
        "synonyms": [
            {"text": s.get("synonym_text", ""), "type": s.get("synonym_type"), "source": s.get("source")}
            for s in (doc.get("synonyms") or [])
        ],
        "source_concepts": doc.get("source_concepts") or [],
        "molecular_targets": molecular_targets,
        "related_records": related_records,
        "mode_of_action": doc.get("mode_of_action"),
        "mode_of_action_notes": doc.get("mode_of_action_notes"),
        "mode_of_action_target_scope": doc.get("mode_of_action_target_scope"),
        "cidality": doc.get("cidality"),
        "clinical_status": doc.get("clinical_status"),
        "activity_spectrum": doc.get("activity_spectrum") or [],
        "resistance_mechanisms": doc.get("resistance_mechanisms") or [],
        "resistance_groups": resistance_groups,
        "producer_organisms": [
            item | {"link_evidence_labels": [
                # An unmapped value would silently vanish from the page, so it
                # falls back to the code itself rather than to nothing.
                LINK_EVIDENCE_LABELS.get(method, method)
                for method in (item.get("link_evidence") or [])]}
            for item in (doc.get("producer_organisms") or [])
        ],
        "causal_graphs": [
            {
                **g,
                "nodes": [
                    {
                        **n,
                        "resolved_grounding": (
                            resolve_curie(n["grounding"], index, root)
                            if n.get("grounding")
                            else None
                        ),
                        "protein_examples": _resolve_protein_examples(
                            n.get("protein_examples") or [], index, root
                        ),
                    }
                    for n in g.get("nodes") or []
                ],
            }
            for g in doc.get("causal_graphs") or []
        ],
        "discussions": doc.get("discussions") or [],
        "datasets": doc.get("datasets") or [],
        "evidence": doc.get("evidence") or [],
        "curation_history": curation_history,
        "repo_path": str(path.relative_to(REPO_ROOT)),
    }


def class_hierarchy() -> dict[str, list[str]]:
    """Parent class dir -> narrower class dirs.

    A thin dir-slug view of `seed_from_sources.class_parents()`, which reads the
    schema's enum `is_a`. One copy of the hierarchy, shared with `just report`
    and the README block, because a hierarchy only the site honours is not one.
    """
    out: dict[str, list[str]] = {}
    for child, parent in class_parents().items():
        if parent in CLASS_DIRS and child in CLASS_DIRS:
            out.setdefault(CLASS_DIRS[parent], []).append(CLASS_DIRS[child])
    return out


def write_redirects(out_dir: Path, index: dict, env: Environment, written: set[Path]) -> None:
    ledger = CORPUS_DIR / "MOVED.tsv"
    if not ledger.exists():
        return
    template = env.get_template("redirect.html")
    with ledger.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            target = index.get(row["identifier"])
            if not target:
                continue
            if not re.fullmatch(r"[\w-]+", row["slug"]):
                raise ValueError(f"invalid slug in MOVED.tsv: {row['slug']!r}")
            old = out_dir / CLASS_DIRS[row["antimicrobial_class"]] / f"{row['slug']}.html"
            if old in written:  # A record can return to its former class.
                continue
            href = f"../{target['class_dir']}/{target['slug']}.html"
            old.parent.mkdir(exist_ok=True)
            old.write_text(template.render(href=href), encoding="utf-8")
            written.add(old)


def build(out_dir: Path, *, records: list[tuple[Path, dict]] | None = None) -> None:
    verify(CONTENT_DIR)
    # Explicit record lists are partial previews. Only full builds advertise the map.
    # Verify the saved generation before writing to the site.
    text_map = prepare_text_map(REPO_ROOT) if records is None else None
    records = load_records() if records is None else records
    chemical_map = load_chemical_map({doc["identifier"] for _, doc in records})
    if not records:
        raise SystemExit(f"no records under {CORPUS_DIR}; run `just seed-apply` first")

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )

    env.filters["graph_svg"] = graph_svg
    env.globals.update(
        text_map_enabled=text_map is not None,
        content=CONTENT,
        content_profile=CONTENT_PROFILE,
        published_taxon_ids=frozenset(
            line
            for line in TAXONMECH_IDS_PATH.read_text(encoding="utf-8").splitlines()
            if line.startswith("NCBITaxon:")
        ),
    )

    # A CURIE referenced by another record (parent_compounds, xrefs,
    # activity_roles, a molecular target, a resistance determinant) is
    # usually NOT itself a record — that is what makes it a cross-reference —
    # but a few are (e.g. one compound's parent_compounds naming another
    # AntibioticRecord's ChEBI CURIE), and those deserve an internal link with
    # a real label rather than a bare, unlinked CURIE.
    index = {doc["identifier"]: {"class_dir": path.parent.name, "slug": path.stem, "label": doc["label"]}
             for path, doc in records}

    # Rendering PRUNES every unrecognised file under out_dir when it finishes, so
    # check before writing anything that this directory is ours to manage. `--out`
    # is documented and easy to point at a real directory; the marker file makes
    # "previously rendered site" checkable instead of assumed.
    marker_path = out_dir / ".antibioticmech-site"
    if out_dir.exists() and any(out_dir.iterdir()) and not marker_path.exists():
        raise SystemExit(
            f"refusing to render into {out_dir}: it is not empty and carries no "
            f".antibioticmech-site marker, and rendering prunes unrecognised files. "
            f"Render into an empty directory, or create the marker if this really is "
            f"a previously rendered site."
        )
    written: set[Path] = set()

    def copy_asset(source: Path, name: str) -> None:
        destination = out_dir / name
        shutil.copyfile(source, destination)
        written.add(destination)

    out_dir.mkdir(parents=True, exist_ok=True)
    class_dirs = sorted({path.parent.name for path, _ in records})
    for class_dir in class_dirs:
        (out_dir / class_dir).mkdir(exist_ok=True)
    (out_dir / "class").mkdir(exist_ok=True)
    (out_dir / "data").mkdir(exist_ok=True)

    # Corpus-wide stats need a full pass before the footer of the FIRST record
    # page can be rendered — reading the fields straight off `doc` here, not
    # through build_record(), so this stays a cheap dict pass rather than a
    # second full page-building pass over 2,603 records.
    total = len(records)
    curation_counts = Counter(doc.get("curation_status", "?") for _, doc in records)
    grounding_counts = Counter(doc.get("grounding_status", "?") for _, doc in records)
    multi_source = sum(1 for _, doc in records if _has_chebi_and_aro(doc))
    structure_complete = sum(
        1 for _, doc in records if (doc.get("chemical_structure") or {}).get("standard_inchi_key")
    )
    mechanism_counts = {
        key: sum(1 for _, doc in records if doc.get(key)) for key, _label in MECHANISM_FIELDS
    }

    import hashlib
    digest_h = hashlib.sha256()
    for _, doc in records:
        row_key = (
            f"{doc.get('identifier', '')}:{doc.get('curation_status', '')}:"
            f"{len(doc.get('curation_history') or [])}\n"
        )
        digest_h.update(row_key.encode())
    corpus_digest = digest_h.hexdigest()[:12]

    stats = {
        "total": total,
        "extracted_at": extracted_at(),
        "corpus_digest": corpus_digest,
        "reviewed": curation_counts.get("REVIEWED", 0),
        "seeded": curation_counts.get("SEEDED", 0),
        "seeded_pct": round(100 * curation_counts.get("SEEDED", 0) / total, 1),
        "grounded": grounding_counts.get("EXACT", 0),
        "multi_source": multi_source,
        "structure_complete": structure_complete,
    }
    groundings = [
        {"name": name, "count": count, "meaning": GROUNDING_MEANING.get(name, "")}
        for name, count in grounding_counts.most_common()
    ]
    mechanism = [
        {"label": label, "count": mechanism_counts[key], "pct": round(100 * mechanism_counts[key] / total, 1)}
        for key, label in MECHANISM_FIELDS
    ]

    by_class: dict[str, list[dict]] = defaultdict(list)
    href_by_identifier: dict[str, str] = {}
    activity_written: set[Path] = set()
    activity_pages: list[str] = []
    browse_rows: list[list] = []
    for path, doc in records:
        class_dir = path.parent.name
        sources = sorted({c["source"] for c in (doc.get("source_concepts") or [])})

        record = build_record(path, doc, index, root="../")
        vector = "".join("+" if record[key] else "-" for key in ("synonyms", "drug_xrefs", "document_xrefs"))
        publication = render_activity_pages(doc, path, out_dir, env, stats)
        activity_written.update(publication["written"])
        activity_pages.extend(publication["pages"])
        if "activity" in publication:
            record["activity"] = publication["activity"]
            record["activity_spectrum"] = publication["preview"]
        (out_dir / class_dir / f"{path.stem}.html").write_text(
            env.get_template("record.html").render(r=record, root="../", stats=stats),
            encoding="utf-8",
        )

        href_by_identifier[str(doc.get("identifier"))] = f"{class_dir}/{path.stem}.html"
        idents = [
            doc["identifier"], *(doc.get("xrefs") or []),
            (doc.get("chemical_structure") or {}).get("standard_inchi_key"),
            *(c.get("source_id") for c in doc.get("source_concepts") or []),
        ]
        by_class[class_dir].append(
            {
                "label": doc["label"],
                "identifier": doc["identifier"],
                "identifiers": idents,
                "vector": vector,
                "slug": path.stem,
                "structural_class": doc.get("structural_class") or "",
                "grounding": doc.get("grounding_status", "?"),
                "status": doc.get("curation_status", "?"),
                "sources": sources,
            }
        )
        bits = (
            (1 if doc.get("molecular_targets") else 0)
            | (2 if doc.get("mode_of_action") else 0)
            | (4 if doc.get("resistance_mechanisms") else 0)
            | (8 if doc.get("activity_spectrum") else 0)
        )
        browse_rows.append(
            [
                doc["label"],
                path.stem,
                class_dir,
                doc.get("antimicrobial_class", ""),
                doc.get("structural_class") or "—",
                doc.get("grounding_status", "?"),
                doc.get("curation_status", "?"),
                ", ".join(sources),
                " ".join(filter(None, idents)),
                bits,
                vector,
            ]
        )

    # Filing is exclusive but the classes are not disjoint: mycobacteria are
    # bacteria, so antimycobacterial records ARE antibacterial ones and a reader
    # on the antibacterial page would otherwise never learn that 78 more sit one
    # click away. Read from the schema so the site cannot disagree with it.
    narrower = class_hierarchy()

    # A subclass must sit immediately after ITS OWN parent. Sorted by directory
    # name, "antimycobacterial" landed after "antifungal", so the indented row
    # and the note saying it is "already counted in the row above it" pointed at
    # the wrong row — the page asserted antimycobacterial were antifungals.
    ordered: list[str] = []
    for class_dir in class_dirs:
        if any(class_dir in kids for kids in narrower.values()):
            continue                       # placed with its parent, below
        ordered.append(class_dir)
        ordered.extend(child for child in narrower.get(class_dir, [])
                       if child in class_dirs)
    # Anything whose parent has no records of its own still has to appear.
    ordered.extend(c for c in class_dirs if c not in ordered)

    parent_of = {child: parent for parent, kids in narrower.items() for child in kids}

    # rollup_by_class keys on ENUM names; the site works in directory slugs.
    # Passing slugs straight in silently rolled nothing up and showed 1037 where
    # 1115 belongs — the very number this change exists to correct.
    enum_of_dir = {d: e for e, d in CLASS_DIRS.items()}

    def rolled(per_dir: dict[str, int]) -> dict[str, int]:
        by_enum = rollup_by_class({enum_of_dir[d]: n for d, n in per_dir.items()
                                   if d in enum_of_dir})
        return {d: by_enum.get(enum_of_dir[d], n) for d, n in per_dir.items()}

    inclusive = rolled({d: len(by_class[d]) for d in class_dirs})
    grounded_incl = rolled({d: sum(1 for i in by_class[d] if i["grounding"] == "EXACT")
                            for d in class_dirs})

    classes = []
    class_pages: list[str] = []
    for class_dir in ordered:
        items = by_class[class_dir]
        classes.append(
            {
                "label": CLASS_LABEL.get(class_dir, class_dir.replace("-", " ").title()),
                "slug": class_dir,
                "count": len(items),
                "count_inclusive": inclusive.get(class_dir, len(items)),
                "broader_of": bool(narrower.get(class_dir)),
                "is_narrower": class_dir in parent_of,
                # Named in the row text, not conveyed by an indent alone: a
                # screen reader hears an ordinary row, and the indent is a lie
                # the moment the sort order changes.
                "parent_label": CLASS_LABEL.get(parent_of.get(class_dir, ""),
                                                (parent_of.get(class_dir) or "").title()),
                # Every derived figure follows the count actually DISPLAYED. A
                # parent showing 1115 with a bar drawn from 1037, or an
                # inclusive count beside an exclusive "grounded", is the same
                # class of error this commit exists to fix, one column over.
                "pct": round(100 * inclusive.get(class_dir, len(items)) / total),
                "grounded": grounded_incl.get(class_dir, 0),
                "description": CLASS_BLURB.get(class_dir, ""),
                "narrower": [
                    {"slug": child, "label": CLASS_LABEL.get(child, child.title()),
                     "count": len(by_class.get(child, []))}
                    for child in narrower.get(class_dir, []) if by_class.get(child)
                ],
                "broader": next(
                    ({"slug": parent, "label": CLASS_LABEL.get(parent, parent.title())}
                     for parent, kids in narrower.items() if class_dir in kids), None),
            }
        )
        ordered = sorted(items, key=lambda r: r["label"])
        content_counts = CONTENT.counts(row["vector"] for row in ordered)
        chunks = [ordered[i:i + CLASS_PAGE_SIZE] for i in range(0, len(ordered), CLASS_PAGE_SIZE)] or [[]]
        pager = [
            {"n": n, "href": f"{class_dir}.html" if n == 1 else f"{class_dir}-{n}.html"}
            for n in range(1, len(chunks) + 1)
        ]
        for n, chunk in enumerate(chunks, start=1):
            target = out_dir / "class" / (f"{class_dir}.html" if n == 1 else f"{class_dir}-{n}.html")
            target.write_text(
                env.get_template("class.html").render(
                    label=CLASS_LABEL.get(class_dir, class_dir.replace("-", " ").title()),
                    slug=class_dir,
                    description=CLASS_BLURB.get(class_dir, ""),
                    narrower=[c for c in classes if c["slug"] == class_dir][0]["narrower"],
                    broader=[c for c in classes if c["slug"] == class_dir][0]["broader"],
                    records=chunk,
                    total=len(ordered),
                    page=n,
                    pager=pager if len(pager) > 1 else [],
                    index_url=f"{class_dir}.json",
                    content_counts=content_counts,
                    root="../",
                    stats=stats,
                ),
                encoding="utf-8",
            )
            class_pages.append(f"class/{target.name}")
        # A compact index so the filter can search the WHOLE class, not just
        # the page in front of you — the same trade HabitatMech's category
        # pages make, for the same reason (antibacterial alone is 4 pages).
        (out_dir / "class" / f"{class_dir}.json").write_text(
            json.dumps(
                [[r["label"], r["slug"], r["structural_class"], r["grounding"], r["status"],
                  ", ".join(r["sources"]), " ".join(filter(None, r["identifiers"])), r["vector"]]
                 for r in ordered],
                separators=(",", ":"), ensure_ascii=False,
            ),
            encoding="utf-8",
        )

    (out_dir / "index.html").write_text(
        env.get_template("index.html").render(
            stats=stats, classes=classes, groundings=groundings, mechanism=mechanism, root=""
        ),
        encoding="utf-8",
    )
    (out_dir / "browse.html").write_text(
        env.get_template("browse.html").render(stats=stats, classes=classes, root="",
                                               content_counts=CONTENT.counts(row[10] for row in browse_rows)),
        encoding="utf-8",
    )
    (out_dir / "catalogue-tree.html").write_text(
        env.get_template("catalogue-tree.html").render(root="", stats=stats), encoding="utf-8"
    )
    browse_rows.sort(key=lambda r: r[0])
    (out_dir / "browse-index.json").write_text(
        json.dumps(browse_rows, separators=(",", ":"), ensure_ascii=False),
        encoding="utf-8",
    )
    if text_map is not None:
        target = out_dir / "text-map" / "index.html"
        target.parent.mkdir(exist_ok=True)
        target.write_text(
            env.get_template("text_map.html").render(root="../", stats=stats, view=text_map),
            encoding="utf-8",
        )
        written.add(target)

    # Keep the historical projection and its address. Never link a retired compound.
    map_path = REPO_ROOT / "data" / "embeddings" / "corpus_map.json"
    map_rendered = map_path.exists()
    if map_rendered:
        corpus_map = json.loads(map_path.read_text(encoding="utf-8"))
        corpus_map["points"] = [p for p in corpus_map["points"] if p[3] in href_by_identifier]
        corpus_map["n"] = len(corpus_map["points"])
        # The browser needs record URLs; it must not have to guess a slug.
        corpus_map["hrefs"] = {p[3]: href_by_identifier[p[3]]
                               for p in corpus_map["points"]}
        (out_dir / "map.html").write_text(
            env.get_template("map.html").render(
                stats=stats, map=corpus_map,
                # Escaped for embedding in a <script> block: a label containing
                # "</script>" would otherwise end the element early. The template
                # marks this |safe, so the escaping has to happen here.
                map_json=json.dumps(corpus_map, separators=(",", ":"))
                .replace("<", "\\u003c").replace("\u2028", "\\u2028")
                .replace("\u2029", "\\u2029"), root=""),
            encoding="utf-8")

    seq_map_path = REPO_ROOT / "data" / "embeddings" / "sequence_map.json"
    seq_map_rendered = seq_map_path.exists()
    if seq_map_rendered:
        seq_map = json.loads(seq_map_path.read_text(encoding="utf-8"))
        (out_dir / "sequence-map.html").write_text(
            env.get_template("sequence_map.html").render(
                stats=stats,
                seq_map=seq_map,
                seq_map_json=json.dumps(seq_map, separators=(",", ":"))
                .replace("<", "\\u003c").replace("\u2028", "\\u2028")
                .replace("\u2029", "\\u2029"),
                root="",
            ),
            encoding="utf-8",
        )
        copy_asset(seq_map_path, "data/sequence_map.json")

    (out_dir / "chemical-map.html").write_text(
        env.get_template("chemical_map.html").render(
            stats=stats,
            quality=chemical_map["quality"],
            model_version=chemical_map["model_version"],
            root="",
        ),
        encoding="utf-8",
    )
    (out_dir / "404.html").write_text(
        env.get_template("not_found.html").render(root=SITE_BASE, stats=stats),
        encoding="utf-8",
    )
    for name, source in TEMPLATE_ASSETS.items():
        copy_asset(TEMPLATES_DIR / source, name)
    for asset in ("record-facets.css", "record-facets.js"):
        copy_asset(CONTENT_DIR / asset, asset)
    copy_asset(CHEMICAL_MAP_ARTIFACT, "data/chemical-structure-map.json")
    # Search metadata is a presentation sidecar: it cannot change scientific
    # distances, coordinates or the hash-bound structure-map artifact.
    search_ids = {
        doc["identifier"]: list(filter(None, [
            doc["identifier"], (doc.get("chemical_structure") or {}).get("standard_inchi_key"),
            *(doc.get("xrefs") or []),
            *(item.get("source_id") for item in doc.get("source_concepts") or []),
        ])) for _, doc in records
    }
    (out_dir / "data" / "chemical-search.json").write_text(
        json.dumps(search_ids, ensure_ascii=False, sort_keys=True), encoding="utf-8"
    )
    # Without this, Pages runs Jekyll over the site and silently drops any
    # path beginning with an underscore — a 404 rather than a visible error.
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")

    listed = [
        "index.html", "browse.html", "chemical-map.html", "catalogue-tree.html", "404.html", *class_pages,
    ]
    if text_map is not None:
        listed.append("text-map/")
    if seq_map_rendered:
        listed.insert(listed.index("chemical-map.html") + 1, "sequence-map.html")
    listed += [f"{path.parent.name}/{path.stem}.html" for path, _ in records] + activity_pages
    urls = "\n".join(f"  <url><loc>{SITE_BASE}{page}</loc></url>" for page in listed)
    (out_dir / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n",
        encoding="utf-8",
    )
    (out_dir / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE_BASE}sitemap.xml\n", encoding="utf-8"
    )

    # Remove pages for records that no longer exist. Curation can rename a
    # record's slug or move it to a different class, so the set of live pages
    # shrinks and shifts, not just grows; without this, pages/ keeps serving a
    # stale page forever and --check would have nothing to catch it with.
    written |= {
        out_dir / "index.html", out_dir / "browse.html", out_dir / "browse-index.json",
        out_dir / "catalogue-tree.html",
        out_dir / "chemical-map.html",
        out_dir / "data" / "chemical-search.json",
        out_dir / "404.html",
        out_dir / ".nojekyll",
        out_dir / "sitemap.xml", out_dir / "robots.txt",
    }
    if map_rendered:
        written.add(out_dir / "map.html")
    if seq_map_rendered:
        written.add(out_dir / "sequence-map.html")
    written |= {out_dir / page for page in class_pages}
    written |= {out_dir / "class" / f"{d}.json" for d in class_dirs}
    written |= {out_dir / path.parent.name / f"{path.stem}.html" for path, _ in records}
    written |= activity_written
    write_redirects(out_dir, index, env, written)
    marker = out_dir / ".antibioticmech-site"
    written.add(marker)
    marker.write_text("Generated by scripts/render_pages.py; safe to prune.\n", encoding="utf-8")
    pruned = 0
    for existing in sorted(out_dir.rglob("*")):
        if existing.is_file() and existing not in written:
            existing.unlink()
            pruned += 1
    # A pruned record page can leave its class directory empty (the class was
    # removed entirely, not just shrunk); an empty dir is otherwise silent
    # debris that --check cannot see because filecmp only walks files.
    for existing in sorted(out_dir.rglob("*"), reverse=True):
        if existing.is_dir() and not any(existing.iterdir()):
            existing.rmdir()

    print(f"rendered {total} compound pages, {len(classes)} classes"
          + (f", pruned {pruned} stale" if pruned else "")
          + f" -> {out_dir}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=PAGES_DIR)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Render to a temp dir and fail if pages/ differs — the site is "
        "committed, so it can go stale against the corpus exactly as records "
        "could go stale against data/raw/.",
    )
    args = parser.parse_args(argv)

    if not args.check:
        build(args.out)
        if args.out.resolve() == PAGES_DIR.resolve():
            shutil.copyfile(PAGES_DIR / "404.html", REPO_ROOT / "404.html")
        return 0

    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "site"
        build(target)
        stale = []
        root_404 = REPO_ROOT / "404.html"
        if not root_404.exists() or root_404.read_bytes() != (target / "404.html").read_bytes():
            stale.append("../404.html")
        for rendered in sorted(target.rglob("*")):
            if rendered.is_dir():
                continue
            committed = PAGES_DIR / rendered.relative_to(target)
            if not committed.exists() or not filecmp.cmp(rendered, committed, shallow=False):
                stale.append(str(rendered.relative_to(target)))
        extra = [
            str(p.relative_to(PAGES_DIR))
            for p in sorted(PAGES_DIR.rglob("*"))
            if p.is_file() and not (target / p.relative_to(PAGES_DIR)).exists()
        ]
        if stale or extra:
            print(f"pages/ is stale: {len(stale)} differing, {len(extra)} orphaned", file=sys.stderr)
            for name in (stale + extra)[:10]:
                print(f"  {name}", file=sys.stderr)
            print("\nRegenerate with `just render`.", file=sys.stderr)
            return 1
        print("pages/ is in step with the corpus")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
