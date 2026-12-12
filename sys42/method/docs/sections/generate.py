"""Generate docs/sections/systems42-sections.svg, the overview of the req42, arc42 and
commons sections.

Usage: python3 docs/sections/generate.py          (systems42-sections.svg)
       python3 docs/sections/generate.py --wide   (systems42-sections-wide.svg)

--wide writes a flat variant, about 2.4:1, that fills the body of a 16:9 slide below
its title band: same grid and colours, lower and wider drawers with the id and the
title on one line, larger type, no legend.

The layout is a strict four-column grid: req42 and arc42 have the same arrangement (a
wide drawer on top, the tall drawer on the left column, three drawers on the right),
and C6 Decisions sits centred under both. Colours are the systems42.org tokens (systems42.org-site, _sass/_tokens.scss).
Every drawer's id and title is checked against the framework pages in
sys42/method/metamodel/frameworks/ before anything is written.
"""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
WIDE = '--wide' in sys.argv[1:]
OUT  = HERE / ('systems42-sections-wide.svg' if WIDE else 'systems42-sections.svg')

M  = 16    # outer margin
w  = 250 if WIDE else 170   # column width
g  = 12    # gutter between drawers
p  = 14    # cabinet inner padding
G  = 28    # gap between req42 and arc42 cabinets
h  = 44 if WIDE else 64     # drawer row height
HD = 40    # cabinet header height
V  = 16 if WIDE else 20     # vertical gap between cabinets / legend
# type sizes: cabinet name, cabinet subtitle, drawer id, drawer title, title line height
FS = dict(name=18, sub=14.5, did=12.5, title=16, lh=20) if WIDE else dict(name=16, sub=13, did=11.5, title=13.5, lh=16)

CW = 2*p + 2*w + g                 # cabinet width
W  = 2*M + 2*CW + G                # canvas width
# column x positions (left edges)
cx = [M+p, M+p+w+g, M+CW+G+p, M+CW+G+p+w+g]
def colspan(a, b):  # inclusive column span a..b
    return cx[a], cx[b]+w-cx[a]

top_y  = M
cab_h  = HD + 4*h + 3*g + p
row_y  = [top_y+HD + i*(h+g) for i in range(4)]
com_y  = top_y + cab_h + V
com_h  = HD + 2*h + g + p
crow_y = [com_y+HD + i*(h+g) for i in range(2)]
leg_y  = com_y + com_h + V
leg_h  = 40
H      = com_y + com_h + M if WIDE else leg_y + leg_h + M

# systems42.org tokens (_sass/_tokens.scss): fill = 100, ink = 700, border = 400 at 45% on white, dot = 400
C = {
  'req':  dict(fill='#E0FCF2', stroke='#A9E4D5', ink='#0F7F66', dot='#3FC4A2'),
  'arc':  dict(fill='#E4EFFF', stroke='#B4D4FE', ink='#1667C4', dot='#58A0FC'),
  'fuse': dict(fill='#E6F9FE', stroke='#A6E3EF', ink='#007B8F', dot='#39C0DB'),
}

# (id, lines, colour, x-span cols, y-row start, rows spanned, out_of_scope)
req = [
  ('R1', ['Vision & Goals'],               'req', (0,1), 0, 1, False),
  ('R2', ['Functional', 'Requirements'],   'req', (0,0), 1, 3, False),
  ('R3', ['Supporting', 'Models'],         'req', (1,1), 1, 1, False),
  ('R4', ['Resources &', 'Team(s)'],       'req', (1,1), 2, 1, False),
  ('R5', ['Roadmap'],                      'req', (1,1), 3, 1, False),
]
arc = [
  ('A1', ['Solution Strategy'],            'arc', (2,3), 0, 1, False),
  ('A2', ['Building Block', 'View'],       'arc', (2,2), 1, 3, False),
  ('A3', ['Deployment', 'View'],           'arc', (3,3), 1, 1, False),
  ('A4', ['Runtime View'],                 'arc', (3,3), 2, 1, False),
  ('A5', ['Crosscutting', 'Concepts'],     'arc', (3,3), 3, 1, False),
]
com = [
  ('C1', ['Scope & Context'],              'fuse', (0,0), 0, 1, False),
  ('C2', ['Quality Requirements'],         'fuse', (1,1), 0, 1, False),
  ('C3', ['Constraints'],                  'fuse', (2,2), 0, 1, False),
  ('C4', ['Stakeholders'],                 'fuse', (3,3), 0, 1, False),
  ('C5', ['Domain Terms'],                 'fuse', (0,0), 1, 1, False),
  ('C6', ['Decisions'],                    'fuse', (1,2), 1, 1, False),
  ('C7', ['Risks &', 'Assumptions'],       'fuse',(3,3), 1, 1, False),
]

def check_against_frameworks():
    known = {}
    for fw in sorted((ROOT / 'metamodel/frameworks').glob('framework.*.md')):
        for m in re.finditer(r'\{id: (\w+),.*?title: "([^"]+)"', fw.read_text()):
            known[m.group(1)] = m.group(2)
    problems = []
    for did, lines, *_ in req + arc + com:
        title = ' '.join(lines)
        if did not in known:
            problems.append(f'{did} is not a block in any framework page')
        elif known[did] != title:
            problems.append(f'{did}: graphic says "{title}", framework says "{known[did]}"')
    if problems:
        sys.exit('Graphic out of step with sys42/method/metamodel/frameworks:\n  ' + '\n  '.join(problems))

