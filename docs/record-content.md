# Catalogue content fields

In Browse, the content filters count the entire compound catalogue. On a class page they count every record filed in that class, including later pages. The three cells next to a compound name and the filters use the same index entry. Readers can combine recorded and missing fields with the existing catalogue controls.

| Cell | Detail section | YAML field | Recorded | Not recorded |
|---|---|---|---:|---:|
| Alias | Also called | `synonyms` | 2,788 | 337 |
| Reg | Drug registries | `drug_xrefs` | 757 | 2,368 |
| Doc | Patents and articles | `document_xrefs` | 983 | 2,142 |

The generator assessed all 3,125 source records in tree `1302f709d05eee470f0857595246fbc4979cdbc6`. Each positive state means the corresponding detail section contains at least one entry. An omitted or empty list in a complete source record gives a checked negative. Other references elsewhere on the detail page have separate meanings. Unassessed and inapplicable have distinct states in the shared viewer. An unavailable index offers a retry.

The native generator owns the three-field profile and emits the vector into both indexes. The shared viewer and release verifier are in `src/antibioticmech/record_content`. After a site build, `uv run python scripts/adhoc/check_record_content.py --pages pages` compares every source record, both indexes and every detail section. Set `--site` to a served `browse.html` URL in an environment with Playwright and Chrome to exercise both browser routes.
