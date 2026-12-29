#!/usr/bin/env python3
"""Assemble a new wiki page from its type's and stereotype's templates (DR-044).

    python3 sys42/method/scripts/new-page.py <type> --title "<title>" [--stereotype <s>] [--level <l>]
                                        [--parent <ID>]... [--id <ID>] [--language <code>] [--stdout]

Agents always create pages with this script and never assemble them by hand.
It writes `<folder>/<ID>-<slug>.md` and prints the path; the agent then
replaces or deletes every `{…}` placeholder. How to write the page, from its
type and stereotype page, goes to stderr, so stdout holds only the path.
`--stdout` prints the page instead of writing it.

  - Frontmatter: the type template's keys, without fields whose `stereotypes:`
    leave this stereotype out, then the stereotype template's keys.
  - Body: the stereotype template replaces the type template's body; where it
    writes `<!-- super -->`, the type's body goes in. Without a stereotype
    template, the type template applies alone.
  - Levels: text before the first `<!-- levels: … -->` marker appears on every
    page; a block runs to the next marker or the end and stays only when it
    names the page's level.
  - Variables: `{{id}}` (the next free ID of the type, unless --id),
    `{{title}}` and `{{date}}` (today).

A functional requirement takes `--parent` (repeatable) and writes the
parents to `parent:` (FR-019). Its stereotype is the one given with
`--stereotype`, else its parents' shared stereotype, else `default_stereotypes`
in sys42.yaml, else the type's `default-stereotype`. Its level is the one given
with `--level`, else the level directly below its deepest parent in that
stereotype. The script stops and asks instead of guessing when the parents'
stereotypes differ, when `--stereotype` differs from every parent's and no
`--level` is given, and when a parent is already at the lowest level. A use
case sits strictly below each use-case parent; it may skip a level. Without a
parent, the stereotype defaults to `default_stereotypes` in sys42.yaml, then,
where the type requires a stereotype, the type's `default-stereotype`; the
level to the stereotype's first level. `--id` must be of the form `<PREFIX>-NNN` and
unused.
The language comes from `language:` in sys42.yaml, else `en`.
Requires PyYAML.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fr_hierarchy  # noqa: E402
import layout  # noqa: E402
import metamodel as mm  # noqa: E402
from metamodel import slug, used_ids  # noqa: E402

ROOT = layout.VAULT


def yaml_string(value: str) -> str:
    """`value` as a YAML scalar that reads back as the same string: plain
    where that is safe, double-quoted otherwise (`Yes`, `a: b`, `"quoted"`)."""
    try:
        if yaml.safe_load(f"k: {value}") == {"k": value} and "{{" not in value:
            return value
    except yaml.YAMLError:
        pass
    return json.dumps(value, ensure_ascii=False)


def next_id(model: mm.Metamodel, type_name: str) -> str:
    prefix = str(model.types[type_name]["prefix"])
    numbers = [int(i.rsplit("-", 1)[1]) for i in used_ids(model, type_name)]
    return f"{prefix}-{max(numbers, default=0) + 1:03d}"


def resolve_parent(model: mm.Metamodel, type_name: str, ref: str) -> tuple[str, dict]:
    """The stem and frontmatter of the page a `--parent` names: an ID
    (`FR-012`), a stem or a wikilink."""
    stem = fr_hierarchy.stem_of(ref)
    folder = model.spec / str(model.types[type_name]["folder"])
    if (folder / f"{stem}.md").is_file():
        hits = [folder / f"{stem}.md"]
    elif re.fullmatch(r"[A-Z]+-\d{3,}", stem):
        hits = sorted(folder.glob(f"{stem}-*.md"))
    else:
        hits = []
    if len(hits) != 1:
        raise SystemExit(f"new-page: --parent {ref} names no page in {folder.relative_to(model.spec)}")
    fm, _ = mm.split(hits[0].read_text(encoding="utf-8"))
    return hits[0].stem, yaml.safe_load(fm) or {}


def inherit(model: mm.Metamodel, type_name: str, parents: list[tuple[str, dict]],
            stereotype: str | None, level: str | None) -> tuple[str, str]:
    """Stereotype and level from the parents (FR-019); `None` keeps the
    explicit value or leaves the defaults to the caller. Exits where only
    the human can choose."""
    names = {stem: str(meta.get("stereotype") or "") for stem, meta in parents}
    if stereotype is None:
        found = sorted(set(names.values()))
        if len(found) > 1:
            listed = ", ".join(f"{s} ({n})" for s, n in names.items())
            raise SystemExit(f"new-page: the parents have different stereotypes: {listed}; "
                             "ask the human which applies and pass it with --stereotype")
        stereotype = found[0] if found and found[0] else None
    if level is not None or stereotype is None:
        return stereotype, level
    levels = [str(x) for x in (model.stereotypes.get((type_name, stereotype)) or {}).get("levels") or []]
    same = [(s, str(m.get("level") or "")) for s, m in parents
            if names[s] == stereotype and str(m.get("level") or "") in levels]
    if not same:
        raise SystemExit(f"new-page: --stereotype {stereotype} differs from the parents' stereotype; "
                         f"choose the level with --level, one of {', '.join(levels)}")
    deepest, at = max(same, key=lambda x: levels.index(x[1]))
    if levels.index(at) + 1 >= len(levels):
        raise SystemExit(f"new-page: parent {deepest} is at {at}, the lowest level of {stereotype}; "
                         "choose another stereotype with --stereotype and --level, or another parent")
    return stereotype, levels[levels.index(at) + 1]


def keep_level(body: str, level: str) -> str:
    """Drop the levels blocks that do not name `level`, and the markers."""
    out, keep = [], True
    for line in body.split("\n"):
        m = mm.LEVEL_MARK.match(line)
        if m:
            keep = not level or level in [x.strip() for x in m.group(1).split(",")]
            continue
        if keep:
            out.append(line)
    return "\n".join(out)


def assemble(model: mm.Metamodel, type_name: str, stereotype: str, level: str,
             language: str | None = None, parents: list[str] | None = None) -> str:
    """The empty page with its variables still in place."""
    if type_name not in model.types:
        raise SystemExit(f"new-page: unknown type {type_name}; one of {', '.join(sorted(model.types))}")
    type_tpl = model.template(type_name, language=language)
    if not type_tpl:
        raise SystemExit(f"new-page: no template.{type_name}.md for language {language or model.language}")
    tfm, tbody = mm.split(type_tpl.read_text(encoding="utf-8"))
    scoped = {str(f["name"]): f["stereotypes"] for f in model.types[type_name].get("fields", [])
              if f.get("stereotypes")}
    lines = []
    for line in tfm.split("\n"):
        key = line.split(":", 1)[0].strip()
        if key in scoped and stereotype not in scoped[key]:
            continue
        if key == "stereotype":
            line = f"stereotype: {stereotype}".rstrip()
        elif key == "level" and level:
            line = f"level: {level}"
        elif key == "parent" and parents:
            line = "parent: " + json.dumps([f"[[{p}]]" for p in parents], ensure_ascii=False)
        lines.append(line)
    body = tbody
    st_tpl = model.template(type_name, stereotype, language=language) if stereotype else None
    if st_tpl:
        sfm, sbody = mm.split(st_tpl.read_text(encoding="utf-8"))
        lines += [line for line in sfm.split("\n") if line.strip()]
        body = sbody
        if mm.SUPER_MARK in body:
            body = body.replace(mm.SUPER_MARK, tbody.strip("\n"))
    body = keep_level(body, level)
    body = re.sub(r"\n{3,}", "\n\n", body).strip("\n") + "\n"
    return "---\n" + "\n".join(lines) + "\n---\n\n" + body


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("type")
    ap.add_argument("--title", required=True)
    ap.add_argument("--stereotype", default=None)
    ap.add_argument("--level", default=None)
    ap.add_argument("--parent", action="append", default=[])
    ap.add_argument("--id", dest="page_id", default=None)
    ap.add_argument("--language", default=None)
    ap.add_argument("--stdout", action="store_true")
    ap.add_argument("--root", default=str(ROOT), help=argparse.SUPPRESS)
    ap.add_argument("--schema-root", type=Path, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    model = mm.Metamodel(Path(args.root), product_root=args.schema_root)
    if args.type not in model.types:
        print(f"new-page: unknown type {args.type}; one of {', '.join(sorted(model.types))}", file=sys.stderr)
        return 2
    values = model.stereotype_values(args.type)
    field = model.stereotype_field(args.type)
    parents: list[tuple[str, dict]] = []
    if args.parent:
        if args.type != "functional-requirement":
            print("new-page: --parent is for functional requirements only", file=sys.stderr)
            return 2
        try:
            parents = [resolve_parent(model, args.type, ref) for ref in args.parent]
            inherited, args.level = inherit(model, args.type, parents, args.stereotype, args.level)
        except SystemExit as exc:
            print(exc, file=sys.stderr)
            return 2
        args.stereotype = args.stereotype if args.stereotype is not None else inherited
    if args.stereotype is not None:
        stereotype = args.stereotype
    elif field and (field.get("required") or model.project_default_stereotype(args.type)):
        stereotype = model.default_stereotype(args.type)
    else:
        stereotype = ""
    if stereotype and stereotype not in values:
        print(f"new-page: {stereotype} is not a stereotype of {args.type}; one of {', '.join(values)}",
              file=sys.stderr)
        return 2
    if field and field.get("required") and not stereotype:
        print(f"new-page: {args.type} needs --stereotype, one of {', '.join(values)}", file=sys.stderr)
        return 2
    levels = [str(x) for x in (model.stereotypes.get((args.type, stereotype)) or {}).get("levels") or []]
    level = args.level or (levels[0] if levels else "")
    if args.level and args.level not in levels:
        print(f"new-page: level {args.level} is not one of {', '.join(levels) or '(none)'}", file=sys.stderr)
        return 2
    pages = dict(parents)
    above = fr_hierarchy.use_case_parents_not_above(
        {"stereotype": stereotype, "level": level, "parent": list(pages)}, pages, levels)
    if above:
        listed = ", ".join(f"{s} ({lv})" for s, lv in above)
        print(f"new-page: a use case at {level} must sit below each use-case parent: {listed}",
              file=sys.stderr)
        return 2

    prefix = str(model.types[args.type]["prefix"])
    folder = model.spec / str(model.types[args.type]["folder"])
    if args.page_id:
        if not re.fullmatch(rf"{re.escape(prefix)}-\d{{3,}}", args.page_id):
            print(f"new-page: --id {args.page_id} is not of the form {prefix}-NNN", file=sys.stderr)
            return 2
        taken = used_ids(model, args.type).get(args.page_id)
        if taken:
            print(f"new-page: {args.page_id} is taken by {taken} (now or in Git history); "
                  "IDs are never reused", file=sys.stderr)
            return 1
    page_id = args.page_id or next_id(model, args.type)
    text = assemble(model, args.type, stereotype, level, args.language, [s for s, _ in parents])
    fm, body = mm.split(text)
    fm = fm.replace("title: {{title}}", f"title: {yaml_string(args.title)}")
    text = f"---\n{fm}\n---\n{body}"
    today = date.today().isoformat()
    text = text.replace("{{id}}", page_id).replace("{{title}}", args.title).replace("{{date}}", today)
    if args.stdout:
        sys.stdout.write(text)
        return 0
    path = model.spec / str(model.types[args.type]["folder"]) / f"{page_id}-{slug(args.title)}.md"
    if path.exists():
        print(f"new-page: {path.relative_to(model.root.parent)} exists", file=sys.stderr)
        return 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(path.relative_to(model.root.parent), flush=True)
    for page, rules in model.writing_rules(args.type, stereotype):
        print(f"\nFrom {model.rel_repo(page)}:\n\n{rules}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
