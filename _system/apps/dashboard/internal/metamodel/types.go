package metamodel

import (
	"path/filepath"
	"slices"
	"strings"
	"sync/atomic"
)

// TypeDecl is what a type page declares about its place in the wiki: its
// name, the folder under wiki/ ("" for a type kept elsewhere, such as
// sources), its ID prefix and its label.
type TypeDecl struct {
	Name   string
	Folder string
	Prefix string
	Label  string
}

// defaultTypes lists the types the dashboard has views for, with the folder,
// ID prefix and label the Systems42 metamodel gives them. A value here is
// used only when the repository's metamodel does not declare it (CON-006): a
// wiki without a metamodel folder, or a type page without that key.
var defaultTypes = []TypeDecl{
	{"goal", "goals", "GOAL", "Goal"},
	{"context", "context", "CTX", "Context"},
	{"external-interface", "external-interfaces", "EIF", "External interface"},
	{"functional-requirement", "functional-requirements", "FR", "Functional requirement"},
	{"activity-model", "activity-models", "ACT", "Activity model"},
	{"diagram", "diagrams", "DIA", "Diagram"},
	{"quality-requirement", "quality-requirements", "QR", "Quality requirement"},
	{"constraint", "constraints", "CON", "Constraint"},
	{"domain-term", "domain-terms", "DT", "Domain term"},
	{"stakeholder", "stakeholders", "STK", "Stakeholder"},
	{"issue", "issues", "ISS", "Issue"},
	{"decision-record", "decisions", "DR", "Decision record"},
	{"solution-strategy", "solution-strategy", "SOL", "Solution strategy"},
	{"building-block", "building-blocks", "BB", "Building block"},
	{"crosscutting-concept", "crosscutting-concepts", "CC", "Crosscutting concept"},
	{"runtime-scenario", "runtime-scenarios", "RS", "Runtime scenario"},
	{"deployment-node", "deployment-nodes", "DN", "Deployment node"},
}

// Presentation: the heading of a type's group in the relations and trace
// panels, and the order of the groups. A type without a heading here shows
// its metamodel label.
var groupLabels = map[string]string{
	"domain-term": "Domain terms", "stakeholder": "Stakeholders", "context": "Context",
	"external-interface": "External interfaces", "goal": "Goals",
	"functional-requirement": "Functional requirements", "activity-model": "Activity models",
	"diagram": "Diagrams", "quality-requirement": "Quality requirements", "constraint": "Constraints",
	"resource": "Resources", "roadmap-entry": "Roadmap entries",
	"decision-record": "Decisions", "solution-strategy": "Solution strategies",
	"building-block": "Building blocks", "crosscutting-concept": "Crosscutting concepts",
	"runtime-scenario": "Runtime scenarios", "deployment-node": "Deployment nodes",
	"issue": "Issues",
}

var groupOrder = []string{
	"domain-term", "stakeholder", "context", "external-interface", "goal",
	"functional-requirement", "activity-model", "diagram", "quality-requirement",
	"constraint", "resource", "roadmap-entry", "decision-record", "solution-strategy",
	"building-block", "crosscutting-concept",
	"runtime-scenario", "deployment-node", "issue",
}

// legacyPrefixes are old prefixes a type keeps for pages migrated into it,
// with the heading of their group, as _LEGACY_PREFIXES in catalog.py. UC: a
// migrated use case keeps its ID as a functional requirement (meta DR-038). ACT: a
// migrated activity model keeps its ID as a diagram (meta#102). No type page
// declares these prefixes as its own.
var legacyPrefixes = []struct{ prefix, owner, label string }{
	{"UC", "functional-requirement", "Use cases"},
	{"ACT", "diagram", "Activity diagrams"},
}

// TypeDecls returns what each type page declares, with English labels.
func (r *Reader) TypeDecls() []TypeDecl { return r.TypeDeclsIn("en") }

