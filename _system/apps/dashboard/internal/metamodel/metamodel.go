package metamodel

import (
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"sort"
	"strconv"
	"strings"
	"sync"

	"gopkg.in/yaml.v3"
)

// SupportedVersions lists the exact metamodel versions this release supports
// (FR-043). Matches metamodel.py.
var SupportedVersions = []string{"0.1", "0.2", "0.3", "0.4"}

// VersionFiles are checked in order under the metamodel directory. The first
// file that exists supplies the declared version.
var VersionFiles = []string{"metamodel-version.md", "meta-metamodel.md"}

var (
	fmRE        = regexp.MustCompile(`(?s)^---\s*\n(.*?)\n---\s*\n?(.*)$`)
	h1RE        = regexp.MustCompile(`(?m)^#\s+.*$`)
	urlRE       = regexp.MustCompile(`https?://[^\s<>()\]]+`)
	slugRE      = regexp.MustCompile(`[^a-z0-9]+`)
	blankLineRE = regexp.MustCompile(`\n\s*\n`)
	levelsRE    = regexp.MustCompile(`(?m)^<!--\s*levels:\s*(.*?)\s*-->[ \t]*$`)
	blockNameRE = regexp.MustCompile(`(?m)^(?:##\s+(.+?)|\*\*(.+?)\*\*.*)$`)
)

var frameworkOrder = map[string]int{
	"req42":   0,
	"commons": 1,
	"arc42":   2,
}

// Data holds everything read from _system/metamodel/ and custom/notations/
// for /metamodel, matching metamodel.py's load().
type Data struct {
	Meta        map[string]any
	Frameworks  []map[string]any
	Blocks      []map[string]any
	Types       []map[string]any
	Notations   []map[string]any
	Relations   []map[string]any
	Projections []map[string]any
	Rules       []map[string]any
	Present     bool
}

// Anchor is a methodological standard in _system/anchors/ (FR-035).
type Anchor struct {
	Name       string
	Slug       string
	ID         string
	Aliases    []string
	AppliesTo  []string
	Definition string
	Reference  string
	File       string
}

// VersionStatus describes how the wiki's metamodel version matches this release.
type VersionStatus struct {
	Version   string
	File      string
	Supported []string
	State     string // "supported", "unsupported", or "missing"
}

// ToMap converts VersionStatus to the dict shape expected by base.html and metamodel.html.
func (v VersionStatus) ToMap() map[string]any {
	sup := make([]string, len(v.Supported))
	copy(sup, v.Supported)
	return map[string]any{
		"version":   v.Version,
		"file":      v.File,
		"supported": sup,
		"state":     v.State,
	}
}

// Block is one framework block declared under _system/metamodel/frameworks/.
type Block struct {
	ID          string
	Title       string
	Framework   string
	Area        string
	Scope       string
	Note        string
	Folders     []string
	Types       []string // the type names the block lists, in file order
	Number      string   // the block's `number` in its framework ("09"), "" if none
	Projections []string // the projections the block lists (`entity-diagram`), in file order
}

// names reads a block key that lists names (`types`, `projections`): one
// name alone counts as a list of one, as _names() in catalog.py.
func names(v any) []string {
	var out []string
	switch tv := v.(type) {
	case string:
		if tv != "" {
			out = []string{tv}
		}
	case []any:
		for _, tn := range tv {
			if s := strVal(tn); s != "" {
				out = append(out, s)
			}
		}
	}
	return out
}

// RelationTargets returns the types a link field may point at: the `to` of
// every edge of the relation pages that declare `field:`, in edge order; nil
// when no relation page declares the field (metamodel.relation_targets).
func (r *Reader) RelationTargets(field string) []string {
	var out []string
	for _, rel := range r.load("relations", "relation") {
		if strVal(rel["field"]) != field {
			continue
		}
		edges, _ := rel["edges"].([]any)
		for _, e := range edges {
			em, ok := e.(map[string]any)
			if !ok {
				continue
			}
			if to := strings.TrimSpace(strVal(em["to"])); to != "" && !slices.Contains(out, to) {
				out = append(out, to)
			}
		}
	}
	return out
}

// SortOrder is one named list ordering declared on a metamodel type page.
type SortOrder struct {
	Label string
	Keys  []string
}

