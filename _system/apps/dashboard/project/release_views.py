"""Release groups shared by the 0.7 Story Map and Backlog Ranking."""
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
        "context": not slices,
        "children": [],
    }


def _story_tree(items, pages):
    roots = {}
    for page, slices in items:
        path = [page]
        for _ in range(2):
            # A refinable use case is a root, as it is in the existing story map.
            if _use_case(path[-1]):
                break
            parent = pages.get(requirements._fr_first_parent(path[-1]))
            if (not parent or parent.stem in {p.stem for p in path}
                    or not _backbone(parent)):
                break
            path.append(parent)
        siblings = roots
        for ancestor in reversed(path[1:]):
            siblings = siblings.setdefault(ancestor.stem, [ancestor, [], {}])[2]
        # An entry can be both assigned work and context for its children.
        siblings.setdefault(page.stem, [page, [], {}])[1] = slices
    return _render_tree(roots)


def _render_tree(nodes):
    def order(node):
        page, _, _ = node
        priority = _priority(page) if requirements._fr_level(page) == "story" else 0
        return priority, *requirements._fr_sort_key(page), page.stem

    return [dict(_item(page, slices), children=_render_tree(children))
            for page, slices, children in sorted(nodes.values(), key=order)]


def _use_case(page):
    return (requirements._fr_stereotype(page) == "use-case"
            and requirements._fr_level(page) in requirements.UC_REFINABLE_LEVELS)


def _backbone(page):
    return (_use_case(page) or (requirements._fr_stereotype(page) == "agile"
                                and requirements._fr_level(page) in ("epic", "feature")))


def groups(story_map: bool) -> list[dict]:
    pages = {p.stem: p for p in wiki.load_type("functional-requirement") if p.status != "deprecated"}
    assigned = roadmap.assignments()
    vocab = common.delivery_vocab()["stereotypes"]
    refined = {requirements._fr_first_parent(p) for p in pages.values()
               if requirements._fr_stereotype(p) == "agile"
               and requirements._fr_level(p) in ("feature", "story")}

    buckets = {}
    for p in pages.values():
        level = requirements._fr_level(p)
        stereotype = requirements._fr_stereotype(p)
        placements = assigned.get(p.stem, [])
        if story_map:
            included = ((stereotype == "agile" and level == "story")
                        or (_use_case(p) and (placements or p.stem in refined)))
        else:
            included = level in (vocab.get(stereotype, {}).get("levels") or [])
        if not included:
            continue
        for release, rank, slice_id in placements or [(None, 0, "")]:
            group = buckets.setdefault(rank, (release, {}))[1]
            group.setdefault(p.stem, (p, []))[1].append(slice_id)

    result = []
    for rank in sorted(buckets, key=lambda rank: (rank == 0, rank)):
        release, items = buckets[rank]
        if story_map:
            rows = _story_tree(items.values(), pages)
        else:
            rows = [_item(page, slices) for page, slices in sorted(
                items.values(), key=lambda item: (_priority(item[0]), *requirements._fr_sort_key(item[0]), item[0].stem))]
        result.append({"title": release.title if release else "Unplanned",
                       "href": links._page_url(release.folder, release.stem) if release else "",
                       "target_date": roadmap.target_date(release) if release else "",
                       "rows": rows})
    return result
