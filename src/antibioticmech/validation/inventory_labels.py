"""Read canonical names for the shared OAK check from the pinned inventories."""

import csv

from oaklib.interfaces.ontology_interface import OntologyInterface

_COLUMNS = {
    "chebi_antimicrobials.tsv": [("chebi_id", "name")],
    "aro_antibiotics.tsv": [("aro_id", "name"), ("drug_class_id", "drug_class_label")],
}


class AntibioticInventoryImplementation(OntologyInterface):
    """Expose inventory identifiers and names to the canonical-label policy."""

    def __init__(self, resource):
        super().__init__(resource)
        path = resource.local_path
        self._labels = {}
        with path.open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                for key, name in _COLUMNS[path.name]:
                    curie, label = row[key], row[name]
                    if key == "drug_class_id" and not curie and not label:
                        continue
                    if not curie or not label or self._labels.setdefault(curie, label) != label:
                        raise ValueError(f"{path}: missing or conflicting name for {curie!r}")
        if not self._labels:
            raise ValueError(f"{path}: empty inventory")

    def entities(self):
        return iter(self._labels)

    def label(self, curie):
        return self._labels.get(curie)
