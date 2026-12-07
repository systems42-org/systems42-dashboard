package web_test

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

// mmRow is the table row of /metamodel whose id is anchor.
func mmRow(t *testing.T, body, anchor string) string {
	t.Helper()
	start := strings.Index(body, `id="`+anchor+`"`)
	if start < 0 {
		t.Fatalf("no row %s on /metamodel", anchor)
	}
	end := strings.Index(body[start:], "</tr>")
	return body[start : start+end]
}

// What metamodel 0.6 leaves to the dashboard (meta#140): sections, "Read by",
// the reverse side of a relation and where a projection shows are derived,
// not declared. Matches test_what_metamodel_0_6_leaves_to_the_dashboard in
// tests/test_metamodel_page.py.
func TestMetamodelPageDerivesWhat06LeftOut(t *testing.T) {
	srv := newRepoServer(t)
	rec := httptest.NewRecorder()
	srv.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/metamodel", nil))
	if rec.Code != http.StatusOK {
		t.Fatalf("GET /metamodel = %d", rec.Code)
	}
	body := rec.Body.String()
	for _, want := range []string{
		`<th class="mm-c-block">Section</th>`,
		" sections are captured in wiki folders",
	} {
		if !strings.Contains(body, want) {
			t.Errorf("/metamodel lacks %q", want)
		}
	}
	if goal := mmRow(t, body, "type-goal"); !strings.Contains(goal, `<span class="mm-block-chip">R1</span>`) {
		t.Errorf("goal is not in section R1: %s", goal)
	}
	bb := mmRow(t, body, "type-building-block")
	if !strings.Contains(bb, `Read by: <a class="wl" href="#proj-addressed-by">addressed-by</a>`) ||
		strings.Contains(bb, `href="#proj-concepts-applied"`) || !strings.Contains(bb, `href="#proj-sequence-diagram"`) {
		t.Errorf("building block Read by is wrong: %s", bb)
	}
	if r := mmRow(t, body, "rel-sources"); !strings.Contains(r, "stored as <code>ingested-pages</code>") {
		t.Errorf("sources: %s", r)
	}
	if r := mmRow(t, body, "rel-related"); !strings.Contains(r, "stored as <code>related</code> · reciprocity enforced") {
		t.Errorf("related: %s", r)
	}
	if r := mmRow(t, body, "rel-parent"); !strings.Contains(r, "projected, not stored") || strings.Contains(r, "reciprocity") {
		t.Errorf("parent: %s", r)
	}
	if r := mmRow(t, body, "proj-story-map"); !strings.Contains(r, `<a class="wl" href="/req42/functional-requirements">`) {
		t.Errorf("story-map: %s", r)
	}
	if r := mmRow(t, body, "proj-concepts-applied"); !strings.Contains(r, "Concepts applied") {
		t.Errorf("concepts-applied: %s", r)
	}
	if r := mmRow(t, body, "proj-backlog-ranking"); !strings.Contains(r, `href="/req42/backlog-ranking"`) {
		t.Errorf("backlog-ranking: %s", r)
	}
	if strings.Contains(body, "not rendered yet") || strings.Contains(body, "mm-naming") {
		t.Error("/metamodel still shows a removed key")
	}
}
