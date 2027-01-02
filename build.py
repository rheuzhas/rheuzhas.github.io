#!/usr/bin/env python3
"""Builds the website into _site/. Needs only Python 3, no packages.

You should not need to edit this file. Edit instead:
  data/site.json          bio, email, highlights, open calls, profile links
  data/publications.csv   your papers (opens in Excel)
  data/tools.json         names and descriptions of the calculators
  pages/*.html            the calculators
"""
import csv, datetime, html, json, os, re, shutil
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "_site"
S = json.loads((ROOT / "data/site.json").read_text("utf-8"))
T = json.loads((ROOT / "data/tools.json").read_text("utf-8"))
with open(ROOT / "data/publications.csv", encoding="utf-8-sig", newline="") as f:
    PUBS = [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f) if (r.get("title") or "").strip()]
PREVIEW = bool(os.environ.get("PREVIEW"))
TODAY = datetime.date.today()
NOW = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")  # Google needs a time and time zone
NAME, DR, PHOTO = S["name"], "Dr " + S["name"], "images/sizheng-steven-zhao.jpg"
e = html.escape
TOPICS = {"axspa": "Axial spondyloarthritis", "psa": "Psoriatic arthritis and psoriasis", "ra": "Rheumatoid arthritis",
  "crystal": "Gout and crystal arthritis", "oa": "Osteoarthritis", "bone": "Osteoporosis and fracture",
  "pmr": "Polymyalgia rheumatica and vasculitis", "ctd": "Sarcoidosis, Sjögren’s and Raynaud’s",
  "pain": "Chronic pain and fibromyalgia", "cardiomet": "Diabetes and heart disease", "general": "Methods and other topics"}

def site_url():
    url, repo = os.environ.get("SITE_URL") or S.get("url") or "", os.environ.get("GITHUB_REPOSITORY", "")
    if not url and "/" in repo:
        owner, name = repo.lower().split("/")[0], repo.split("/")[1]
        url = f"https://{owner}.github.io" + ("" if name.lower() == f"{owner}.github.io" else f"/{name}")
    return url.rstrip("/")
URL = site_url()

for n, p in enumerate(PUBS, 2):
    where = f"data/publications.csv row {n} ({p['title'][:50]})"
    if not re.fullmatch(r"(19|20)\d\d", p["year"]): raise SystemExit(f"{where}: year must be four digits")
    p["t"] = p["topics"].split() or ["general"]
    for t in p["t"]:
        if t not in TOPICS: raise SystemExit(f"{where}: unknown topic '{t}'. Use {', '.join(TOPICS)}")
    p["href"] = f"https://pubmed.ncbi.nlm.nih.gov/{p['pmid']}/" if p["pmid"] else p["link"]
    p["a"] = [a.strip() for a in p["authors"].split(",") if a.strip()]
PUBS.sort(key=lambda p: -int(p["year"]))
ME = re.compile(r"Zhao SS?")

def find(key):
    hit = [p for p in PUBS if p["pmid"] == key or p["title"].lower().startswith(key.lower())]
    if len(hit) != 1: raise SystemExit(f"Highlight '{key}' in data/site.json matches {len(hit)} papers. Use a PMID or the start of a title.")
    return hit[0]

def names(p, short):
    a = p["a"]
    show = lambda x: "<b>" + e(x).replace(" ", "&nbsp;") + "</b>" if ME.fullmatch(x) else re.sub(r" (?=[A-Z]{1,4}$)", "&nbsp;", e(x))
    if not short or len(a) <= 2: return ", ".join(map(show, a))
    if ME.fullmatch(a[0]): return show(a[0]) + ", et al."
    return f"{show(a[0])} … {show(next(x for x in a if ME.fullmatch(x)))}"

def item(p, short=False):
    title = f'<a href="{e(p["href"])}">{e(p["title"])}</a>' if p["href"] else f"<strong>{e(p['title'])}</strong>"
    j = f"<em>{e(p['journal'])}</em> " if p["journal"] else ""
    status = f" ({e(p['status'])})" if p["status"] else ""
    return f'<li data-t="{" ".join(p["t"])}">{title}<p>{names(p, short).rstrip(".")}. {j}{p["year"]}{status}</p></li>'

def person():
    d = {"@type": "Person", "@id": f"{URL}/#person", "name": NAME, "alternateName": S["also_known_as"], "honorificPrefix": "Dr",
      "url": f"{URL}/", "image": f"{URL}/{PHOTO}", "jobTitle": [S["job_title"]] + ([S["second_role"]] if S.get("second_role") else []), "description": S["description"],
      "worksFor": {"@type": "CollegeOrUniversity", "name": S["employer"]}, "alumniOf": {"@type": "CollegeOrUniversity", "name": S["studied_at"]},
      "memberOf": [{"@type": "Organization", "name": n} for n in S["member_of"]], "knowsAbout": S["search_topics"],
      "sameAs": list(S["profiles"].values()) + ([f"https://orcid.org/{S['orcid']}"] if S.get("orcid") else [])}
    if S.get("email"): d["email"] = S["email"]
    return d

