"""The requirements map (FR-047): every functional requirement in one map,
arranged by `parent:` and by release.

Owns what the map contains (`build`, the metamodel's projection
`requirements-map`): which requirement is a card, a heading or not broken down
yet, its parents, its releases and the values it can be filtered by. It knows
nothing about the screen: rows, columns and filters are worked out in the
browser by static/requirements-map.js (DR-006).

May import `wiki`, `links`, `metamodel`, `project.common`,
`project.requirements` and `project.roadmap`. No Flask import and no import of
`app` here (tests/test_module_imports.py).
"""
from __future__ import annotations

import links as links_module  # link resolver and indexes
import metamodel  # which version stores the link to a building block
import project.common  # the delivery states and implementable levels
import project.requirements  # stereotype, level, delivery and order of a requirement
import project.roadmap  # releases and what is assigned to them
import wiki  # paths, pages, parse cache and loaders

PRIORITIES = ("Must", "Should", "Could", "Won't")
STATUSES = ("draft", "review", "accepted")
STEREOTYPES = {"agile": "Agile", "use-case": "Use case", "ears": "EARS", "prose": "Prose"}
NONE = "none"   # the filter value and the row of requirements without a value


def _priority(page: wiki.Page) -> str:
    """`priority:` in the spelling of PRIORITIES, another value as written."""
    value = str(page.meta.get("priority") or "").strip()
    known = {p.lower().replace("'", ""): p for p in PRIORITIES}
    return known.get(value.lower().replace("'", "").replace("’", ""), value)


def _missing_parents(page: wiki.Page) -> list[str]:
    """The names in `parent:` that lead to no page."""
    index = links_module.page_index()
    out: list[str] = []

    def walk(value: object) -> None:
        if isinstance(value, (list, tuple)):
            for v in value:
                walk(v)
        elif value and links_module.resolve_link(value, index) is None:
            out.append(links_module.link_name(value))

    walk(page.meta.get("parent"))
    return out


def _upper_first(text: str) -> str:
    return text[:1].upper() + text[1:]


def _label(page: wiki.Page) -> str:
    """The level as the card shows it. EARS and prose have the one level
    `requirement`, which says less than their stereotype."""
    level, stereotype = project.requirements._fr_level(page), project.requirements._fr_stereotype(page)
    if level in ("", "requirement"):
        return STEREOTYPES.get(stereotype, _upper_first(stereotype)) or "No level"
    return _upper_first(level)


