"""Exercise SVG integrity and safety independently of the record corpus."""

import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from mechanism_graph import graph_svg  # noqa: E402

NS = {"s": "http://www.w3.org/2000/svg"}


def svg(graph, instance="one"):
    html = str(graph_svg(graph, instance))
    return ET.fromstring(html[html.index("<svg ") : html.index("</svg>") + 6])


def test_cycles_parallel_edges_isolated_and_unresolved_nodes_are_visible():
    graph = {
        "title": "Mechanism",
        "nodes": [
            {"node_id": "a", "label": "Source"},
            {"node_id": "b", "label": "Target"},
            {"node_id": "alone", "label": "Isolated"},
        ],
        "edges": [
            {"subject": "a", "object": "b", "predicate": "activates"},
            {"subject": "a", "object": "b", "predicate": "binds"},
            {"subject": "b", "object": "a", "predicate": "feedback"},
            {"subject": "b", "object": "b", "predicate": "self"},
            {"subject": "b", "object": "missing", "predicate": "causes"},
        ],
    }
    root = svg(graph)
    nodes = root.findall('.//s:g[@class="graph-node"]', NS)
    edges = root.findall('.//s:g[@class="graph-edge"]', NS)
    assert {n.attrib["data-node-id"] for n in nodes} == {"a", "b", "alone", "missing"}
    assert len(edges) == 5
    assert len({e.find("s:path", NS).attrib["d"] for e in edges}) == 5
    assert all(e.find("s:path", NS).attrib.get("marker-end") for e in edges)
    assert "UNRESOLVED" in "".join(root.itertext())
    assert graph["nodes"][-1]["node_id"] == "alone"  # source remains untouched


def test_labels_evidence_and_ids_are_escaped_and_keyboard_accessible():
    attack = '<script>alert("x")</script> & "quoted"'
    graph = {
        "title": attack,
        "nodes": [{"node_id": attack, "label": attack}],
        "edges": [
            {
                "subject": attack,
                "object": attack,
                "predicate": attack,
                "evidence": [{"reference": "PMID:123"}],
            }
        ],
    }
    root = svg(graph)
    assert root.find(".//s:script", NS) is None
    assert attack in "".join(root.itertext())
    assert "PMID:123" in "".join(root.itertext())
    assert all(g.attrib["tabindex"] == "0" for g in root.findall(".//s:g", NS))
    assert root.attrib["aria-labelledby"]


def test_multiple_graphs_have_distinct_markers_and_deterministic_output():
    graph = {"nodes": [{"node_id": "a", "label": "A"}], "edges": []}
    one, two = svg(graph, "one"), svg(graph, "two")
    assert one.find(".//s:marker", NS).attrib["id"] != two.find(".//s:marker", NS).attrib["id"]
    assert str(graph_svg(graph, "one")) == str(graph_svg(graph, "one"))
    assert "<svg" not in str(graph_svg({}))


def _record_graph(slug):
    folder = Path(__file__).resolve().parents[1] / "data/antibiotics/antibacterial"
    return yaml.safe_load((folder / f"{slug}.yaml").read_bytes())["causal_graphs"][0]


def _curves(root):
    for edge in root.findall("s:g[@class='graph-edge']", NS):
        yield edge, edge.find("s:path", NS).get("d")


@pytest.mark.parametrize("slug", ["ciprofloxacin", "novobiocin", "trimethoprim"])
def test_predicates_have_separate_space_outside_nodes(slug):
    root = svg(_record_graph(slug))
    occupied = list(_boxes(root).values())
    for edge, _ in _curves(root):
        label = edge.find("s:text", NS)
        x, y = float(label.get("x")), float(label.get("y"))
        half = 4 * len(label.text) + 4
        for left, top, right, bottom in occupied:
            assert x + half <= left or x - half >= right or y + 5 <= top or y - 14 >= bottom, label.text
        occupied.append((x - half, y - 14, x + half, y + 5))


def _boxes(root):
    result = {}
    for node in root.findall("s:g[@class='graph-node']", NS):
        rect = node.find("s:rect", NS)
        x, y, w, h = (float(rect.get(k)) for k in ("x", "y", "width", "height"))
        result[node.get("data-node-id")] = (x, y, x + w, y + h)
    return result


def test_incoming_arrowheads_are_separated_on_the_target_boundary():
    root = svg(_record_graph("ciprofloxacin"))
    tips = []
    for edge, path in _curves(root):
        x, y = map(float, path.split()[-1].split(","))
        left, top, right, bottom = _boxes(root)[edge.get("data-object")]
        assert left <= x <= right and top <= y <= bottom
        assert x in (left, right) or y in (top, bottom)
        assert all(math.dist((x, y), tip) >= 12 for tip in tips)
        tips.append((x, y))


def _sample(path):
    """Evaluate the emitted absolute SVG line and cubic segments, including bends."""
    start = None
    for command, args in re.findall(r"([MLC])([^MLC]+)", path):
        points = [tuple(map(float, pair.split(","))) for pair in args.split()]
        if command != "M":
            assert start is not None
            for i in range(101):
                t = i / 100
                weights = (1 - t, t) if command == "L" else (
                    (1 - t)**3, 3 * t * (1 - t)**2, 3 * t**2 * (1 - t), t**3,
                )
                yield tuple(sum(w * v for w, v in zip(weights, axis, strict=True))
                            for axis in zip(start, *points, strict=True))
        start = points[-1]


def test_skip_edge_clears_the_intermediate_box():
    root = svg(_record_graph("triclosan"))
    edge, path = next((g, d) for g, d in _curves(root) if g.find("s:text", NS).text == "enables")
    samples = list(_sample(path))
    assert samples
    for node, (left, top, right, bottom) in _boxes(root).items():
        if node not in (edge.get("data-subject"), edge.get("data-object")):
            assert not any(left < x < right and top < y < bottom for x, y in samples), node


def test_readable_size_is_the_default_with_optional_fit_and_native_scrolling():
    html = str(graph_svg(_record_graph("ciprofloxacin")))
    assert 'tabindex="0" role="region"' in html and "overflow:auto" in html
    assert "Fit to width" in html and 'type="checkbox" checked' not in html
    assert ".mechanism-svg{width:100%" not in html
    assert re.search(r":checked\s*~\s*div svg\s*\{width:100%;height:auto", html)


def test_caption_describes_focus_highlighting_and_points_to_the_tables():
    html = str(graph_svg(_record_graph("ciprofloxacin")))
    caption = html.split("<figcaption>")[1].split("</figcaption>")[0].lower()
    assert "focus" in caption and "highlight" in caption and "tables" in caption
    assert ".graph-edge:focus path" in html and ".graph-node:focus rect" in html
