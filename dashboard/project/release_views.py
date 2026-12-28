"""The Backlog Ranking: what can be implemented, by release and priority."""
import links
import wiki
from project import common, requirements, roadmap

_PRIORITY = {"must": 1, "should": 2, "could": 3, "won't": 4, "wont": 4}


def _priority(page):
    return _PRIORITY.get(str(page.meta.get("priority") or "").strip().lower(), 5)


def _item(page, slices):
    return {
        **requirements._fr_node(page),
        "href": links._page_url(page.folder, page.stem),
        "slices": [part or "Whole requirement" for part in slices] if any(slices) else [],
    }


def groups() -> list[dict]:
    assigned = roadmap.assignments()
    vocab = common.delivery_vocab()["stereotypes"]
    buckets = {}
    for p in wiki.load_type("functional-requirement"):
        levels = vocab.get(requirements._fr_stereotype(p), {}).get("levels") or []
        if p.status == "deprecated" or requirements._fr_level(p) not in levels:
            continue
        for release, rank, slice_id in assigned.get(p.stem) or [(None, 0, "")]:
            group = buckets.setdefault(rank, (release, {}))[1]
            group.setdefault(p.stem, (p, []))[1].append(slice_id)

    result = []
    for rank in sorted(buckets, key=lambda rank: (rank == 0, rank)):
        release, items = buckets[rank]
        rows = [_item(page, slices) for page, slices in sorted(
            items.values(), key=lambda item: (_priority(item[0]), *requirements._fr_sort_key(item[0]), item[0].stem))]
        result.append({"title": release.title if release else "Without a release",
                       "href": links._page_url(release.folder, release.stem) if release else "",
                       "target_date": roadmap.target_date(release) if release else "",
                       "rows": rows})
    return result
