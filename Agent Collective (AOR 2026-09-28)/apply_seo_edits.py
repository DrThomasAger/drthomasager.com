"""Apply the SEO edits to build.py and base.css, once.

Adds to every page a canonical address, a site icon, preview tags for
social sites, and structured data. Adds authors and an optional slug to
posts. Writes sitemap.xml and robots.txt at build. Gives card titles a
heading level that fits the page they are on. A copy of build.py from
before these edits sits beside this file.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
p = ROOT / "build.py"
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70])
    s = s.replace(old, new)


rep("import itertools, math, re, shutil",
    "import html, itertools, json, math, re, shutil")

rep('''            "pill": child or sub, "slug": slugify(meta["title"]),''',
    '''            "pill": child or sub,
            "slug": meta.get("slug") or slugify(meta["title"]),
            "authors": [a.strip() for a in
                        meta.get("authors", SITE_NAME).split(",") if a.strip()],''')

old_page = s[s.index("def page(title, body, desc=TAGLINE):"):s.index("def card(p):")]
new_page = '''def page(title, body, desc=TAGLINE, path="index.html", kind="website",
         data=None):
    """Every page names its own canonical address, carries the preview
    tags social sites read, and carries structured data for search."""
    url = SITE_URL + ("" if path == "index.html" else path)
    t, d = html.escape(title, quote=True), html.escape(desc, quote=True)
    data = data or {"@context": "https://schema.org", "@type": "WebPage",
                    "name": title, "description": desc, "url": url}
    ld = json.dumps(data, ensure_ascii=False).replace("</", "<\\\\/")
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{t}</title><meta name="description" content="{d}">'
            f'<meta name="google" content="notranslate">'
            f'<meta name="robots" content="index, follow, max-snippet:-1, '
            f'max-image-preview:large">'
            f'<link rel="canonical" href="{url}">'
            f'<link rel="icon" type="image/svg+xml" href="assets/favicon.svg">'
            f'<link rel="alternate" type="application/atom+xml" '
            f'title="{SITE_NAME}" href="{SITE_URL}atom.xml">'
            f'<meta property="og:type" content="{kind}">'
            f'<meta property="og:site_name" content="{SITE_NAME}">'
            f'<meta property="og:title" content="{t}">'
            f'<meta property="og:description" content="{d}">'
            f'<meta property="og:url" content="{url}">'
            f'<meta name="twitter:card" content="summary">'
            f'<meta name="twitter:title" content="{t}">'
            f'<meta name="twitter:description" content="{d}">'
            f'<script type="application/ld+json">{ld}</script>'
            f'<link rel="stylesheet" href="assets/base.css">'
            f'<link rel="stylesheet" href="assets/themes.css">'
            f'</head><body class="theme-ink">{header()}{body}{footer()}{popup()}'
            f'<script src="assets/site.js" defer></script></body></html>')

'''
s = s.replace(old_page, new_page)

rep('''def card(p):
    proj = p.get("project", SITE_NAME)''',
    '''def card(p, level="h3"):
    proj = p.get("project", SITE_NAME)''')
rep('''            f'<h3 class="ptx-shadow" style="--pc:{shadow_color(proj)}">'
            f'{p["title"]}</h3><p>{p["description"]}</p></a>')''',
    '''            f'<{level} class="ptx-shadow card-title" '
            f'style="--pc:{shadow_color(proj)}">'
            f'{p["title"]}</{level}><p>{p["description"]}</p></a>')''')

rep('''            f'<img class="buddha-eyes" src="assets/buddha_eyes.png" '
            f'alt="Buddha eyes">\'''',
    '''            f'<img class="buddha-eyes" src="assets/buddha_eyes.webp" '
            f'width="1024" height="1024" loading="lazy" decoding="async" '
            f'alt="Buddha eyes">\'''')

rep('''        page(f"{SITE_NAME} — {TAGLINE}", index_body(posts)), encoding="utf-8")''',
    '''        page(f"{SITE_NAME} — {TAGLINE}", index_body(posts),
             data={"@context": "https://schema.org", "@type": "WebSite",
                   "name": SITE_NAME, "description": TAGLINE,
                   "url": SITE_URL}), encoding="utf-8")''')

rep('''            page(f"{cat} — {SITE_NAME}", body, c["blurb"]), encoding="utf-8")''',
    '''            page(f"{cat} — {SITE_NAME}", body, c["blurb"],
                 path=f'{c["slug"]}.html'), encoding="utf-8")''')

rep('''        cards = "".join(card(p) for p in items)
        body = (f'<section class="hero hero-lite">\'''',
    '''        cards = "".join(card(p, "h2") for p in items)
        body = (f'<section class="hero hero-lite">\'''')
rep('''            page(f"{name} — {SITE_NAME}", body, blurb or TAGLINE),
            encoding="utf-8")''',
    '''            page(f"{name} — {SITE_NAME}", body, blurb or TAGLINE,
                 path=f"{slugify(name)}.html"),
            encoding="utf-8")''')

rep('''            f'<strong>{SITE_NAME}</strong><span class="dot">|</span>\'''',
    '''            f'<strong>{", ".join(p["authors"])}</strong>'
            f'<span class="dot">|</span>\'''')
rep('''            page(f'{p["title"]} — {SITE_NAME}', body, p["description"]),
            encoding="utf-8")''',
    '''            page(f'{p["title"]} — {SITE_NAME}', body, p["description"],
                 path=f'{p["slug"]}.html', kind="article",
                 data=article_data(p)),
            encoding="utf-8")''')

rep('''FOOT_SVG = [""]''',
    '''def article_data(p):
    url = f'{SITE_URL}{p["slug"]}.html'
    return {
        "@context": "https://schema.org", "@type": "Article",
        "headline": p["title"], "description": p["description"],
        "datePublished": p["date"],
        "dateModified": p.get("updated", p["date"]),
        "author": [{"@type": "Person", "name": a} for a in p["authors"]],
        "publisher": {"@type": "Person", "name": SITE_NAME, "url": SITE_URL},
        "mainEntityOfPage": url, "url": url,
        "articleSection": p["pill"], "keywords": ", ".join(p["tags"]),
        "inLanguage": "en",
    }

FOOT_SVG = [""]''')

rep('''def main():''',
    '''def build_sitemap(posts, names):
    """sitemap.xml lists every page with its last change, and
    robots.txt invites every crawler and names the sitemap."""
    latest = posts[0]["date"] if posts else "2026-08-30"
    rows = [("", latest)] + [(f"{n}.html", latest) for n in names]
    rows += [(f'{p["slug"]}.html', p.get("updated", p["date"])) for p in posts]
    urls = "".join(f"<url><loc>{SITE_URL}{path}</loc>"
                   f"<lastmod>{day}</lastmod></url>" for path, day in rows)
    (SITE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"{urls}</urlset>", encoding="utf-8")
    (SITE / "robots.txt").write_text(
        f"User-agent: *\\nAllow: /\\n\\nSitemap: {SITE_URL}sitemap.xml\\n",
        encoding="utf-8")

def page_names():
    names = []
    for cat, c in CATEGORIES.items():
        names.append(c["slug"])
        for sub, s in c["subs"].items():
            names.append(slugify(sub))
            names += [slugify(ch) for ch in s["children"]]
    return names

def main():''')

rep('''    build_feed(posts)
    print(''',
    '''    build_feed(posts)
    build_sitemap(posts, page_names())
    print(''')

p.write_text(s, encoding="utf-8")

c = ROOT / "assets" / "base.css"
t = c.read_text(encoding="utf-8")
t = t.replace(".card h3 { font-size: 1.25rem; margin-bottom: .4rem; }",
              ".card h3, .card .card-title { font-size: 1.25rem; margin-bottom: .4rem; }")
c.write_text(t, encoding="utf-8")
print("edits applied to", p)
