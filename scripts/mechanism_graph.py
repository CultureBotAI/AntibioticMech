"""Deterministic, dependency-free SVG diagrams for record mechanism graphs.

SVG is emitted during the site build, including for asynchronously loaded record
fragments. No browser library, network request or JavaScript is needed. Tables
remain the complete, accessible evidence view. The layout never infers edges.
"""

from __future__ import annotations

import json
import textwrap
from collections import defaultdict, deque
from hashlib import sha256
from html import escape

from markupsafe import Markup


def _layout(nodes, edges, lines):
    """Place layers top to bottom, with one labelled exit per directed edge."""
    outgoing, incoming = defaultdict(list), defaultdict(list)
    for i, (source, target, _) in enumerate(edges):
        outgoing[source].append(i)
        incoming[target].append(i)

    # Use the longest path from any root. A shortcut must not pull its
    # destination up beside another predecessor. Cyclic edges can use the
    # outside routes below even when neither end has a topological rank.
    level = dict.fromkeys(nodes, 0)
    remaining = {key: len(incoming[key]) for key in nodes}
    queue = deque(key for key in nodes if not remaining[key])
    while queue:
        source = queue.popleft()
        for i in outgoing[source]:
            target = edges[i][1]
            level[target] = max(level[target], level[source] + 1)
            remaining[target] -= 1
            if not remaining[target]:
                queue.append(target)

    layers = defaultdict(list)
    for key in nodes:
        layers[level[key]].append(key)
    detours = {
        i: lane for lane, i in enumerate(
            i for i, (a, b, _) in enumerate(edges) if level[b] != level[a] + 1
        )
    }
    box_h = max(76, 40 + max(map(len, lines.values())) * 17)
    box_w = 248
    for key in nodes:
        ports = outgoing[key]
        # Adjacent predicates have separate horizontal slots before the
        # curves can cross. Reserve room for long predicates and fan-in.
        slot = max((8 * len(edges[i][2]) + 24 for i in ports), default=0)
        box_w = max(box_w, len(ports) * slot, 28 * len(incoming[key]))
    row_w = max(map(len, layers.values())) * (box_w + 32) - 32
    extra = 16 * len(detours)
    top = 32 + extra if detours else 16
    gap = 88 + 2 * extra
    positions = {}
    for rank in sorted(layers, reverse=True):
        # Place shared sources between the destinations they feed.
        def destination_center(key):
            xs = [positions[edges[i][1]][0] for i in outgoing[key] if i not in detours]
            return sum(xs) / len(xs) if xs else row_w

        row = sorted(layers[rank], key=destination_center)
        start = 16 + (row_w - (len(row) * (box_w + 32) - 32)) / 2
        for j, key in enumerate(row):
            positions[key] = (start + j * (box_w + 32), top + rank * (box_h + gap))

    def ports_for(key, indices, opposite):
        # Give every arrow a distinct attachment, with outside routes last.
        ordered = sorted(indices, key=lambda i: (i in detours, positions[edges[i][opposite]][0]))
        return {i: positions[key][0] + (j + 0.5) * box_w / len(ordered)
                for j, i in enumerate(ordered)}

    exits, entries = {}, {}
    for key in nodes:
        exits.update(ports_for(key, outgoing[key], 1))
        entries.update(ports_for(key, incoming[key], 0))
    routes = []
    for i, (a, b, _) in enumerate(edges):
        sx, sy = exits[i], positions[a][1] + box_h
        tx, ty = entries[i], positions[b][1]
        if i in detours:
            # Skip, return and loop edges turn only in the clear gaps between
            # rows and travel vertically beyond the rightmost box.
            lane = detours[i] * 16
            right = row_w + 40 + lane
            leave, enter = sy + 50 + lane, ty - 24 - lane
            path = (f"M{sx},{sy} L{sx},{leave} L{right},{leave} "
                    f"L{right},{enter} L{tx},{enter} L{tx},{ty}")
        else:
            bend = (sy + 38 + ty) / 2
            path = f"M{sx},{sy} L{sx},{sy + 38} C{sx},{bend} {tx},{bend} {tx},{ty}"
        routes.append((path, sx, sy + 26))
    width = row_w + 32 + (24 + extra if detours else 0)
    height = top + max(layers) * (box_h + gap) + box_h + (52 + extra if detours else 16)
    return positions, routes, box_w, box_h, width, height


