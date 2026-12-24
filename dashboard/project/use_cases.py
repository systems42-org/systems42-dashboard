"""The use case diagrams (FR-082): who uses a system, and for what.

Owns what each diagram contains (project_scopes, the metamodel's projection
`use-case-diagram`) and where its parts stand (layout). The two are separate:
the projection knows no coordinates. The template _use_case_diagram.html draws
the result as an SVG, because Mermaid has no ellipse (DR-006).

May import `wiki`, `links`, `metamodel` and `project.common`. No Flask import
and no import of `app` here (tests/test_module_imports.py).
"""
from __future__ import annotations

import unicodedata

import links as links_module  # link resolver and indexes
import metamodel  # the version that has the fields
import project.common  # labels shared by the projections
import wiki  # paths, pages, parse cache and loaders

LEVELS = ("kite", "sea", "fish")


def enabled() -> bool:
    """The fields `use-case-scope:` and `supporting-actors:` came with
    metamodel 10."""
    check = metamodel.version_check()
    key = metamodel._version_key(check["version"])
    return check["state"] == "supported" and key is not None and key >= (10,)


# --- what a diagram contains --------------------------------------------------

def _field(p: wiki.Page, name: str) -> str:
    return str(p.meta.get(name) or "").strip().lower()


def _ancestors(stem: str, parents: dict[str, list[str]]) -> set[str]:
    """Every page above `stem` through `parent:`, at any distance."""
    found: set[str] = set()
    queue = [stem]
    while queue:
        for up in parents.get(queue.pop(), []):
            if up not in found:
                found.add(up)
                queue.append(up)
    return found


def _actor(p: wiki.Page) -> dict:
    """How an actor is drawn: `kind` is person, box or block."""
    if wiki._is(p.folder, "building-block"):
        kind = "block"
    elif wiki._is(p.folder, "stakeholder") and _field(p, "nature") != "organization":
        kind = "person"
    else:
        kind = "box"
    return {**project.common._node_link(p), "stem": p.stem, "kind": kind,
            "label": project.common._short_title(p) if wiki._is(p.folder, "external-interface") else p.title}


def project_scopes(system_name: str, accepted_only: bool = False) -> list[dict]:
    """One entry per scope that has use cases to show, the whole system first,
    then the building blocks by ID:

      name       the label of the frame. The whole system is called
                 `system_name`, or like its context page when that is ""
      whole      whether the scope is the whole system
      use_cases  {id, title, url, actors}, `actors` the stems of its actors
      left       the actors that are the primary actor of a use case shown here
      right      every other actor

    A use case whose scope is not exactly one building block or context page
    is in no diagram. `accepted_only` leaves out the use cases that are not
    accepted before anything else is worked out. The actors' own status does
    not matter."""
    if not enabled():
        return []
    index = links_module.page_index()
    requirements = wiki.load_type("functional-requirement")
    parents = {p.stem: links_module.links_of(p, "parent") for p in requirements}
    scopes: dict[str, dict] = {}
    for p in sorted(requirements, key=lambda q: q.id):
        if (_field(p, "stereotype") != "use-case" or _field(p, "level") not in LEVELS
                or p.status == "deprecated" or (accepted_only and p.status != "accepted")):
            continue
        targets = [index[s] for s in links_module.links_of(p, "use-case-scope")]
        if len(targets) != 1 or not wiki._is(targets[0].folder, "building-block", "context"):
            continue
        whole = wiki._is(targets[0].folder, "context")
        scope = scopes.setdefault("" if whole else targets[0].stem,
                                  {"whole": whole, "page": targets[0], "pages": []})
        scope["pages"].append(p)

    out = []
    for scope in sorted(scopes.values(), key=lambda s: (not s["whole"], s["page"].id, s["page"].stem)):
        name = (system_name if scope["whole"] else "") or scope["page"].title
        out.append({"name": name, "whole": scope["whole"],
                    **_contents(_without_covered_kites(scope["pages"], parents), index)})
    return out