type cacheKey struct {
	path string
	kind string // "page" or "version"
}

type stamp struct {
	mtimeNs int64
	size    int64
}

type entry struct {
	stamp stamp
	data  map[string]any
}

type anchorEntry struct {
	stamp  stamp
	anchor *Anchor
}

// Reader parses _system/metamodel/ and _system/anchors/ pages and caches them
// by (mtime_ns, size).
type Reader struct {
	Dir          string
	NotationsDir string
	// LegacyNotationsDir is read instead of NotationsDir while that is absent
	// and this exists: _system/notations/ of a project from before meta#96.
	LegacyNotationsDir string
	AnchorsDir         string

	mu          sync.RWMutex
	cache       map[cacheKey]entry
	anchorCache map[string]anchorEntry
	types       *Types
}

// NewReader creates a metamodel Reader for the given directories.
func NewReader(dir, notationsDir, anchorsDir string) *Reader {
	return &Reader{
		Dir:          dir,
		NotationsDir: notationsDir,
		AnchorsDir:   anchorsDir,
		cache:        map[cacheKey]entry{},
		anchorCache:  map[string]anchorEntry{},
	}
}

// ClearCaches drops every cached metamodel and anchor parse.
func (r *Reader) ClearCaches() {
	r.mu.Lock()
	r.cache = map[cacheKey]entry{}
	r.anchorCache = map[string]anchorEntry{}
	r.mu.Unlock()
}

func (r *Reader) forgetMissing(folder string, present []string) {
	keep := make(map[string]struct{}, len(present))
	for _, p := range present {
		keep[p] = struct{}{}
	}
	r.mu.Lock()
	for k := range r.cache {
		if filepath.Dir(k.path) == folder {
			if _, ok := keep[k.path]; !ok {
				delete(r.cache, k)
			}
		}
	}
	r.mu.Unlock()
}

func (r *Reader) readCached(path, kind string, parse func(string) map[string]any) map[string]any {
	key := cacheKey{path: path, kind: kind}
	st, err := os.Stat(path)
	if err != nil {
		r.mu.Lock()
		delete(r.cache, key)
		r.mu.Unlock()
		return nil
	}
	cur := stamp{mtimeNs: st.ModTime().UnixNano(), size: st.Size()}
	r.mu.RLock()
	hit, ok := r.cache[key]
	r.mu.RUnlock()
	if !ok || hit.stamp != cur {
		hit = entry{stamp: cur, data: parse(path)}
		r.mu.Lock()
		r.cache[key] = hit
		r.mu.Unlock()
	}
	if hit.data == nil {
		return nil
	}
	cp := make(map[string]any, len(hit.data))
	for k, v := range hit.data {
		cp[k] = v
	}
	return cp
}

func parseMetamodelPage(path string) map[string]any {
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil
	}
	text := strings.ReplaceAll(string(raw), "\r\n", "\n")
	m := fmRE.FindStringSubmatch(text)
	if m == nil {
		return nil
	}
	var parsed any
	if err := yaml.Unmarshal([]byte(m[1]), &parsed); err != nil {
		return nil
	}
	meta, ok := parsed.(map[string]any)
	if !ok || strVal(meta["type"]) != "metamodel" {
		return nil
	}
	body := strings.TrimSpace(m[2])
	meta["_body"] = body
	meta["_summary"] = SummaryOf(body)
	meta["_file"] = filepath.Base(path)
	return meta
}

// SummaryOf returns the first paragraph of a metamodel page body with the
// leading H1 heading dropped, collapsed to one line.
func SummaryOf(body string) string {
	text := body
	if loc := h1RE.FindStringIndex(text); loc != nil {
		text = text[:loc[0]] + text[loc[1]:]
	}
	text = strings.TrimSpace(text)
	if text == "" {
		return ""
	}
	parts := blankLineRE.Split(text, 2)
	head := parts[0]
	trimmed := strings.TrimLeft(head, " \t\r\n")
	if strings.HasPrefix(trimmed, "-") || strings.HasPrefix(trimmed, "*") ||
		strings.HasPrefix(trimmed, "|") || strings.HasPrefix(trimmed, "#") {
		return ""
	}
	var lines []string
	for _, l := range strings.Split(head, "\n") {
		lines = append(lines, strings.TrimSpace(l))
	}
	return strings.Join(lines, " ")
}

