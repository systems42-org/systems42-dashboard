package metamodel

import (
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"testing"
)

func repoMetamodelDir(t *testing.T) string {
	t.Helper()
	_, file, _, ok := runtime.Caller(0)
	if !ok {
		t.Fatal("runtime.Caller failed")
	}
	// internal/metamodel/metamodel_test.go -> _system/metamodel
	return filepath.Clean(filepath.Join(filepath.Dir(file), "..", "..", "..", "..", "metamodel"))
}

func TestVersionCheck(t *testing.T) {
	dir := t.TempDir()
	r := NewReader(dir, "", "")

	// Missing when neither file exists
	if got := r.VersionCheck(); got.State != "missing" || got.Version != "" {
		t.Fatalf("expected missing, got %+v", got)
	}

	// Supported version in meta-metamodel.md
	metaPath := filepath.Join(dir, "meta-metamodel.md")
	_ = os.WriteFile(metaPath, []byte("---\nversion: 0.5\n---\n"), 0o644)
	if got := r.VersionCheck(); got.State != "supported" || got.Version != "0.5" || got.File != "meta-metamodel.md" || got.Older {
		t.Fatalf("expected supported 0.5, got %+v", got)
	}

	// An older version is unsupported and names the migration (meta DR-044 point 29)
	_ = os.WriteFile(metaPath, []byte("---\nversion: \"0.4\"\n---\n"), 0o644)
	if got := r.VersionCheck(); got.State != "unsupported" || !got.Older {
		t.Fatalf("expected unsupported older 0.4, got %+v", got)
	}

	// Raw scalar preservation: 0.10 must stay "0.10", not float "0.1"
	verPath := filepath.Join(dir, "metamodel-version.md")
	_ = os.WriteFile(verPath, []byte("---\nversion: 0.10\n---\n"), 0o644)
	if got := r.VersionCheck(); got.State != "unsupported" || got.Version != "0.10" || got.File != "metamodel-version.md" {
		t.Fatalf("expected unsupported 0.10 from metamodel-version.md, got %+v", got)
	}
	if got := r.VersionCheck(); got.Older {
		t.Fatalf("0.10 is newer than 0.5, not older: %+v", got)
	}
}

func TestCatalogFromRepoMetamodel(t *testing.T) {
	mmDir := repoMetamodelDir(t)
	r := NewReader(mmDir, "", "")
	vc := r.VersionCheck()
	if vc.State != "supported" {
		t.Fatalf("expected repo metamodel supported, got %+v", vc)
	}

	cat := BuildCatalog(r.Blocks())
	if len(cat.Sections) == 0 {
		t.Fatal("expected sections from repo metamodel")
	}

	for _, sid := range []string{"R1", "R3", "R4", "A2", "A5", "C1", "C5", "C6", "C7"} {
		if _, ok := cat.ByID[sid]; !ok {
			t.Fatalf("missing section %s in catalog", sid)
		}
	}

	if _, ok := cat.ByFolder["glossary"]; ok {
		t.Fatal("glossary is no folder of the metamodel (meta DR-039)")
	}
	if s, ok := cat.ByFolder["domain-terms"]; !ok || s.ID != "C5" {
		t.Fatalf("domain-terms should map to C5, got %+v (%v)", s, ok)
	}

	// Longest href match: /req42/functional-requirements -> R2, /req42 -> requirements area only
	if s, ok := cat.SectionForPath("/req42/functional-requirements"); !ok || s.ID != "R2" {
		t.Fatalf("expected R2 for /req42/functional-requirements, got %+v (%v)", s, ok)
	}
	if a, ok := cat.AreaForPath("/req42"); !ok || a.Key != "requirements" {
		t.Fatalf("expected requirements for /req42, got %+v (%v)", a, ok)
	}
	if _, ok := cat.AreaForPath("/"); ok {
		t.Fatal("expected no area for /")
	}
}

func TestAnchorsVocabAndSectionHref(t *testing.T) {
	mmDir := repoMetamodelDir(t)
	anchorsDir := filepath.Clean(filepath.Join(mmDir, "..", "anchors"))
	r := NewReader(mmDir, "", anchorsDir)

	anchors := r.MethodAnchors()
	if len(anchors) == 0 {
		t.Fatal("expected method anchors from repo _system/anchors")
	}
	idx := AnchorIndex(anchors)
	if a, ok := idx["q42"]; !ok || a.Slug == "" {
		t.Fatalf("expected q42 alias in AnchorIndex, got %+v (%v)", a, ok)
	}

	lc := r.Lifecycle("issue")
	if len(lc) == 0 {
		t.Fatal("expected non-empty issue lifecycle from metamodel")
	}
	sev := r.FieldValues("issue", "severity")
	if len(sev) == 0 {
		t.Fatal("expected non-empty issue severity values from metamodel")
	}

	cat := BuildCatalog(r.Blocks())
	if href := SectionHref(cat.ByID["C7"]); href != "/issues" {
		t.Fatalf("SectionHref(C7) = %q, want /issues", href)
	}
	if href := SectionHref(Section{ID: "X9", Area: "requirements"}); href != "/req42#tile-x9" {
		t.Fatalf("SectionHref(X9) = %q, want /req42#tile-x9", href)
	}
}