check_against_frameworks()

def esc(s): return s.replace('&', '&amp;')
o = []
o.append(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="'Atkinson Hyperlegible Next', 'Atkinson Hyperlegible', 'Helvetica Neue', Helvetica, Arial, sans-serif" role="img" aria-labelledby="s42-title s42-desc">
  <title id="s42-title">systems42 sections: req42, arc42 and commons</title>
  <desc id="s42-desc">Two cabinets with the same arrangement above a shared one. req42 (problem space): R1 Vision &amp; Goals, R2 Functional Requirements, R3 Supporting Models, R4 Resources &amp; Team(s), R5 Roadmap. arc42 (solution space): A1 Solution Strategy, A2 Building Block View, A3 Deployment View, A4 Runtime View, A5 Crosscutting Concepts. R2 and A2, the central sections, are the tall drawers on the left of their cabinets. commons (shared by both): C1 Scope &amp; Context, C2 Quality Requirements, C3 Constraints, C4 Stakeholders, C5 Domain Terms, C6 Decisions, centred under both cabinets, C7 Risks &amp; Assumptions. Colour: green = req42 requirements, blue = arc42 architecture, teal = common to both.</desc>
  <rect width="{W}" height="{H}" fill="#F5F8FB"/>''')

def cabinet(x, y, wd, ht, name, sub, k):
    o.append(f'  <rect x="{x}" y="{y}" width="{wd}" height="{ht}" rx="10" fill="#FFFFFF" stroke="#D6DFEA"/>')
    o.append(f'  <circle cx="{x+p+6}" cy="{y+21}" r="6" fill="{C[k]["dot"]}"/>')
    o.append(f'  <text x="{x+p+20}" y="{y+26}" font-size="{FS["name"]}" fill="#15213A"><tspan font-weight="bold">{name}</tspan><tspan fill="#55657C" font-size="{FS["sub"]}" dx="8">{sub}</tspan></text>')

def drawer(d, rows):
    did, lines, col, (a,b), r, span, oos = d
    x, wd = colspan(a, b)
    y = rows[r]
    ht = span*h + (span-1)*g
    c = C[col]
    dash = ' stroke-dasharray="5 4"' if oos else ''
    op = ' opacity="0.5"' if oos else ''
    o.append(f'  <g{op}>')
    o.append(f'    <rect x="{x}" y="{y}" width="{wd}" height="{ht}" rx="6" fill="{c["fill"]}" stroke="{c["stroke"]}" stroke-width="1.2"{dash}/>')
    mid = x + wd/2
    lh = FS['lh']
    if WIDE:
        # id and title share the row's baseline; only the tall drawers keep two lines
        if span == 1: lines = [' '.join(lines)]
        did_y = y + h/2 + 5.5
        base = y + ht/2 - (len(lines)-1)*lh/2 + 5.5
    else:
        # title block centred in the area below the badge strip
        did_y = y + 19
        area_top = y + 24
        cy = area_top + (y+ht - area_top)/2
        base = cy - (len(lines)-1)*lh/2 + 4.5
    o.append(f'    <text x="{x+10}" y="{did_y:g}" font-family="ui-monospace, \'SF Mono\', Menlo, Consolas, monospace" font-size="{FS["did"]}" font-weight="600" fill="{c["ink"]}">{did}</text>')
    tsp = ''.join(f'<tspan x="{mid}" y="{base+i*lh:.1f}">{esc(t)}</tspan>' for i,t in enumerate(lines))
    o.append(f'    <text font-size="{FS["title"]}" font-weight="600" fill="{c["ink"]}" text-anchor="middle">{tsp}</text>')
    o.append('  </g>')

cabinet(M, top_y, CW, cab_h, 'req42', 'Requirements', 'req')
cabinet(M+CW+G, top_y, CW, cab_h, 'arc42', 'Architecture', 'arc')
cabinet(M, com_y, 2*CW+G, com_h, 'commons', 'Shared by req42 and arc42', 'fuse')
for d in req+arc: drawer(d, row_y)
for d in com: drawer(d, crow_y)

# legend: one row on the four columns (the wide variant has none; its cabinet headers say the same)
if not WIDE:
    o.append('  <g font-size="12.5" fill="#15213A">')
    ly = leg_y + 14
    items = [(0,'req','req42, requirements',False),(1,'arc','arc42, architecture',False),(2,'fuse','common to both',False)]
    for col, k, label, oos in items:
        c = C[k]; x = cx[col]
        extra = ' stroke-dasharray="4 3" opacity="0.5"' if oos else ''
        o.append(f'    <rect x="{x}" y="{ly}" width="20" height="14" rx="3" fill="{c["fill"]}" stroke="{c["dot"]}"{extra}/>')
        o.append(f'    <text x="{x+28}" y="{ly+11}">{esc(label)}</text>')
    o.append('  </g>')
o.append('</svg>')
OUT.write_text('\n'.join(o) + '\n')
print(f'wrote {OUT.relative_to(ROOT)} ({W}x{H})')