def graph_svg(graph: dict, instance: str = "graph") -> Markup:
    """Render every supplied node and directed edge, including cycles/isolates.

    Missing endpoints appear as dashed placeholders. The node and evidence
    tables remain available below the scrollable diagram.
    """
    nodes = {str(n["node_id"]): dict(n) for n in (graph.get("nodes") or [])}
    edges = graph.get("edges") or []
    if not nodes and not edges:
        return Markup('<p class="graph-empty">No graph nodes or edges recorded.</p>')
    for edge in edges:
        for key in ("subject", "object"):
            node_id = str(edge[key])
            nodes.setdefault(
                node_id, {"node_id": node_id, "label": node_id, "node_type": "UNRESOLVED", "unresolved": True}
            )
    uid = (
        "graph-"
        + sha256((str(instance) + json.dumps(graph, sort_keys=True, default=str)).encode()).hexdigest()[:16]
    )
    title = str(graph.get("title") or graph.get("graph_id") or "Mechanism graph")
    lines = {key: textwrap.wrap(str(n.get("label") or key), 28) or [key] for key, n in nodes.items()}
    links = [(str(e["subject"]), str(e["object"]), str(e.get("predicate") or "related to"))
             for e in edges]
    positions, routes, box_w, box_h, width, height = _layout(nodes, links, lines)
    out = [
        '<figure class="mechanism-diagram" style="margin:1rem 0">',
        "<figcaption>Arrows point from subject to object. Focus or hover to highlight a node "
        "or arrow. The tables below give labels and evidence.</figcaption>",
        f'<input type="checkbox" id="{uid}-scale"/>'
        f'<label for="{uid}-scale"> Fit to width</label> · Scroll to explore at full size',
        f"<style>#{uid}-scale:checked ~ div svg {{width:100%;height:auto}}</style>",
        '<div tabindex="0" role="region" aria-label="Scrollable mechanism graph" '
        'style="overflow:auto;max-height:75vh;border:1px solid #94a3b8;'
        'border-radius:8px;background:#f8fafc">',
        f'<svg xmlns="http://www.w3.org/2000/svg" class="mechanism-svg" role="img" '
        f'aria-labelledby="{uid}-title {uid}-desc" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        'style="display:block;margin:auto;max-width:none;font:13px system-ui,sans-serif;color:#172033">',
        f'<title id="{uid}-title">{escape(title)}</title>',
        f'<desc id="{uid}-desc">{len(nodes)} nodes and {len(edges)} directed relationships. '
        "Labels and evidence are also available in the adjacent table.</desc>",
        f'<defs><marker id="{uid}-arrow" markerWidth="10" markerHeight="8" '
        'refX="10" refY="4" orient="auto" markerUnits="userSpaceOnUse">'
        '<path d="M0,0 L10,4 L0,8 Z" fill="#475569"/></marker></defs>',
        "<style>.mechanism-svg .graph-node:focus rect,"
        ".mechanism-svg .graph-node:hover rect"
        "{stroke:#0369a1;stroke-width:3}.mechanism-svg .graph-edge:focus path,"
        ".mechanism-svg .graph-edge:hover path{stroke:#0369a1;stroke-width:3}</style>",
    ]
    for edge, (a, b, predicate), (path, lx, ly) in zip(edges, links, routes, strict=True):
        evidence = "; ".join(
            str(e.get("reference", "")) for e in edge.get("evidence", []) if isinstance(e, dict)
        )
        details = f"{nodes[a].get('label', a)} — {predicate} → {nodes[b].get('label', b)}"
        if evidence:
            details += "; Evidence: " + evidence
        out += [
            f'<g class="graph-edge" tabindex="0" role="group" aria-label="{escape(details, quote=True)}" '
            f'data-subject="{escape(a, quote=True)}" data-object="{escape(b, quote=True)}">',
            f'<title>{escape(details)}</title><path d="{path}" fill="none" stroke="#475569" '
            f'stroke-width="1.7" marker-end="url(#{uid}-arrow)"/>',
            f'<rect x="{lx - 4 * len(predicate) - 6}" y="{ly - 14}" '
            f'width="{8 * len(predicate) + 12}" height="19" fill="#f8fafc"/>',
            f'<text x="{lx}" y="{ly}" text-anchor="middle" fill="#334155">'
            f"{escape(predicate)}</text></g>",
        ]
    for key, node in nodes.items():
        x, y = positions[key]
        node_type = str(node.get("node_type") or "NODE")
        label = str(node.get("label") or key)
        detail = f"{label} ({node_type}); {key}"
        if node.get("grounding"):
            detail += "; " + str(node["grounding"])
        dash = ' stroke-dasharray="5 3"' if node.get("unresolved") else ""
        out += [
            f'<g class="graph-node" tabindex="0" role="group" aria-label="{escape(detail, quote=True)}" '
            f'data-node-id="{escape(key, quote=True)}"><title>{escape(detail)}</title>',
            f'<rect x="{x}" y="{y}" width="{box_w}" height="{box_h}" rx="8" '
            f'fill="#e0f2fe" stroke="#0369a1"{dash}/>',
            f'<text x="{x + 12}" y="{y + 19}" fill="#075985" font-size="10">{escape(node_type)}</text>',
        ]
        for i, line in enumerate(lines[key]):
            out.append(f'<text x="{x + 12}" y="{y + 39 + i * 17}" fill="#172033">{escape(line)}</text>')
        out.append("</g>")
    out.append("</svg></div></figure>")
    return Markup("\n".join(out))
