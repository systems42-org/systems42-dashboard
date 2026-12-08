package metamodel

import (
	"os"
	"path/filepath"
	"testing"
)

// FR-075: a title shows in the project language when the page translates it,
// else in English; English ignores the translations.
func TestTranslated(t *testing.T) {
	page := map[string]any{"translations": map[string]any{"de": " Randbedingung ", "fr": ""}}
	cases := []struct{ language, want string }{
		{"en", "Constraint"}, {"de", "Randbedingung"}, {"fr", "Constraint"}, {"it", "Constraint"},
	}
	for _, c := range cases {
		if got := Translated(page, "Constraint", c.language); got != c.want {
			t.Errorf("%s: %q, want %q", c.language, got, c.want)
		}
	}
	if got := Translated(map[string]any{"translations": []any{"Ziel"}}, "Goal", "de"); got != "Goal" {
		t.Errorf("translations as a list: %q", got)
	}
}

// Type labels and section titles in German where translated, else English.
func TestLanguageAwareReaders(t *testing.T) {
	dir := t.TempDir()
	writeType(t, dir, "constraint", "folder: wiki/constraints\nprefix: CON\nlabel: Constraint\ntranslations: {de: Randbedingung}\n")
	writeType(t, dir, "goal", "folder: wiki/goals\nprefix: GOAL\nlabel: Goal\n")
	fw := filepath.Join(dir, "frameworks", "framework.commons.md")
	if err := os.MkdirAll(filepath.Dir(fw), 0o755); err != nil {
		t.Fatal(err)
	}
	text := "---\ntype: metamodel\nconstruct: framework\nname: commons\nsections:\n" +
		"  - {id: C3, title: \"Constraints\", translations: {de: \"Randbedingungen\"}, types: [constraint]}\n" +
		"  - {id: C4, title: \"Goals\", types: [goal]}\n---\n"
	if err := os.WriteFile(fw, []byte(text), 0o644); err != nil {
		t.Fatal(err)
	}
	r := NewReader(dir, "", "")

	titles := map[string]string{}
	for _, b := range r.BlocksIn("de") {
		titles[b.ID] = b.Title
	}
	if titles["C3"] != "Randbedingungen" || titles["C4"] != "Goals" {
		t.Fatalf("de sections: %v", titles)
	}
	for _, b := range r.Blocks() {
		if b.ID == "C3" && b.Title != "Constraints" {
			t.Fatalf("en section: %q", b.Title)
		}
	}
	if de := r.TypesIn("de"); de.Label("constraints") != "Randbedingung" || de.Label("goals") != "Goal" {
		t.Fatalf("de labels: %q %q", de.Label("constraints"), de.Label("goals"))
	}
	if en := r.Types(); en.Label("constraints") != "Constraint" {
		t.Fatalf("en label: %q", en.Label("constraints"))
	}
	mm := r.Load("de")
	for _, ty := range mm.Types {
		if StrVal(ty["name"]) == "constraint" && (StrVal(ty["label"]) != "Randbedingung" || StrVal(ty["block_title"]) != "Randbedingungen") {
			t.Fatalf("Load(de): %v / %v", ty["label"], ty["block_title"])
		}
	}
}
