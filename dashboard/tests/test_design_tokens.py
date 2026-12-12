"""Design-system contract for style.css and the templates. No pytest."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
CSS = (HERE / "static" / "style.css").read_text(encoding="utf-8")
FONTS = HERE / "static" / "vendor" / "fonts"
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿\U0001F000-\U0001F2FF]")


def test_fonts_are_vendored():
    for name in ("BricolageGrotesque-var.woff2", "JetBrainsMono-400.woff2", "JetBrainsMono-600.woff2"):
        f = FONTS / name
        assert f.is_file() and f.stat().st_size > 10_000, name
    assert CSS.count("@font-face") == 3
    assert "fonts.googleapis.com" not in CSS


def test_no_gradients_or_glow():
    """No colour transitions. `linear-gradient(c, c)` with the same colour
    twice is a flat tint laid over the card colour, which is how the area
    tiles get their tint, so it passes."""
    assert "radial-gradient" not in CSS and "conic-gradient" not in CSS
    for args in re.findall(r"linear-gradient\(((?:[^()]|\([^()]*\))*)\)", CSS):
        stops = [s.strip() for s in re.split(r",(?![^(]*\))", args)]
        assert len(stops) == 2 and stops[0] == stops[1], f"real gradient: linear-gradient({args})"
    assert CSS.count("linear-gradient") == len(re.findall(r"linear-gradient\(", CSS))
    assert "--glow" not in CSS


def test_no_emoji_in_ui():
    for p in list((HERE / "templates").glob("*.html")) + [HERE / "app.py", *(HERE / "web").glob("*.py")]:
        txt = p.read_text(encoding="utf-8")
        m = EMOJI.search(txt)
        assert not m, f"emoji {m.group()!r} in {p.name}"


def _block(selector):
    i = CSS.index(selector + " {")
    return CSS[i:CSS.index("}", i)]


# Classes a template sets that style.css deliberately does not define. Each is
# a behavioural hook, not a visual one — if you add to this list, say why.
HOOKLESS_OK = {
    # queried by base.html's JS to swap the unit and the toggle's own wording
    "presence-unit", "theme-toggle-label",
    # graph.html's layout switcher: `#graph-layout .lay-btn` in JS; the visual
    # styling comes from .layer-btn, which sits on the same buttons
    "lay-btn",
    # not a class attribute at all — it appears inside a JS comment in
    # _mermaid.html describing the markup markdown emits for a ```mermaid fence
    "language-mermaid",
    # issues.html: the Apply button, which its script hides once it filters live
    "issue-filters-apply",
    # issues.html: name the columns and the open count, read by
    # test_issue_list.py and test_open_issues.py; c-kind completes the set
    "c-kind", "c-category", "c-severity", "c-istatus", "c-owner", "issue-open-count",
    # the empty-list hint that list-view.js shows and hides
    "list-empty",
    # search.html: the slot its script fills with the matching passage
    "sresult-passage",
}

# A token with a character no class name has comes from markup that a script
# builds by joining strings (`'<span class="status status-' + e(...)`), so its
# class is as unknowable as a Jinja-composed one.
_CLASS_NAME = re.compile(r"-?[A-Za-z_][\w-]*\Z")

_JINJA_STMT = re.compile(r"\{%.*?%\}", re.S)     # control flow: contributes no text
_JINJA_EXPR = re.compile(r"\{\{.*?\}\}", re.S)   # a value: makes its token unknowable
_CLASS_ATTR = re.compile(r'class="([^"]*)"')
_SELECTOR_CLASS = re.compile(r"\.(-?[A-Za-z_][\w-]*)")


def _css_class_selectors():
    """Every class name that appears in a selector in style.css (comments and
    at-rule preludes stripped, so a URL or a prose `.` never counts)."""
    body = re.sub(r"/\*.*?\*/", " ", CSS, flags=re.S)
    names = set()
    for sel in re.findall(r"(?:^|[}{;])([^{}]*)\{", body):
        if sel.strip().startswith("@"):
            sel = re.sub(r"@[\w-]+[^{]*", " ", sel)
        names |= set(_SELECTOR_CLASS.findall(sel))
    return names


def test_every_template_class_has_a_rule_or_a_reason():
    """A class in the markup with no rule behind it is either a leftover from a
    deleted design or a typo for a class that does exist. Jinja-composed names
    (`tile-{{ t.key }}`) are unknowable statically and are skipped."""
    css_classes = _css_class_selectors()
    orphans = {}
    for tpl in sorted((HERE / "templates").glob("*.html")):
        txt = tpl.read_text(encoding="utf-8")
        for attr in _CLASS_ATTR.findall(txt):
            attr = _JINJA_EXPR.sub("\x00", _JINJA_STMT.sub(" ", attr))
            for name in attr.split():
                if "\x00" in name or name in css_classes or name in HOOKLESS_OK:
                    continue
                if not _CLASS_NAME.match(name) or name.endswith("-"):
                    continue
                orphans.setdefault(name, set()).add(tpl.name)
    assert not orphans, "class with no CSS rule and no documented hook: " + ", ".join(
        f"{k} ({', '.join(sorted(v))})" for k, v in sorted(orphans.items()))


def test_every_token_exists_in_both_themes():
    dark = set(re.findall(r"--[\w-]+(?=\s*:)", _block(":root")))
    light = set(re.findall(r"--[\w-]+(?=\s*:)", _block(':root[data-theme="light"]')))
    structural = {t for t in dark if not t.startswith(("--font", "--radius", "--space", "--step"))}
    assert structural <= light, f"missing in light theme: {sorted(structural - light)}"
    assert light <= dark, f"only in light theme: {sorted(light - dark)}"


def _hex(token, block):
    m = re.search(re.escape(token) + r":\s*(#[0-9a-fA-F]{6})", block)
    assert m, f"{token} missing or not a 6-digit hex"
    return m.group(1)


def _lum(h):
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4  # noqa: E731
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def _contrast(a, b):
    la, lb = _lum(a), _lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def test_area_tokens_exist_and_pass_aa_on_cards():
    for theme_block in (_block(":root"), _block(':root[data-theme="light"]')):
        card = _hex("--card", theme_block)
        for tok in ("--area-req", "--area-arc", "--area-fuse"):
            ratio = _contrast(_hex(tok, theme_block), card)
            assert ratio >= 4.5, f"{tok} on --card is {ratio:.2f}:1"


def test_chip_text_passes_aa_on_every_chip_background():
    """The View dialog paints section IDs on area-coloured chips. Those
    colours are pale in the dark theme and deep in the light one, so the chip
    text needs its own per-theme token rather than the QR plate's ink."""
    for theme_block in (_block(":root"), _block(':root[data-theme="light"]')):
        ink = _hex("--on-area", theme_block)
        for tok in ("--area-req", "--area-arc", "--area-fuse", "--ink-soft"):
            ratio = _contrast(ink, _hex(tok, theme_block))
            assert ratio >= 4.5, f"--on-area on {tok} is {ratio:.2f}:1"


if __name__ == "__main__":
    test_fonts_are_vendored()
    test_no_gradients_or_glow()
    test_no_emoji_in_ui()
    test_area_tokens_exist_and_pass_aa_on_cards()
    test_chip_text_passes_aa_on_every_chip_background()
    test_every_token_exists_in_both_themes()
    test_every_template_class_has_a_rule_or_a_reason()
    print("OK: design tokens")
