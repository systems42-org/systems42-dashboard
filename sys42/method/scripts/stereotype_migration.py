"""Rewrite one page as the stereotype migration of metamodel 0.5 did (DR-044).

`delivery.py` compares a page with its delivery baseline as this migration
would have rewritten it, so the migration's own changes are no drift. The
project-wide migration itself was removed with the sys42/ layout (metamodel
0.8); older projects run it from the last method before that.
"""
from __future__ import annotations

import re


import metamodel as mm

yaml = mm.yaml

LEGACY_LEVELS = ("epic", "feature", "story")


# --- one page ----------------------------------------------------------------
def _blocks(fm: str) -> list[tuple[str | None, list[str]]]:
    """Frontmatter lines grouped by top-level key: (key, lines). A key's block
    runs over the indented or comment lines that follow it."""
    out: list[tuple[str | None, list[str]]] = []
    for line in fm.split("\n"):
        m = re.match(r"^([A-Za-z][\w-]*)\s*:", line)
        if m:
            out.append((m.group(1), [line]))
        elif out and (line.startswith((" ", "\t", "#")) or not line.strip()):
            out[-1][1].append(line)
        else:
            out.append((None, [line]))
    return out


def _empty(value: object) -> bool:
    return value is None or (isinstance(value, (str, list, dict)) and not value)


def _legacy_key(text: str, name: str):
    document = yaml.compose(text, Loader=yaml.SafeLoader)
    if not isinstance(document, yaml.MappingNode):
        return None
    keys = [key for key, _ in document.value if isinstance(key, yaml.ScalarNode) and key.value == name]
    if len(keys) > 1:
        raise ValueError(f"duplicate {name} field")
    return keys[0] if keys else None


def _rename_key(text: str, key, name: str) -> str:
    start, end = key.start_mark.index, key.end_mark.index
    if not re.match(r"[ \t]*:", text[end:]):
        raise ValueError(f"{key.value} must be a key followed by a colon on the same line")
    renamed = text[:start] + name + text[end:]
    expected = yaml.safe_load(text)
    expected[name] = expected.pop(key.value)
    try:
        actual = yaml.safe_load(renamed)
    except yaml.YAMLError as exc:
        raise ValueError(f"renaming {key.value} would produce invalid YAML: {exc}") from exc
    if actual != expected:
        raise ValueError(f"renaming {key.value} would change other YAML fields")
    return renamed


def migrate_page(text: str, model: mm.Metamodel) -> str:
    """One wiki page: `notation:` becomes `stereotype:` on a functional
    requirement, empty keys that belong neither to the page's type nor to its
    stereotype go, and links to old metamodel names are rewritten."""
    fm, body = mm.split(text)
    if fm:
        data = mm.load_yaml(text)
        type_name = str(data.get("type") or "")
        if type_name == "functional-requirement" and "notation" in data and "stereotype" not in data \
                and (key := _legacy_key(fm, "notation")) is not None:
            fm = _rename_key(fm, key, "stereotype")
            data["stereotype"] = data.pop("notation")
        if type_name in model.types:
            allowed = model.allowed_keys(type_name, str(data.get("stereotype") or ""))
            kept = []
            for key, lines in _blocks(fm):
                if key and key not in allowed and key in data and _empty(data[key]) \
                        and key in model.all_type_keys(type_name):
                    continue
                kept.extend(lines)
            fm = "\n".join(kept)
        text = f"---\n{fm}\n---\n{body}"
    return mm.rewrite_old_names(text)
