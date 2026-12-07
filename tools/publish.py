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
  why        "Why it matters": 1–2 plain sentences (HTML, no links) on what the news changes, using
             only facts the body states and cites. Required for briefs dated 2026-12-08 or later;
             shown in a box at the top of the article.
  published  optional ISO timestamp used for ordering (defaults to now, UTC)
  topics     optional list of topic slugs from TOPICS below (feeds "Trending now"; add a new
             topic to TOPICS when no existing one fits)
  connects   optional list of links to OTHER verified briefs, shown as "How this connects":
             [{"slug": "...", "dir": "upstream|downstream|same|related", "why": "one sentence",
               "analysis": true}]   (analysis=true labels the link as our own inference;
             reindex adds the reverse link to the other brief automatically)

Weekly "State of the pipe" (fully automatic during the test window; the take section only
appears when the owner supplies take_html, and is never written for them):

  python3 tools/publish.py weekly-draft   WEEKLY_SPEC.json
  python3 tools/publish.py weekly-publish WEEKLY_SPEC.json --verified YYYY-MM-DD

WEEKLY_SPEC.json fields: slug ("YYYY-MM-DD-state-of-the-pipe"), date, title, dek, week_label,
  thread_html (the paragraph tying the week together), sections [{"layer": slug, "html": ...}]
  in pipe order, briefs [slugs of that week's verified briefs], take_html (optional: the owner's
  own words only; leave empty and the section is omitted).
