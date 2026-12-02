package web

import "testing"

// diagramBlock finds the one diagram block of a diagram page, as
// _DIAGRAM_BLOCK_RE in web/common.py: the opening fence names plantuml or
// mermaid, and only the same fence closes it.
func TestDiagramBlock(t *testing.T) {
	for body, want := range map[string]string{
		"Text.\n\n```plantuml\n@startuml\nA -> B\n@enduml\n```\n\nMore.": "```plantuml\n@startuml\nA -> B\n@enduml\n```",
		"~~~mermaid\ngraph TD\n```\n~~~\n":                               "~~~mermaid\ngraph TD\n```\n~~~",
		"````plantuml\n```\n````  \n":                                    "````plantuml\n```\n````  ",
		"```yaml\na: 1\n```\n":                                           "",
		"```plantuml\nnever closed\n":                                    "",
	} {
		if got := diagramBlock(body); got != want {
			t.Errorf("diagramBlock(%q) = %q, want %q", body, got, want)
		}
	}
}
