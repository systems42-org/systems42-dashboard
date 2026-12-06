package project

import (
	yaml "gopkg.in/yaml.v3"
	"testing"

	"github.com/systems42-org/systems42-dashboard/_system/apps/dashboard/internal/wiki"
)

func TestRoadmapTimestampPreservesItsCalendarDay(t *testing.T) {
	// Decode into any just as the wiki frontmatter reader does.
	var frontmatter any
	if err := yaml.Unmarshal([]byte("target-date: 2027-06-01T23:30:00-03:00"), &frontmatter); err != nil {
		t.Fatal(err)
	}
	page := &wiki.Page{Meta: frontmatter.(map[string]any)}
	if got := RoadmapDate(page); got != "2027-06-01" {
		t.Errorf("display date = %q", got)
	}
	if got := roadmapOrder(page); got != (periodOrder{start: 20270601, precision: 3}) {
		t.Errorf("order key = %+v", got)
	}
}
