"""Generate a standalone HTML quest dependency graph from local JSON data."""

from __future__ import annotations

import argparse
import json
import sys
import textwrap
from collections import defaultdict
from graphlib import TopologicalSorter
from html import escape
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CARD_WIDTH = 260
CARD_HEIGHT = 108
COLUMN_GAP = 110
ROW_GAP = 140
MARGIN = 32
LANE_GAP = 18


def build_graph(
    quests: dict[str, dict[str, Any]],
) -> dict[str, set[str]]:
    """Combine both dependency fields, preserving quests with no links."""
    parents: dict[str, set[str]] = {quest_id: set() for quest_id in quests}
    for quest_id, quest in quests.items():
        parents[quest_id].update(quest.get("previousQuestIds", []))
        for child in quest.get("nextQuestIds", []):
            if child not in parents:
                raise ValueError(f"Unknown quest ID: {child}")
            parents[child].add(quest_id)
    missing = {p for values in parents.values() for p in values} - quests.keys()
    if missing:
        raise ValueError(f"Unknown quest IDs: {', '.join(sorted(missing))}")
    return parents


def quest_status(quest_id: str, parents: set[str], completed: set[str]) -> str:
    if quest_id in completed:
        return "completed"
    return "available" if parents <= completed else "locked"


def layout(
    quests: dict[str, dict[str, Any]], parents: dict[str, set[str]]
) -> dict[str, tuple[int, int]]:
    """Place final quests at the top, with prerequisites branching below."""
    children: dict[str, set[str]] = {quest_id: set() for quest_id in quests}
    for child, prerequisites in parents.items():
        for parent in prerequisites:
            children[parent].add(child)
    order = list(TopologicalSorter(children).static_order())
    depths: dict[str, int] = {}
    levels: dict[int, list[str]] = defaultdict(list)
    for quest_id in order:
        depth = max((depths[c] + 1 for c in children[quest_id]), default=0)
        depths[quest_id] = depth
        levels[depth].append(quest_id)

    positions: dict[str, tuple[int, int]] = {}
    row_numbers: dict[str, int] = {}
    for depth, level in sorted(levels.items()):
        # Put prerequisites near the quests that depend on them.
        level.sort(
            key=lambda q: (
                sum(row_numbers[c] for c in children[q]) / len(children[q])
                if children[q]
                else 0,
                quests[q]["trader"],
                quests[q]["name"]["en"],
                q,
            )
        )
        for row, quest_id in enumerate(level):
            row_numbers[quest_id] = row
            positions[quest_id] = (
                MARGIN + row * (CARD_WIDTH + COLUMN_GAP),
                MARGIN + depth * (CARD_HEIGHT + ROW_GAP),
            )

    return center_branches(positions, levels, parents)


def center_branches(
    positions: dict[str, tuple[int, int]],
    levels: dict[int, list[str]],
    parents: dict[str, set[str]],
) -> dict[str, tuple[int, int]]:
    """Center quests above their prerequisites without overlapping cards."""
    spacing = CARD_WIDTH + COLUMN_GAP
    for _, level in sorted(levels.items(), reverse=True):
        targets = {
            q: sum(positions[p][0] for p in parents[q]) // len(parents[q])
            if parents[q]
            else positions[q][0]
            for q in level
        }
        level.sort(key=lambda q: (targets[q], q))
        cursor = min(targets.values()) - spacing
        for quest_id in level:
            x = max(targets[quest_id], cursor + spacing)
            positions[quest_id] = (x, positions[quest_id][1])
            cursor = x
        shift = sum(targets[q] - positions[q][0] for q in level) // len(level)
        for quest_id in level:
            x, y = positions[quest_id]
            positions[quest_id] = (x + shift, y)
    offset = min((x for x, _ in positions.values()), default=MARGIN) - MARGIN
    return {q: (x - offset, y) for q, (x, y) in positions.items()}


