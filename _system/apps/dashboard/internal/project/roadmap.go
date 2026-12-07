package project

import (
	"regexp"
	"sort"
	"strconv"
	"strings"
	"time"

	"github.com/systems42-org/systems42-dashboard/_system/apps/dashboard/internal/metamodel"
	"github.com/systems42-org/systems42-dashboard/_system/apps/dashboard/internal/wiki"
)

var roadmapPeriod = regexp.MustCompile(`^([0-9]{4})(?:-(?:Q([1-4])|([0-9]{2})(?:-([0-9]{2}))?))?$`)

// RoadmapDate returns the delivery period at its recorded precision.
func RoadmapDate(page *wiki.Page) string {
	switch v := page.Meta["target-date"].(type) {
	case time.Time:
		return v.Format("2006-01-02")
	case string, int:
		return strings.TrimSpace(wiki.ScalarString(v))
	default:
		return ""
	}
}

type periodOrder struct {
	start     int
	precision int
}

func roadmapOrder(page *wiki.Page) periodOrder {
	fields := roadmapPeriod.FindStringSubmatch(RoadmapDate(page))
	if fields == nil {
		return periodOrder{start: 100000000}
	}
	year, _ := strconv.Atoi(fields[1])
	month, day, precision := 1, 1, 0
	if fields[2] != "" {
		quarter, _ := strconv.Atoi(fields[2])
		month, precision = (quarter-1)*3+1, 1
	}
	if fields[3] != "" {
		month, _ = strconv.Atoi(fields[3])
		precision = 2
	}
	if fields[4] != "" {
		day, _ = strconv.Atoi(fields[4])
		precision = 3
	}
	valid := time.Date(year, time.Month(month), day, 0, 0, 0, 0, time.UTC)
	if year == 0 || valid.Year() != year || int(valid.Month()) != month || valid.Day() != day {
		return periodOrder{start: 100000000}
	}
	return periodOrder{start: year*10000 + month*100 + day, precision: precision}
}

// SortRoadmap orders pages by first day, precision, and ID, with open periods last.
func SortRoadmap(pages []*wiki.Page) {
	keys := make(map[*wiki.Page]periodOrder, len(pages))
	for _, p := range pages {
		keys[p] = roadmapOrder(p)
	}
	sort.SliceStable(pages, func(i, j int) bool {
		a, b := keys[pages[i]], keys[pages[j]]
		if a.start != b.start {
			return a.start < b.start
		}
		if a.precision != b.precision {
			return a.precision < b.precision
		}
		if pages[i].ID() != pages[j].ID() {
			return pages[i].ID() < pages[j].ID()
		}
		return pages[i].Stem < pages[j].Stem
	})
}

type RoadmapAssignment struct {
	Release *wiki.Page
	Rank    int
	Slice   string
}

func (a RoadmapAssignment) Label() string {
	label := a.Release.Title()
	if a.Slice != "" {
		label += " (" + a.Slice + ")"
	}
	return label
}

func RoadmapAssignments(entries []*wiki.Page, index map[string]*wiki.Page) map[string][]RoadmapAssignment {
	pages := append([]*wiki.Page(nil), entries...)
	SortRoadmap(pages)
	out := map[string][]RoadmapAssignment{}
	seen := map[[3]string]bool{}
	for i, entry := range pages {
		if entry.Status() == "deprecated" || entry.MetaString("kind") != "release" {
			continue
		}
		targets, _ := entry.Meta["targets"].([]any)
		for _, raw := range targets {
			target, ok := raw.(map[string]any)
			if !ok {
				continue
			}
			page, exists := wiki.ResolveLink(wiki.Scalar(target["to"]), index)
			if !exists || !metamodel.IsType(page.Folder, "functional-requirement") {
				continue
			}
			slice, _ := target["slice"].(string)
			slice = strings.TrimSpace(slice)
			scope := [3]string{entry.Stem, page.Stem, slice}
			if !seen[scope] {
				seen[scope] = true
				out[page.Stem] = append(out[page.Stem], RoadmapAssignment{entry, i + 1, slice})
			}
		}
	}
	return out
}

func RoadmapReleaseLabel(items []RoadmapAssignment) string {
	labels := make([]string, 0, len(items))
	for _, item := range items {
		labels = append(labels, item.Label())
	}
	return strings.Join(labels, ", ")
}