func TestLoadAnchorsAndStereotypes(t *testing.T) {
	mmDir := repoMetamodelDir(t)
	root := t.TempDir()
	ownDir := filepath.Join(root, "custom", "stereotypes")
	tplDir := filepath.Join(root, "custom", "templates", "en")
	_ = os.MkdirAll(ownDir, 0o755)
	_ = os.MkdirAll(tplDir, 0o755)
	_ = os.WriteFile(filepath.Join(ownDir, "stereotype.functional-requirement.custom.md"), []byte(
		"---\ntype: metamodel\nconstruct: stereotype\nname: custom\nextends: functional-requirement\n"+
			"title: Custom\nlevels: [a, b]\n---\n\n# Stereotype: Custom\n"), 0o644)
	_ = os.WriteFile(filepath.Join(tplDir, "template.functional-requirement.custom.md"), []byte(
		"# {{title}}\n\n<!-- levels: a, b -->\n## Summary\n\n<!-- levels: b -->\n**Details.** text\n"), 0o644)
	// a stereotype that extends no type defines nothing
	_ = os.WriteFile(filepath.Join(ownDir, "stereotype.orphan.md"), []byte(
		"---\ntype: metamodel\nconstruct: stereotype\nname: orphan\n---\n"), 0o644)

	r := NewReader(mmDir, ownDir, "")
	mm := r.Load("en")
	if !mm.Present || len(mm.Types) == 0 || len(mm.Relations) == 0 || len(mm.Projections) == 0 || len(mm.Rules) == 0 {
		t.Fatalf("Load missing constructs: present=%v types=%d rel=%d proj=%d rules=%d",
			mm.Present, len(mm.Types), len(mm.Relations), len(mm.Projections), len(mm.Rules))
	}
	if len(mm.Frameworks) < 3 || StrVal(mm.Frameworks[0]["name"]) != "req42" || StrVal(mm.Frameworks[1]["name"]) != "commons" || StrVal(mm.Frameworks[2]["name"]) != "arc42" {
		t.Fatalf("unexpected framework order: %+v", mm.Frameworks)
	}
	if StrVal(mm.Types[0]["name"]) != "goal" || StrVal(mm.Types[len(mm.Types)-1]["name"]) != "source" {
		t.Fatalf("unexpected type block order: first=%q last=%q", StrVal(mm.Types[0]["name"]), StrVal(mm.Types[len(mm.Types)-1]["name"]))
	}
	for _, tp := range mm.Types {
		if StrVal(tp["_summary"]) == "" {
			t.Errorf("empty _summary for type %q", StrVal(tp["name"]))
		}
	}

	anc := Anchors(mm)
	if anc["FR"] != "type-functional-requirement" || anc["goal"] != "type-goal" {
		t.Fatalf("unexpected Anchors: FR=%q goal=%q", anc["FR"], anc["goal"])
	}
	// file names resolve too (meta DR-044 point 15)
	for k, want := range map[string]string{
		"type.goal": "type-goal", "relation.parent": "rel-parent", "framework.req42": "fw-req42",
		"stereotype.goal.vision": "stereotype-goal-vision", "use-case": "stereotype-functional-requirement-use-case",
		"custom": "stereotype-functional-requirement-custom",
	} {
		if anc[k] != want {
			t.Errorf("Anchors[%q] = %q, want %q", k, anc[k], want)
		}
	}
	for _, n := range mm.Stereotypes {
		if StrVal(n["name"]) == "orphan" {
			t.Fatal("a stereotype without extends must define nothing")
		}
	}
	for _, tp := range mm.Types {
		if StrVal(tp["name"]) == "functional-requirement" {
			got := names(tp["stereotypes"])
			if len(got) == 0 || got[len(got)-1] != "custom" {
				t.Fatalf("an open type lists the project's stereotypes too, got %v", got)
			}
		}
	}
	if got := r.TypeForFolder("quality-requirements"); got != "quality-requirement" {
		t.Fatalf("TypeForFolder(quality-requirements) = %q", got)
	}

	foundCustom := false
	for _, n := range mm.Stereotypes {
		if StrVal(n["name"]) == "custom" {
			foundCustom = true
			secs, _ := n["_sections"].([]map[string]any)
			if len(secs) != 2 || StrVal(secs[0]["heading"]) != "Summary" || StrVal(secs[1]["heading"]) != "Details" {
				t.Fatalf("unexpected stereotype sections: %+v", secs)
			}
		}
	}
	if !foundCustom {
		t.Fatal("expected project-specific stereotype from StereotypesDir")
	}
	// the shipped agile stereotype takes its sections from its template
	for _, n := range r.TypeStereotypes("functional-requirement") {
		if StrVal(n["name"]) == "agile" {
			secs, _ := n["_sections"].([]map[string]any)
			if len(secs) == 0 || StrVal(secs[0]["heading"]) != "Story" {
				t.Fatalf("agile sections from _system/templates/en/: %+v", secs)
			}
		}
	}
}