def _without_covered_kites(pages: list[wiki.Page], parents: dict[str, list[str]]) -> list[wiki.Page]:
    """The use cases of one diagram without each kite that has another of them
    below it. Whatever stands below a left-out kite is itself shown or has a
    shown use case below it, so one look at all pages is enough. Two kites that
    name each other as parent do not hide each other."""
    above = {p.stem: _ancestors(p.stem, parents) for p in pages}
    return [p for p in pages if _field(p, "level") != "kite"
            or not any(p.stem in above[q.stem] and q.stem not in above[p.stem] for q in pages)]


def _contents(pages: list[wiki.Page], index: dict[str, wiki.Page]) -> dict:
    """The use cases of one diagram and its actors, by side. Use cases with the
    same primary actor stand together, so that fewer lines cross."""
    def actors_of(p: wiki.Page, field: str) -> list[str]:
        return [s for s in links_module.links_of(p, field)
                if wiki._is(index[s].folder, "stakeholder", "external-interface", "building-block")]

    primary = {p.stem: actors_of(p, "primary-actor") for p in pages}
    left = list(dict.fromkeys(s for p in pages for s in primary[p.stem]))
    pages = sorted(pages, key=lambda p: left.index(primary[p.stem][0]) if primary[p.stem] else len(left))
    use_cases = [{**project.common._node_link(p),
                  "actors": list(dict.fromkeys(primary[p.stem] + actors_of(p, "supporting-actors")))}
                 for p in pages]
    right = list(dict.fromkeys(s for u in use_cases for s in u["actors"] if s not in left))
    return {"use_cases": use_cases, "left": [_actor(index[s]) for s in left],
            "right": [_actor(index[s]) for s in right]}


# --- where its parts stand ----------------------------------------------------
#
# Three columns: the actors on the left, the ellipses inside the frame, the
# actors on the right. All ellipses are equally wide and a line ends at the
# outer edge of its ellipse, so no line crosses an ellipse. Lines may cross
# each other. Sizes are SVG units, one CSS pixel at full size.

LINE = 17            # height of a line of text
RX = 112             # half the width of an ellipse
FRAME = 2 * RX + 44  # width of the frame
ACTOR = 132          # width of an actor column
GAP = 84             # room for the lines between an actor column and the frame
PAD = 8              # margin around the picture


def _letter_width(c: str) -> float:
    """How wide a letter is, roughly, in average small letters (about 7 units)."""
    if unicodedata.east_asian_width(c) in "WF" or c in "MW@%":
        return 2
    return 1.4 if c.isupper() or c in "mw" else 1


def _wrap(text: str, width: int) -> list[str]:
    """`text` in lines of at most `width` average letters. A word that is
    longer than a line is broken."""
    lines, used = [""], 0.0
    for word in str(text).split():
        size = sum(map(_letter_width, word))
        if lines[-1] and used + 1 + size <= width:
            lines[-1] += " "
            used += 1
        elif lines[-1]:
            lines.append("")
            used = 0.0
        for c in word:
            if used + _letter_width(c) > width:
                lines.append("")
                used = 0.0
            lines[-1] += c
            used += _letter_width(c)
    return lines


def _text(x: float, middle: float, lines: list[str]) -> list[dict]:
    """The lines of a label, centred on (x, middle)."""
    top = middle - (len(lines) - 1) * LINE / 2
    return [{"x": round(x), "y": round(top + i * LINE), "text": t} for i, t in enumerate(lines)]