// TypeDeclsIn returns what each type page declares, in file order, with the
// label in language. The type lookups are built from this (CON-006).
func (r *Reader) TypeDeclsIn(language string) []TypeDecl {
	var out []TypeDecl
	for _, t := range r.load("types", "type") {
		name := strings.TrimSpace(strVal(t["name"]))
		if name == "" {
			continue
		}
		folder := ""
		if raw := strVal(t["folder"]); raw != "" {
			p := filepath.FromSlash(raw)
			if parent := filepath.Base(filepath.Dir(p)); parent == "wiki" || parent == "." {
				folder = filepath.Base(p)
			}
		}
		out = append(out, TypeDecl{
			Name:   name,
			Folder: folder,
			Prefix: strings.TrimSpace(strVal(t["prefix"])),
			Label:  Translated(t, strings.TrimSpace(strVal(t["label"])), language),
		})
	}
	return out
}

// Types answers where a type's pages live and what they are called: the one
// lookup behind every specialized loader and projection, matching the type
// lookups of catalog.py.
type Types struct {
	decls    []TypeDecl
	byName   map[string]TypeDecl
	byFolder map[string]string
	byPrefix map[string]string
	order    []string
}

// BuildTypes makes the lookups from what the type pages declare, filled from
// the defaults where a page leaves a key out, plus the default types no page
// declares.
func BuildTypes(decls []TypeDecl) *Types {
	defaults := make(map[string]TypeDecl, len(defaultTypes))
	for _, d := range defaultTypes {
		defaults[d.Name] = d
	}
	t := &Types{
		decls:    slices.Clone(decls),
		byName:   map[string]TypeDecl{},
		byFolder: map[string]string{},
		byPrefix: map[string]string{},
	}
	var names []string
	add := func(d TypeDecl) {
		if _, ok := t.byName[d.Name]; ok {
			return
		}
		t.byName[d.Name] = d
		names = append(names, d.Name)
	}
	for _, d := range decls {
		base, known := defaults[d.Name]
		if d.Folder == "" {
			d.Folder = base.Folder
		}
		if d.Prefix == "" {
			d.Prefix = base.Prefix
		}
		if d.Label == "" {
			d.Label = base.Label
			if !known {
				d.Label = d.Name
			}
		}
		add(d)
	}
	for _, d := range defaultTypes {
		add(d)
	}
	// Declared types first, so a declared folder or prefix wins over a
	// default. The old prefix of a declared type comes next and wins over a
	// default type that is no longer declared: ACT belongs to `diagram` in a
	// wiki that declares `diagram` and no `activity-model`.
	declared := map[string]bool{}
	for _, d := range decls {
		declared[d.Name] = true
	}
	all := map[string]bool{}
	for _, name := range names {
		all[name] = true
	}
	for _, in := range []map[string]bool{declared, all} {
		for _, name := range names {
			if !in[name] {
				continue
			}
			d := t.byName[name]
			if _, ok := t.byFolder[d.Folder]; d.Folder != "" && !ok {
				t.byFolder[d.Folder] = name
			}
			if _, ok := t.byPrefix[d.Prefix]; d.Prefix != "" && !ok {
				t.byPrefix[d.Prefix] = name
			}
		}
		for _, l := range legacyPrefixes {
			if _, ok := t.byPrefix[l.prefix]; in[l.owner] && !ok {
				t.byPrefix[l.prefix] = l.owner
			}
		}
	}
	for _, name := range groupOrder {
		own := []string{t.byName[name].Prefix}
		for _, l := range legacyPrefixes {
			if l.owner == name {
				own = append(own, l.prefix)
			}
		}
		for _, p := range own {
			if owner, ok := t.byPrefix[p]; ok && owner == name && !slices.Contains(t.order, p) {
				t.order = append(t.order, p)
			}
		}
	}
	return t
}

// Folder returns the wiki folder that holds the pages of a type, "" for an
// unknown type.
func (t *Types) Folder(typeName string) string { return t.byName[typeName].Folder }

// TypeOf returns the type whose pages live in wiki/<folder>, or "".
func (t *Types) TypeOf(folder string) string { return t.byFolder[folder] }

// Is reports whether wiki/<folder> holds the pages of one of the named types.
func (t *Types) Is(folder string, typeNames ...string) bool {
	name, ok := t.byFolder[folder]
	return ok && slices.Contains(typeNames, name)
}