// parseVersion reads `version:` as raw text via yaml.Node so `0.10` stays
// `"0.10"`, matching PyYAML's BaseLoader in metamodel.py.
func parseVersion(path string) map[string]any {
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil
	}
	text := strings.ReplaceAll(string(raw), "\r\n", "\n")
	m := fmRE.FindStringSubmatch(text)
	if m == nil {
		return map[string]any{"version": ""}
	}
	var doc yaml.Node
	if err := yaml.Unmarshal([]byte(m[1]), &doc); err != nil {
		return map[string]any{"version": ""}
	}
	if doc.Kind != yaml.DocumentNode || len(doc.Content) == 0 {
		return map[string]any{"version": ""}
	}
	root := doc.Content[0]
	if root.Kind != yaml.MappingNode {
		return map[string]any{"version": ""}
	}
	for i := 0; i+1 < len(root.Content); i += 2 {
		k, v := root.Content[i], root.Content[i+1]
		if k.Kind == yaml.ScalarNode && k.Value == "version" {
			if v.Kind == yaml.ScalarNode && v.Tag != "!!null" {
				return map[string]any{"version": strings.TrimSpace(v.Value)}
			}
			return map[string]any{"version": ""}
		}
	}
	return map[string]any{"version": ""}
}

// VersionCheck compares the repository's metamodel version against SupportedVersions.
func (r *Reader) VersionCheck() VersionStatus {
	var version, file string
	for _, name := range VersionFiles {
		p := filepath.Join(r.Dir, name)
		st, err := os.Stat(p)
		if err == nil && st.Mode().IsRegular() {
			file = name
			if d := r.readCached(p, "version", parseVersion); d != nil {
				version = strVal(d["version"])
			}
			break
		}
	}
	state := "missing"
	if version != "" {
		state = "unsupported"
		for _, sup := range SupportedVersions {
			if version == sup {
				state = "supported"
				break
			}
		}
	}
	sup := make([]string, len(SupportedVersions))
	copy(sup, SupportedVersions)
	return VersionStatus{
		Version:   version,
		File:      file,
		Supported: sup,
		State:     state,
	}
}

func (r *Reader) load(folder, construct string) []map[string]any {
	d := filepath.Join(r.Dir, folder)
	entries, err := os.ReadDir(d)
	var paths []string
	if err == nil {
		for _, e := range entries {
			if strings.HasSuffix(e.Name(), ".md") {
				paths = append(paths, filepath.Join(d, e.Name()))
			}
		}
		sort.Strings(paths)
	}
	r.forgetMissing(d, paths)
	var out []map[string]any
	for _, p := range paths {
		fm := r.readCached(p, "page", parseMetamodelPage)
		if fm != nil && strVal(fm["construct"]) == construct {
			out = append(out, fm)
		}
	}
	return out
}

// declaredBlocks returns the blocks a framework page declares, each as a copy
// with "id" as trimmed text. An entry that is no mapping or has no ID declares
// no block.
func declaredBlocks(fw map[string]any) []map[string]any {
	rawBlocks, _ := fw["blocks"].([]any)
	out := make([]map[string]any, 0, len(rawBlocks))
	for _, item := range rawBlocks {
		bm, ok := item.(map[string]any)
		if !ok {
			continue
		}
		id := strings.TrimSpace(strVal(bm["id"]))
		if id == "" {
			continue
		}
		cp := make(map[string]any, len(bm)+3)
		for k, v := range bm {
			cp[k] = v
		}
		cp["id"] = id
		out = append(out, cp)
	}
	return out
}

// BlockTitle is the name a block shows under: its title, else its ID. The
// section navigation and /metamodel both use it.
func BlockTitle(title, id string) string {
	if title == "" {
		return id
	}
	return title
}

