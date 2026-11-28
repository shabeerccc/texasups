#!/usr/bin/env python3
"""Publish helper for the Tech, Space & Energy Journal (static site, no build step).

The site itself stays plain HTML. This script only writes those HTML files so every brief
lands in all the right places the same way.

  python3 tools/publish.py draft  SPEC.json            # write briefs/<slug>.html, "Verification pending", linked from nowhere
  python3 tools/publish.py publish SPEC.json --verified YYYY-MM-DD   # rewrite page as Verified, then reindex
  python3 tools/publish.py reindex                     # rebuild every list from the verified brief pages

Only run `publish` after a clean Stage 2 verification pass (see CLAUDE.md).

SPEC.json fields:
  slug       "YYYY-MM-DD-short-slug" (date = publication date)
  date       "YYYY-MM-DD"
  title      headline (number + consequence verb)
  dek        one sentence under the headline (also the meta description)
  card       1–2 sentences for the cards on index pages
  mins       reading time in minutes (int)
  layers     list of layer slugs, first one is the primary
  maps       [[layer_slug, "why it maps here, one line"], ...]
  mech       [[title, url, publisher, "Mon D, YYYY"], ...]   sources on the mechanism
  opp        [[title, url, publisher, "Mon D, YYYY"], ...]   sources on the opportunity
  body_html  the article sections (What happened / How it actually works / The opportunity,
             with any <aside class="analysis">), as HTML. Maps to, Sources, follow box and
             disclosure are added by this script.
  published  optional ISO timestamp used for ordering (defaults to now, UTC)
"""
import datetime, email.utils, glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://shabeerccc.github.io/texasups/"
LAYERS = ["reservoir", "pumping-station", "mains", "water-tower", "treatment", "tap", "regulation", "financial-plumbing"]
PLAIN = {"reservoir": "Power &amp; money", "pumping-station": "Chips &amp; factories", "mains": "Grid, cables &amp; satellites",
         "water-tower": "Data centers &amp; clouds", "treatment": "AI models", "tap": "Apps, cars &amp; robots",
         "regulation": "Rules &amp; regulators", "financial-plumbing": "Money flows"}
PIPE = {"reservoir": "Reservoir", "pumping-station": "Pumping Station", "mains": "Mains", "water-tower": "Water Tower",
        "treatment": "Treatment", "tap": "Tap", "regulation": "Regulation", "financial-plumbing": "Financial Plumbing"}
X_URL = "https://x.com/shabeerdreams"
XICON = '<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.9 2H22l-6.8 7.8L23 22h-6.2l-4.8-6.3L6.4 22H3.3l7.3-8.3L1 2h6.3l4.4 5.8L18.9 2zm-1.1 18h1.7L6.3 3.9H4.5L17.8 20z"/></svg>'
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>'


def path(*p): return os.path.join(ROOT, *p)
def read(p): return open(path(p), encoding="utf-8").read()
def write(p, s): open(path(p), "w", encoding="utf-8").write(s)
def tagcls(s): return " reg" if s == "regulation" else (" fin" if s == "financial-plumbing" else "")
def date_h(d): return datetime.date.fromisoformat(d).strftime("%b %-d, %Y")


def check_spec(spec):
    need = ["slug", "date", "title", "dek", "card", "mins", "layers", "maps", "mech", "opp", "body_html"]
    missing = [k for k in need if k not in spec]
    if missing: sys.exit(f"spec missing: {missing}")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-[a-z0-9-]+", spec["slug"]): sys.exit("slug must be YYYY-MM-DD-short-slug")
    bad = [l for l in spec["layers"] if l not in LAYERS]
    if bad: sys.exit(f"unknown layers: {bad}")


def srcs(lst):
    return "\n".join(f'        <li><a href="{html.escape(u)}">{t}</a>, {p} <span class="src-date">· {d}</span></li>' for t, u, p, d in lst)