// Label returns the label of the type whose pages live in the folder, else
// the folder name: the "Type" of a page in lists, search and on its detail page.
func (t *Types) Label(folder string) string {
	if name, ok := t.byFolder[folder]; ok {
		return t.byName[name].Label
	}
	return folder
}

// FolderForPrefix returns the folder a page with this ID prefix belongs in, or "".
func (t *Types) FolderForPrefix(prefix string) string {
	return t.byName[t.byPrefix[prefix]].Folder
}

// GroupLabel returns the heading of the group that collects links to pages
// with this ID prefix. An unknown prefix is its own heading.
func (t *Types) GroupLabel(prefix string) string {
	name, ok := t.byPrefix[prefix]
	if !ok {
		return prefix
	}
	for _, l := range legacyPrefixes {
		if prefix == l.prefix && name == l.owner && t.byName[name].Prefix != prefix {
			return l.label
		}
	}
	if l := groupLabels[name]; l != "" {
		return l
	}
	return t.byName[name].Label
}

// TypeLabel returns the label of a type by name, or def when it has none
// (FR-075); matches catalog.type_label().
func (t *Types) TypeLabel(typeName, def string) string {
	if l := t.byName[typeName].Label; l != "" {
		return l
	}
	return def
}

// PrefixOrder returns the ID prefixes in the order their groups show.
func (t *Types) PrefixOrder() []string { return t.order }

// Types returns the lookups for the repository's type pages. It reads the
// pages through the reader's cache and builds new lookups only when a
// declaration changed.
func (r *Reader) Types() *Types { return r.TypesIn("en") }

// TypesIn is Types with the labels in language (FR-075).
func (r *Reader) TypesIn(language string) *Types {
	decls := r.TypeDeclsIn(language)
	r.mu.RLock()
	last := r.types
	r.mu.RUnlock()
	if last != nil && slices.Equal(last.decls, decls) {
		return last
	}
	t := BuildTypes(decls)
	r.mu.Lock()
	r.types = t
	r.mu.Unlock()
	return t
}

// current holds the lookups every package asks. One process serves one wiki,
// so the server sets them once per request (UseTypes), as catalog.refresh()
// does in the Python dashboard.
var current atomic.Pointer[Types]

func init() { current.Store(BuildTypes(nil)) }

// UseTypes makes t the lookups the package-level functions below answer from.
func UseTypes(t *Types) { current.Store(t) }

// CurrentTypes returns the lookups in use.
func CurrentTypes() *Types { return current.Load() }

// Folder is CurrentTypes().Folder.
func Folder(typeName string) string { return current.Load().Folder(typeName) }

// TypeOf is CurrentTypes().TypeOf.
func TypeOf(folder string) string { return current.Load().TypeOf(folder) }

// IsType is CurrentTypes().Is.
func IsType(folder string, typeNames ...string) bool {
	return current.Load().Is(folder, typeNames...)
}

// Label is CurrentTypes().Label.
func Label(folder string) string { return current.Load().Label(folder) }

// FolderForPrefix is CurrentTypes().FolderForPrefix.
func FolderForPrefix(prefix string) string { return current.Load().FolderForPrefix(prefix) }

// GroupLabel is CurrentTypes().GroupLabel.
func GroupLabel(prefix string) string { return current.Load().GroupLabel(prefix) }

// PrefixOrder is CurrentTypes().PrefixOrder.
func PrefixOrder() []string { return current.Load().PrefixOrder() }

// targetFields are the link fields whose target types the trace panels ask
// (rel-drivers, rel-realizes).
var targetFields = []string{"drivers", "realizes"}

var currentTargets atomic.Pointer[map[string][]string]

// UseRelationTargets reads the target types of the trace fields from r's
// relation pages, once per request like UseTypes.
func UseRelationTargets(r *Reader) {
	m := map[string][]string{}
	for _, f := range targetFields {
		m[f] = r.RelationTargets(f)
	}
	currentTargets.Store(&m)
}

// RelationTargets returns the types the link field may point at, as the
// relation pages in use declare them, else defaults (CON-006).
func RelationTargets(field string, defaults ...string) []string {
	if m := currentTargets.Load(); m != nil && len((*m)[field]) > 0 {
		return (*m)[field]
	}
	return defaults
}
