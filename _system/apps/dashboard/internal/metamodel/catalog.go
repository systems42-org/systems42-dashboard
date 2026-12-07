package metamodel

import (
	"slices"
	"sort"
	"strings"
)

// Area describes one of the three top-level Systems42 areas.
type Area struct {
	Key      string
	Label    string
	Subtitle string
	Href     string
	Colors   []string
}

// ToMap converts Area to the dict shape expected by base.html and index.html.
func (a Area) ToMap() map[string]any {
	cols := make([]string, len(a.Colors))
	copy(cols, a.Colors)
	return map[string]any{
		"key":      a.Key,
		"label":    a.Label,
		"subtitle": a.Subtitle,
		"href":     a.Href,
		"colors":   cols,
	}
}

// Areas defines the display order of the three cabinets, matching catalog.py.
var Areas = []Area{
	{Key: "requirements", Label: "Requirements", Subtitle: "goals, needs, constraints", Href: "/req42", Colors: []string{"req"}},
	{Key: "architecture", Label: "Architecture", Subtitle: "structure, interfaces, views", Href: "/arc42", Colors: []string{"arc"}},
	{Key: "commons", Label: "Commons", Subtitle: "shared by both areas", Href: "/commons", Colors: []string{"fuse"}},
}

// AreaByKey indexes Areas by Key.
var AreaByKey = func() map[string]Area {
	m := make(map[string]Area, len(Areas))
	for _, a := range Areas {
		m[a.Key] = a
	}
	return m
}()

var areaOrder = map[string]int{
	"requirements": 0,
	"architecture": 1,
	"commons":      2,
}

type knownMeta struct {
	href string
	slug string
	note string
}

const outNote = "deliberately not captured in this wiki."

// knownSections is keyed by what a section holds (SectionRole), not by its
// ID, so a framework that renumbers its blocks keeps every view (#235).
// Every section takes its area's colour (see catalog.py).
var knownSections = map[string]knownMeta{
	"goal":                   {href: "/goals"},
	"functional-requirement": {href: "/req42/functional-requirements", slug: "functional-requirements"},
	"activity-model":         {href: "/req42/models", slug: "models"},
	"diagram":                {href: "/req42/models", slug: "models"},
	"req42-09":               {note: "Project resources — " + outNote},
	"req42-10":               {note: "Organisation / team setup — " + outNote},
	"req42-11":               {note: "Release planning — " + outNote},
	"solution-strategy":      {href: "/arc42/strategy", slug: "strategy"},
	"building-block":         {href: "/arc42/building-blocks", slug: "building-blocks"},
	"deployment-node":        {href: "/arc42/deployment", slug: "deployment"},
	"runtime-scenario":       {href: "/arc42/runtime", slug: "runtime"},
	"crosscutting-concept":   {href: "/arc42/concepts", slug: "concepts"},
	"quality-requirement":    {href: "/req42/quality", slug: "quality"},
	"constraint":             {href: "/req42/constraints", slug: "constraints"},
	"context":                {href: "/req42/scope", slug: "scope"},
	"stakeholder":            {href: "/stakeholders"},
	"domain-term":            {href: "/domain-terms"},
	"issue":                  {href: "/issues"},
	"decision-record":        {href: "/decisions"},
}

// SectionRole is what a block holds, independent of its ID, matching
// catalog.py's section_role(): the first type it lists that the dashboard
// has a view for; for a block without types, its framework and `number`
// ("req42-11" for the roadmap); else its first type, else its ID. A block
// without types falls back on the types of its folders.
func SectionRole(b Block) string {
	types := b.Types
	if len(types) == 0 {
		for _, f := range b.Folders {
			if t := TypeOf(f); t != "" {
				types = append(types, t)
			}
		}
	}
	b.Types = types
	for _, t := range b.Types {
		if _, ok := knownSections[t]; ok {
			return t
		}
	}
	if len(b.Types) == 0 && b.Number != "" && b.Framework != "" {
		return b.Framework + "-" + b.Number
	}
	if len(b.Types) > 0 {
		return b.Types[0]
	}
	return b.ID
}

