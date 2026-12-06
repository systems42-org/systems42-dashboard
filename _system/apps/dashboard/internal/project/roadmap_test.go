package project

import (
	"testing"
	"time"

	"github.com/systems42-org/systems42-dashboard/_system/apps/dashboard/internal/wiki"
)

func TestRoadmapTimestampPreservesItsCalendarDay(t *testing.T) {
	value, err := time.Parse(time.RFC3339, "2027-06-01T23:30:00-03:00")
	if err != nil {
		t.Fatal(err)
	}
	page := &wiki.Page{Meta: map[string]any{"target-date": value}}
	if got := RoadmapDate(page); got != "2027-06-01" {
		t.Errorf("display date = %q", got)
	}
	if got := roadmapOrder(page); got != (periodOrder{start: 20270601, precision: 3}) {
		t.Errorf("order key = %+v", got)
	}
}