def _place(actors: list[dict], centres: dict[str, list[float]], top: float) -> float:
    """Give each actor its `y`, close to the middle of its use cases and below
    the actor before it. Returns where the column ends."""
    actors.sort(key=lambda a: sum(centres[a["stem"]]) / len(centres[a["stem"]]))
    for a in actors:
        a["lines"] = _wrap(a["label"], 18)
        if a["kind"] == "block":
            a["lines"].insert(0, "«building block»")
        text = len(a["lines"]) * LINE
        a["h"] = 54 + text if a["kind"] == "person" else text + 18
        wanted = sum(centres[a["stem"]]) / len(centres[a["stem"]])
        a["y"] = max(wanted, top + a["h"] / 2)
        top = a["y"] + a["h"] / 2 + 16
    return top


def layout(scope: dict) -> dict:
    """The coordinates of one diagram: {width, height, frame, label, ellipses,
    actors, lines}, ready for the template. A line is the `points` of a polyline."""
    frame_x = PAD + (ACTOR + GAP if scope["left"] else 0)
    cx = frame_x + FRAME / 2
    label = _wrap(scope["name"], 28)
    y = PAD + 24 + len(label) * LINE
    ellipses, centres = [], {}
    for u in scope["use_cases"]:
        lines = _wrap(u["title"], 24)
        ry = max(26.0, 12.5 * len(lines) + 5)
        y += ry
        ellipses.append({**u, "cx": round(cx), "cy": round(y), "rx": RX, "ry": round(ry),
                         "text": _text(cx, y, lines)})
        for s in u["actors"]:
            centres.setdefault(s, []).append(y)
        y += ry + 16
    sides = {"left": [dict(a) for a in scope["left"]], "right": [dict(a) for a in scope["right"]]}
    height = max([y + 4] + [_place(actors, centres, PAD) for actors in sides.values()])
    width = frame_x + FRAME + (GAP + ACTOR if scope["right"] else 0) + PAD
    actors, ends = [], {}
    for side, column in sides.items():
        x = PAD + ACTOR / 2 if side == "left" else width - PAD - ACTOR / 2
        inner = 1 if side == "left" else -1
        for a in column:
            top = a["y"] - a["h"] / 2
            text = len(a["lines"]) * LINE
            person = a["kind"] == "person"
            # from beside a person's arm and past the label, or from the edge of a box.
            # The small gap keeps the line from looking like a longer arm
            start = f"{x + inner * 18:.0f},{top + 24:.0f} {x + inner * ACTOR / 2:.0f},{top + 24:.0f}" \
                if person else f"{x + inner * ACTOR / 2:.0f},{a['y']:.0f}"
            ends[a["stem"]] = (start, round(cx - inner * RX))
            actors.append({**a, "side": side, "x": round(x), "left": round(x - ACTOR / 2), "top": round(top),
                           "w": ACTOR, "h": round(a["h"]),
                           "text": _text(x, top + a["h"] - text / 2 - 1 if person else a["y"], a["lines"])})
    lines = [f"{ends[s][0]} {ends[s][1]},{e['cy']}" for e in ellipses for s in e["actors"]]
    return {"width": round(width), "height": round(height), "lines": lines, "ellipses": ellipses,
            "actors": actors, "label": _text(cx, PAD + 12 + len(label) * LINE / 2, label),
            "frame": {"x": round(frame_x), "y": PAD, "w": FRAME, "h": round(height) - 2 * PAD}}


# --- for the pages ------------------------------------------------------------

def _diagram(scope: dict) -> dict:
    nodes = scope["use_cases"] + scope["left"] + scope["right"]
    return {"name": scope["name"], "whole": scope["whole"], "count": len(scope["use_cases"]),
            "svg": layout(scope), "links": [{k: n[k] for k in ("id", "title", "url")} for n in nodes]}


def diagrams(system_name: str, accepted_only: bool = False) -> list[dict]:
    """The diagram of every scope: {name, whole, count, svg, links}."""
    return [_diagram(s) for s in project_scopes(system_name, accepted_only)]


def whole_system_diagram(system_name: str) -> dict | None:
    """The diagram of the whole system, for the context page."""
    return next((_diagram(s) for s in project_scopes(system_name) if s["whole"]), None)