// Blocks returns every framework block in framework-filename then block order,
// resolving each listed type name to its wiki subfolder via types/*.md.
func (r *Reader) Blocks() []Block {
	folderOf := map[string]string{}
	for _, t := range r.load("types", "type") {
		name := strVal(t["name"])
		folder := strVal(t["folder"])
		if name != "" && folder != "" {
			folderOf[name] = filepath.Base(filepath.FromSlash(folder))
		}
	}

	var out []Block
	for _, fw := range r.load("frameworks", "framework") {
		fwName := strVal(fw["name"])
		fwArea := strVal(fw["area"])
		for _, bm := range declaredBlocks(fw) {
			id := strVal(bm["id"])
			typeNames := names(bm["types"])
			folders := make([]string, 0, len(typeNames))
			for _, tn := range typeNames {
				if f, ok := folderOf[tn]; ok {
					folders = append(folders, f)
				}
			}
			scope := strVal(bm["scope"])
			if scope == "" {
				scope = "in"
			}
			number := strVal(bm["number"])
			if number != "" && strings.Trim(number, "0123456789") == "" && len(number) < 2 {
				number = "0" + number
			}
			out = append(out, Block{
				ID:          id,
				Title:       BlockTitle(strVal(bm["title"]), id),
				Framework:   fwName,
				Area:        fwArea,
				Scope:       scope,
				Note:        strVal(bm["note"]),
				Folders:     folders,
				Types:       typeNames,
				Number:      number,
				Projections: names(bm["projections"]),
			})
		}
	}
	return out
}

// SortOrders returns the declared sort orders for a metamodel type name.
func (r *Reader) SortOrders(typeName string) []SortOrder {
	for _, t := range r.load("types", "type") {
		if strVal(t["name"]) != typeName {
			continue
		}
		rawOrders, _ := t["sort_orders"].([]any)
		var out []SortOrder
		for _, item := range rawOrders {
			m, ok := item.(map[string]any)
			if !ok {
				continue
			}
			label := strVal(m["label"])
			rawKeys, _ := m["keys"].([]any)
			if label == "" || len(rawKeys) == 0 {
				continue
			}
			keys := make([]string, 0, len(rawKeys))
			for _, k := range rawKeys {
				keys = append(keys, strVal(k))
			}
			out = append(out, SortOrder{Label: label, Keys: keys})
		}
		return out
	}
	return nil
}

func (r *Reader) typePage(typeName string) map[string]any {
	for _, t := range r.load("types", "type") {
		if strVal(t["name"]) == typeName {
			return t
		}
	}
	return nil
}

// FieldValues returns the closed enum list a type's field allows, or nil.
func (r *Reader) FieldValues(typeName, field string) []string {
	tp := r.typePage(typeName)
	if tp == nil {
		return nil
	}
	fields, _ := tp["fields"].([]any)
	for _, item := range fields {
		fm, ok := item.(map[string]any)
		if !ok || strVal(fm["name"]) != field {
			continue
		}
		rawVals, _ := fm["values"].([]any)
		out := make([]string, 0, len(rawVals))
		for _, v := range rawVals {
			out = append(out, strVal(v))
		}
		return out
	}
	return nil
}

// stereotypeValues returns the values of a type page's `stereotype` field as
// a []any, the shape the `stereotypes:` key had before metamodel 0.3.
func stereotypeValues(t map[string]any) []any {
	fields, _ := t["fields"].([]any)
	for _, item := range fields {
		if fm, ok := item.(map[string]any); ok && strVal(fm["name"]) == "stereotype" {
			vals, _ := fm["values"].([]any)
			return append([]any{}, vals...)
		}
	}
	return []any{}
}

// Lifecycle returns the status values a type's lifecycle allows, or nil.
func (r *Reader) Lifecycle(typeName string) []string {
	meta := r.readCached(filepath.Join(r.Dir, "meta-metamodel.md"), "page", parseMetamodelPage)
	tp := r.typePage(typeName)
	if meta == nil || tp == nil {
		return nil
	}
	lcName := strVal(tp["lifecycle"])
	lifecycles, _ := meta["lifecycles"].(map[string]any)
	rawVals, _ := lifecycles[lcName].([]any)
	out := make([]string, 0, len(rawVals))
	for _, v := range rawVals {
		out = append(out, strVal(v))
	}
	return out
}

