"""Read metamodel 0.7 roadmap order and per-requirement release assignments."""
from datetime import date, datetime
import re
from typing import NamedTuple

import links
import metamodel
import wiki

_PERIOD = re.compile(r"([0-9]{4})(?:-(?:Q([1-4])|([0-9]{2})(?:-([0-9]{2}))?))?")


def enabled() -> bool:
    """The roadmap came with metamodel 0.7 and is in every version since that
    this release supports."""
    version = metamodel.version_check()["version"]
    return version == "0.7" or version in metamodel.SUPPORTED_VERSIONS


def target_date(page: wiki.Page) -> str:
    value = page.meta.get("target-date")
    if isinstance(value, datetime):
        return value.date().isoformat()
    return str(value).strip() if isinstance(value, (str, date)) or type(value) is int else ""


def order_key(page: wiki.Page) -> tuple[bool, date, int, str, str]:
    match = _PERIOD.fullmatch(target_date(page))
    if match:
        year, quarter, month, day = match.groups()
        precision = 3 if day else 2 if month else 1 if quarter else 0
        try:
            first_month = (int(quarter) - 1) * 3 + 1 if quarter else int(month or 1)
            start = date(int(year), first_month, int(day or 1))
        except ValueError:
            pass
        else:
            return False, start, precision, page.id, page.stem
    return True, date.max, 0, page.id, page.stem


class Assignment(NamedTuple):
    release: wiki.Page
    rank: int
    slice: str

    @property
    def label(self) -> str:
        return f"{self.release.title} ({self.slice})" if self.slice else self.release.title


@wiki._request_cached
def assignments() -> dict[str, list[Assignment]]:
    by_requirement = {}
    seen = set()
    index = links.page_index()
    for rank, entry in enumerate(sorted(wiki.load_type("roadmap-entry"), key=order_key), 1):
        if entry.status == "deprecated" or entry.meta.get("kind") != "release":
            continue
        targets = entry.meta.get("targets")
        if not isinstance(targets, list):
            continue
        for target in targets:
            if not isinstance(target, dict):
                continue
            spelling = target.get("to")
            while isinstance(spelling, list) and spelling:
                spelling = spelling[0]
            page = links.resolve_link(spelling, index)
            if not page or not wiki._is(page.folder, "functional-requirement"):
                continue
            slice_id = target.get("slice")
            slice_id = slice_id.strip() if isinstance(slice_id, str) else ""
            scope = (entry.stem, page.stem, slice_id)
            if scope in seen:
                continue
            seen.add(scope)
            by_requirement.setdefault(page.stem, []).append(Assignment(entry, rank, slice_id))
    return by_requirement


def release_fields(page: wiki.Page, ranked: dict | None) -> dict:
    if ranked is None:
        return {"release": str(page.meta.get("release") or "").strip()}
    items = ranked.get(page.stem, [])
    return {"release": ", ".join(item.label for item in items),
            "release_rank": str(items[0].rank) if items else ""}


def annotate_hierarchy(hierarchy: dict, ranked: dict) -> None:
    for collection in ("epics", "use_cases", "other_stereotypes"):
        for row in hierarchy[collection]:
            row["release"] = ", ".join(item.label for item in ranked.get(row["stem"], []))
