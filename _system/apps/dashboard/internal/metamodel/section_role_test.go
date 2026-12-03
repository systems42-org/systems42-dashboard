package metamodel

import (
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"testing"
)

// The numbering of meta#114: R2 Functional Requirements, C1 Scope & Context,
// C6 Decisions, C7 Risks & Assumptions. Matches tests/test_renumbered_sections.py.
const renumberedReq42 = `  - {id: R1, number: "01", title: "Vision & Goals", types: [goal], scope: in}
  - {id: R2, number: "04", title: "Functional Requirements", types: [functional-requirement], scope: in}
  - {id: R3, number: "05", title: "Supporting Models", types: [diagram], projections: [entity-diagram], scope: in}
  - {id: R4, number: "09", title: "Resources & Team(s)", types: [], scope: out, note: "includes req42 block 10, Team Structure"}
  - {id: R5, number: "11", title: "Roadmap", types: [], scope: out}
`

const renumberedCommons = `  - {id: C1, number: "03", title: "Scope & Context", types: [context, external-interface], scope: in}
  - {id: C2, number: "06", title: "Quality Requirements", types: [quality-requirement], scope: in}
  - {id: C3, number: "07", title: "Constraints", types: [constraint], scope: in}
  - {id: C4, number: "02", title: "Stakeholders", types: [stakeholder], scope: in}
  - {id: C5, number: "08", title: "Domain Terms", types: [domain-term], scope: in}
  - {id: C6, title: "Decisions", types: [decision-record], scope: in}
  - {id: C7, number: "12", title: "Risks & Assumptions", types: [issue], scope: in}
`

