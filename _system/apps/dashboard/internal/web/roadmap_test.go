package web_test

import (
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"
	"testing"

	dashboard "github.com/systems42-org/systems42-dashboard/_system/apps/dashboard"
	"github.com/systems42-org/systems42-dashboard/_system/apps/dashboard/internal/web"
	"github.com/systems42-org/systems42-dashboard/_system/apps/dashboard/internal/wiki"
)

func newRoadmapServer(t *testing.T, version string) *web.Server {
	t.Helper()
	root := filepath.Join(repoRoot(t), "_system", "apps", "dashboard", "tests", "fixtures", "roadmap-07")
	paths, err := wiki.ResolvePaths(root, func(string) string { return "" })
	if err != nil {
		t.Fatal(err)
	}
	if version != "0.7" {
		dir := filepath.Join(t.TempDir(), "metamodel")
		if err := os.CopyFS(dir, os.DirFS(paths.MetamodelDir)); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(filepath.Join(dir, "metamodel-version.md"), []byte("---\nversion: \""+version+"\"\n---\n"), 0o644); err != nil {
			t.Fatal(err)
		}
		paths.MetamodelDir = dir
	}
	return web.NewServer(web.Options{
		Paths: paths, StaticFS: dashboard.StaticFS(), TemplatesFS: dashboard.TemplatesFS(),
		BrandsFS: dashboard.BrandsFS(), HelpMD: dashboard.HelpMD(),
		Version: dashboard.Version(), DisplayTZ: "UTC", PublicURL: "http://127.0.0.1:8080",
	})
}

func requireRoadmapPage(t *testing.T, server *web.Server, path string, markers ...string) string {
	t.Helper()
	rec := httptest.NewRecorder()
	server.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, path, nil))
	if rec.Code != http.StatusOK {
		t.Fatalf("%s = %d, want 200", path, rec.Code)
	}
	body := rec.Body.String()
	for _, marker := range markers {
		if !strings.Contains(body, marker) {
			t.Errorf("%s lacks %q", path, marker)
		}
	}
	return body
}

func TestRoadmapSectionsAndReleaseLookup(t *testing.T) {
	server := newRoadmapServer(t, "0.7")
	requireRoadmapPage(t, server, "/req42", `href="/section/R4"`, `href="/section/R5"`)
	requireRoadmapPage(t, server, "/section/R4", "/page/resources/RES-001-team-alpha", "Team Alpha")
	requireRoadmapPage(t, server, "/page/resources/RES-001-team-alpha", "This team delivers the checkout.")
	roadmap := requireRoadmapPage(t, server, "/section/R5", ">2027<", ">2027-Q1<", ">2027-01<", ">2027-01-01<", ">Open<")
	var got []string
	for _, match := range regexp.MustCompile(`<td class="c-id"><code>(RDM-[0-9]+)</code>`).FindAllStringSubmatch(roadmap, -1) {
		got = append(got, match[1])
	}
	if want := []string{"RDM-007", "RDM-006", "RDM-005", "RDM-004", "RDM-002", "RDM-001", "RDM-003", "RDM-008"}; !slices.Equal(got, want) {
		t.Errorf("roadmap IDs = %v, want %v", got, want)
	}
	requireRoadmapPage(t, server, "/page/roadmap/RDM-002-june", "First checkout and order receipts.",
		"/functional-requirements/FR-001-checkout", "/page/resources/RES-001-team-alpha",
		"/page/stakeholders/STK-001-product-owner")
	requireRoadmapPage(t, server, "/page/roadmap/RDM-004-day", "/page/building-blocks/BB-001-catalog")

	requirements := requireRoadmapPage(t, server, "/req42/functional-requirements",
		`data-sort="numeric" data-key="release"`, `<span class="badge">June (main), July (1a)</span>`,
		`data-sort-value="5">June (main), July (1a)<`, `data-sort-value="5">June<`)
	if strings.Contains(requirements, "obsolete") {
		t.Error("metamodel 0.7 showed legacy release")
	}
	for _, row := range strings.Split(requirements, "</tr>") {
		if strings.Contains(row, "<code>FR-003</code>") && !strings.Contains(row, `data-sort-value=""></td>`) {
			t.Error("unplanned FR should have an empty release sort key")
		}
	}
	requireRoadmapPage(t, server, "/functional-requirements/FR-001-checkout", `<span class="badge">June (main), July (1a)</span>`)
	requireRoadmapPage(t, server, "/functional-requirements/FR-004-receipt", `<span class="badge">June</span>`)
}

func TestRoadmapKeepsLegacyReleaseOnOtherVersions(t *testing.T) {
	for _, version := range []string{"0.6", "0.8"} {
		t.Run(version, func(t *testing.T) {
			server := newRoadmapServer(t, version)
			body := requireRoadmapPage(t, server, "/req42/functional-requirements",
				`data-sort="text" data-key="release"`, ">obsolete<")
			if strings.Contains(body, "June (main)") || strings.Contains(body, `class="metamodel-mismatch"`) != (version == "0.8") {
				t.Fatal("wrong release source or mismatch notice")
			}
		})
	}
}
