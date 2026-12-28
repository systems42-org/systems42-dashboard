// The requirements map (FR-047).
//
// The server works out what the map contains (project/requirements_map.py) and
// puts it into <script type="application/json" id="req-map-data">. This script
// owns the screen: rows and columns (FR-085, FR-073), search and filters
// (FR-086), and the address (FR-087):
//
//   ?rows=release|delivery|priority|all, ?order=priority|order
//   ?q=<text>, ?goal=, ?stereotype=, ?block=, ?priority=, ?delivery=, ?lane=,
//   ?release=, ?status=          one value each, "none" = without a value
//   ?implemented=hide            leaves out what is implemented
//   ?cols=<key>.open~<key>.min~<key>.fan   the columns the reader changed
//
// Unknown values are ignored.
//
// Three words: a requirement *matches* when it meets every filter itself. It is
// *context* when it does not, but stands above a match or below a matching
// heading. It is *gone* when "hide implemented" takes it out.
(function () {
  "use strict";

  const NONE = "none", SHARED = "shared";
  const WIDTH = {min: 112, open: 250, part: 215};    // of a column, in pixels
  const ROWS = ["release", "delivery", "priority", "all"];
  const MODES = ["open", "min", "fan"], ORDERS = ["priority", "order"];

  const plain = s => String(s || "").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, "");

  // --- what the map shows, without the page: tests run this under node --------

  function createMap(data) {
    const all = data.requirements;                   // by `order`, then ID
    const by = new Map(all.map(r => [r.key, r]));
    const children = new Map(all.map(r => [r.key, []]));
    const rank = new Map(all.map((r, i) => [r.key, i]));
    all.forEach(r => r.parents.forEach(p => children.get(p).push(r)));
    const kids = r => children.get(r.key);
    const priority = r => {
      const i = data.priorities.indexOf(r.values.priority[0]);
      return i < 0 ? data.priorities.length : i;
    };
    const inOrder = (rs, state) => state.order === "priority"
      ? rs.slice().sort((a, b) => priority(a) - priority(b) || rank.get(a.key) - rank.get(b.key)) : rs;
    const implemented = r => r.values.delivery[0] === "implemented";
    const defaultRows = all.some(r => Object.keys(r.slices).length) ? "release" : "delivery";
    const rowChoices = ROWS.filter(name => name !== "release" || data.releases.length);

    // r and everything below it, each once
    const branch = r => {
      const found = new Set([r]);
      found.forEach(x => kids(x).forEach(c => found.add(c)));    // a Set visits what is added on the way
      return found;
    };
    const cardsOf = rs => [...rs].filter(r => r.kind !== "heading");

    // a yes/no question asked down or up the branches. A loop of parents answers `loop`
    const asked = (ask, loop) => {
      const memo = new Map();
      const answer = r => {
        if (!memo.has(r)) { memo.set(r, loop); memo.set(r, ask(r, answer)); }
        return memo.get(r);
      };
      return answer;
    };

    function defaults() {
      return {rows: defaultRows, order: "priority", q: "", filters: {}, hide: false, cols: {}};
    }

    function select(state) {
      const q = plain(state.q), number = /^fr0*(\d+)$/.exec(q);
      const active = Object.entries(state.filters).filter(f => f[1]);
      const found = r => !q || plain(r.title).includes(q) || plain(r.id).includes(q) ||
        (number && /^FR-0*(\d+)$/i.exec(r.id) && Number(/\d+/.exec(r.id)[0]) === Number(number[1]));
      const gone = asked((r, go) => state.hide && (implemented(r) || r.kind === "heading") && kids(r).every(go), true);
      const hits = new Set(all.filter(r => !gone(r) && found(r) && active.every(f => r.values[f[0]].includes(f[1]))));
      const above = asked((r, go) => r.parents.some(p => {
        const up = by.get(p);
        return (up.kind === "heading" && hits.has(up)) || go(up);
      }), false);
      const below = asked((r, go) => kids(r).some(c => hits.has(c) || go(c)), false);
      return {filtered: !!q || active.length > 0, hits, isHit: r => hits.has(r),
              shows: r => !gone(r) && (hits.has(r) || above(r) || below(r)),
              asCard: r => r.kind !== "heading" && !gone(r) && (hits.has(r) || above(r))};
    }

    // How many requirements match each choice of a filter, with the other filters as they are
    function choices(state, name) {
      const {hits} = select({...state, filters: {...state.filters, [name]: ""}}), n = {"": hits.size};
      hits.forEach(r => new Set(r.values[name]).forEach(v => { n[v] = (n[v] || 0) + 1; }));
      return n;
    }

    function rowsFor(state) {
      if (state.rows === "release") {
        const rows = data.releases.map(r => ({key: r.key, title: r.title, url: r.url, date: r.date}))
          .concat({key: NONE, title: "Without a release"});
        return state.filters.release ? rows.filter(r => r.key === state.filters.release) : rows;
      }
      if (state.rows === "delivery") {
        return data.deliveries.map(d => ({key: d.value, title: d.label})).concat({key: NONE, title: "No delivery status"});
      }
      if (state.rows === "priority") {
        return data.priorities.map(p => ({key: p, title: p})).concat({key: NONE, title: "Without a priority"});
      }
      return [{key: "all", title: "All requirements"}];
    }
    const inRow = (r, state, row) => state.rows === "all" || r.values[state.rows].includes(row.key);

    // The columns to show. `width`: the room for the map, or 0 for a phone's list
    function columns(state, sel, width) {
      const roots = all.filter(r => !r.parents.length);
      const single = roots.filter(r => !kids(r).length);
      let cols = roots.filter(r => kids(r).length).map(r => ({key: r.key, root: r, title: r.title, items: branch(r)}));
      if (single.length) cols.push({key: SHARED, root: null, title: "Without parent or children", items: new Set(single)});
      cols = cols.filter(c => c.root ? sel.shows(c.root) : [...c.items].some(sel.shows));
      cols.forEach(c => {
        c.cards = cardsOf(c.items);
        c.hits = [...c.items].filter(sel.isHit).length;
        c.parts = c.root ? inOrder(kids(c.root), state).filter(sel.shows) : [];
        c.mode = state.cols[c.key] || "";
        if (c.mode === "fan" && c.parts.length < 2) c.mode = "open";
      });
      if (!width) {
        // the list starts folded. A filter unfolds the columns it leaves
        cols.forEach(c => { c.mode = c.mode === "min" || !(c.mode || sel.filtered) ? "min" : "open"; });
        return cols;
      }
      // A column the reader has not changed: open with a card in a release, then from the left while there is room
      const free = cols.filter(c => !c.mode), extra = WIDTH.open - WIDTH.min;
      let room = width - cols.reduce((sum, c) => sum + (c.mode === "fan" ? parts(c).length * WIDTH.part
        : c.mode === "open" ? WIDTH.open : WIDTH.min), 0);
      free.filter(c => c.cards.some(r => Object.keys(r.slices).length && sel.shows(r)))
        .forEach(c => { c.mode = "open"; room -= extra; });
      free.filter(c => !c.mode).forEach(c => {
        c.mode = room >= extra ? "open" : "min";
        room = room >= extra ? room - extra : 0;
      });
      return cols;
    }

    // All columns at once: open, collapsed (min), or "" for what fits
    const columnKeys = all.filter(r => !r.parents.length && kids(r).length).map(r => r.key)
      .concat(all.some(r => !r.parents.length && !kids(r).length) ? [SHARED] : []);
    const setColumns = mode => mode ? Object.fromEntries(columnKeys.map(k => [k, mode])) : {};
    const columnsAre = state => !Object.keys(state.cols).length ? ""
      : ["open", "min"].find(mode => columnKeys.every(k => state.cols[k] === mode)) || "own";

    // what stands side by side in one column: itself, or its fanned out children
    function parts(col) {
      if (col.mode !== "fan") return [{col}];
      return (col.root.kind === "heading" ? [] : [{col, self: col.root}]).concat(col.parts.map(r => ({col, part: r})));
    }

    // One cell as a tree of {item, card, under, children}, and what it holds
    function cell(part, row, state, sel) {
      const cards = new Set();
      const node = (r, under, path) => {
        if (!sel.shows(r) || path.includes(r)) return null;
        const card = sel.asCard(r) && inRow(r, state, row);
        if (card) cards.add(r);
        const below = inOrder(kids(r), state).map(c => node(c, r, path.concat(r))).filter(Boolean);
        return card || below.length ? {item: r, card, under, children: below} : null;
      };
      let tree;
      if (part.self) {
        const card = sel.asCard(part.self) && inRow(part.self, state, row);
        if (card) cards.add(part.self);
        tree = card ? [{item: part.self, card, under: null, children: []}] : [];
      } else {
        const top = part.part || part.col.root;
        // the top stands in the head of the column: a heading does not repeat in the cells
        const one = top && node(top, part.part ? part.col.root : null, []);
        tree = !top ? inOrder([...part.col.items], state).map(r => node(r, null, [])).filter(Boolean)
          : !one ? [] : one.card ? [{...one, children: []}, ...one.children] : one.children;
      }
      return {tree, cards, hits: new Set([...cards].filter(sel.isHit))};
    }

    function rows(cols, state, sel) {
      const across = cols.flatMap(parts);
      return rowsFor(state).map(row => {
        const cells = across.map(p => cell(p, row, state, sel));
        const cards = new Set(cells.flatMap(c => [...c.cards])), hits = new Set(cells.flatMap(c => [...c.hits]));
        return {...row, cells, cards, hits};
      }).filter(row => row.cards.size || row.key !== NONE || state.rows === "delivery");
    }

    function counts(rs) {
      const n = k => rs.filter(r => r.kind === k).length;
      return {total: rs.length, cards: n("card"), todo: n("todo"), headings: n("heading")};
    }

    // --- the address
    function read(params) {
      const state = defaults(), pick = (name, allowed) => allowed.includes(params.get(name)) ? params.get(name) : null;
      state.rows = pick("rows", rowChoices) || state.rows;
      state.order = pick("order", ORDERS) || state.order;
      state.q = params.get("q") || "";
      state.hide = params.get("implemented") === "hide";
      data.filters.forEach(f => {
        const value = pick(f.name, f.options.map(o => o.value));
        if (value) state.filters[f.name] = value;
      });
      (params.get("cols") || "").split("~").forEach(part => {
        const at = part.lastIndexOf("."), key = part.slice(0, at), mode = part.slice(at + 1);
        if ((by.has(key) || key === SHARED) && MODES.includes(mode)) state.cols[key] = mode;
      });
      return state;
    }
    function write(state, params) {
      const start = defaults(), put = (name, value) => { if (value) params.set(name, value); else params.delete(name); };
      ["rows", "order", "q"].forEach(name => put(name, state[name] === start[name] ? "" : state[name]));
      put("implemented", state.hide ? "hide" : "");
      data.filters.forEach(f => put(f.name, state.filters[f.name]));
      put("cols", Object.entries(state.cols).map(c => c.join(".")).join("~"));
      return params;
    }

    return {all, by, kids, implemented, cardsOf, branch, defaults, select, choices, columns, setColumns, columnsAre, parts, rows, counts, read, write};
  }

  window.S42Map = {createMap, WIDTH};
  if (typeof document === "undefined") return;       // under node, for the tests

  // --- the page ----------------------------------------------------------------

  const root = document.querySelector(".rm-page");
  if (!root) return;
  const data = JSON.parse(document.getElementById("req-map-data").textContent);
  const map = createMap(data);
  const $ = name => root.querySelector('[data-map="' + name + '"]');
  const bar = $("bar"), panel = $("panel"), more = $("more"), help = $("help");
  const search = $("q"), rowPicker = $("rows"), orderPicker = $("order"), colPicker = $("cols"), hide = $("hide");
  const box = $("box"), summary = $("summary"), chips = $("chips"), none = $("none"), frame = $("frame"), further = $("further");
  const pickers = [...root.querySelectorAll("[data-filter]")];
  const phone = matchMedia("(max-width: 700px)");
  let state = map.read(new URLSearchParams(location.search));

  const esc = s => String(s === undefined || s === null ? "" : s)
    .replace(/[&<>"']/g, c => "&#" + c.charCodeAt(0) + ";");
  const ICONS = {
    unfold: '<path d="M9 6l6 6-6 6"/>', min: '<path d="M4 12h6M7 9l3 3-3 3M20 12h-6M17 9l-3 3 3 3"/>',
    open: '<path d="M9 12H3M6 9l-3 3 3 3M15 12h6M18 9l3 3-3 3"/>',
    fan: '<path d="M4 5h4v14H4zM10 5h4v14h-4zM16 5h4v14h-4z"/>', stack: '<path d="M5 4h14v4H5zM5 10h14v4H5zM5 16h14v4H5z"/>',
    implemented: '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.7 2.7L16 9.5"/>',
    other: '<circle cx="12" cy="12" r="9"/><path d="M12 7v6M12 16.5v.1"/>', x: '<path d="M7 7l10 10M17 7L7 17"/>'};
  const icon = name => '<svg viewBox="0 0 24 24" aria-hidden="true">' + ICONS[name] + "</svg>";
  const plural = (n, one, many) => n + " " + (n === 1 ? one : many);
  const deliveryLabel = Object.fromEntries(data.deliveries.map(d => [d.value, d.label]));

  function marked(text) {
    const q = state.q.trim(), at = q ? text.toLowerCase().indexOf(q.toLowerCase()) : -1;
    return at < 0 ? esc(text)
      : esc(text.slice(0, at)) + "<mark>" + esc(text.slice(at, at + q.length)) + "</mark>" + esc(text.slice(at + q.length));
  }
  const link = r => '<a class="rm-link" href="' + esc(r.url) + '">' + marked(r.title) + "</a>";
  function facts(r, extra) {
    const priority = r.values.priority[0];
    return '<span class="rm-facts"><code>' + esc(r.id) + "</code><span>" + esc(r.label) + "</span>" +
      (priority !== NONE ? "<span>" + esc(priority) + "</span>" : "") + (extra || []).map(t => "<span>" + esc(t) + "</span>").join("") + "</span>";
  }
  function progress(cards) {
    const done = cards.filter(map.implemented).length;
    return '<span class="rm-progress' + (done ? " some" : "") + '">' + done + " of " + cards.length + " implemented</span>";
  }
  const tag = (r, sel) => sel.filtered && sel.isHit(r) ? ' <span class="rm-tag">Match</span>' : "";

  function nodeHTML(node, row, sel) {
    const r = node.item;
    let html;
    if (node.card) {
      const others = node.under ? r.parents.filter(p => p !== node.under.key).map(p => map.by.get(p).id) : [];
      const slices = state.rows === "release" ? (r.slices[row.key] || []).map(s => "Slice " + s) : [];
      const delivery = r.values.delivery[0];
      html = '<div class="rm-card' + (map.implemented(r) ? " done" : "") + (r.kind === "todo" ? " todo" : "") +
        (sel.isHit(r) ? "" : " context") + '">' + link(r) +
        (deliveryLabel[delivery] ? '<span class="rm-state' + (map.implemented(r) ? "" : " open") + '" title="' + esc(deliveryLabel[delivery]) + '">' +
          icon(map.implemented(r) ? "implemented" : "other") + '<span class="sr-only">' + esc(deliveryLabel[delivery]) + "</span></span>" : "") +
        facts(r, (r.kind === "todo" ? ["not broken down yet"] : []).concat(slices,
          others.length ? ["also under " + others.join(", ")] : [])) + "</div>";
    } else {
      html = '<div class="rm-heading' + (sel.filtered && sel.isHit(r) ? " hit" : "") + '">' + link(r) + tag(r, sel) +
        facts(r) + (r.kind === "heading" ? progress(map.cardsOf(map.branch(r))) : "") + "</div>";
    }
    return "<li>" + html + treeHTML(node.children, row, sel) + "</li>";
  }
  const treeHTML = (nodes, row, sel) => nodes.length
    ? '<ul class="rm-stack">' + nodes.map(n => nodeHTML(n, row, sel)).join("") + "</ul>" : "";

  const notBrokenDown = (n, of) => !n ? "" : (n === of ? "" : n + " of them ") + "not broken down yet";
  function rowNote(row, sel) {
    const hits = [...row.hits], todo = hits.filter(r => r.kind === "todo").length, done = hits.filter(map.implemented).length;
    return [sel.filtered ? plural(hits.length, "match", "matches") : plural(hits.length, "card", "cards"),
            notBrokenDown(todo, hits.length),
            state.rows !== "delivery" && done ? done + " implemented" : "",
            row.date ? "target date: " + row.date : ""].filter(Boolean).join(" · ");
  }
  const rowTitle = row => row.url ? '<a href="' + esc(row.url) + '">' + esc(row.title) + "</a>" : esc(row.title);
  const button = (col, to, name, label, extra) => '<button type="button" class="rm-icon" data-focus="' + name + esc(col.key) +
    '" data-col="' + esc(col.key) + '" data-to="' + to + '" title="' + label + '" aria-label="' + label + ": " + esc(col.title) + '"' +
    (extra || "") + ">" + icon(name) + "</button>";

  function mapHTML(cols, rows, sel) {
    const fanned = cols.some(c => c.mode === "fan"), across = cols.flatMap(map.parts);
    const widths = across.map(p => p.part || p.self ? WIDTH.part : WIDTH[p.col.mode]);
    const head = c => {
      const span = fanned && c.mode !== "fan" ? ' rowspan="2"' : "";
      if (c.mode === "min") {
        return '<th scope="col" class="min"' + span + '><button type="button" class="rm-closed" data-focus="min' + esc(c.key) +
          '" data-col="' + esc(c.key) + '" data-to="open" aria-expanded="false" aria-label="Expand: ' + esc(c.title) + '" title="Expand: ' + esc(c.title) +
          '"><span class="rm-name">' + marked(c.title) + "</span>" + (c.root ? "<span>" + tag(c.root, sel) + "</span>" : "") + "<small><span>" +
          (sel.filtered || state.hide ? plural(c.hits, "match", "matches") : c.root ? "<code>" + esc(c.root.id) + "</code>" : plural(c.cards.length, "card", "cards")) +
          "</span>" + icon("open") + "</small></button></th>";
      }
      const fan = c.mode === "fan" ? button(c, "open", "stack", "Stack the children")
        : c.parts.length > 1 ? button(c, "fan", "fan", "Children side by side") : "";
      return '<th scope="col" colspan="' + map.parts(c).length + '"' + span + ' class="' + (c.mode === "fan" ? "fan" : "") +
        '"><div class="rm-head"><div>' + (c.root ? link(c.root) + tag(c.root, sel) + facts(c.root) : esc(c.title)) + progress(c.cards) +
        '</div><div class="rm-tools">' + fan + button(c, "min", "min", "Collapse", ' aria-expanded="true"') + "</div></div></th>";
    };
    const sub = p => '<th scope="col" class="sub">' + (p.self ? "<code>" + esc(p.self.id) + "</code>"
      : p.part.kind === "heading" ? link(p.part) + tag(p.part, sel) + facts(p.part) + progress(map.cardsOf(map.branch(p.part)))
      : link(p.part) + "<code>" + esc(p.part.id) + "</code>") + "</th>";
    const cellHTML = (p, c, row) => {
      if (p.col.mode !== "min") return "<td>" + treeHTML(c.tree, row, sel) + "</td>";
      const done = [...c.hits].filter(map.implemented).length;
      return '<td class="count" data-col="' + esc(p.col.key) + '" data-to="open" title="Expand: ' + esc(p.col.title) + '">' + (c.hits.size || "") + (done && state.rows !== "delivery" ? "<small>" + done + " done</small>" : "") + "</td>";
    };
    // rows by delivery or priority without a card share the last line
    const bare = state.rows === "release" ? [] : rows.filter(row => !row.cards.size);
    const band = html => '<tr class="band"><th scope="rowgroup" colspan="' + across.length + '"><span class="rm-row">' + html + "</span></th></tr>";
    return '<table class="rm" style="width:' + widths.reduce((a, b) => a + b, 0) + 'px"><caption class="sr-only">Requirements map</caption><colgroup>' +
      widths.map(w => '<col style="width:' + w + 'px">').join("") + "</colgroup><thead><tr>" + cols.map(head).join("") + "</tr>" +
      (fanned ? "<tr>" + cols.filter(c => c.mode === "fan").flatMap(map.parts).map(sub).join("") + "</tr>" : "") + "</thead>" +
      rows.filter(row => !bare.includes(row)).map(row => "<tbody>" + band(rowTitle(row) + " <small>" + esc(rowNote(row, sel)) + "</small>") +
        (row.cards.size ? "<tr>" + across.map((p, i) => cellHTML(p, row.cells[i], row)).join("") + "</tr>" : "") + "</tbody>").join("") +
      (bare.length ? '<tbody class="bare">' + band("<small>" + (sel.filtered ? "No matches: " : "No cards: ") + esc(bare.map(row => row.title).join(", ")) + "</small>") + "</tbody>" : "") + "</table>";
  }

  function listHTML(cols, sel) {
    return cols.map(c => {
      const open = c.mode === "open";
      const done = c.cards.filter(map.implemented).length;
      const rows = open ? map.rows([c], state, sel).filter(r => r.cards.size) : [];
      return '<section class="rm-col"><button type="button" data-focus="list' + esc(c.key) + '" data-col="' + esc(c.key) + '" data-to="' + (open ? "min" : "open") +
        '" aria-expanded="' + open + '">' + icon("unfold") + "<span>" + marked(c.title) + (c.root ? tag(c.root, sel) : "") + "<small>" +
        (c.root ? esc(c.root.label) + (c.root.values.priority[0] !== NONE ? " · " + esc(c.root.values.priority[0]) : "") + " · " : "") +
        (sel.filtered || state.hide ? plural(c.hits, "match", "matches") : done + " of " + c.cards.length + " implemented") + "</small></span></button>" +
        (open ? "<div>" + (c.root ? '<a class="rm-open" href="' + esc(c.root.url) + '">Open ' + esc(c.root.id) + "</a>" : "") +
          rows.map(r => "<h3>" + rowTitle(r) + " <small>" + esc(rowNote(r, sel)) + "</small></h3>" + treeHTML(r.cells[0].tree, r, sel)).join("") + "</div>" : "") +
        "</section>";
    }).join("");
  }

  function activeFilters() {
    const out = state.q.trim() ? [["q", "Search: " + state.q.trim()]] : [];
    data.filters.forEach(f => {
      const value = state.filters[f.name];
      if (value) out.push([f.name, f.label + ": " + f.options.find(o => o.value === value).label]);
    });
    if (state.hide) out.push(["hide", "Implemented hidden"]);
    return out;
  }

  function stickRows() {
    const head = box.querySelector("thead");
    box.style.setProperty("--rm-head", (head ? head.offsetHeight : 0) + "px");
  }

  // says how many columns are out of sight on the right
  function showFurther() {
    const edge = box.getBoundingClientRect().right + 1;
    const n = [...box.querySelectorAll("thead tr:first-child th")].filter(th => th.getBoundingClientRect().right > edge).length;
    if (!n && document.activeElement === further) box.focus({preventScroll: true});
    further.classList.toggle("off", !n);
    frame.classList.toggle("further", n > 0);
    if (n) further.textContent = plural(n, "more column", "more columns") + " on the right";
  }

  function draw() {
    const inside = root.contains(document.activeElement);
    const focus = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.focus : "";
    const left = box.scrollLeft, top = box.scrollTop;
    const sel = map.select(state);
    const active = activeFilters(), inPanel = active.filter(a => a[0] !== "q").length;

    if (search.value !== state.q) search.value = state.q;
    rowPicker.value = state.rows;
    orderPicker.value = state.order;
    colPicker.value = map.columnsAre(state);
    hide.checked = state.hide;
    pickers.forEach(p => { p.value = state.filters[p.dataset.filter] || ""; });
    if (!panel.hidden) pickers.forEach(p => {
      const name = p.dataset.filter, n = map.choices(state, name);
      p.options[0].textContent = "All (" + n[""] + ")";
      data.filters.find(f => f.name === name).options.forEach((o, i) => {
        const option = p.options[i + 1];
        option.textContent = o.label + " (" + (n[o.value] || 0) + ")";
        option.disabled = !n[o.value] && !option.selected;
      });
    });
    more.textContent = (phone.matches ? "Filter and sort" : "Filter") + (inPanel ? " (" + inPanel + ")" : "");
    more.setAttribute("aria-expanded", String(!panel.hidden));

    const n = map.counts(map.all);
    summary.textContent = sel.filtered || state.hide
      ? plural(sel.hits.size, "match", "matches") + " among " + plural(n.total, "requirement", "requirements")
      : plural(n.total, "requirement", "requirements") + ": " + 
        [plural(n.cards + n.todo, "card", "cards"), notBrokenDown(n.todo, n.cards + n.todo)].filter(Boolean).join(", ") + ", " + plural(n.headings, "heading", "headings");
    const empty = !sel.hits.size && map.all.length > 0;
    chips.innerHTML = active.map(a => '<button type="button" class="rm-chip" data-focus="chip' + a[0] +
      '" data-remove="' + a[0] + '" aria-label="Remove filter ' + esc(a[1]) + '">' + esc(a[1]) + icon("x") + "</button>").join("") +
      (active.length > 1 && !empty ? '<button type="button" class="rm-clear" data-remove="*">Clear filters</button>' : "");

    none.hidden = !empty;
    box.hidden = empty;
    if (!empty) {
      const cols = map.columns(state, sel, phone.matches ? 0 : frame.clientWidth - 2);
      box.classList.toggle("rm-list", phone.matches);
      box.innerHTML = phone.matches ? listHTML(cols, sel) : mapHTML(cols, map.rows(cols, state, sel), sel);
      stickRows();
      box.scrollLeft = left;
      box.scrollTop = top;
    }
    showFurther();
    if (focus) {
      // collapsing a column replaces its button by the one that expands it, with the same name
      const again = root.querySelector('[data-focus="' + CSS.escape(focus) + '"]') ||
        root.querySelector('[data-focus="' + CSS.escape(focus.replace(/^(fan|stack)/, m => m === "fan" ? "stack" : "fan")) + '"]');
      if (again) {
        again.focus({preventScroll: true});
        const head = again.closest("th");
        if (head) {                                  // an opened column may reach beyond the right edge
          const h = head.getBoundingClientRect(), b = box.getBoundingClientRect();
          if (h.right > b.right) box.scrollLeft += Math.min(h.right - b.right + 2, h.left - b.left);
        }
      }
    }
    // the control is gone, such as a removed filter
    if (inside && !(root.contains(document.activeElement) && document.activeElement.checkVisibility())) more.focus({preventScroll: true});

    const query = map.write(state, new URLSearchParams(location.search)).toString().replace(/%3A/gi, ":").replace(/%2C/gi, ",").replace(/%7E/gi, "~");
    const url = location.pathname + (query ? "?" + query : "") + location.hash;
    if (url !== location.pathname + location.search + location.hash) history.replaceState(history.state, "", url);
  }

  root.addEventListener("click", e => {
    const b = e.target.closest("button, td[data-col]");    // the head of a column has the button for the keyboard
    if (!b) return;
    const d = b.dataset;
    if (d.col) state.cols[d.col] = d.to;
    else if (d.remove === "*") { state.q = ""; state.filters = {}; state.hide = false; }
    else if (d.remove === "q") state.q = "";
    else if (d.remove === "hide") state.hide = false;
    else if (d.remove) delete state.filters[d.remove];
    else if (b === more) panel.hidden = !panel.hidden;
    else if (b === further) { box.scrollBy(box.clientWidth * .8, 0); return; }
    else if (d.map === "explain") { help.showModal(); return; }
    else if (d.map === "close") { help.close(); return; }
    else return;
    draw();
  });
  search.addEventListener("input", () => { state.q = search.value; draw(); });
  rowPicker.addEventListener("change", () => { state.rows = rowPicker.value; draw(); });
  orderPicker.addEventListener("change", () => { state.order = orderPicker.value; draw(); });
  colPicker.addEventListener("change", () => { state.cols = map.setColumns(colPicker.value); draw(); });
  hide.addEventListener("change", () => { state.hide = hide.checked; draw(); });
  pickers.forEach(p => p.addEventListener("change", () => {
    if (p.value) state.filters[p.dataset.filter] = p.value; else delete state.filters[p.dataset.filter];
    draw();
  }));
  box.addEventListener("scroll", showFurther, {passive: true});
  let width = innerWidth, waiting = 0;
  addEventListener("resize", () => {
    if (innerWidth === width) return;                // a phone's address bar changes the height only
    width = innerWidth;
    cancelAnimationFrame(waiting);
    waiting = requestAnimationFrame(draw);
  });

  root.querySelectorAll("[data-icon]").forEach(i => { i.innerHTML = icon(i.dataset.icon); });
  bar.hidden = false;
  draw();
  if (document.fonts) document.fonts.ready.then(stickRows);
})();