// renumberedMetamodel copies this repository's metamodel and replaces the
// req42 and commons blocks with the numbering of meta#114.
func renumberedMetamodel(t *testing.T) string {
	t.Helper()
	src := repoMetamodelDir(t)
	dst := t.TempDir()
	err := filepath.Walk(src, func(p string, info os.FileInfo, err error) error {
		if err != nil {
			return err
		}
		rel, _ := filepath.Rel(src, p)
		if info.IsDir() {
			return os.MkdirAll(filepath.Join(dst, rel), 0o755)
		}
		b, err := os.ReadFile(p)
		if err != nil {
			return err
		}
		return os.WriteFile(filepath.Join(dst, rel), b, 0o644)
	})
	if err != nil {
		t.Fatal(err)
	}
	blocks := regexp.MustCompile(`(?m)^blocks:\n(?:  - .*\n)+`)
	for name, repl := range map[string]string{"framework.req42.md": renumberedReq42, "framework.commons.md": renumberedCommons} {
		p := filepath.Join(dst, "frameworks", name)
		b, err := os.ReadFile(p)
		if err != nil {
			t.Fatal(err)
		}
		out := blocks.ReplaceAllLiteralString(string(b), "blocks:\n"+repl)
		if out == string(b) {
			t.Fatalf("%s: no blocks list replaced", name)
		}
		if err := os.WriteFile(p, []byte(out), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	return dst
}

func TestRenumberedSectionsKeepTheirViews(t *testing.T) {
	cat := BuildCatalog(NewReader(renumberedMetamodel(t), "", "").Blocks())
	want := map[string][2]string{
		"R1": {"goal", "/goals"},
		"R2": {"functional-requirement", "/req42/functional-requirements"},
		"R3": {"diagram", "/req42/models"},
		"R4": {"req42-09", ""},
		"R5": {"req42-11", ""},
		"C1": {"context", "/req42/scope"},
		"C2": {"quality-requirement", "/req42/quality"},
		"C3": {"constraint", "/req42/constraints"},
		"C4": {"stakeholder", "/stakeholders"},
		"C5": {"domain-term", "/domain-terms"},
		"C6": {"decision-record", "/decisions"},
		"C7": {"issue", "/issues"},
	}
	for sid, w := range want {
		s, ok := cat.ByID[sid]
		if !ok || s.Role != w[0] || s.Href != w[1] {
			t.Errorf("%s: want role %q href %q, got %+v (%v)", sid, w[0], w[1], s, ok)
		}
	}
	for path, sid := range map[string]string{
		"/functional-requirements/FR-001-order": "R2",
		"/entity-diagram":                       "R3",
		"/graph/domain-terms":                   "C5",
		"/req42/scope":                          "C1",
		"/decisions":                            "C6",
		"/issues":                               "C7",
	} {
		if s, ok := cat.SectionForPath(path); !ok || s.ID != sid {
			t.Errorf("%s: want %s, got %+v (%v)", path, sid, s, ok)
		}
	}
	if r := cat.ByRole["issue"]; r.ID != "C7" {
		t.Errorf("ByRole[issue]: want C7, got %+v", r)
	}
}

func TestOldAndNewNumberingShareTheirRoles(t *testing.T) {
	roles := func(dir string) map[string]string {
		out := map[string]string{}
		for _, s := range BuildCatalog(NewReader(dir, "", "").Blocks()).Sections {
			out[s.Title] = s.Role
		}
		return out
	}
	old, renumbered := roles(repoMetamodelDir(t)), roles(renumberedMetamodel(t))
	for _, title := range []string{"Vision & Goals", "Functional Requirements", "Supporting Models",
		"Roadmap", "Scope & Context", "Quality Requirements", "Constraints", "Stakeholders",
		"Domain Terms", "Decisions", "Solution Strategy", "Building Block View"} {
		if old[title] == "" || old[title] != renumbered[title] {
			t.Errorf("%s: old role %q, renumbered role %q", title, old[title], renumbered[title])
		}
	}
}

func TestSectionRoleFallsBackOnFolders(t *testing.T) {
	b := Block{ID: "A1", Framework: "arc42", Area: "architecture", Folders: []string{"solution-strategy"}}
	if got := SectionRole(b); got != "solution-strategy" {
		t.Fatalf("want solution-strategy, got %q", got)
	}
	if got := SectionRole(Block{ID: "X9"}); got != "X9" {
		t.Fatalf("a block with nothing to go by keeps its ID, got %q", got)
	}
}

// meta#102: R3 holds diagrams instead of activity models. It keeps its view
// and the entity diagram, found by the projection it lists, not by a type.
// Matches tests/test_diagram_type.py.
func TestSupportingModelsHoldDiagrams(t *testing.T) {
	dir := renumberedMetamodel(t)
	fw := filepath.Join(dir, "frameworks", "framework.req42.md")
	b, err := os.ReadFile(fw)
	if err != nil {
		t.Fatal(err)
	}
	out := strings.Replace(string(b), "types: [activity-model], projections: [entity-diagram]",
		"types: [diagram], projections: [entity-diagram]", 1)
	if !strings.Contains(out, "types: [diagram], projections: [entity-diagram]") {
		t.Fatal("fw-req42.md: R3 holds no diagrams")
	}
	if err := os.WriteFile(fw, []byte(out), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.Remove(filepath.Join(dir, "types", "type.activity-model.md")); err != nil && !os.IsNotExist(err) {
		t.Fatal(err)
	}
	writeType(t, dir, "diagram", "prefix: DIA\nfolder: wiki/diagrams\nlabel: Diagram\n")
	r := NewReader(dir, "", "")
	UseTypes(r.Types())
	defer UseTypes(BuildTypes(nil))
	cat := BuildCatalog(r.Blocks())
	r3 := cat.ByID["R3"]
	if r3.Role != "diagram" || r3.Href != "/req42/models" || !r3.HasProjection("entity-diagram") {
		t.Fatalf("R3: %+v", r3)
	}
	if len(r3.Folders) != 1 || r3.Folders[0] != "diagrams" {
		t.Fatalf("R3 folders: %v", r3.Folders)
	}
	if s, ok := cat.SectionForPath("/entity-diagram"); !ok || s.ID != "R3" {
		t.Fatalf("/entity-diagram: %+v %v", s, ok)
	}
	if p, _ := r3.ToMap()["projections"].([]string); len(p) != 1 || p[0] != "entity-diagram" {
		t.Fatalf("ToMap projections: %v", r3.ToMap()["projections"])
	}
}
