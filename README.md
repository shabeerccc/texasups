# AI Stack: companion website

Static companion site for the AI Stack YouTube series: AI infrastructure, SpaceX, Tesla and
physical robotics, organized around an 8-layer "water-pipe" map of the AI ecosystem.

- Plain HTML/CSS plus a little vanilla JS. No framework and no build step.
- Served by GitHub Pages. During the test window Pages serves the
  `claude/dazzling-shannon-13zh11` branch.
- Editorial rules, data sources and the two-stage publish pipeline are in [`CLAUDE.md`](CLAUDE.md).

## Layout

| Path | What |
| --- | --- |
| `index.html` | Home: hero, clickable pipe map, latest briefs, deep dives |
| `layers/*.html` | One hub per layer (6 main + Regulation + Financial Plumbing) |
| `briefs/` | Daily briefs index and `_template.html` |
| `deep-dives/` | Video companion index and `_template.html` |
| `about.html` | Method: template, verification, no-investment-content policy |
| `assets/` | `css/site.css` (all design tokens), `js/site.js`, `img/` |
| `feed.xml`, `sitemap.xml`, `robots.txt` | RSS, sitemap, crawler rules |