def article(p):
    d = {"@type": "ScholarlyArticle", "headline": p["title"], "datePublished": p["year"],
      "author": [{"@type": "Person", "name": NAME, "@id": f"{URL}/#person"} if ME.fullmatch(a) else {"@type": "Person", "name": a} for a in p["a"] if a not in ("…", "et al")]}
    if p["href"]: d["url"] = p["href"]
    if p["journal"]: d["isPartOf"] = {"@type": "Periodical", "name": p["journal"]}
    if p["pmid"]: d["identifier"] = {"@type": "PropertyValue", "propertyID": "PMID", "value": p["pmid"]}
    return d

PAGES = []
def page(path, title, desc, body, graph, script="", index=True):
    missing = path == "404"
    rel = re.sub(r"^https?://[^/]+", "", URL) + "/" if missing else "../" * len([x for x in path.split("/") if x])
    tail = "index.html" if PREVIEW else ""
    go = lambda p: rel + (p + "/" if p else "") + tail or "./"
    body = re.sub(r'href="page:([^"]*)"', lambda m: f'href="{go(m[1])}"', body).replace("{{rel}}", rel)
    full = f"{URL}/{path}/" if path else f"{URL}/"
    head = "" if index else '<meta name="robots" content="noindex">'
    if URL and index:
        ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
        head = f'''<link rel="canonical" href="{full}">
<meta property="og:url" content="{full}">
<meta property="og:image" content="{URL}/images/share.png">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>'''
    if S.get("google_verification") and not path:
        head += f'\n<meta name="google-site-verification" content="{e(S["google_verification"])}">'
    menu = "".join(f'<a href="{go(p)}"' + (' aria-current="page"' if path.split("/")[0] == p else "") + f">{t}</a>" for p, t in (("publications", "Publications"), ("tools", "Tools")))
    doc = f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="author" content="{NAME}">
<meta property="og:type" content="{"website" if path else "profile"}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
{head}
<link rel="icon" href="{rel}favicon.svg" type="image/svg+xml">
<link rel="preload" href="{rel}fonts/schibsted-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{rel}style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head"><div class="wrap"><a class="name" href="{go('')}">{NAME}</a><nav aria-label="Main">{menu}</nav></div></header>
<main id="main"><div class="wrap page">{body}</div></main>
<footer class="site-foot"><div class="wrap"><div>{NAME}, {S["employer"]}</div><div>Updated {TODAY.day} {TODAY:%B %Y}</div></div></footer>
{f'<script src="{rel}{script}"></script>' if script else ""}
</body>
</html>
'''
    dest = OUT / ("404.html" if missing else f"{path}/index.html" if path else "index.html")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(re.sub(r"\n{2,}", "\n", doc), "utf-8")
    if index: PAGES.append((full, title, desc))

if OUT.exists(): shutil.rmtree(OUT)
shutil.copytree(ROOT / "static", OUT)
(OUT / ".nojekyll").write_text("")

# ---- Home
prof = dict(S["profiles"]) | ({"ORCID": f"https://orcid.org/{S['orcid']}"} if S.get("orcid") else {})
links = "".join(f'<a href="{e(u)}" rel="me">{e(n)}</a>' for n, u in prof.items())
reach = f'<a href="mailto:{e(S["email"])}">{e(S["email"])}</a>' if S.get("email") else f'<a href="{e(S["profiles"]["LinkedIn"])}">LinkedIn</a>'
high = "".join(f'<h3 class="sub">{e(g)}</h3><ul class="list">{"".join(item(find(k), True) for k in ks)}</ul>' for g, ks in S["highlights"].items())
def call(c):
    t = f'<a href="{e(c["link"])}">{e(c["title"])}</a>' if c["link"] else f"<strong>{e(c['title'])}</strong>"
    return f"<li>{t}<p>{e(c['detail'])}</p></li>"
page("", S["page_title"], S["description"], f'''<div class="id"><img src="{{{{rel}}}}{PHOTO}" width="220" height="275" alt="{DR}, consultant rheumatologist and epidemiologist at the {S["employer"]}">
<div><h1>{DR}</h1><p>{S["job_title"]}<br>{S["employer"]}</p>{f'<p class="role">{e(S["second_role"])}</p>' if S.get("second_role") else ""}<p class="links">{links}</p></div></div>
<section class="bio" aria-label="Biography">{"".join(f"<p>{e(b).replace('H-index', 'H&#8209;index')}</p>" for b in S["bio"])}</section>
<section><h2>Highlights</h2>{high}<p style="margin-top:20px"><a href="page:publications">All publications</a></p></section>
<section id="open-calls"><h2>Open calls</h2><ul class="list">{"".join(map(call, S["open_calls"]))}</ul></section>
<section id="contact"><h2>Contact</h2><p>For collaborations, committees, commissioned articles, talks and supervision: {reach}</p></section>
<p class="keywords"><strong>Keywords:</strong> {e(", ".join(S["keywords"]))}</p>''',
  [{"@type": "WebSite", "@id": f"{URL}/#website", "name": NAME, "url": f"{URL}/"},
   {"@type": "ProfilePage", "url": f"{URL}/", "dateModified": NOW, "mainEntity": person()}])

# ---- Publications
opts = "".join(f'<option value="{k}">{v}</option>' for k, v in TOPICS.items())
years = "".join(f'<section class="year"><h2>{y}</h2><ul class="list">{"".join(map(item, ps))}</ul></section>' for y, ps in groupby(PUBS, key=lambda p: p["year"]))
page("publications", f"Publications | {DR}",
  "Publications by Dr Sizheng Steven Zhao on axial spondyloarthritis, psoriatic arthritis, comorbidity, Mendelian randomisation and drug safety, with PubMed links.",
  f'''<h1>Publications</h1><p class="lead">Also on <a href="{S["profiles"]["Google Scholar"]}">Google Scholar</a>.</p>