"""
from collections import defaultdict
import datetime, email.utils, glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://txsejournal.com/"
LAYERS = ["reservoir", "pumping-station", "mains", "water-tower", "treatment", "tap", "regulation", "financial-plumbing"]
PLAIN = {"reservoir": "Power &amp; money", "pumping-station": "Chips &amp; factories", "mains": "Grid, cables &amp; satellites",
         "water-tower": "Data centers &amp; clouds", "treatment": "AI models", "tap": "Apps, cars &amp; robots",
         "regulation": "Rules &amp; regulators", "financial-plumbing": "Money flows"}
PIPE = {"reservoir": "Reservoir", "pumping-station": "Pumping Station", "mains": "Mains", "water-tower": "Water Tower",
        "treatment": "Treatment", "tap": "Tap", "regulation": "Regulation", "financial-plumbing": "Financial Plumbing"}
# Reader topics for "Trending now" (home hero + briefs index). Slug -> label. Trending = the topics
# with the most verified stories in the last TREND_DAYS, newer stories weighted higher.
TOPICS = {"ai-power": "AI &amp; electricity", "memory": "Memory &amp; RAM prices", "space-data-centers": "Data centers in space",
          "satellite-phones": "Phones via satellite", "spacex": "SpaceX", "starlink": "Starlink &amp; broadband",
          "tesla": "Tesla", "robots": "Robots", "pc-chips": "PC chips", "chips": "AI chips", "optics": "Light &amp; networking",
          "gas-turbines": "Gas turbines", "texas": "Texas", "transformers": "Grid equipment", "ai-cloud": "AI cloud &amp; compute"}
# Company pages: a brief whose topics touch one of these sets gets a link card to the company page.
COMPANY_LINKS = [("spacex", "SpaceX", {"spacex", "starlink", "satellite-phones", "space-data-centers"})]
# Area pages (technology/, space/, energy/): reader-facing groups of topics, rebuilt on every reindex
# from verified briefs only. Keep the topic lists in step with AREAS in assets/js/site.js.
AREAS = {
    "technology": {"name": "Technology", "h1": "Technology: the chips, memory and networks AI runs on",
                   "short": "AI, chips &amp; data centers",
                   "desc": "How AI hardware works and who builds it: AI and PC chips, memory, optical links, AI clouds and robots, with the engineering in real numbers and every source linked.",
                   "lede": "How AI hardware actually works and who builds it: AI and PC chips, memory, optical links and networking, the clouds that rent out computing, and the robots and cars at the end of the line. Every story shows the engineering in real numbers and links its sources.",
                   "topics": ["chips", "pc-chips", "memory", "optics", "ai-cloud", "robots"],
                   "layers": ["pumping-station", "water-tower", "treatment", "tap"], "companies": []},
    "space": {"name": "Space", "h1": "Space: SpaceX, Starlink and computing in orbit",
              "short": "SpaceX &amp; satellites",
              "desc": "The satellites, spectrum and rules behind the space economy: Starlink broadband, phones that connect to satellites and data centers in orbit, with every source linked.",
              "lede": "The satellites, spectrum and rules behind the space economy: Starlink broadband, phones that connect straight to satellites, plans for data centers in orbit, and the regulators who sign off on them. Every story shows the engineering in real numbers and links its sources.",
              "topics": ["spacex", "starlink", "satellite-phones", "space-data-centers"],
              "layers": ["mains", "water-tower", "regulation"], "companies": [("spacex", "SpaceX")]},
    "energy": {"name": "Energy", "h1": "Energy: the power plants and grids behind AI",
               "short": "power, grids &amp; turbines",
               "desc": "Where the electricity for AI comes from and what it costs: data-center demand, gas turbines, transformers, grid hookups and electric bills, with every source linked.",
               "lede": "Where the electricity for AI comes from and what it costs: power demand from data centers, gas turbines and fuel cells, transformers and grid hookups, and what it all means for electric bills. Every story shows the engineering in real numbers and links its sources.",
               "topics": ["ai-power", "gas-turbines", "transformers"],
               "layers": ["reservoir", "mains", "regulation"], "companies": []},
}
WHY_FROM = "2026-12-08"  # briefs from this date on must carry a "why" (Why it matters) line
TREND_DAYS, TREND_MAX = 14, 8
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
    bad = [t for t in spec.get("topics", []) if t not in TOPICS]
    if bad: sys.exit(f"unknown topics (add them to TOPICS first): {bad}")
    if spec["date"] >= WHY_FROM and not spec.get("why", "").strip():
        sys.exit(f'spec missing "why" (Why it matters), required for briefs dated {WHY_FROM} or later')


def article_ld(headline, description, url, published, kind="NewsArticle"):
    org = {"@type": "NewsMediaOrganization", "name": "Tech, Space & Energy Journal", "url": BASE,
           "logo": {"@type": "ImageObject", "url": BASE + "assets/img/logo-512.png", "width": 512, "height": 512}}
    ld = {"@context": "https://schema.org", "@type": kind,
          "headline": html.unescape(re.sub("<[^>]+>", "", headline))[:110],
          "description": html.unescape(re.sub("<[^>]+>", "", description)),
          "datePublished": published, "dateModified": published,
          "author": org, "publisher": org, "mainEntityOfPage": url,
          "image": [BASE + "assets/img/og-default.png"], "isAccessibleForFree": True}
    return '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n'


def srcs(lst):
    return "\n".join(f'        <li><a href="{html.escape(u)}">{t}</a>, {p} <span class="src-date">· {d}</span></li>' for t, u, p, d in lst)


REV = {"upstream": "downstream", "downstream": "upstream", "same": "same", "related": "related"}
DIRLABEL = {"upstream": "⬆ Upstream", "downstream": "⬇ Downstream", "same": "↔ Same layer", "related": "↔ Related"}


def connects_html(items, by_slug):
    rows, seen = [], set()
    for c in items:
        t = by_slug.get(c["slug"])
        if not t or c["slug"] in seen: continue
        seen.add(c["slug"])
        tag = '<em class="connect-analysis">Our analysis</em>' if c.get("analysis", True) else ""
        rows.append(f'      <a class="connect" href="{t["slug"]}.html"><span class="connect-dir">{DIRLABEL[c["dir"]]}</span>'
                    f'<strong>{t["title"]}</strong><span class="connect-why">{c["why"]}</span>{tag}</a>')
    if not rows: return ""
    return "\n    <h2>How this connects</h2>\n    <div class=\"connects\">\n" + "\n".join(rows) + "\n    </div>\n"


def why_html(spec):
    w = spec.get("why", "").strip()
    return f'    <div class="why-matters"><h2>Why it matters</h2><p>{w}</p></div>\n\n' if w else ""


def build_page(spec, verified, incoming=None, published=None, by_slug=None):
    if by_slug is None: by_slug = {p["slug"]: p for p in load_posts()}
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
    meta["topics"] = list(spec.get("topics", []))
    meta["published"] = published or spec.get("published") or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    meta["verified"] = verified or ""
    l0 = spec["layers"][0]
    tags = "\n".join(f'        <a class="tag{tagcls(l)}" href="../layers/{l}.html">{PLAIN[l]}</a>' for l in spec["layers"])
    ver = f'<span class="verified">{CHECK}Verified {verified}</span>' if verified else "<span>Verification pending</span>"
    maps = "\n".join(f'      <a href="../layers/{l}.html"><strong>{PLAIN[l]} <em class="meta">{PIPE[l]}</em></strong><span>{why}</span></a>' for l, why in spec["maps"])
    for cslug, cname, ctopics in COMPANY_LINKS:
        if ctopics & set(spec.get("topics", [])):
            maps += (f'\n      <a class="company-link" href="../companies/{cslug}.html"><strong>{cname} across the pipe <em class="meta">Company page</em></strong>'
                     f'<span>Where {cname} sits on every stage, with every brief about it</span></a>')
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
{why_html(spec)}{spec["body_html"].rstrip()}

    <h2>Maps to</h2>
    <div class="maps-to">
{maps}
    </div>
{connects_html(list(spec.get("connects", [])) + list(incoming or []), by_slug)}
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
    <p class="disclosure">Analysis and explanation only, not investment advice. Checked against every cited source by an independent verification pass before publishing. Spot an error? <a href="../about.html#contact">Tell us</a> and it gets corrected and noted here.</p>
  </div>
</article>
</main>'''
    head = head.replace("</head>", article_ld(spec["title"], spec["dek"], f'{BASE}briefs/{spec["slug"]}.html', meta["published"]) + "</head>", 1)
    write(f'briefs/{spec["slug"]}.html', head + main + tail)
    return meta


def load_posts(folder="briefs"):
    posts = []
    for f in glob.glob(path(folder, "*.html")):
        name = os.path.basename(f)
        if name.startswith("_") or name == "index.html": continue
        m = re.search(r'<script type="application/json" id="post-meta">(.*?)</script>', open(f, encoding="utf-8").read(), re.S)
        if not m: continue
        meta = json.loads(m.group(1))
        if meta.get("verified"): posts.append(meta)
    return sorted(posts, key=lambda p: p["published"], reverse=True)


def card(p, prefix):
    tags = "".join(f'<a class="tag{tagcls(l)}" href="{prefix}layers/{l}.html">{PLAIN[l]}</a>' for l in p["layers"])
    return f'''      <article class="card" data-layers="{" ".join(p["layers"])}" data-topics="{" ".join(p.get("topics", []))}">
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


def specs_by_slug(folder="content/briefs"):
    out = {}
    for f in glob.glob(path(folder, "*.json")):
        sp = json.load(open(f, encoding="utf-8")); out[sp["slug"]] = sp
    return out


def rebuild_links(posts):
    by_slug = {p["slug"]: p for p in posts}
    specs = specs_by_slug()
    incoming = defaultdict(list)
    for sp in specs.values():
        if sp["slug"] not in by_slug: continue
        for c in sp.get("connects", []):
            if c["slug"] in by_slug:
                incoming[c["slug"]].append({"slug": sp["slug"], "dir": REV[c["dir"]], "why": c["why"], "analysis": c.get("analysis", True)})
    for slug, p in by_slug.items():
        if slug in specs:
            build_page(specs[slug], p["verified"], incoming=incoming[slug], published=p["published"], by_slug=by_slug)


def weekly_card(w, prefix, feature=False):
    cls = "card card-feature weekly-card" if feature else "card weekly-card"
    return f'''      <article class="{cls}">
        <div><div class="tags"><span class="tag">State of the pipe</span><span class="tag type">{w.get("week_label", "")}</span></div>
        <h3><a href="{prefix}weekly/{w["slug"]}.html">{w["title"]}</a></h3>
        <p>{w["dek"]}</p>
        <div class="card-meta"><time datetime="{w["date"]}">{date_h(w["date"])}</time><span>Weekly</span></div></div>
      </article>'''


def recent(posts):
    today = max([datetime.date.today()] + [datetime.date.fromisoformat(p["date"]) for p in posts])
    return [(p, (today - datetime.date.fromisoformat(p["date"])).days) for p in posts
            if (today - datetime.date.fromisoformat(p["date"])).days <= TREND_DAYS]


def flow_html(posts, layer):
    """Topics 'flowing' through one stage: topics of recent stories on that stage (map panel)."""
    score, count = defaultdict(float), defaultdict(int)
    for p, age in recent(posts):
        if layer not in p["layers"]: continue
        for t in p.get("topics", []):
            if t in TOPICS: score[t] += 1 / (1 + age / 7); count[t] += 1
    top = sorted(score, key=lambda t: (-score[t], TOPICS[t]))[:3]
    if not top: return ""
    links = " · ".join(f'<a href="briefs/index.html?topic={t}" title="{count[t]} {"story" if count[t] == 1 else "stories"} in the last two weeks">{TOPICS[t]}</a>' for t in top)
    return f'<p class="detail-flow"><span>Flowing now</span>{links}</p>'


def trending_html(posts, prefix):
    today = max([datetime.date.today()] + [datetime.date.fromisoformat(p["date"]) for p in posts])
    score, count = defaultdict(float), defaultdict(int)
    for p in posts:
        age = (today - datetime.date.fromisoformat(p["date"])).days
        if age > TREND_DAYS: continue
        for t in p.get("topics", []):
            if t in TOPICS: score[t] += 1 / (1 + age / 7); count[t] += 1
    top = sorted(score, key=lambda t: (-score[t], -count[t], TOPICS[t]))[:5]
    if not top: return '    <p class="flow-line" hidden></p>'
    links = '<span class="flow-sep" aria-hidden="true">·</span>'.join(
        f'<a class="trend" href="{prefix}briefs/index.html?topic={t}" data-topic="{t}" title="{count[t]} {"story" if count[t] == 1 else "stories"} in the last two weeks">{TOPICS[t]}</a>' for t in top)
    return f'    <p class="flow-line"><span class="flow-label"><i aria-hidden="true"></i>Flowing now</span>{links}</p>'


def first_stat(slug):
    """The first key-number tile of a verified brief, verbatim: (number, label) or None."""
    m = re.search(r'<div class="stat"><b>(.*?)</b><span>(.*?)</span></div>', read(f"briefs/{slug}.html"), re.S)
    return m.groups() if m else None


def build_areas(posts):
    shell = read("layers/mains.html")
    head, rest = shell.split('<main id="main">', 1)
    _, tail = rest.split("</main>", 1)
    head = head.replace(' aria-current="page"', "")
    descs = {l: re.search(r'<meta name="description" content="([^"]*)"', read(f"layers/{l}.html")).group(1) for l in LAYERS}
    for key, a in AREAS.items():
        mine = [p for p in posts if set(a["topics"]) & set(p.get("topics", []))]
        title = f'{a["name"]}: {a["short"]} · Tech, Space &amp; Energy Journal'
        url = f"{BASE}{key}/"
        h = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", head)
        h = h.replace(f'data-section="{key}"', f'data-section="{key}" aria-current="page"', 1)
        h = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*"', lambda m: m.group(1) + a["desc"] + '"', h)
        h = re.sub(r'(<meta property="og:title" content=")[^"]*"', lambda m: m.group(1) + title + '"', h)
        h = re.sub(r'(<link rel="canonical" href=")[^"]*"', lambda m: m.group(1) + url + '"', h)
        h = re.sub(r'(<meta property="og:url" content=")[^"]*"', lambda m: m.group(1) + url + '"', h)
        ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": html.unescape(title), "url": url,
              "description": html.unescape(a["desc"]), "isPartOf": {"@type": "WebSite", "name": "Tech, Space & Energy Journal", "url": BASE},
              "mainEntity": {"@type": "ItemList", "itemListElement": [
                  {"@type": "ListItem", "position": i + 1, "url": f'{BASE}briefs/{p["slug"]}.html'} for i, p in enumerate(mine)]}}
        h = h.replace("</head>", f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n</head>', 1)
        stats = []
        for p in mine:
            st = first_stat(p["slug"])
            if st: stats.append(f'      <div class="stat"><b>{st[0]}</b><span>{st[1]}</span>'
                                f'<a class="stat-src" href="../briefs/{p["slug"]}.html">{p["title"]} <em>({datetime.date.fromisoformat(p["date"]).strftime("%b %-d")})</em></a></div>')
            if len(stats) == 4: break
        count = defaultdict(int)
        for p in mine:
            for t in p.get("topics", []):
                if t in a["topics"]: count[t] += 1
        chips = "".join(f'<a class="interest" href="../briefs/index.html?topic={t}">{TOPICS[t]}</a>' for t in a["topics"] if count[t])
        latest = f'{len(mine)} verified {"story" if len(mine) == 1 else "stories"}' + (f', latest {date_h(mine[0]["date"])}' if mine else "")
        stages = "\n".join(f'<li><a href="../layers/{l}.html"><strong>{PLAIN[l]}</strong></a>{descs[l]}</li>' for l in a["layers"])
        comps = "".join(f'<div class="panel key"><h3>Company page</h3><p><a href="../companies/{c}.html"><strong>{n} across the pipe →</strong></a><br>Where {n} sits on every stage, with every brief about it.</p></div>' for c, n in a["companies"])
        others = "".join(f'<li><a href="../{k}/"><strong>{o["name"]}</strong></a>{o["short"][0].upper() + o["short"][1:]}</li>' for k, o in AREAS.items() if k != key)
        grid = ('      <div class="grid">\n' + "\n".join(card(p, "../") for p in mine) + "\n      </div>") if mine else (
            '      <div class="empty"><h3>No verified stories here yet</h3><p>Stories land here once they pass verification.</p></div>')
        main = f'''<main id="main">
<section class="page-head">
  <div class="wrap">
    <div class="crumbs"><a href="../index.html">Home</a> / {a["name"]}</div>
    <span class="eyebrow">{a["name"]} · {latest}</span>
    <h1>{a["h1"]}</h1>
    <p>{a["lede"]}</p>
    <div class="interests" role="group" aria-label="Topics in {a["name"]}">{chips}</div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="section-head" style="margin-bottom:4px"><div><h2>Key numbers from our latest briefs</h2></div></div>
    <div class="stats area-stats">
{chr(10).join(stats)}
    </div>
  </div>
  <div class="wrap hub-grid">
    <div>
      <div class="section-head" style="margin-bottom:20px"><div><h2>Latest stories</h2></div></div>
{grid}
    </div>
    <aside>
      {comps}<div class="panel"><h3>Follow it through the pipe</h3><ul>{stages}</ul></div>
      <div class="panel"><h3>Also on the Journal</h3><ul>{others}</ul></div>
    </aside>
  </div>
</section>
</main>'''
        os.makedirs(path(key), exist_ok=True)
        write(f"{key}/index.html", h + main + tail)


def reindex():
    posts = load_posts()
    rebuild_links(posts)
    posts = load_posts()  # re-read: rebuilt pages carry the latest meta (e.g. topics)
    weeks = load_posts("weekly")
    s = read("index.html")
    inner = (weekly_card(weeks[0], "", True) if weeks else
             '    <div class="empty"><h3>The first State of the pipe lands on a Sunday</h3><p>Once a week we walk the whole pipe, from power to robots, and connect that week\'s stories, with a take from Space Techie.</p></div>')
    s = between(s, "WEEKLY:START", "WEEKLY:END", inner if not weeks else '    <div class="grid">\n' + inner + "\n    </div>")
    write("index.html", s)
    if os.path.exists(path("weekly", "index.html")):
        w = read("weekly/index.html")
        inner = ('    <div class="grid">\n' + "\n".join(weekly_card(x, "../") for x in weeks) + "\n    </div>") if weeks else (
            '    <div class="empty"><h3>The first issue lands on a Sunday</h3><p>Each week walks the pipe stage by stage, links that week\'s verified briefs, and ends with Space Techie\'s take.</p></div>')
        write("weekly/index.html", between(w, "WEEKLY:START", "WEEKLY:END", inner))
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
        n = sum(1 for p, _ in recent(posts) if l in p["layers"])
        tip = f' title="{n} new {"story" if n == 1 else "stories"} in the last two weeks"' if n else ""
        s = re.sub(rf'<li class="pipe-node(?: flowing)?"><a href="layers/{l}.html"', f'<li class="pipe-node{" flowing" if n else ""}"><a href="layers/{l}.html"', s, count=1)
        s = re.sub(rf'<button type="button" class="interest(?: flowing)?" data-select="{l}"(?: title="[^"]*")?>',
                   f'<button type="button" class="interest{" flowing" if n else ""}" data-select="{l}"{tip}>', s)
        flow = flow_html(posts, l)
        latest = (f'<a class="detail-story" href="briefs/{mine[0]["slug"]}.html"><span>Latest story</span>{mine[0]["title"]}</a>' if mine
                  else '<div class="detail-story none"><span>Latest story</span>No verified brief yet. The first one is on the way.</div>')
        s = re.sub(rf'(<div class="map-detail-panel" data-panel="{l}"[^>]*>.*?)(?:<p class="detail-flow">.*?</p>\s*)?(<a class="detail-story"[^>]*>.*?</a>|<div class="detail-story none">.*?</div>)',
                   lambda m: m.group(1) + (flow + "\n          " if flow else "") + latest, s, count=1, flags=re.S)
    if "TRENDING:START" in s: s = between(s, "TRENDING:START", "TRENDING:END", trending_html(posts, ""))
    write("index.html", s)
    # briefs index: all, newest first
    s = read("briefs/index.html")
    s = between(s, "TRENDING:START", "TRENDING:END", trending_html(posts, "../"))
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
    build_areas(posts)
    # RSS
    items = ""
    allitems = sorted([dict(p, _dir="briefs") for p in posts] + [dict(w, _dir="weekly", card=w["dek"]) for w in weeks],
                      key=lambda p: p["published"], reverse=True)
    for p in allitems:
        dt = email.utils.format_datetime(datetime.datetime.fromisoformat(p["published"].replace("Z", "+00:00")))
        t = html.escape(html.unescape(p["title"])); d = html.escape(html.unescape(re.sub("<[^>]+>", "", p["card"])))
        u = f'{BASE}{p["_dir"]}/{p["slug"]}.html'
        items += f"  <item>\n    <title>{t}</title>\n    <link>{u}</link>\n    <guid>{u}</guid>\n    <pubDate>{dt}</pubDate>\n    <description>{d}</description>\n  </item>\n"
    s = read("feed.xml")
    s = re.sub(r"(  <!-- ITEMS: newest first -->\n).*?(</channel>)", lambda m: m.group(1) + items + m.group(2), s, flags=re.S)
    write("feed.xml", s)
    # sitemap
    urls = ["index.html", "briefs/index.html", "weekly/index.html", "deep-dives/index.html", "about.html", "companies/index.html", "companies/spacex.html"] + [f"{k}/" for k in AREAS] + [f"layers/{l}.html" for l in LAYERS]
    body = "".join(f"  <url><loc>{BASE}{u}</loc></url>\n" for u in urls)
    body += "".join(f'  <url><loc>{BASE}briefs/{p["slug"]}.html</loc><lastmod>{p["date"]}</lastmod></url>\n' for p in posts)
    body += "".join(f'  <url><loc>{BASE}weekly/{w["slug"]}.html</loc><lastmod>{w["date"]}</lastmod></url>\n' for w in weeks)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n")
    print(f"reindexed {len(posts)} verified briefs, {len(weeks)} weekly issues")


def build_weekly(spec, verified):
    for k in ["slug", "date", "title", "dek", "week_label", "thread_html", "sections", "briefs"]:
        if k not in spec: sys.exit(f"weekly spec missing: {k}")
    by_slug = {p["slug"]: p for p in load_posts()}
    T = read("briefs/_template.html")
    T = re.sub(r"<!-- TEMPLATE:.*?-->\n", "", T, flags=re.S)
    title_attr = html.escape(html.unescape(spec["title"]), quote=True)
    dek_attr = html.escape(html.unescape(re.sub("<[^>]+>", "", spec["dek"])), quote=True)
    T = T.replace("[HEADLINE] · ", f"{title_attr} · ").replace('content="[HEADLINE]', f'content="{title_attr}')
    T = T.replace("[One-sentence description for search and social.]", dek_attr)
    T = T.replace("briefs/[YYYY-MM-DD-slug].html", f'weekly/{spec["slug"]}.html')
    T = T.replace('content="[YYYY-MM-DD]"', f'content="{spec["date"]}"')
    T = T.replace('href="../briefs/index.html" aria-current="page"', 'href="../briefs/index.html"').replace('href="../weekly/index.html"', 'href="../weekly/index.html" aria-current="page"')
    head, rest = T.split('<main id="main">', 1)
    _, tail = rest.split("</main>", 1)
    meta = {k: spec[k] for k in ("slug", "date", "title", "dek", "week_label")}
    meta["kind"] = "weekly"
    meta["published"] = spec.get("published") or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    meta["verified"] = verified or ""
    ver = f'<span class="verified">{CHECK}Verified {verified}</span>' if verified else "<span>Verification pending</span>"
    secs = "\n".join(f'''      <div class="week-layer"><h3><a href="../layers/{x["layer"]}.html">{PLAIN[x["layer"]]}</a> <em class="meta">{PIPE[x["layer"]]}</em></h3>
{x["html"]}
      </div>''' for x in spec["sections"])
    take = spec.get("take_html", "").strip()
    take_block = (f"\n    <h2>Space Techie's take</h2>\n    <aside class=\"take\"><span class=\"take-by\">Space Techie's take</span>\n{take}\n    </aside>\n" if take else "")
    blist = "\n".join(f'        <li><a href="../briefs/{b}.html">{by_slug[b]["title"]}</a></li>' for b in spec["briefs"] if b in by_slug)
    main = f'''<main id="main">
<script type="application/json" id="post-meta">{json.dumps(meta, ensure_ascii=False)}</script>
<article>
  <header class="article-head">
    <div class="wrap">
      <div class="crumbs"><a href="index.html">Weekly</a> / {spec["week_label"]}</div>
      <div class="tags"><span class="tag">State of the pipe</span><span class="tag type">{spec["week_label"]}</span></div>
      <h1>{spec["title"]}</h1>
      <p class="dek">{spec["dek"]}</p>
      <div class="byline">
        <time datetime="{spec["date"]}">{date_h(spec["date"])}</time>
        <span>Weekly</span>
        {ver}
      </div>
    </div>
  </header>
  <div class="article-body">
    <h2>The thread this week</h2>
{spec["thread_html"].rstrip()}

    <h2>Stage by stage</h2>
    <div class="week-layers">
{secs}
    </div>

{take_block}
    <h2>This week's briefs</h2>
    <ul class="week-briefs">
{blist}
    </ul>
    <aside class="follow-box"><div><strong>Get next week's issue first</strong><span>Space Techie posts each issue and episode on X.</span></div><a class="btn btn-primary btn-x" href="{X_URL}" rel="noopener">{XICON}Follow on X</a></aside>
    <p class="disclosure">Analysis and explanation only, not investment advice. Summaries are built from that week's verified briefs and checked by an independent verification pass before publishing.</p>
  </div>
</article>
</main>'''
    head = head.replace("</head>", article_ld(spec["title"], spec["dek"], f'{BASE}weekly/{spec["slug"]}.html', meta["published"]) + "</head>", 1)
    write(f'weekly/{spec["slug"]}.html', head + main + tail)


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "reindex": return reindex()
    if cmd in ("weekly-draft", "weekly-publish"):
        if len(sys.argv) < 3: sys.exit(__doc__)
        spec = json.load(open(sys.argv[2], encoding="utf-8"))
        verified = ""
        if cmd == "weekly-publish":
            if "--verified" not in sys.argv: sys.exit("weekly-publish needs --verified YYYY-MM-DD (only after a clean Stage 2 pass)")
            verified = sys.argv[sys.argv.index("--verified") + 1]; datetime.date.fromisoformat(verified)
        build_weekly(spec, verified)
        print(("published " if verified else "drafted ") + f'weekly/{spec["slug"]}.html')
        if verified: reindex()
        return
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