def build(delivery_labels: dict[str, str]) -> dict:
    """The map's content, ready for JSON:

      requirements  every requirement that is not deprecated, by `order` and
                    ID. `kind` is `card` (its stereotype declares the level
                    implementable), `heading` (another level with children)
                    or `todo` (another level without children, "not broken down
                    yet"). `values` holds what each filter compares. `slices`
                    names the slices of each release.
      releases      the releases of the roadmap in roadmap order
      deliveries    the delivery states with their labels
      priorities    the priorities, in rank order
      filters       the filters that have something to choose
      missing       parents that lead to no page
      loops         requirements that name each other as parent, below no
                    requirement without a parent: they have no column
                    and are not among `requirements`
    """
    fr = project.requirements
    pages = sorted((p for p in wiki.load_type("functional-requirement") if p.status != "deprecated"),
                   key=fr._fr_sort_key)
    live = {p.stem for p in pages}
    # the ID names a requirement in the address; a second page with the same ID its file name
    keys: dict[str, str] = {}
    for p in pages:
        keys[p.stem] = p.stem if p.id in keys.values() else p.id
    parents = {p.stem: [s for s in links_module.links_of(p, "parent") if s in live and s != p.stem]
               for p in pages}
    children = {s for up in parents.values() for s in up}
    loops = _loops(parents)
    rules = project.common.delivery_vocab()["stereotypes"]
    assigned = project.roadmap.assignments() if project.roadmap.enabled() else {}
    by_block = metamodel.at_least(11)
    index = links_module.page_index()

    requirements = []
    for p in pages:
        if p.stem in loops:
            continue
        stereotype, level = fr._fr_stereotype(p), fr._fr_level(p)
        kind = ("card" if level in ((rules.get(stereotype) or {}).get("levels") or [])
                else "heading" if p.stem in children else "todo")
        delivery = "" if kind == "heading" else fr.fr_delivery(p)["value"]
        slices: dict[str, list[str]] = {}
        for a in assigned.get(p.stem, []) if kind != "heading" else []:
            slices.setdefault(a.release.stem, []).extend([a.slice] if a.slice else [])
        # a heading has neither a release nor a delivery status of its own (FR-086)
        absent = [] if kind == "heading" else [NONE]
        requirements.append({
            "key": keys[p.stem], "id": p.id, "title": p.title,
            "url": links_module._page_url(p.folder, p.stem),
            "label": _label(p), "kind": kind, "parents": [keys[s] for s in parents[p.stem] if s not in loops],
            "slices": slices,
            "values": {
                "goal": links_module.links_of(p, "goal"),
                "stereotype": [stereotype] if stereotype else [],
                "block": links_module.links_of(p, "implemented-by") if by_block else [],
                "priority": [_priority(p)] if _priority(p) else [NONE],
                "delivery": [delivery] if delivery else absent,
                "lane": [str(p.meta.get("lane") or "").strip()] if p.meta.get("lane") else [],
                "status": [str(p.status or "").strip()],
                "release": list(slices) or absent,
            },
        })

    releases = [{"key": r.stem, "title": r.title, "url": links_module._page_url(r.folder, r.stem),
                 "date": project.roadmap.target_date(r) or "Open"}
                for r in sorted(wiki.load_type("roadmap-entry"), key=project.roadmap.order_key)
                if r.status != "deprecated" and r.meta.get("kind") == "release"] if project.roadmap.enabled() else []

    def used(name: str) -> list[str]:
        return list(dict.fromkeys(v for r in requirements for v in r["values"][name] if v != NONE))

    states = project.common.delivery_vocab()["states"]
    deliveries = [{"value": s, "label": _upper_first(delivery_labels.get(s, s))}
                  for s in states + [v for v in used("delivery") if v not in states]]
    priorities = list(PRIORITIES) + sorted(v for v in used("priority") if v not in PRIORITIES)

    def pages_of(name: str) -> list[dict]:
        named = sorted((index[s] for s in used(name)), key=lambda q: q.id)
        return [{"value": q.stem, "label": f"{q.id} {q.title}"} for q in named]

    filters = [
        ("goal", "Goal", pages_of("goal")),
        ("stereotype", "Stereotype", [{"value": s, "label": STEREOTYPES.get(s, _upper_first(s))}
                                      for s in sorted(used("stereotype"))]),
        ("block", "Building block", pages_of("block")),
        ("priority", "Priority", [{"value": v, "label": v} for v in priorities if v in used("priority")]),
        ("delivery", "Delivery", [d for d in deliveries if d["value"] in used("delivery")]
                                 + ([{"value": NONE, "label": "No delivery status"}] if used("delivery") else [])),
        ("lane", "Lane", [{"value": v, "label": v} for v in sorted(used("lane"))]),
        ("release", "Release", [{"value": r["key"], "label": r["title"]} for r in releases]
                               + ([{"value": NONE, "label": "Without a release"}] if releases else [])),
        ("status", "Status", [{"value": s, "label": s.capitalize()} for s in STATUSES]),
    ]
    return {
        "requirements": requirements, "releases": releases, "deliveries": deliveries, "priorities": priorities,
        "filters": [{"name": n, "label": label, "options": options} for n, label, options in filters if options],
        "missing": [{"id": p.id, "parent": name} for p in pages for name in _missing_parents(p)],
        "loops": [keys[p.stem] for p in pages if p.stem in loops],
    }


def _loops(parents: dict[str, list[str]]) -> set[str]:
    """The requirements no requirement without a parent leads down to."""
    children: dict[str, list[str]] = {}
    for stem, up in parents.items():
        for s in up:
            children.setdefault(s, []).append(stem)
    reached = {s for s, up in parents.items() if not up}
    queue = list(reached)
    while queue:
        for c in children.get(queue.pop(), []):
            if c not in reached:
                reached.add(c)
                queue.append(c)
    return set(parents) - reached
