package project

import (
	"slices"
	"sort"
	"strings"

	"github.com/systems42-org/systems42-dashboard/_system/apps/dashboard/internal/wiki"
)

var releasePriority = map[string]int{"must": 1, "should": 2, "could": 3, "won't": 4, "wont": 4}

func releasePriorityOf(page *wiki.Page) int {
	if rank, ok := releasePriority[strings.ToLower(strings.TrimSpace(page.MetaString("priority")))]; ok {
		return rank
	}
	return 5
}

type assignedWork struct {
	page   *wiki.Page
	slices []string
}

type releaseGroup struct {
	release *wiki.Page
	work    map[string]*assignedWork
}

type outlineNode struct {
	work     assignedWork
	children map[string]*outlineNode
}

func releaseViewRow(work assignedWork) map[string]any {
	row := frNode(work.page)
	row["href"] = wiki.PageURL(work.page.Folder, work.page.Stem)
	row["context"] = len(work.slices) == 0
	labels := []string{}
	for _, part := range work.slices {
		if part != "" {
			labels = append(labels, part)
		}
	}
	if len(labels) != 0 && slices.Contains(work.slices, "") {
		labels = make([]string, 0, len(work.slices))
		for _, part := range work.slices {
			if part == "" {
				part = "Whole requirement"
			}
			labels = append(labels, part)
		}
	}
	row["slices"] = labels
	row["children"] = []map[string]any{}
	return row
}

func isRefinableUseCase(page *wiki.Page) bool {
	return FRStereotype(page) == "use-case" && (FRLevel(page) == "sea" || FRLevel(page) == "fish")
}

func isStoryBackbone(page *wiki.Page) bool {
	return isRefinableUseCase(page) ||
		(FRStereotype(page) == "agile" && (FRLevel(page) == "epic" || FRLevel(page) == "feature"))
}

func outlineEntry(siblings map[string]*outlineNode, page *wiki.Page) *outlineNode {
	if siblings[page.Stem] == nil {
		siblings[page.Stem] = &outlineNode{work: assignedWork{page: page}, children: map[string]*outlineNode{}}
	}
	return siblings[page.Stem]
}

func releaseStoryTree(work map[string]*assignedWork, pages, index map[string]*wiki.Page) []map[string]any {
	roots := map[string]*outlineNode{}
	for _, item := range work {
		path := []*wiki.Page{item.page}
		for len(path) < 3 {
			// A refinable use case is a root of the story map.
			current := path[len(path)-1]
			if isRefinableUseCase(current) {
				break
			}
			parent := pages[frFirstParent(current, index)]
			if parent == nil || slices.Contains(path, parent) || !isStoryBackbone(parent) {
				break
			}
			path = append(path, parent)
		}
		siblings := roots
		for i := len(path) - 1; i > 0; i-- {
			siblings = outlineEntry(siblings, path[i]).children
		}
		outlineEntry(siblings, item.page).work.slices = item.slices
	}
	return renderReleaseTree(roots)
}

func releaseRowLess(a, b *wiki.Page, priorityA, priorityB int) bool {
	if priorityA != priorityB {
		return priorityA < priorityB
	}
	if oa, ob := frOrder(a), frOrder(b); oa != ob {
		return oa < ob
	}
	if a.ID() != b.ID() {
		return a.ID() < b.ID()
	}
	return a.Stem < b.Stem
}

func renderReleaseTree(nodes map[string]*outlineNode) []map[string]any {
	sorted := make([]*outlineNode, 0, len(nodes))
	for _, node := range nodes {
		sorted = append(sorted, node)
	}
	storyPriority := func(page *wiki.Page) int {
		if FRLevel(page) == "story" {
			return releasePriorityOf(page)
		}
		return 0
	}
	sort.Slice(sorted, func(i, j int) bool {
		a, b := sorted[i].work.page, sorted[j].work.page
		return releaseRowLess(a, b, storyPriority(a), storyPriority(b))
	})
	rows := make([]map[string]any, 0, len(sorted))
	for _, node := range sorted {
		row := releaseViewRow(node.work)
		row["children"] = renderReleaseTree(node.children)
		rows = append(rows, row)
	}
	return rows
}

func rankedBacklog(work map[string]*assignedWork) []map[string]any {
	items := make([]*assignedWork, 0, len(work))
	for _, item := range work {
		items = append(items, item)
	}
	sort.Slice(items, func(i, j int) bool {
		a, b := items[i].page, items[j].page
		return releaseRowLess(a, b, releasePriorityOf(a), releasePriorityOf(b))
	})
	rows := make([]map[string]any, 0, len(items))
	for _, item := range items {
		rows = append(rows, releaseViewRow(*item))
	}
	return rows
}

// ReleaseGroups projects explicit assignments only. A parent can appear as
// context in a group without inheriting or passing on that release.
func ReleaseGroups(frs []*wiki.Page, index map[string]*wiki.Page, assigned map[string][]RoadmapAssignment, vocab DeliveryVocab, storyMap bool) []map[string]any {
	pages := map[string]*wiki.Page{}
	refined := map[string]bool{}
	for _, page := range frs {
		if page.Status() != "deprecated" {
			pages[page.Stem] = page
			if FRStereotype(page) == "agile" && (FRLevel(page) == "story" || FRLevel(page) == "feature") {
				refined[frFirstParent(page, index)] = true
			}
		}
	}
	groups := map[int]*releaseGroup{}
	for stem, page := range pages {
		placements := assigned[stem]
		included := slices.Contains(vocab.Stereotypes[FRStereotype(page)].Levels, FRLevel(page))
		if storyMap {
			included = (FRStereotype(page) == "agile" && FRLevel(page) == "story") ||
				(isRefinableUseCase(page) && (len(placements) > 0 || refined[stem]))
		}
		if !included {
			continue
		}
		if len(placements) == 0 {
			placements = []RoadmapAssignment{{}} // unplanned rank
		}
		for _, placement := range placements {
			if groups[placement.Rank] == nil {
				groups[placement.Rank] = &releaseGroup{release: placement.Release, work: map[string]*assignedWork{}}
			}
			work := groups[placement.Rank].work
			if work[stem] == nil {
				work[stem] = &assignedWork{page: page}
			}
			work[stem].slices = append(work[stem].slices, placement.Slice)
		}
	}
	ranks := make([]int, 0, len(groups))
	for rank := range groups {
		if rank != 0 {
			ranks = append(ranks, rank)
		}
	}
	slices.Sort(ranks)
	if groups[0] != nil {
		ranks = append(ranks, 0)
	}
	result := make([]map[string]any, 0, len(ranks))
	for _, rank := range ranks {
		group := groups[rank]
		title, href, targetDate := "Unplanned", "", ""
		if group.release != nil {
			title = group.release.Title()
			href = wiki.PageURL(group.release.Folder, group.release.Stem)
			targetDate = RoadmapDate(group.release)
		}
		var rows []map[string]any
		if storyMap {
			rows = releaseStoryTree(group.work, pages, index)
		} else {
			rows = rankedBacklog(group.work)
		}
		result = append(result, map[string]any{"title": title, "href": href, "target_date": targetDate, "rows": rows})
	}
	return result
}
