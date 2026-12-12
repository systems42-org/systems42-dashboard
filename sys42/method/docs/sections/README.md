# systems42 sections graphic

`systems42-sections.svg` shows the seventeen sections of a systems42 spec: five from
req42, five from arc42 and seven shared in commons. `systems42-sections.png` is the
same picture at 2x, for slides and flyers.

![systems42 sections](systems42-sections.svg)

## Change it

Edit `generate.py`, then run it from the repository root:

```
python3 sys42/method/docs/sections/generate.py
rsvg-convert -w 1640 sys42/method/docs/sections/systems42-sections.svg -o sys42/method/docs/sections/systems42-sections.png
```

For a 16:9 slide with a title band, use the wide variant (1140 x 468, about 2.4:1).
It has the same grid and colours, lower and wider drawers with id and title on one
line, larger type and no legend:

```
python3 sys42/method/docs/sections/generate.py --wide
rsvg-convert -w 2280 sys42/method/docs/sections/systems42-sections-wide.svg -o sys42/method/docs/sections/systems42-sections-wide.png
```

The script refuses to write the SVG if a drawer's id or title differs from the
framework pages in `sys42/method/metamodel/frameworks/` (`fw-req42`, `fw-arc42`,
`fw-commons`). Those pages are the source of truth; change them first.

## Layout and colour

- Everything sits on one four-column grid. The legend uses the same columns.
- req42 and arc42 have the same arrangement: a wide drawer on top, the tall drawer
  (R2, A2) on the left column, three drawers on the right column.
- C6 Decisions spans the two middle columns, so it sits centred under both cabinets.
- Colours are the systems42.org tokens (`_sass/_tokens.scss` in the website
  repository): green for req42, blue for arc42, teal (`fuse`) for commons.
  Fill, text and border use the same shades as the section cards on the website.

## Where it is used

Each place below copies the layout or a picture of it. When the layout changes,
update all of them in the same round:

- **Dashboard help page:** `dashboard/static/systems42-sections.svg`
  in systems42-dashboard, synced from here. A wiki shows it only after a dashboard
  release that contains it *and* a `dashboard_version:` pin in that wiki's
  `sys42/sys42.yaml` naming that release (systems42, shop-example, …).
- **Website home page:** built from `_data/sections.yml` (ids, titles, group names,
  subtitles) with the layout in CSS, `grid-template-areas` in `_sass/_home.scss`, so
  it follows the site's light and dark themes. The arrangement there is written by
  hand; keep it equal to `generate.py`.
- **Website blog posts:** screenshots of the dashboard (for example
  `assets/img/blog/dashboard-home*.webp`) show the sections as they were. Retake
  them from the live demo when ids or titles change.
- Slides, flyers and other material outside the repositories.