def render_card(
    quest_id: str, quest: dict[str, Any], status: str, position: tuple[int, int]
) -> str:
    name = quest["name"]["en"]
    trader = quest["trader"]
    x, y = position
    search = escape(f"{name} {trader} {quest_id}".lower(), quote=True)
    tooltip = escape(f"{name}\n{trader}\n{status.title()}\n{quest_id}")
    parts = [
        (
            f'<g class="quest {status}" data-search="{search}" '
            f'data-id="{escape(quest_id, quote=True)}" '
            f'data-name="{escape(name, quote=True)}" '
            'tabindex="0" role="button" '
            f'aria-label="{escape(name, quote=True)}" '
            f'transform="translate({x},{y})">'
        ),
        f"<title>{tooltip}</title>",
        f'<rect width="{CARD_WIDTH}" height="{CARD_HEIGHT}" rx="10"/>',
    ]
    lines = textwrap.wrap(name, width=28) or [quest_id]
    for index, line in enumerate(lines[:2]):
        label = line[:25] + "..." if index == 1 and len(lines) > 2 else line
        parts.append(
            f'<text class="name" x="14" y="{26 + index * 21}">'
            f"{escape(label)}</text>"
        )
    parts.extend(
        [
            f'<text class="trader" x="14" y="73">{escape(trader)}</text>',
            (f'<text class="status" x="14" y="94">{status.title()}</text></g>'),
        ]
    )
    return "\n".join(parts)


def render_edges(
    parents: dict[str, set[str]], positions: dict[str, tuple[int, int]]
) -> tuple[list[str], int]:
    """Route connections that skip levels through lanes outside the cards."""
    boundary = max((x for x, _ in positions.values()), default=0) + CARD_WIDTH
    lane = boundary
    paths: list[str] = []
    for child, prerequisites in parents.items():
        x1, y1 = positions[child]
        x1 += CARD_WIDTH // 2
        y1 += CARD_HEIGHT
        for parent in sorted(prerequisites):
            x2, y2 = positions[parent]
            x2 += CARD_WIDTH // 2
            if y2 - y1 > ROW_GAP:
                lane += LANE_GAP
                upper = y1 + ROW_GAP // 3
                lower = y2 - ROW_GAP // 3
                route = f"M{x1},{y1} V{upper} H{lane} V{lower} H{x2} V{y2}"
            else:
                middle = (y1 + y2) // 2
                route = f"M{x1},{y1} C{x1},{middle} {x2},{middle} {x2},{y2}"
            paths.append(
                '<path class="edge" '
                f'data-from="{escape(child, quote=True)}" '
                f'data-to="{escape(parent, quote=True)}" d="{route}"/>'
            )
    return paths, lane + MARGIN


def render_tree(quests: dict[str, dict[str, Any]], completed: set[str]) -> str:
    """Render escaped SVG inside a standalone HTML page."""
    parents = build_graph(quests)
    positions = layout(quests, parents)
    edges, width = render_edges(parents, positions)
    height = max((y for _, y in positions.values()), default=0)
    height += CARD_HEIGHT + MARGIN
    parts = [
        (
            f'<svg width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" '
            'xmlns="http://www.w3.org/2000/svg" '
            'role="img" aria-label="Quest prerequisite tree">'
        ),
    ]
    parts.extend(edges)

    counts: dict[str, int] = defaultdict(int)
    for quest_id, quest in quests.items():
        status = quest_status(quest_id, parents[quest_id], completed)
        counts[status] += 1
        parts.append(render_card(quest_id, quest, status, positions[quest_id]))
    parts.append("</svg>")
    legend = " ".join(
        f'<span class="{status}">{status.title()}: {counts[status]}</span>'
        for status in ("completed", "available", "locked")
    )
    return HTML.replace("__LEGEND__", legend).replace(
        "__GRAPH__", "\n".join(parts)
    )


HTML = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARC Raiders quest tree</title>
<style>
:root { color-scheme: dark; font-family: system-ui, sans-serif; }
body { margin: 0; background: #10141c; color: #e6edf3;
  height: 100vh; display: flex; flex-direction: column; }