// TypeForFolder returns the metamodel type name whose pages live in
// wiki/<folder>, or "" when none matches.
func (r *Reader) TypeForFolder(folder string) string {
	for _, t := range r.load("types", "type") {
		f := strVal(t["folder"])
		if f != "" && filepath.Base(filepath.FromSlash(f)) == folder {
			return strVal(t["name"])
		}
	}
	return ""
}

// NotationSections extracts the `<!-- levels: ... -->`-marked template blocks
// from a notation page body, in order.
func NotationSections(body string) []map[string]any {
	marks := levelsRE.FindAllStringSubmatchIndex(body, -1)
	out := make([]map[string]any, 0, len(marks))
	for i, m := range marks {
		end := len(body)
		if i+1 < len(marks) {
			end = marks[i+1][0]
		}
		chunk := body[m[1]:end]
		heading := ""
		if nm := blockNameRE.FindStringSubmatch(chunk); nm != nil {
			h := nm[1]
			if h == "" {
				h = nm[2]
			}
			heading = strings.TrimRight(strings.TrimSpace(h), ".")
		}
		rawLevels := body[m[2]:m[3]]
		levels := []string{}
		for _, s := range strings.Split(rawLevels, ",") {
			if t := strings.TrimSpace(s); t != "" {
				levels = append(levels, t)
			}
		}
		out = append(out, map[string]any{
			"heading": heading,
			"levels":  levels,
		})
	}
	return out
}

// ownNotationsDir is NotationsDir, or LegacyNotationsDir while only that one
// exists. Checked on every read, so a sync while the dashboard runs is picked up.
func (r *Reader) ownNotationsDir() string {
	if r.LegacyNotationsDir != "" && !isDir(r.NotationsDir) && isDir(r.LegacyNotationsDir) {
		return r.LegacyNotationsDir
	}
	return r.NotationsDir
}

func isDir(path string) bool {
	info, err := os.Stat(path)
	return err == nil && info.IsDir()
}

// Notations returns shipped notations under _system/metamodel/notations/ plus
// project-specific notations under custom/notations/, sorted by name.
func (r *Reader) Notations() []map[string]any {
	raw := r.load("notations", "notation")
	if dir := r.ownNotationsDir(); dir != "" {
		entries, err := os.ReadDir(dir)
		var paths []string
		if err == nil {
			for _, e := range entries {
				if strings.HasSuffix(e.Name(), ".md") {
					paths = append(paths, filepath.Join(dir, e.Name()))
				}
			}
			sort.Strings(paths)
		}
		r.forgetMissing(dir, paths)
		for _, p := range paths {
			n := r.readCached(p, "page", parseMetamodelPage)
			if n != nil && strVal(n["construct"]) == "notation" {
				raw = append(raw, n)
			}
		}
	}
	out := make([]map[string]any, 0, len(raw))
	for _, n := range raw {
		name := strings.TrimSpace(strVal(n["name"]))
		if name == "" {
			continue
		}
		n["name"] = name
		n["_sections"] = NotationSections(strVal(n["_body"]))
		levels := []string{}
		if rawLevels, ok := n["levels"].([]any); ok {
			for _, v := range rawLevels {
				levels = append(levels, strVal(v))
			}
		}
		n["levels"] = levels
		out = append(out, n)
	}
	sort.SliceStable(out, func(i, j int) bool {
		return strings.ToLower(strVal(out[i]["name"])) < strings.ToLower(strVal(out[j]["name"]))
	})
	return out
}

