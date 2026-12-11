"""Functional-requirement hierarchy shared by metamodel-lint.py and delivery.py.

One place resolves `parent:` links and decides which Agile children count, so
the two checks cannot disagree with each other (or with systems42-dashboard,
which matches parents by stem and drops deprecated pages).

`pages` maps a page stem to its frontmatter dict.
"""
from __future__ import annotations

import re

_LINK = re.compile(r"\[\[([^\]|#]+)")


def stem_of(ref: object) -> str:
    """Page stem of a `parent:` entry: `[[FR-1-x]]`, `[[wiki/…/FR-1-x|alias]]` or a bare stem."""
    s = str(ref or "").strip()
    m = _LINK.match(s)
    return (m.group(1) if m else s).split("/")[-1].strip()


def parent_stems(meta: dict) -> list[str]:
    refs = meta.get("parent") or []
    return [s for s in (stem_of(r) for r in (refs if isinstance(refs, list) else [refs])) if s]


def is_active(meta: dict) -> bool:
    """A deprecated page no longer counts towards a parent's delivery. Maturity
    and delivery are independent: a valid requirement whose implementation was
    removed (`delivery: removed`) still counts, and keeps its parent from `implemented`."""
    return meta.get("status") != "deprecated"


def agile_children(pages: dict[str, dict]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for stem, meta in pages.items():
        if str(meta.get("stereotype") or "") == "agile" and is_active(meta):
            for parent in parent_stems(meta):
                out.setdefault(parent, []).append(stem)
    return out


def refining_stories(stem: str, pages: dict[str, dict],
                     children: dict[str, list[str]]) -> tuple[list[str], list[str]]:
    """Stories refining `stem`, directly or through features and epics below it,
    and the direct children whose subtree holds no story."""
    def below(node: str, seen: set[str]) -> list[str]:
        if str(pages[node].get("level") or "") == "story":
            return [node]
        out: list[str] = []
        for kid in children.get(node, []):
            if kid not in seen:
                seen.add(kid)
                out += below(kid, seen)
        return out

    stories: list[str] = []
    empty: list[str] = []
    for kid in children.get(stem, []):
        found = below(kid, {stem, kid})
        stories += [s for s in found if s not in stories]
        if not found:
            empty.append(kid)
    return stories, empty


def use_case_parents_not_above(meta: dict, pages: dict[str, dict],
                               levels: list[str]) -> list[tuple[str, str]]:
    """The use-case parents of a use case that are not on a higher level than it
    (FR-019): `(parent stem, parent level)`. A use case sits strictly below each
    use-case parent; it may skip a level. Parents with another stereotype, or
    with a level outside `levels`, are not checked (mixing is allowed)."""
    if str(meta.get("stereotype") or "") != "use-case":
        return []
    level = str(meta.get("level") or "")
    if level not in levels:
        return []
    out = []
    for parent in parent_stems(meta):
        p = pages.get(parent)
        if not p or str(p.get("stereotype") or "") != "use-case":
            continue
        p_level = str(p.get("level") or "")
        if p_level in levels and levels.index(level) <= levels.index(p_level):
            out.append((parent, p_level))
    return out