header { padding: 18px 24px; border-bottom: 1px solid #384152; }
h1 { margin: 0 0 12px; font-size: 22px; }
p { color: #aab7c8; font-size: 14px; }
.controls { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
input, button { background: #202938; color: inherit; border: 1px solid #536176;
  border-radius: 6px; padding: 8px 12px; }
input { width: 230px; }
button { cursor: pointer; }
.legend { display: flex; gap: 20px; flex-wrap: wrap; margin-top: 12px; }
.completed { color: #70dfa4; }
.available { color: #7bbcff; }
.locked { color: #aab7c8; }
.workspace { display: flex; flex: 1; min-height: 0; }
#viewport { flex: 1; min-width: 0; overflow: auto; }
#details { width: 260px; padding: 18px; overflow: auto;
  border-left: 1px solid #384152; background: #161d28; }
#details h2 { font-size: 17px; margin-top: 0; }
#details h3 { font-size: 14px; color: #aab7c8; }
#details button { display: block; width: 100%; text-align: left;
  margin: 8px 0; }
@media (max-width: 700px) { #details { width: 180px; padding: 10px; } }
#canvas { position: relative; }
svg { display: block; transform-origin: top left; position: absolute; }
.edge { fill: none; stroke: #8797ae; stroke-width: 2; opacity: .5;
  pointer-events: none; }
.edge.active { stroke: #f8d56a; stroke-width: 3; opacity: 1; }
.edge.direct { stroke: #ffffff; stroke-width: 4; }
.edge.dim { opacity: .04; }
.quest { cursor: pointer; outline: none; }
.quest rect { fill: #202938; stroke: #67768a; stroke-width: 1.5; }
.quest.completed rect { fill: #153529; stroke: #70dfa4; }
.quest.available rect { fill: #192f49; stroke: #7bbcff; }
.quest text { fill: #e6edf3; font-size: 13px; }
.quest .name { font-size: 15px; font-weight: 600; }
.quest .trader { fill: #b5c2d3; }
.quest .status { fill: currentColor; font-size: 12px; }
.quest.dim { opacity: .15; }
.quest.match rect { stroke: #f8d56a; stroke-width: 3; }
.quest.selected rect, .quest:focus rect { stroke: #ffffff; stroke-width: 4; }
</style>
<header>
<h1>ARC Raiders quest tree</h1>
<div class="controls">
<input id="search" type="search" aria-label="Search quests"
  placeholder="Search quests or traders">
<button id="out" aria-label="Zoom out">Zoom out</button>
<button id="in" aria-label="Zoom in">Zoom in</button>
<button id="reset">Reset zoom</button>
<button id="clear">Clear selection</button>
<span id="zoom">100%</span>
</div>
<div class="legend">__LEGEND__</div>
<p>Final quests are at the top, with prerequisites branching downward.
Hover to trace a chain. Click a quest to keep it selected.
White lines are direct connections. Gold lines trace the rest of the chain.
Available means all listed prerequisites are complete.
Other unlock conditions are not included.</p>
</header>
<div class="workspace">
<main id="viewport"><div id="canvas">__GRAPH__</div></main>
<aside id="details" aria-live="polite">
<h2>Quest connections</h2><p>Select a quest to see its prerequisites
and the quests it unlocks.</p>
</aside>
</div>
<script>
const svg = document.querySelector('svg');
const canvas = document.querySelector('#canvas');
const viewport = document.querySelector('#viewport');
const nodes = new Map([...document.querySelectorAll('.quest')]
  .map(node => [node.dataset.id, node]));
const edges = [...document.querySelectorAll('.edge')];
const parents = new Map([...nodes.keys()].map(id => [id, []]));
const children = new Map([...nodes.keys()].map(id => [id, []]));
edges.forEach(edge => {
  parents.get(edge.dataset.from).push(edge.dataset.to);
  children.get(edge.dataset.to).push(edge.dataset.from);
});
let selected = null;
let query = '';
let scale = 1;
function zoom(value) {
  scale = Math.max(.1, Math.min(2, value));
  svg.style.transform = `scale(${scale})`;
  canvas.style.width = `${svg.viewBox.baseVal.width * scale}px`;
  canvas.style.height = `${svg.viewBox.baseVal.height * scale}px`;
  document.querySelector('#zoom').textContent = `${Math.round(scale * 100)}%`;
}
document.querySelector('#in').onclick = () => zoom(scale * 1.25);
document.querySelector('#out').onclick = () => zoom(scale / 1.25);
document.querySelector('#reset').onclick = () => zoom(1);
function trace(id, graph) {
  const found = new Set([id]);
  const pending = [id];
  while (pending.length) {
    for (const next of graph.get(pending.pop())) {
      if (!found.has(next)) { found.add(next); pending.push(next); }
    }
  }
  return found;
}
function highlight(id) {
  const above = id ? trace(id, children) : new Set();
  const below = id ? trace(id, parents) : new Set();
  nodes.forEach((node, key) => {
    const match = Boolean(query && node.dataset.search.includes(query));
    const related = above.has(key) || below.has(key);
    node.classList.toggle('dim', id ? !related : Boolean(query && !match));
    node.classList.toggle('match', match);
    node.classList.toggle('selected', key === id);
  });
  edges.forEach(edge => {
    const a = edge.dataset.from, b = edge.dataset.to;
    const active = (above.has(a) && above.has(b)) ||
      (below.has(a) && below.has(b));
    edge.classList.toggle('dim', Boolean(id && !active));
    edge.classList.toggle('active', active);
    edge.classList.toggle('direct', Boolean(id && (a === id || b === id)));
    if (active) svg.insertBefore(edge, svg.querySelector('.quest'));
  });
}
function reveal(id) {
  const position = nodes.get(id).transform.baseVal.getItem(0).matrix;
  viewport.scrollTo({left: Math.max(0, position.e * scale - 100),
    top: Math.max(0, position.f * scale - 80), behavior: 'smooth'});
}
function select(id) {
  selected = id;
  highlight(id);
  const details = document.querySelector('#details');
  details.replaceChildren();
  const heading = document.createElement('h2');
  heading.textContent = id ? nodes.get(id).dataset.name : 'Quest connections';
  details.append(heading);
  if (!id) return;
  for (const [label, graph] of [['Prerequisites', parents],
    ['Unlocks', children]]) {
    const title = document.createElement('h3');
    title.textContent = label;
    details.append(title);
    const links = [...graph.get(id)].sort((a, b) =>
      nodes.get(a).dataset.name.localeCompare(nodes.get(b).dataset.name));
    if (!links.length) {
      const empty = document.createElement('p');
      empty.textContent = 'None';
      details.append(empty);
    }
    links.forEach(next => {
      const button = document.createElement('button');
      button.textContent = nodes.get(next).dataset.name;
      button.onclick = () => { select(next); reveal(next); };
      details.append(button);
    });
  }
}
nodes.forEach((node, id) => {
  node.onmouseenter = () => { if (!selected) highlight(id); };
  node.onmouseleave = () => { if (!selected) highlight(null); };
  node.onclick = () => select(selected === id ? null : id);
  node.onkeydown = event => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      select(selected === id ? null : id);
    }
  };
});
document.querySelector('#clear').onclick = () => select(null);
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') select(null);
});
document.querySelector('#search').oninput = event => {
  query = event.target.value.trim().toLowerCase();
  highlight(selected);
  const first = [...nodes.values()].find(node =>
    query && node.dataset.search.includes(query));
  if (first) reveal(first.dataset.id);
};
zoom(1);
</script>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    _ = parser.add_argument(
        "--quests", type=Path, default=ROOT / "data/quests.json"
    )
    _ = parser.add_argument(
        "--user-quests", type=Path, default=ROOT / "data/user_quests.json"
    )
    _ = parser.add_argument(
        "-o", "--output", type=Path, default=ROOT / "data/quest_tree.html"
    )
    args = parser.parse_args()
    try:
        quests = json.loads(args.quests.read_text(encoding="utf-8"))["quests"]
        user_quests = json.loads(args.user_quests.read_text(encoding="utf-8"))[
            "quests"
        ]
        completed = {q["id"] for q in user_quests if q["completed"]}
        args.output.parent.mkdir(parents=True, exist_ok=True)
        _ = args.output.write_text(
            render_tree(quests, completed), encoding="utf-8"
        )
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Error: {error}\n")
    _ = sys.stdout.write(f"Quest tree written to {args.output}\n")


if __name__ == "__main__":
    main()