// Load parses the entire metamodel directory for /metamodel, matching metamodel.py's load().
func (r *Reader) Load() *Data {
	meta := r.readCached(filepath.Join(r.Dir, "meta-metamodel.md"), "page", parseMetamodelPage)
	if meta == nil {
		meta = map[string]any{}
	}
	frameworks := r.load("frameworks", "framework")
	fwRank := func(fw map[string]any) int {
		if idx, ok := frameworkOrder[strVal(fw["name"])]; ok {
			return idx
		}
		return 99
	}
	sort.SliceStable(frameworks, func(i, j int) bool {
		return fwRank(frameworks[i]) < fwRank(frameworks[j])
	})

	blocks := make([]map[string]any, 0)
	blockPos := map[string]int{}
	blockByID := map[string]map[string]any{}
	for _, fw := range frameworks {
		for _, cp := range declaredBlocks(fw) {
			bid := strVal(cp["id"])
			cp["title"] = BlockTitle(strVal(cp["title"]), bid)
			cp["framework"] = fw["name"]
			cp["area"] = fw["area"]
			blockPos[bid] = len(blocks)
			blockByID[bid] = cp
			blocks = append(blocks, cp)
		}
	}

	types := r.load("types", "type")
	for _, t := range types {
		bid := strings.TrimSpace(strVal(t["block"]))
		if bid != "" {
			t["block"] = bid // as text, like the block's ID
		}
		if b, ok := blockByID[bid]; ok {
			t["block_title"] = strVal(b["title"])
			t["block_area"] = b["area"]
		} else {
			t["block_title"] = ""
			t["block_area"] = nil
		}
		if len(names(t["stereotypes"])) == 0 { // since 0.3 the stereotype field's values are the only list (meta#106)
			t["stereotypes"] = stereotypeValues(t)
		}
	}
	sort.SliceStable(types, func(i, j int) bool {
		pi, ok := blockPos[strVal(types[i]["block"])]
		if !ok {
			pi = len(blocks)
		}
		pj, ok := blockPos[strVal(types[j]["block"])]
		if !ok {
			pj = len(blocks)
		}
		if pi != pj {
			return pi < pj
		}
		return strVal(types[i]["name"]) < strVal(types[j]["name"])
	})

	return &Data{
		Meta:        meta,
		Frameworks:  frameworks,
		Blocks:      blocks,
		Types:       types,
		Notations:   r.Notations(),
		Relations:   r.load("relations", "relation"),
		Projections: r.load("projections", "projection"),
		Rules:       r.load("rules", "rule"),
		Present:     len(types) > 0,
	}
}

// Anchors maps every metamodel construct name and alias to its in-page anchor
// ID on /metamodel, matching metamodel.py's anchors().
func Anchors(mm *Data) map[string]string {
	out := map[string]string{}
	add := func(items []map[string]any, prefix string) {
		for _, p := range items {
			name := strVal(p["name"])
			if name == "" {
				continue
			}
			anchor := prefix + name
			out[name] = anchor
			if aliases, ok := p["aliases"].([]any); ok {
				for _, a := range aliases {
					if s := strVal(a); s != "" {
						out[s] = anchor
					}
				}
			}
		}
	}
	// Types last so a bare [[goal]] resolves to the type, not the relation.
	add(mm.Relations, "rel-")
	add(mm.Frameworks, "fw-")
	add(mm.Projections, "proj-")
	add(mm.Rules, "rule-")
	add(mm.Notations, "notation-")
	add(mm.Types, "type-")
	return out
}

// StrVal converts a YAML scalar value to string (matching PyYAML's str()).
func StrVal(v any) string {
	return strVal(v)
}

func anchorDefinition(body string) string {
	for _, para := range blankLineRE.Split(body, -1) {
		head := strings.TrimLeft(para, " \t\r\n")
		if head == "" {
			continue
		}
		if strings.HasPrefix(head, ">") || strings.HasPrefix(head, "-") ||
			strings.HasPrefix(head, "*") || strings.HasPrefix(head, "|") ||
			strings.HasPrefix(head, "#") || strings.HasPrefix(head, "<!--") {
			continue
		}
		var lines []string
		for _, l := range strings.Split(strings.TrimSpace(para), "\n") {
			lines = append(lines, strings.TrimSpace(l))
		}
		return strings.Join(lines, " ")
	}
	return ""
}

