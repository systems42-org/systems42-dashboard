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
    return (m.group(1) if m else s).split("/")[-1].strip().removesuffix(".md")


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


def link_stem(value: object) -> str:
    """The page stem of a value that is one wikilink and nothing else, else ''."""
    s = str(value or "").strip()
    return stem_of(s) if re.fullmatch(r"\[\[[^\[\]]+\]\]", s) else ""


def use_case_field_problems(meta: dict) -> list[str]:
    """What is wrong with the shape of the actor and scope fields of a use case.
    An empty required field is the required-field check's finding, not one here."""
    out = []
    for name in ("primary-actor", "use-case-scope"):
        value = meta.get(name)
        entries = value if isinstance(value, list) else [value]
        if value not in (None, "", [], {}) and (len(entries) != 1 or not link_stem(entries[0])):
            out.append(f"{name} must hold exactly one wikilink")
    actors = meta.get("supporting-actors")
    if actors is not None and not (isinstance(actors, list) and all(link_stem(a) for a in actors)):
        out.append("supporting-actors must be a list of wikilinks")
    return out


def _field_stems(meta: dict, name: str) -> list[str]:
    value = meta.get(name)
    return [s for s in map(link_stem, value if isinstance(value, list) else [value]) if s]


# `1.` in the main flow, `- *1a.*` in the extensions. The numbers tell a step,
# not the heading: a project may write its pages in any language.
_STEP = re.compile(r"[ \t]*(?:\d+[.)][ \t]|[-*+][ \t]+[*_]*\d+[a-z]\d*(?!\w))")
_ENDS_STEP = re.compile(r"#|>|[-*+][ \t]")


def _step_lines(body: str) -> list[str]:
    """The lines of the numbered steps and extensions, with their wrapped and indented lines."""
    out, inside, blank = [], False, False
    for line in body.splitlines():
        if not line.strip():
            blank = True
            continue
        if _STEP.match(line):
            inside = True
        elif line[0] not in " \t" and (blank or _ENDS_STEP.match(line)):
            inside = False
        if inside:
            out.append(line)
        blank = False
    return out


def _why_not_outside(actor: str, scope: str, blocks: dict[str, dict], contexts: set[str]) -> str:
    """Why the building block `actor` does not stand outside `scope`, or ''."""
    def above(stem: str) -> set[str]:
        found: set[str] = set()
        queue = [stem]
        while queue:
            for parent in parent_stems(blocks.get(queue.pop()) or {}):
                if parent in blocks and parent not in found:
                    found.add(parent)
                    queue.append(parent)
        return found

    if scope in contexts:
        return "lies inside the whole system"
    if actor == scope:
        return "is the scope"
    if scope in above(actor):
        return "lies inside the scope"
    return "contains the scope" if actor in above(scope) else ""


def use_case_actors_not_in_fields(meta: dict, body: str, outsiders: set[str],
                                  blocks: dict[str, dict], contexts: set[str]) -> list[str]:
    """The actors that a step of the use case links although neither actor field
    names them, in the order of the text: a page in `outsiders`, or a building
    block outside the block that is the scope. `body` comes without code.
    Fields of the wrong shape are the finding of `use_case_field_problems`."""
    if not is_active(meta) or use_case_field_problems(meta):
        return []
    named = {*_field_stems(meta, "primary-actor"), *_field_stems(meta, "supporting-actors")}
    linked = [m[1].split("/")[-1].strip() for line in _step_lines(body) for m in _LINK.finditer(line)]
    scope = next(iter(_field_stems(meta, "use-case-scope")), "")

    def is_actor(stem: str) -> bool:
        return stem in outsiders or (stem in blocks and scope in blocks
                                     and not _why_not_outside(stem, scope, blocks, contexts))
    return [s for s in dict.fromkeys(linked) if s not in named and is_actor(s)]


def use_case_actors_not_outside(meta: dict, blocks: dict[str, dict],
                                contexts: set[str]) -> list[tuple[str, str]]:
    """The building blocks a use case names as actors although they do not stand
    outside its scope: `(block stem, reason)`. `blocks` maps the stem of every
    building block to its frontmatter, `contexts` holds the context stems."""
    scope = next(iter(_field_stems(meta, "use-case-scope")), "")
    actors = dict.fromkeys(_field_stems(meta, "primary-actor") + _field_stems(meta, "supporting-actors"))
    reasons = ((a, _why_not_outside(a, scope, blocks, contexts)) for a in actors if a in blocks)
    return [(actor, reason) for actor, reason in reasons if reason]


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
