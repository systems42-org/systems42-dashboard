package web_test

import (
	"encoding/json"
	"path/filepath"
	"reflect"
	"regexp"
	"testing"

	dashboard "github.com/systems42-org/systems42-dashboard/_system/apps/dashboard"
	"github.com/systems42-org/systems42-dashboard/_system/apps/dashboard/internal/web"
	"github.com/systems42-org/systems42-dashboard/_system/apps/dashboard/internal/wiki"
)

// Port of tests/test_translations.py: a page's `translations:` (meta#143)
// shows in the page head, and the search finds the page by them.

var (
	translationsRE = regexp.MustCompile(`(?s)<dl class="issue-fields" id="translations">(.*?)</dl>`)
	translationRE  = regexp.MustCompile(`(?s)<dt>(.*?)</dt>\s*<dd lang="([^"]*)">(.*?)</dd>`)
)

func translationsOf(doc string) [][]string {
	m := translationsRE.FindStringSubmatch(doc)
	if m == nil {
		return nil
	}
	out := [][]string{}
	for _, t := range translationRE.FindAllStringSubmatch(m[1], -1) {
		out = append(out, t[1:])
	}
	return out
}

func TestTranslations(t *testing.T) {
	tmp := t.TempDir()
	wikiDir := filepath.Join(tmp, "wiki")
	pages := []struct{ folder, stem, fields string }{
		{"domain-terms", "DT-001-training-provider", "type: domain-term\ntitle: Training provider\nstatus: draft\n" +
			"translations: {fr: Organisme de formation, de: Schulungsanbieter}"},
		{"stakeholders", "STK-001-trainer", "type: stakeholder\ntitle: Trainer\nstatus: draft\ntranslations: {de: \"Trainerin <b>\"}"},
		{"domain-terms", "DT-002-exam", "type: domain-term\ntitle: Exam\nstatus: draft\ntranslations: [Prüfung]"},
		{"domain-terms", "DT-003-session", "type: domain-term\ntitle: Session\nstatus: draft\ntranslations: {german: Sitzung, de: ''}"},
	}
	ids := map[string]string{"DT-001-training-provider": "DT-001", "STK-001-trainer": "STK-001",
		"DT-002-exam": "DT-002", "DT-003-session": "DT-003"}
	for _, p := range pages {
		writePage(t, wikiDir, p.folder, p.stem, "id: "+ids[p.stem]+"\n"+p.fields, "\n**Definition.** Text.\n")
	}
	root := repoRoot(t)
	srv := web.NewServer(web.Options{
		Paths: wiki.Paths{
			RepoDir:        tmp,
			WikiDir:        wikiDir,
			SourcesDir:     filepath.Join(tmp, "raw", "sources"),
			ConfigPath:     filepath.Join(tmp, "wiki.yaml"),
			DocsDir:        filepath.Join(tmp, "docs"),
			MetamodelDir:   filepath.Join(root, "_system", "metamodel"),
			StereotypesDir: filepath.Join(root, "_system", "stereotypes"),
			AnchorsDir:     filepath.Join(root, "_system", "anchors"),
		},
		StaticFS:    dashboard.StaticFS(),
		TemplatesFS: dashboard.TemplatesFS(),
		BrandsFS:    dashboard.BrandsFS(),
		Version:     dashboard.Version(),
		DisplayTZ:   "UTC",
		PublicURL:   "http://127.0.0.1:8080",
	})
	get := func(url string) string {
		t.Helper()
		rec := doGet(srv, url)
		if rec.Code != 200 {
			t.Fatalf("%s: status %d", url, rec.Code)
		}
		return rec.Body.String()
	}

	if got, want := translationsOf(get("/page/domain-terms/DT-001-training-provider")),
		[][]string{{"DE", "de", "Schulungsanbieter"}, {"FR", "fr", "Organisme de formation"}}; !reflect.DeepEqual(got, want) {
		t.Errorf("term translations = %q, want %q", got, want)
	}
	if got, want := translationsOf(get("/page/stakeholders/STK-001-trainer")),
		[][]string{{"DE", "de", "Trainerin &lt;b&gt;"}}; !reflect.DeepEqual(got, want) {
		t.Errorf("a translation is text, not markup: %q, want %q", got, want)
	}
	for _, url := range []string{"/page/domain-terms/DT-002-exam", "/page/domain-terms/DT-003-session"} {
		if got := translationsOf(get(url)); got != nil {
			t.Errorf("%s: invalid translations shown: %q", url, got)
		}
	}

	var index struct {
		Records []struct {
			ID      string   `json:"id"`
			Aliases []string `json:"aliases"`
		} `json:"records"`
		Synonyms [][]string `json:"synonyms"`
	}
	if err := json.Unmarshal([]byte(get("/search.json")), &index); err != nil {
		t.Fatal(err)
	}
	aliases := map[string][]string{}
	for _, r := range index.Records {
		aliases[r.ID] = r.Aliases
	}
	if got, want := aliases["DT-001"], []string{"Schulungsanbieter", "Organisme de formation"}; !reflect.DeepEqual(got, want) {
		t.Errorf("DT-001 search names = %q, want %q", got, want)
	}
	if got, want := aliases["STK-001"], []string{"Trainerin <b>"}; !reflect.DeepEqual(got, want) {
		t.Errorf("STK-001 search names = %q, want %q", got, want)
	}
	found := false
	for _, g := range index.Synonyms {
		if reflect.DeepEqual(g, []string{"training provider", "schulungsanbieter", "organisme de formation"}) {
			found = true
		}
	}
	if !found {
		t.Errorf("no synonym group with the translations: %q", index.Synonyms)
	}
}
