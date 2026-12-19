#!/usr/bin/env python3
"""List what Implement can build from a roadmap entry or a building block (FR-059).

From a roadmap entry: every target and its children; a release that assigns a
use-case slice proposes only that slice, unless the entry also reaches that
requirement whole; a building-block target counts like a start from that block. From a building block: every requirement that names it
or a block below it in `building-blocks:` or `scope-building-block:`, or that
such a block names in `drivers:`, with its children.

Only directly implementable requirements are listed. Nothing is changed.

Run from the repository root:
    python3 sys42/method/scripts/candidates.py <RDM-NNN | BB-NNN>
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("candidates.py needs PyYAML: pip install pyyaml")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fr_hierarchy  # noqa: E402
import layout  # noqa: E402
import metamodel  # noqa: E402
import roadmap  # noqa: E402

FOLDERS = ("functional-requirements", "building-blocks", "roadmap")
OPEN = {"", "partial", "outdated"}


def load(vault: Path) -> dict[str, roadmap.Page]:
    pages = {}
    for folder in FOLDERS:
        for path in sorted((layout.wiki(vault) / folder).glob("*.md")):
            try:
                pages[path.stem] = roadmap.load_page(path.read_text(encoding="utf-8"))
            except (ValueError, yaml.YAMLError) as exc:
                print(f"WARNING {path.name}: not read: {exc}", file=sys.stderr)
    return pages


def links(value: object) -> list[str]:
    values = value if isinstance(value, list) else [value]
    return [fr_hierarchy.stem_of(v) for v in values if v]


class Collector:
    def __init__(self, pages: dict[str, roadmap.Page], model: metamodel.Metamodel):
        self.pages = pages
        self.model = model
        self.by_id = {str(p.fields.get("id")): stem for stem, p in pages.items()}
        self.found: dict[str, list[str]] = {}  # requirement stem -> how it was found
        self.slices: dict[str, set[str]] = {}  # requirement stem -> assigned slices
        self.whole: set[str] = set()  # reached whole, not only as a slice
        self.warnings: list[str] = []

    def resolve(self, ref: str, type_name: str) -> str | None:
        stem = ref if ref in self.pages else self.by_id.get(ref)
        if stem and self.pages[stem].fields.get("type") == type_name:
            return stem
        return None

    def id_of(self, stem: str) -> str:
        return str(self.pages[stem].fields.get("id") or stem)

    def children(self, stem: str, type_name: str) -> list[str]:
        return [child for child, page in self.pages.items()
                if page.fields.get("type") == type_name
                and stem in fr_hierarchy.parent_stems(page.fields)]

    def add(self, stem: str, how: str, seen: set[str] | None = None) -> None:
        """A whole requirement, and everything below it."""
        seen = set() if seen is None else seen
        hows = self.found.setdefault(stem, [])
        if how not in hows:
            hows.append(how)
        self.whole.add(stem)
        seen.add(stem)
        for child in self.children(stem, "functional-requirement"):
            if child not in seen:
                self.add(child, f"child of {self.id_of(stem)}", seen)

    def add_slice(self, stem: str, slice_id: str, how: str) -> None:
        hows = self.found.setdefault(stem, [])
        if how not in hows:
            hows.append(how)
        self.slices.setdefault(stem, set()).add(slice_id)

    def block(self, start: str) -> None:
        blocks, queue = [], [start]
        while queue:
            stem = queue.pop(0)
            if stem not in blocks:
                blocks.append(stem)
                queue += self.children(stem, "building-block")
        for block in blocks:
            name = self.id_of(block)
            for ref in links(self.pages[block].fields.get("drivers")):
                # drivers also link goals, quality requirements and constraints
                if stem := self.resolve(ref, "functional-requirement"):
                    self.add(stem, f"drivers of {name}")
                elif ref.startswith("FR-"):
                    self.warnings.append(f"{name}: drivers names {ref}, which has no page")
            for stem, page in self.pages.items():
                if page.fields.get("type") != "functional-requirement":
                    continue
                for field in ("building-blocks", "scope-building-block"):
                    if any(self.resolve(ref, "building-block") == block
                           for ref in links(page.fields.get(field))):
                        self.add(stem, f"{field}: {name}")

    def entry(self, stem: str) -> None:
        fields = self.pages[stem].fields
        name = self.id_of(stem)
        for target in fields.get("targets") or []:
            ref = fr_hierarchy.stem_of(target.get("to")) if isinstance(target, dict) else ""
            if block := self.resolve(ref, "building-block"):
                self.block(block)
            elif fr := self.resolve(ref, "functional-requirement"):
                slice_id = target.get("slice")
                if slice_id and fields.get("kind") == "release":
                    problem = roadmap.assignment_problem(self.model, self.pages[fr], str(slice_id))
                    if problem:
                        self.warnings.append(f"{name}: {self.id_of(fr)} slice {slice_id} "
                                             f"does not exist or cannot be assigned: {problem}")
                    else:
                        self.add_slice(fr, str(slice_id), f"slice assigned by {name}")
                else:
                    self.add(fr, f"target of {name}")
            else:
                self.warnings.append(f"{name}: target {ref or target} has no page")


def report(vault: Path, start: str) -> str:
    pages = load(vault)
    model = metamodel.Metamodel(vault, product_root=layout.VAULT)
    found = Collector(pages, model)
    if stem := found.resolve(start, "roadmap-entry"):
        found.entry(stem)
    elif stem := found.resolve(start, "building-block"):
        found.block(stem)
    else:
        raise ValueError(f"{start} is no roadmap entry or building block")

    open_, done, excluded = [], [], []
    paths = []  # not implementable themselves
    for fr in sorted(found.found, key=found.id_of):
        page = pages[fr]
        fields = page.fields
        line = f"- {found.id_of(fr)} {fields.get('title', '')}"
        if not roadmap.implementable_stereotype(model, page):
            if not found.children(fr, "functional-requirement") and fields.get("status") != "deprecated":
                paths.append(f"{line} ({fields.get('level')})")
            continue
        # whole includes every slice: a parent or block that leads here lifts it
        if fr in found.slices and fr not in found.whole:
            line += f" [slice {', '.join(sorted(found.slices[fr]))} only]"
        delivery = str(fields.get("delivery") or "").strip()
        line += (f" | status: {fields.get('status')} | delivery: {delivery or 'none'}"
                 f" | found by: {'; '.join(found.found[fr])}")
        if fields.get("status") == "deprecated":
            excluded.append(f"{line} (deprecated)")
        elif delivery in OPEN:
            open_.append(line)
        elif delivery == "implemented":
            done.append(line)
        else:
            excluded.append(line)

    out = [f"# Candidates from {found.id_of(stem)} {pages[stem].fields.get('title', '')}"]
    for heading, lines in (("Open", open_), ("Done", done), ("Not proposed", excluded),
                           ("Nothing to implement below", paths),
                           ("Warnings", [f"- {w}" for w in dict.fromkeys(found.warnings)])):
        if lines or heading == "Open":
            out += ["", f"## {heading} ({len(lines)})", *(lines or ["- none"])]
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("start", help="ID or page name of a roadmap entry or building block")
    parser.add_argument("--root", type=Path, default=layout.VAULT.parent,
                        help="the repository that holds sys42/")
    args = parser.parse_args()
    try:
        print(report(args.root / "sys42", args.start))
    except ValueError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