func parseAnchor(path string) *Anchor {
	raw, err := os.ReadFile(path)
	if err != nil {
		return nil
	}
	text := strings.ReplaceAll(string(raw), "\r\n", "\n")
	m := fmRE.FindStringSubmatch(text)
	if m == nil {
		return nil
	}
	var parsed any
	if err := yaml.Unmarshal([]byte(m[1]), &parsed); err != nil {
		return nil
	}
	meta, ok := parsed.(map[string]any)
	if !ok || strVal(meta["type"]) != "anchor" {
		return nil
	}
	body := strings.TrimSpace(m[2])
	if loc := h1RE.FindStringIndex(body); loc != nil {
		body = strings.TrimSpace(body[:loc[0]] + body[loc[1]:])
	}
	stem := strings.TrimSuffix(filepath.Base(path), ".md")
	slug := strings.Trim(slugRE.ReplaceAllString(strings.ToLower(stem), "-"), "-")
	ref := ""
	if u := urlRE.FindString(body); u != "" {
		ref = strings.TrimRight(u, ".,;:")
	}
	name := strVal(meta["title"])
	if name == "" {
		name = stem
	}
	var aliases []string
	if rawA, ok := meta["aliases"].([]any); ok {
		for _, a := range rawA {
			if s := strVal(a); s != "" {
				aliases = append(aliases, s)
			}
		}
	}
	var applies []string
	switch rawAp := meta["applies-to"].(type) {
	case []any:
		for _, a := range rawAp {
			if s := strVal(a); s != "" {
				applies = append(applies, s)
			}
		}
	case string:
		if rawAp != "" {
			applies = []string{rawAp}
		}
	}
	return &Anchor{
		Name:       name,
		Slug:       slug,
		ID:         "anchor-" + slug,
		Aliases:    aliases,
		AppliesTo:  applies,
		Definition: anchorDefinition(body),
		Reference:  ref,
		File:       filepath.Base(path),
	}
}

func (r *Reader) forgetMissingAnchors(folder string, present []string) {
	keep := make(map[string]struct{}, len(present))
	for _, p := range present {
		keep[p] = struct{}{}
	}
	r.mu.Lock()
	for p := range r.anchorCache {
		if filepath.Dir(p) == folder {
			if _, ok := keep[p]; !ok {
				delete(r.anchorCache, p)
			}
		}
	}
	r.mu.Unlock()
}

// MethodAnchors loads every method anchor from AnchorsDir sorted by name,
// cached by (mtime_ns, size).
func (r *Reader) MethodAnchors() []Anchor {
	entries, err := os.ReadDir(r.AnchorsDir)
	var paths []string
	if err == nil {
		for _, e := range entries {
			if strings.HasSuffix(e.Name(), ".md") {
				paths = append(paths, filepath.Join(r.AnchorsDir, e.Name()))
			}
		}
		sort.Strings(paths)
	}
	r.forgetMissingAnchors(r.AnchorsDir, paths)
	var out []Anchor
	for _, p := range paths {
		st, err := os.Stat(p)
		if err != nil {
			r.mu.Lock()
			delete(r.anchorCache, p)
			r.mu.Unlock()
			continue
		}
		cur := stamp{mtimeNs: st.ModTime().UnixNano(), size: st.Size()}
		r.mu.RLock()
		hit, ok := r.anchorCache[p]
		r.mu.RUnlock()
		if !ok || hit.stamp != cur {
			hit = anchorEntry{stamp: cur, anchor: parseAnchor(p)}
			r.mu.Lock()
			r.anchorCache[p] = hit
			r.mu.Unlock()
		}
		if hit.anchor != nil {
			out = append(out, *hit.anchor)
		}
	}
	sort.SliceStable(out, func(i, j int) bool {
		return strings.ToLower(out[i].Name) < strings.ToLower(out[j].Name)
	})
	return out
}

// AnchorIndex maps lower-cased anchor name, slug and aliases to the Anchor.
func AnchorIndex(found []Anchor) map[string]Anchor {
	idx := map[string]Anchor{}
	for _, a := range found {
		keys := make([]string, 0, 2+len(a.Aliases))
		keys = append(keys, a.Name, a.Slug)
		keys = append(keys, a.Aliases...)
		for _, k := range keys {
			norm := strings.ToLower(strings.TrimSpace(k))
			if norm == "" {
				continue
			}
			if _, exists := idx[norm]; !exists {
				idx[norm] = a
			}
		}
	}
	return idx
}

func strVal(v any) string {
	if v == nil {
		return ""
	}
	switch x := v.(type) {
	case string:
		return x
	case int:
		return strconv.Itoa(x)
	case int64:
		return strconv.FormatInt(x, 10)
	case float64:
		return strconv.FormatFloat(x, 'g', -1, 64)
	case bool:
		if x {
			return "True"
		}
		return "False"
	default:
		return fmt.Sprint(x)
	}
}