// A block without a title shows its ID in the catalog and in Load (issue 205).
// A block without an ID and a block entry that is plain text declare no block.
func TestBlockWithoutTitleShowsItsID(t *testing.T) {
	dir := t.TempDir()
	for _, d := range []string{"frameworks", "types"} {
		if err := os.MkdirAll(filepath.Join(dir, d), 0o755); err != nil {
			t.Fatal(err)
		}
	}
	fwPath := filepath.Join(dir, "frameworks", "framework.req42.md")
	declare := func(r4 string) {
		t.Helper()
		text := "---\ntype: metamodel\nconstruct: framework\nname: req42\narea: requirements\nblocks:\n" +
			"  - " + r4 + "\n" +
			"  - {number: \"98\", title: \"Block without an ID\", types: [], scope: in}\n" +
			"  - a block that is plain text\n---\n\n# Framework: req42\n"
		if err := os.WriteFile(fwPath, []byte(text), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	typePage := "---\ntype: metamodel\nconstruct: type\nname: activity-model\nblock: R4\n" +
		"folder: wiki/activity-models\n---\n\n# Type: activity-model\n"
	if err := os.WriteFile(filepath.Join(dir, "types", "type.activity-model.md"), []byte(typePage), 0o644); err != nil {
		t.Fatal(err)
	}

	shown := func(want string) {
		t.Helper()
		r := NewReader(dir, "", "")
		cat := BuildCatalog(r.Blocks())
		if len(cat.Sections) != 1 || cat.Sections[0].ID != "R4" || cat.Sections[0].Title != want {
			t.Fatalf("catalog: expected one section R4 titled %q, got %+v", want, cat.Sections)
		}
		mm := r.Load("en")
		if len(mm.Blocks) != 1 || strVal(mm.Blocks[0]["id"]) != "R4" || strVal(mm.Blocks[0]["title"]) != want {
			t.Fatalf("load: expected one block R4 titled %q, got %+v", want, mm.Blocks)
		}
		if len(mm.Types) != 1 || strVal(mm.Types[0]["block_title"]) != want {
			t.Fatalf("load: expected block_title %q, got %+v", want, mm.Types)
		}
	}

	declare("{id: R4, types: [activity-model], scope: in}")
	shown("R4")
	declare("{id: R4, title: \"Helper Models\", types: [activity-model], scope: in}")
	shown("Helper Models")
}

// A CRLF template keeps its sections, as Python's universal newlines read it;
// a template symlinked out of its folder, or a name with a separator, is not read.
func TestTemplateSectionsCRLFAndContainment(t *testing.T) {
	root := t.TempDir()
	mm := filepath.Join(root, "_system", "metamodel")
	tpl := filepath.Join(root, "_system", "templates", "en")
	_ = os.MkdirAll(filepath.Join(mm, "stereotypes"), 0o755)
	_ = os.MkdirAll(tpl, 0o755)
	page := "---\ntype: metamodel\nconstruct: stereotype\nname: %s\nextends: functional-requirement\nlevels: [a, b]\n---\n"
	for _, n := range []string{"crlf", "linked"} {
		_ = os.WriteFile(filepath.Join(mm, "stereotypes", "stereotype.functional-requirement."+n+".md"),
			[]byte(fmt.Sprintf(page, n)), 0o644)
	}
	_ = os.WriteFile(filepath.Join(tpl, "template.functional-requirement.crlf.md"),
		[]byte("# T\r\n\r\n<!-- levels: a, b -->\r\n## One\r\n\r\n<!-- levels: b -->\r\n**Two.** x\r\n"), 0o644)
	outside := filepath.Join(t.TempDir(), "secret.md")
	_ = os.WriteFile(outside, []byte("<!-- levels: a -->\n## Secret\n"), 0o644)
	if err := os.Symlink(outside, filepath.Join(tpl, "template.functional-requirement.linked.md")); err != nil {
		t.Fatal(err)
	}
	r := NewReader(mm, filepath.Join(root, "custom", "stereotypes"), "")
	seen := map[string]bool{}
	for _, n := range r.Stereotypes("en") {
		secs, _ := n["_sections"].([]map[string]any)
		seen[StrVal(n["name"])] = true
		switch StrVal(n["name"]) {
		case "crlf":
			if len(secs) != 2 || StrVal(secs[0]["heading"]) != "One" || StrVal(secs[1]["heading"]) != "Two" {
				t.Fatalf("CRLF sections: %+v", secs)
			}
		case "linked":
			if len(secs) != 0 {
				t.Fatalf("a symlink out of the folder must not be read: %+v", secs)
			}
		}
	}
	if !seen["crlf"] || !seen["linked"] {
		t.Fatalf("both fixture stereotypes must be read, got %v", seen)
	}
	if p := r.TemplatePath("functional-requirement", "../../x", "en"); p != "" {
		t.Fatalf("a name with a separator names no template, got %q", p)
	}
	// a language folder symlinked out of the templates folder is not read either
	away := t.TempDir()
	_ = os.WriteFile(filepath.Join(away, "template.functional-requirement.crlf.md"),
		[]byte("<!-- levels: a -->\n## Secret\n"), 0o644)
	if err := os.Symlink(away, filepath.Join(root, "_system", "templates", "xx")); err != nil {
		t.Fatal(err)
	}
	if p, want := r.TemplatePath("functional-requirement", "crlf", "xx"), filepath.Join(tpl, "template.functional-requirement.crlf.md"); p != want {
		t.Fatalf("symlinked language folder: got %q, want %q", p, want)
	}
}

// A project's own stereotypes live in custom/stereotypes/ (meta DR-044 point
// 12); a page removed there leaves no stale cache entry.
func TestOwnStereotypesAreReadAgain(t *testing.T) {
	root := t.TempDir()
	dir := filepath.Join(root, "custom", "stereotypes")
	r := NewReader(filepath.Join(root, "_system", "metamodel"), dir, "")
	names := func() map[string]bool {
		out := map[string]bool{}
		for _, n := range r.Stereotypes("en") {
			out[StrVal(n["name"])] = true
		}
		return out
	}
	if got := names(); len(got) != 0 {
		t.Fatalf("no folder: got %v", got)
	}
	if err := os.MkdirAll(dir, 0o755); err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(dir, "stereotype.functional-requirement.brief.md")
	page := "---\ntype: metamodel\nconstruct: stereotype\nname: Brief\nextends: functional-requirement\nlevels: [brief]\n---\n"
	if err := os.WriteFile(path, []byte(page), 0o644); err != nil {
		t.Fatal(err)
	}
	if got := names(); !got["Brief"] {
		t.Fatalf("expected Brief, got %v", got)
	}
	_ = os.Remove(path)
	if got := names(); len(got) != 0 {
		t.Fatalf("removed: got %v", got)
	}
}

// Since metamodel 0.3 a type page has no `stereotypes:` key: the values of its
// `stereotype` field are the list (meta#106, DR-044 point 18). Load fills the
// key from them; a leftover `stereotypes:` key counts for nothing.
func TestStereotypesComeFromTheField(t *testing.T) {
	dir := t.TempDir()
	types := filepath.Join(dir, "types")
	_ = os.MkdirAll(types, 0o755)
	write := func(name, body string) {
		_ = os.WriteFile(filepath.Join(types, name), []byte(body), 0o644)
	}
	write("type.goal.md", "---\ntype: metamodel\nconstruct: type\nname: goal\nfields:\n"+
		"  - {name: stereotype, kind: enum, values: [vision, objective]}\n---\n")
	write("type.issue.md", "---\ntype: metamodel\nconstruct: type\nname: issue\nfields: []\n---\n")
	write("type.old.md", "---\ntype: metamodel\nconstruct: type\nname: old\nstereotypes: [a, b]\nfields: []\n---\n")
	got := map[string][]string{}
	for _, tp := range NewReader(dir, "", "").Load("en").Types {
		got[strVal(tp["name"])] = names(tp["stereotypes"])
	}
	want := map[string][]string{"goal": {"vision", "objective"}, "issue": nil, "old": nil}
	for name, w := range want {
		if len(got[name]) != len(w) || (len(w) > 0 && (got[name][0] != w[0] || got[name][len(w)-1] != w[len(w)-1])) {
			t.Fatalf("%s: stereotypes %v, want %v", name, got[name], w)
		}
	}
}