def build_page(spec, verified):
    T = read("briefs/_template.html")
    T = re.sub(r"<!-- TEMPLATE:.*?-->\n", "", T, flags=re.S)
    title_attr = html.escape(html.unescape(spec["title"]), quote=True)
    dek_attr = html.escape(html.unescape(re.sub("<[^>]+>", "", spec["dek"])), quote=True)
    T = T.replace("[HEADLINE] · ", f"{title_attr} · ").replace('content="[HEADLINE]', f'content="{title_attr}')
    T = T.replace("[One-sentence description for search and social.]", dek_attr)
    T = T.replace("briefs/[YYYY-MM-DD-slug].html", f'briefs/{spec["slug"]}.html')
    T = T.replace('content="[YYYY-MM-DD]"', f'content="{spec["date"]}"')
    head, rest = T.split('<main id="main">', 1)
    _, tail = rest.split("</main>", 1)
    meta = {k: spec[k] for k in ("slug", "date", "title", "card", "mins", "layers")}
    meta["published"] = spec.get("published") or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    meta["verified"] = verified or ""
    l0 = spec["layers"][0]
    tags = "\n".join(f'        <a class="tag{tagcls(l)}" href="../layers/{l}.html">{PLAIN[l]}</a>' for l in spec["layers"])
    ver = f'<span class="verified">{CHECK}Verified {verified}</span>' if verified else "<span>Verification pending</span>"
    maps = "\n".join(f'      <a href="../layers/{l}.html"><strong>{PLAIN[l]} <em class="meta">{PIPE[l]}</em></strong><span>{why}</span></a>' for l, why in spec["maps"])
    main = f'''<main id="main">
<script type="application/json" id="post-meta">{json.dumps(meta, ensure_ascii=False)}</script>
<article>
  <header class="article-head">
    <div class="wrap">
      <div class="crumbs"><a href="index.html">Daily briefs</a> / {PLAIN[l0]}</div>
      <div class="tags">
{tags}
        <span class="tag type">Daily brief</span>
      </div>
      <h1>{spec["title"]}</h1>
      <p class="dek">{spec["dek"]}</p>
      <div class="byline">
        <time datetime="{spec["date"]}">{date_h(spec["date"])}</time>
        <span>{spec["mins"]} min read</span>
        {ver}
      </div>
    </div>
  </header>
  <div class="article-body">
{spec["body_html"].rstrip()}

    <h2>Maps to</h2>
    <div class="maps-to">
{maps}
    </div>

    <h2>Sources</h2>
    <div class="sources">
      <section><h3>On the mechanism</h3><ol>
{srcs(spec["mech"])}
      </ol></section>
      <section><h3>On the opportunity</h3><ol>
{srcs(spec["opp"])}
      </ol></section>
    </div>
    <aside class="follow-box"><div><strong>Get the next brief first</strong><span>Space Techie posts each new brief and episode on X.</span></div><a class="btn btn-primary btn-x" href="{X_URL}" rel="noopener">{XICON}Follow on X</a></aside>
    <p class="disclosure">Analysis and explanation only, not investment advice. Checked against every cited source by an independent verification pass before publishing. Spot an error? It gets corrected and noted here.</p>
  </div>
</article>
</main>'''
    write(f'briefs/{spec["slug"]}.html', head + main + tail)
    return meta


def load_posts():
    posts = []
    for f in glob.glob(path("briefs", "*.html")):
        name = os.path.basename(f)
        if name.startswith("_") or name == "index.html": continue
        m = re.search(r'<script type="application/json" id="post-meta">(.*?)</script>', open(f, encoding="utf-8").read(), re.S)
        if not m: continue
        meta = json.loads(m.group(1))
        if meta.get("verified"): posts.append(meta)
    return sorted(posts, key=lambda p: p["published"], reverse=True)


def card(p, prefix):
    tags = "".join(f'<a class="tag{tagcls(l)}" href="{prefix}layers/{l}.html">{PLAIN[l]}</a>' for l in p["layers"])
    return f'''      <article class="card" data-layers="{" ".join(p["layers"])}">
        <div class="tags">{tags}</div>
        <h3><a href="{prefix}briefs/{p["slug"]}.html">{p["title"]}</a></h3>
        <p>{p["card"]}</p>
        <div class="card-meta"><time datetime="{p["date"]}">{date_h(p["date"])}</time><span>{p["mins"]} min</span></div>
      </article>'''


def between(s, start, end, inner):
    pat = rf"(<!-- {start}[^>]*-->).*?(\n\s*<!-- {end} -->)"
    s2, k = re.subn(pat, lambda m: m.group(1) + "\n" + inner + m.group(2), s, flags=re.S)
    if k != 1: sys.exit(f"marker {start} not found exactly once")
    return s2