<div class="find" id="find" hidden><label>Search titles, authors and journals<input id="q" type="search"></label><label>Topic<select id="topic"><option value="">All topics</option>{opts}</select></label></div>
<p id="count" role="status"></p>{years}''',
  [{"@type": "CollectionPage", "url": f"{URL}/publications/", "about": {"@id": f"{URL}/#person", "@type": "Person", "name": NAME},
    "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i, "item": article(p)} for i, p in enumerate(PUBS, 1)]}}], "site.js")

# ---- Tools
def scale(m):
    key, label, *ends = m[1].split("|")
    boxes = "".join(f'<label><input type="radio" name="{key}" value="{i}">{i}</label>' for i in range(11))
    foot = f'<div class="ends">{"".join(f"<span>{x}</span>" for x in ends)}</div>' if ends else ""
    return f'<fieldset><legend>{label}</legend><div class="scale">{boxes}</div>{foot}</fieldset>'
RESULT = '''<div class="result"><h2>Results</h2><div id="out" aria-live="polite"></div><div class="acts"><button type="button" id="copy">Copy results</button><button type="reset">Clear</button><span id="said" role="status"></span></div>
<p class="note">For healthcare professionals. Check results before using them in clinical decisions. What you enter stays in your browser.</p></div>'''
for t in T["own"]:
    body = (ROOT / f"pages/{t['key']}.html").read_text("utf-8").replace("{{result}}", RESULT)
    page(t["path"], f"{t['seo']} | {NAME}", t["description"], f"<h1>{e(t['title'])}</h1>" + re.sub(r"\{\{scale:(.*?)\}\}", scale, body),
      [{"@type": "WebApplication", "name": t["title"], "alternateName": t["alt"], "url": f"{URL}/{t['path']}/", "description": t["description"],
        "applicationCategory": "HealthApplication", "operatingSystem": "Any", "isAccessibleForFree": True, "about": {"@type": "Thing", "name": t["about"]},
        "author": {"@type": "Person", "@id": f"{URL}/#person", "name": NAME, "url": f"{URL}/"}, "dateModified": NOW}], "tools.js")
own = "".join(f'<li><a href="page:{t["path"]}">{e(t["name"])}</a><p>{e(t["detail"])}</p></li>' for t in T["own"])
other = "".join(f'<li><a href="{e(u)}">{e(n)}</a><p>{e(d)}</p></li>' for n, (u, d) in T["other"].items())
page("tools", f"Rheumatology calculators: ASDAS, BASDAI, DAS28 | {NAME}", "Free rheumatology calculators for clinic: ASDAS, BASDAI, DAS28, BMI and body surface area, with links to FRAX, QRISK3, HAQ-DI, MMT8 and HScore.",
  f'<h1>Tools</h1><p class="lead">Calculators for the rheumatology clinic.</p><ul class="list" style="margin-top:28px">{own}</ul><h2>On other sites</h2><ul class="list">{other}</ul>',
  [{"@type": "CollectionPage", "url": f"{URL}/tools/", "name": "Rheumatology calculators"}])

page("404", f"Page not found | {NAME}", "Page not found.", '<h1>This page does not exist</h1><p class="lead">Go to the <a href="page:">home page</a>, <a href="page:publications">publications</a> or <a href="page:tools">tools</a>.</p>', [], index=False)

robots = "User-agent: *\nAllow: /\n"
if URL:
    robots += f"\nSitemap: {URL}/sitemap.xml\n"
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"<url><loc>{u}</loc><lastmod>{TODAY.isoformat()}</lastmod></url>\n" for u, _, _ in PAGES) + "</urlset>\n", "utf-8")
(OUT / "robots.txt").write_text(robots)
(OUT / "llms.txt").write_text(f"# {DR}\n\n> {S['description']}\n\n" + "\n\n".join(S["bio"]) + "\n\n## Pages\n\n" + "".join(f"- [{t}]({u}): {d}\n" for u, t, d in PAGES), "utf-8")
print(f"Built {len(PAGES)} pages and {len(PUBS)} papers for {URL or '(no address set)'}")
if not S.get("email"): print("Note: no email set in data/site.json, so the contact link goes to LinkedIn.")