var extraPathPrefixes = map[string]string{
	"/functional-requirements/": "requirements",
	"/entity-diagram":           "requirements",
	"/graph/domain-terms":       "commons",
}

// extraSectionPrefixes maps a route to the role of the section it belongs to.
var extraSectionPrefixes = map[string]string{
	"/functional-requirements/":   "functional-requirement",
	"/graph/domain-terms":         "domain-term",
	"/req42/story-map-by-release": "roadmap-entry",
	"/req42/backlog-ranking":      "roadmap-entry",
}

// extraProjectionPrefixes maps a route to a projection; it belongs to the
// section that lists that projection (catalog.py, meta#102).
var extraProjectionPrefixes = map[string]string{
	"/entity-diagram": "entity-diagram",
}

// Section combines a metamodel framework section with dashboard presentation
// metadata (route, slug, colours, note).
type Section struct {
	ID          string
	Role        string
	Area        string
	Title       string
	Folders     []string
	Href        string
	Slug        string
	Scope       string
	Colors      []string
	Note        string
	Framework   string
	Projections []string
}

// HasProjection reports whether the section's block lists the projection.
func (s Section) HasProjection(name string) bool { return slices.Contains(s.Projections, name) }

// ToMap converts Section to the dict shape expected by templates (req42_block.html, issues.html).
func (s Section) ToMap() map[string]any {
	folders := make([]string, len(s.Folders))
	copy(folders, s.Folders)
	colors := make([]string, len(s.Colors))
	copy(colors, s.Colors)
	var hrefVal any
	if s.Href != "" {
		hrefVal = s.Href
	}
	var slugVal any
	if s.Slug != "" {
		slugVal = s.Slug
	}
	return map[string]any{
		"id":          s.ID,
		"role":        s.Role,
		"area":        s.Area,
		"title":       s.Title,
		"folders":     folders,
		"href":        hrefVal,
		"slug":        slugVal,
		"scope":       s.Scope,
		"colors":      colors,
		"note":        s.Note,
		"framework":   s.Framework,
		"projections": append([]string{}, s.Projections...),
	}
}

// Catalog holds the sections built from metamodel.Blocks() and lookup maps.
type Catalog struct {
	Sections        []Section
	ByID            map[string]Section
	ByRole          map[string]Section
	BySlug          map[string]Section
	ByFolder        map[string]Section
	sectionsByHrefD []Section // sections with non-empty Href sorted longest Href first
}

func sectionHrefForScope(sid, role, scope string) string {
	if scope != "in" {
		return ""
	}
	if k, ok := knownSections[role]; ok && k.href != "" {
		return k.href
	}
	return "/section/" + sid
}

// BuildCatalog constructs a Catalog from blocks, matching catalog.py's build().
func BuildCatalog(blocks []Block) *Catalog {
	var sections []Section
	seen := map[string]bool{}
	for _, b := range blocks {
		area, ok := AreaByKey[b.Area]
		if !ok || seen[b.ID] {
			continue
		}
		seen[b.ID] = true
		role := SectionRole(b)
		known := knownSections[role]
		scope := "out"
		if b.Scope == "in" {
			scope = "in"
		}
		colorsCopy := make([]string, len(area.Colors))
		copy(colorsCopy, area.Colors)
		foldersCopy := make([]string, len(b.Folders))
		copy(foldersCopy, b.Folders)
		note := known.note
		if note == "" {
			note = b.Note
		}
		sections = append(sections, Section{
			ID:          b.ID,
			Role:        role,
			Area:        b.Area,
			Title:       BlockTitle(b.Title, b.ID),
			Folders:     foldersCopy,
			Href:        sectionHrefForScope(b.ID, role, scope),
			Slug:        known.slug,
			Scope:       scope,
			Colors:      colorsCopy,
			Note:        note,
			Framework:   b.Framework,
			Projections: append([]string{}, b.Projections...),
		})
	}
	sort.SliceStable(sections, func(i, j int) bool {
		return areaOrder[sections[i].Area] < areaOrder[sections[j].Area]
	})

	cat := &Catalog{
		Sections: sections,
		ByID:     make(map[string]Section, len(sections)),
		ByRole:   make(map[string]Section, len(sections)),
		BySlug:   make(map[string]Section, len(sections)),
		ByFolder: make(map[string]Section),
	}
	for _, s := range sections {
		cat.ByID[s.ID] = s
		if _, exists := cat.ByRole[s.Role]; !exists {
			cat.ByRole[s.Role] = s
		}
		if s.Slug != "" {
			cat.BySlug[s.Slug] = s
		}
		for _, f := range s.Folders {
			if _, exists := cat.ByFolder[f]; !exists {
				cat.ByFolder[f] = s
			}
		}
		if s.Href != "" {
			cat.sectionsByHrefD = append(cat.sectionsByHrefD, s)
		}
	}
	sort.SliceStable(cat.sectionsByHrefD, func(i, j int) bool {
		return len(cat.sectionsByHrefD[i].Href) > len(cat.sectionsByHrefD[j].Href)
	})
	return cat
}