def reindex():
    posts = load_posts()
    # home: 6 newest
    s = read("index.html")
    if posts:
        s = between(s, "BRIEFS:START", "BRIEFS:END", '    <div class="grid">\n' + "\n".join(card(p, "") for p in posts[:6]) + "\n    </div>")
    # map counts + latest story per stage
    for l in LAYERS:
        mine = [p for p in posts if l in p["layers"]]
        badge = (f'<span class="node-count">{len(mine)} {"story" if len(mine) == 1 else "stories"}</span>' if mine
                 else '<span class="node-count none">Coming soon</span>')
        s = re.sub(rf'(<a [^>]*data-select="{l}"[^>]*>.*?)<span class="node-count[^"]*">[^<]*</span>', lambda m: m.group(1) + badge, s, count=1, flags=re.S)
        latest = (f'<a class="detail-story" href="briefs/{mine[0]["slug"]}.html"><span>Latest story</span>{mine[0]["title"]}</a>' if mine
                  else '<div class="detail-story none"><span>Latest story</span>No verified brief yet. The first one is on the way.</div>')
        s = re.sub(rf'(<div class="map-detail-panel" data-panel="{l}"[^>]*>.*?)(<a class="detail-story"[^>]*>.*?</a>|<div class="detail-story none">.*?</div>)',
                   lambda m: m.group(1) + latest, s, count=1, flags=re.S)
    write("index.html", s)
    # briefs index: all, newest first
    s = read("briefs/index.html")
    s = between(s, "BRIEFS:START", "BRIEFS:END", '    <div class="grid" data-filterable>\n' + "\n".join(card(p, "../") for p in posts) +
                '\n    </div>\n    <div class="empty" data-empty' + (" hidden" if posts else "") +
                '><h3>Nothing in this layer yet</h3><p>Try another layer, or check back tomorrow.</p></div>')
    write("briefs/index.html", s)
    # layer hubs
    for l in LAYERS:
        mine = [p for p in posts if l in p["layers"]]
        inner = ('      <div class="grid">\n' + "\n".join(card(p, "../") for p in mine) + "\n      </div>") if mine else (
            f'      <div class="empty">\n        <h3>No verified posts here yet</h3>\n        <p>Briefs and deep dives tagged {PLAIN[l]} will appear here once they pass verification.</p>\n      </div>')
        write(f"layers/{l}.html", between(read(f"layers/{l}.html"), "POSTS:START", "POSTS:END", inner))
    # RSS
    items = ""
    for p in posts:
        dt = email.utils.format_datetime(datetime.datetime.fromisoformat(p["published"].replace("Z", "+00:00")))
        t = html.escape(html.unescape(p["title"])); d = html.escape(html.unescape(re.sub("<[^>]+>", "", p["card"])))
        u = f'{BASE}briefs/{p["slug"]}.html'
        items += f"  <item>\n    <title>{t}</title>\n    <link>{u}</link>\n    <guid>{u}</guid>\n    <pubDate>{dt}</pubDate>\n    <description>{d}</description>\n  </item>\n"
    s = read("feed.xml")
    s = re.sub(r"(  <!-- ITEMS: newest first -->\n).*?(</channel>)", lambda m: m.group(1) + items + m.group(2), s, flags=re.S)
    write("feed.xml", s)
    # sitemap
    urls = ["index.html", "briefs/index.html", "deep-dives/index.html", "about.html"] + [f"layers/{l}.html" for l in LAYERS]
    body = "".join(f"  <url><loc>{BASE}{u}</loc></url>\n" for u in urls)
    body += "".join(f'  <url><loc>{BASE}briefs/{p["slug"]}.html</loc><lastmod>{p["date"]}</lastmod></url>\n' for p in posts)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n")
    print(f"reindexed {len(posts)} verified briefs")


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "reindex": return reindex()
    if cmd in ("draft", "publish"):
        if len(sys.argv) < 3: sys.exit(__doc__)
        spec = json.load(open(sys.argv[2], encoding="utf-8")); check_spec(spec)
        verified = ""
        if cmd == "publish":
            if "--verified" not in sys.argv: sys.exit("publish needs --verified YYYY-MM-DD (only after a clean Stage 2 pass)")
            verified = sys.argv[sys.argv.index("--verified") + 1]
            datetime.date.fromisoformat(verified)
        build_page(spec, verified)
        print(("published " if verified else "drafted ") + f'briefs/{spec["slug"]}.html')
        if verified: reindex()
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
