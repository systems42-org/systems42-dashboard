"""The cards of the Roadmap page: per entry its targets and how many of the
targeted requirements are implemented (systems42#257)."""
import links
import wiki
from project import common, requirements, roadmap


def _can_carry_delivery(page: wiki.Page) -> bool:
    """Whether the metamodel allows a delivery state at the page's level. An
    epic or a building block has none, so it counts for no progress."""
    if not wiki._is(page.folder, "functional-requirement"):
        return False
    rules = common.delivery_vocab()["stereotypes"].get(requirements._fr_stereotype(page)) or {}
    return rules.get("levels") is None or requirements._fr_level(page) in rules["levels"]


def _targets(entry: wiki.Page) -> list[dict]:
    """The entry's targets as written, each page once with all its slices. A
    link no page answers keeps its name, with `page` None."""
    declared = entry.meta.get("targets")
    index = links.page_index()
    rows: dict[str, dict] = {}
    for target in declared if isinstance(declared, list) else []:
        if not isinstance(target, dict):
            continue
        spelling = target.get("to")
        while isinstance(spelling, list) and spelling:
            spelling = spelling[0]
        name = links.link_name(spelling)
        if not name:
            continue
        page = links.resolve_link(spelling, index)
        row = rows.setdefault(page.stem if page else name, {
            "page": page, "name": name, "slices": [],
            "href": links._page_url(page.folder, page.stem) if page else ""})
        slice_id = target.get("slice")
        slice_id = str(slice_id).strip() if type(slice_id) in (str, int) else ""
        if slice_id and slice_id not in row["slices"]:
            row["slices"].append(slice_id)
    return list(rows.values())


def _responsible(entry: wiki.Page) -> dict | None:
    value = entry.meta.get("responsible")
    while isinstance(value, list) and value:
        value = value[0]
    name = links.link_name(value) if value else ""
    if not name:
        return None
    page = links.resolve_link(value, links.page_index())
    return {"title": page.title if page else name,
            "href": links._page_url(page.folder, page.stem) if page else ""}


def cards() -> list[dict]:
    """One card per roadmap entry that is not deprecated, in delivery order.

    `counted` requirements can carry a delivery state, `done` of them are
    implemented. Delivery is recorded for a whole requirement, so a slice
    counts only once its requirement is implemented. `counted` is 0 in a wiki
    without any delivery record: absent means no record, not "not implemented".
    """
    tracked = any(requirements.fr_delivery(p)["value"] for p in wiki.load_type("functional-requirement"))
    result = []
    for entry in sorted(wiki.load_type("roadmap-entry"), key=roadmap.order_key):
        if entry.status == "deprecated":
            continue
        remaining, done, counted = [], [], 0
        for row in _targets(entry):
            row["counted"] = tracked and bool(row["page"]) and _can_carry_delivery(row["page"])
            counted += row["counted"]
            state = requirements.fr_delivery(row["page"]) if row["counted"] else {}
            implemented = state.get("known") and state["value"] == "implemented"
            (done if implemented else remaining).append(row)
        kind = entry.meta.get("kind")
        result.append({
            "id": entry.id, "stem": entry.stem, "title": entry.title,
            "href": links._page_url(entry.folder, entry.stem),
            "kind": kind.strip() if isinstance(kind, str) else "",
            "target_date": roadmap.target_date(entry), "responsible": _responsible(entry),
            "remaining": remaining, "done": done, "counted": counted})
    return result