// SectionHref returns the section's own URL, or its anchor on the area page.
func SectionHref(s Section) string {
	if s.Href != "" {
		return s.Href
	}
	if a, ok := AreaByKey[s.Area]; ok {
		return a.Href + "#tile-" + strings.ToLower(s.ID)
	}
	return ""
}

// SectionsOf returns the area's sections in diagram order.
func (c *Catalog) SectionsOf(areaKey string) []Section {
	var out []Section
	for _, s := range c.Sections {
		if s.Area == areaKey {
			out = append(out, s)
		}
	}
	return out
}

// SectionForPath resolves which section a request path belongs to.
func (c *Catalog) SectionForPath(path string) (Section, bool) {
	if strings.HasPrefix(path, "/page/") {
		parts := strings.SplitN(path, "/", 4)
		if len(parts) > 2 {
			s, ok := c.ByFolder[parts[2]]
			return s, ok
		}
		return Section{}, false
	}
	for prefix, role := range extraSectionPrefixes {
		if strings.HasPrefix(path, prefix) {
			s, ok := c.ByRole[role]
			return s, ok
		}
	}
	for prefix, projection := range extraProjectionPrefixes {
		if strings.HasPrefix(path, prefix) {
			return c.SectionWithProjection(projection)
		}
	}
	for _, s := range c.sectionsByHrefD {
		if path == s.Href || strings.HasPrefix(path, s.Href+"/") || strings.HasPrefix(path, s.Href+"?") {
			return s, true
		}
	}
	return Section{}, false
}

// SectionWithProjection returns the first section whose block lists the
// projection (section_with_projection in catalog.py).
func (c *Catalog) SectionWithProjection(name string) (Section, bool) {
	for _, s := range c.Sections {
		if s.HasProjection(name) {
			return s, true
		}
	}
	return Section{}, false
}

// AreaForPath resolves which area a request path belongs to (false for home,
// help, search, join, who, etc.).
func (c *Catalog) AreaForPath(path string) (Area, bool) {
	for _, a := range Areas {
		if path == a.Href {
			return a, true
		}
	}
	if strings.HasPrefix(path, "/page/") {
		parts := strings.SplitN(path, "/", 4)
		if len(parts) > 2 {
			if s, ok := c.ByFolder[parts[2]]; ok {
				a, ok := AreaByKey[s.Area]
				return a, ok
			}
		}
		return Area{}, false
	}
	for prefix, key := range extraPathPrefixes {
		if strings.HasPrefix(path, prefix) {
			a, ok := AreaByKey[key]
			return a, ok
		}
	}
	for _, s := range c.sectionsByHrefD {
		if path == s.Href || strings.HasPrefix(path, s.Href+"/") || strings.HasPrefix(path, s.Href+"?") {
			a, ok := AreaByKey[s.Area]
			return a, ok
		}
	}
	return Area{}, false
}
