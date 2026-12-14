"""Publisher module — the engine builds any site folder into a website.

Usage: python publish.py <site-name>
Reads sites/<site-name>/site.toml, posts/, theme/ and renders out/.
The engine owns structure; the site folder owns identity and content.
"""
import math, re, shutil, sys, tomllib
from pathlib import Path
import markdown

ENGINE = Path(__file__).parent
ROOT = ENGINE.parent

CFG = {}
SITE_DIR = None
OUT = None

def cfg(*keys, default=None):
    node = CFG
    for k in keys:
        if not isinstance(node, dict) or k not in node:
            return default
        node = node[k]
    return node

def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

def categories():
    return cfg("categories", default={})

def projects():
    return cfg("projects", default={})

def sub_lineage(name):
    for cat, c in categories().items():
        for sub, s in c.get("subs", {}).items():
            if name == sub:
                return cat, sub, None
            if name in s.get("children", []):
                return cat, sub, name
    raise ValueError(f"Unknown subcategory: {name}")

def load_posts():
    posts = []
    for f in sorted((SITE_DIR / "posts").glob("*.md")):
        raw = f.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        meta = dict(re.findall(r"^(\w+):\s*(.+)$", m.group(1), re.M))
        body = markdown.markdown(m.group(2), extensions=["extra"])
        cat, sub, child = sub_lineage(meta["subcategory"])
        posts.append({
            **meta, "category": cat, "sub": sub, "child": child,
            "pill": child or sub, "slug": slugify(meta["title"]),
            "tags": [t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
            "body": body,
        })
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts

def _hx(c):
    return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))

def _mix(c1, c2, t):
    a, b = _hx(c1), _hx(c2)
    return "#" + "".join(f"{round(a[i] + (b[i]-a[i]) * t):02x}" for i in range(3))

def project_color(name):
    p = projects().get(name)
    return p["color"] if p else "#ffffff"

def shadow_color(name):
    c = project_color(name)
    return "#cfcfcf" if c == "#ffffff" else c

def tag_color(project, tag):
    n = sum(map(ord, tag))
    return _mix(project_color(project), "#ffffff", 0.18 + (n % 4) * 0.10)

def deep(color):
    return _mix(color, "#000000", 0.55)

def stream_svg(h=320):
    """The site's weave, drawn from its configured projects. A site
    with no projects renders no weave at all."""
    if not projects():
        return ""
    w = 1440
    strands = []
    for k, (name, st) in enumerate(projects().items()):
        for v, hue in enumerate(st.get("hues", [st["color"]])):
            strands.append((name, st, hue, k, v))
    n = len(strands)
    n_proj = len(projects())
    pts = 240
    coils = 3.3
    thread = cfg("thread", default=[])
    content = ""
    if thread:
        cycle = thread + thread
        stops = "".join(
            f'<stop offset="{i / (len(cycle) - 1):.3f}" stop-color="{c}"/>'
            for i, c in enumerate(cycle))
        content += (f'<defs><linearGradient id="dta-thread" '
                    f'x1="0" y1="0" x2="1" y2="0">{stops}</linearGradient></defs>')
    for name, st, hue, k, v in strands:
        phase = 2 * math.pi * k / n_proj + v * (math.pi / n)
        idx = k * 2 + v
        thick = 11 if v == 0 else 6.5
        mid = []
        for i in range(pts + 1):
            u = i / pts
            cyu = (h * 0.5
                   + h * 0.24 * math.sin(1.15 * math.pi * u + 0.6)
                   + h * 0.10 * math.sin(2.6 * math.pi * u + 2.2))
            breathe = h * (0.10 + 0.085 * math.sin(2.0 * math.pi * u + 1.1))
            y = cyu + breathe * math.sin(2 * math.pi * coils * u + phase)
            mid.append((u * w, y))
        tops = [(x, y - thick / 2) for x, y in mid]
        bots = [(x, y + thick / 2) for x, y in mid]
        d = ("M" + " L".join(f"{x:.0f},{y:.1f}" for x, y in tops)
             + " L" + " L".join(f"{x:.0f},{y:.1f}" for x, y in reversed(bots))
             + " Z")
        content += f'<path d="{d}" fill="{hue}" fill-opacity="0.75"/>'
        ink = ("#8a8a8a" if hue.startswith("url")
               else _mix(hue, "#000000", 0.6))
        j = 0
        u = 0.03 + (idx % 3) * 0.02
        symbols = st.get("symbols", ["*"])
        while u < 0.97:
            i = int(u * pts)
            x, y = mid[i]
            x2, y2 = mid[min(i + 2, pts)]
            ang = math.degrees(math.atan2(y2 - y, x2 - x))
            size = 5.5 + ((j * 7 + idx * 3) % 4) * 1.1
            glyph = symbols[j % len(symbols)]
            content += (f'<text x="{x:.0f}" y="{y:.1f}" '
                        f'font-size="{size:.1f}" fill="{ink}" '
                        f'text-anchor="middle" '
                        f'transform="rotate({ang:.0f} {x:.0f} {y:.1f})" '
                        f'font-family="Cascadia Mono, Segoe UI Historic, Segoe UI Symbol, Leelawadee UI, Consolas, monospace">'
                        f'{glyph}</text>')
            u += 0.02 + ((j * 3) % 3) * 0.004
            j += 1
    return (f'<svg class="planes" viewBox="0 0 {w} {h}" '
            f'preserveAspectRatio="none" aria-hidden="true">{content}</svg>')

WAVE = ('<div class="wave" aria-hidden="true"><svg viewBox="0 0 1440 44" '
        'preserveAspectRatio="none"><path d="M0,22 C120,44 240,0 360,22 '
        'C480,44 600,0 720,22 C840,44 960,0 1080,22 C1200,44 1320,0 1440,22 '
        'L1440,44 L0,44 Z"/></svg></div>')

def dropdown(idp):
    lists = cfg("mailing", "lists", default=None)
    if lists:
        boxes = "".join(
            f'<label><input type="checkbox" name="tag" '
            f'value="{slugify(l)}" checked> {l}</label>'
            for l in lists)
        return (f'<details class="interests" id="{idp}-interests">'
                f'<summary>Choose which lists you receive</summary>'
                f'<div class="interest-grid">{boxes}</div></details>')
    boxes = ""
    for cat, c in categories().items():
        boxes += (f'<label><input type="checkbox" name="tag" '
                  f'value="{c["slug"]}" checked> {cat}</label>')
        for sub, s in c.get("subs", {}).items():
            boxes += (f'<label class="sub-choice"><input type="checkbox" '
                      f'name="tag" value="{slugify(sub)}" checked> {sub}</label>')
            for ch in s.get("children", []):
                note = cfg("children", ch, "note", default="")
                note_html = (f' <span class="choice-note">{note}</span>'
                             if note else "")
                boxes += (f'<label class="sub-choice child-choice">'
                          f'<input type="checkbox" name="tag" '
                          f'value="{slugify(ch)}" checked> {ch}{note_html}</label>')
    return (f'<details class="interests" id="{idp}-interests">'
            f'<summary>Choose which projects you receive</summary>'
            f'<div class="interest-grid">{boxes}</div></details>')

def signup_form(idp, button_text):
    endpoint = cfg("site", "mailing_endpoint", default="#")
    return (f'<form class="signup" id="{idp}" method="post" '
            f'action="{endpoint}" data-signup>'
            f'<input type="text" name="metadata-name" placeholder="Name" '
            f'aria-label="Name">'
            f'<input type="email" name="email" placeholder="Email" aria-label="Email" required>'
            f'{dropdown(idp)}'
            f'<button type="submit" class="btn">{button_text}</button>'
            f'<p class="reassure">We\'ll never share your info with anyone.</p></form>')

def header():
    nav = "".join(f'<a href="{c["slug"]}.html">{cat}</a>'
                  for cat, c in categories().items())
    if cfg("products"):
        nav += '<a href="shop.html">Shop</a>'
    for label, href in cfg("site", "nav_links", default=[]):
        nav += f'<a href="{href}">{label}</a>'
    logo = cfg("site", "logo", default="")
    if logo:
        mark_html = (f'<img class="brand-logo" src="assets/{logo}" '
                     f'alt="" aria-hidden="true"> ')
    else:
        mark = cfg("site", "brand_mark", default="")
        mark_html = f'<span class="brand-mark">{mark}</span> ' if mark else ""
    cta_text = cfg("cta", "header_text", default="Join the List")
    cta_href = cfg("cta", "header_href", default="")
    if cta_href:
        cta = f'<a class="btn btn-small" href="{cta_href}">{cta_text}</a>'
    else:
        cta = (f'<button class="btn btn-small" type="button" data-open-popup>'
               f'{cta_text}</button>')
    return (f'<header class="top"><a class="brand" href="index.html">'
            f'{mark_html}{cfg("site", "name")}</a>'
            f'<nav>{nav}</nav>{cta}</header>')

FOOT_SVG = [""]

def footer():
    cols = ""
    for cat, c in categories().items():
        links = ""
        for sub, s in c.get("subs", {}).items():
            links += f'<a href="{slugify(sub)}.html">{sub}</a>'
            for ch in s.get("children", []):
                links += (f'<a class="child-link" '
                          f'href="{slugify(ch)}.html">{ch}</a>')
        cols += f'<div><h3>{cat}</h3>{links}</div>'
    if projects():
        proj = "".join(
            f'<a class="ptx-shadow" style="--pc:{st["color"]}" '
            f'href="index.html">{name}</a>'
            for name, st in projects().items())
        cols += f'<div><h3>Projects</h3>{proj}</div>'
    site_links = '<a href="index.html">Home</a>' + "".join(
        f'<a href="{u}">{t}</a>'
        for t, u in cfg("footer", "links", default=[]))
    cols += f'<div><h3>Site</h3>{site_links}</div>'
    cta_color = project_color(cfg("footer", "cta_project", default=""))
    eyes = ""
    if (SITE_DIR / "theme" / "buddha_eyes.png").exists():
        eyes = ('<img class="buddha-eyes" src="assets/buddha_eyes.png" '
                'alt="Buddha eyes">')
    hhm = cfg("footer", "hhm", default="")
    hhm_html = (f'<div class="hhm notranslate" translate="no" lang="zh" '
                f'aria-label="Hsin Hsin Ming, the original Chinese">{hhm}</div>'
                if hhm else "")
    close = (f'<div class="foot-close">{eyes}{hhm_html}</div>'
             if (eyes or hhm_html) else "")
    art = cfg("site", "brand_mark", default="")
    return (f'<footer class="deep">{WAVE}<div class="foot-inner">{FOOT_SVG[0]}'
            f'<div class="foot-cta">'
            f'<div><p class="eyebrow" style="color:{cta_color}">'
            f'{cfg("cta", "foot_eyebrow", default="The mailing list")}</p>'
            f'<h2>{cfg("cta", "foot_heading", default="New posts arrive by email.")}</h2>'
            f'<p>{cfg("cta", "foot_text", default="Join once, choose your projects, and each new piece is sent when it is published.")}</p>'
            + ((f'<a class="btn" href="{cfg("cta", "foot_href")}">'
                f'{cfg("cta", "foot_button", default="Join the Mailing List")}</a>')
               if cfg("cta", "foot_href") else
               (f'<button class="btn" type="button" data-open-popup>'
                f'{cfg("cta", "foot_button", default="Join the Mailing List")}</button>'))
            + f'</div>'
            f'<div class="foot-cta-art" aria-hidden="true">{art}</div></div>'
            f'<div class="foot-grid">{cols}</div>'
            f'{close}</div>'
            f'<div class="foot-legal">&copy; 2026 {cfg("site", "name")}. '
            f'{cfg("footer", "legal", default="")}</div></footer>')

def popup():
    photo = cfg("cta", "popup_photo", default="")
    if photo:
        art_html = (f'<div class="popup-art popup-photo">'
                    f'<img src="assets/{photo}" alt="{cfg("site", "name")}">'
                    f'</div>')
    else:
        art = cfg("site", "brand_mark", default="")
        art_html = f'<div class="popup-art" aria-hidden="true"><span>{art}</span></div>'
    heading = cfg("cta", "popup_heading", default="Join the mailing list.")
    note = cfg("cta", "popup_note", default="")
    note_html = f'<p class="popup-note">{note}</p>' if note else ""
    return (f'<div class="popup-veil" id="popup" hidden><div class="popup-card">'
            f'<button class="popup-close" id="popup-close" aria-label="Close">&times;</button>'
            f'{art_html}'
            f'<div class="popup-body"><h2>{heading}</h2>{note_html}'
            f'{signup_form("popup-form", "Join")}'
            f'</div></div></div>')

def page(title, body, desc=None):
    desc = desc or cfg("site", "tagline", default="")
    theme = cfg("site", "theme_class", default="")
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{title}</title><meta name="description" content="{desc}">'
            f'<meta name="google" content="notranslate">'
            + (f'<link rel="icon" href="assets/{cfg("site", "favicon")}">'
               if cfg("site", "favicon") else "")
            + f'<link rel="stylesheet" href="assets/base.css">'
            f'<link rel="stylesheet" href="assets/theme.css">'
            f'</head><body class="{theme}">{header()}{body}{footer()}{popup()}'
            f'<script src="assets/site.js"></script></body></html>')

def card(p):
    proj = p.get("project", cfg("site", "name"))
    return (f'<a class="card" href="{p["slug"]}.html">'
            f'<div class="card-art" aria-hidden="true" style="color:'
            f'{deep(project_color(proj))}">'
            f'<span>{p.get("glyph", "☀")}</span></div>'
            f'<h3 class="ptx-shadow" style="--pc:{shadow_color(proj)}">'
            f'{p["title"]}</h3><p>{p["description"]}</p></a>')

def hero(title_html, sub_text, svg=""):
    art = cfg("site", "brand_mark", default="")
    orn = cfg("site", "ornament", default="")
    orn_html = (f'<div class="ornament" aria-hidden="true">{orn}</div>'
                if orn else "")
    btn_text = cfg("hero", "button_text", default="Join the Mailing List")
    btn_href = cfg("hero", "button_href", default="")
    if btn_href:
        btn = f'<a class="btn btn-hero" href="{btn_href}">{btn_text}</a>'
    else:
        btn = (f'<button class="btn btn-hero" type="button" data-open-popup>'
               f'{btn_text}</button>')
    photo = cfg("hero", "photo", default="")
    if photo:
        art_html = (f'<div class="hero-art hero-photo">'
                    f'<img src="assets/{photo}" alt="{cfg("site", "name")}">'
                    f'</div>')
    elif cfg("hero", "art", default="mark") == "none":
        art_html = ""
    else:
        art_html = f'<div class="hero-art" aria-hidden="true"><span>{art}</span></div>'
    sub2 = cfg("hero", "subtitle_below", default="")
    sub2_html = f'<p class="hero-sub hero-sub-below">{sub2}</p>' if sub2 else ""
    return (f'<section class="hero">{svg}<div class="hero-inner"><div class="hero-copy">'
            f'<h1>{title_html}</h1><p class="hero-sub">{sub_text}</p>'
            f'{sub2_html}{btn}</div>'
            f'{art_html}'
            f'</div>{orn_html}{WAVE}</section>')

def index_body(posts):
    n_symbols = sum(len(p.get("symbols", [])) for p in projects().values())
    stats = [("☸", str(len(projects())), "Writing Projects"),
             ("✎", str(len(posts)), "Pieces of Writing")]
    if n_symbols:
        stats.append(("✳", str(n_symbols), "Symbols in the Weave"))
    stats.append((cfg("site", "brand_mark", default="✦"), "1", "Author"))
    tr = cfg("trust", default=None)
    if tr:
        awards = "".join(
            f'<div class="card"><div class="card-art" aria-hidden="true" '
            f'style="padding:0;overflow:hidden">'
            f'<img src="assets/{a["photo"]}" alt="{a["title"]}" '
            f'style="width:100%;height:100%;object-fit:cover"></div>'
            f'<h3>{a["title"]}</h3><p>{a["sub"]}</p></div>'
            for a in tr.get("awards", []))
        tiles = "".join(
            f'<div><div class="stat-num">{t["num"]}</div>'
            f'<div class="stat-label">{t["label"]}'
            + "".join(f'<br><small>{s}</small>' for s in t.get("subs", []))
            + '</div></div>'
            for t in tr.get("tiles", []))
        trust = (f'<section class="trust"><h2>{tr.get("title", "")}</h2>'
                 f'<div class="grid">{awards}</div>'
                 f'<div class="trust-grid">{tiles}</div></section>')
    else:
        trust = ('<section class="trust"><h2>What Is Here</h2>'
                 '<div class="trust-grid">'
                 + "".join(
                     f'<div><div class="stat-num"><span class="stat-ico">{ico}'
                     f'</span>{num}</div><div class="stat-label">{lab}</div></div>'
                     for ico, num, lab in stats)
                 + '</div></section>')
    main_top = ""
    feat = cfg("feature", default=None)
    if feat:
        collage = "".join(
            f'<span style="color:{deep(st["color"])}">{s}</span>'
            for st in projects().values() for s in st.get("symbols", [])[:6])
        feat_post = next(
            (p for p in posts if p.get("project") == feat.get("project")), None)
        btn = (f'<a class="btn" href="{feat_post["slug"]}.html">'
               f'{feat["button"]}</a>' if feat_post and feat.get("button") else "")
        main_top += (
            f'<section class="feature"><div class="feature-art" aria-hidden="true">'
            f'{collage}</div><div class="feature-copy">'
            f'<p class="eyebrow">{feat["eyebrow"]}</p>'
            f'<h2>{feat["heading"]}</h2>'
            f'<p>{feat["text"]}</p>{btn}</div></section>')
    featured = []
    seen_subs = set()
    for p in posts:
        if p["pill"] not in seen_subs:
            featured.append(p)
            seen_subs.add(p["pill"])
        if len(featured) == 4:
            break
    main_top += ('<div class="grid grid-4">'
                 + "".join(card(p) for p in featured) + '</div>')
    mid = ""
    mb = cfg("midband", default=None)
    if mb:
        mb_color = project_color(mb.get("project", ""))
        art = cfg("site", "brand_mark", default="")
        mid = (
            f'<section class="midband">{WAVE.replace("wave", "wave wave-top", 1)}'
            f'{stream_svg(h=260)}'
            f'<div class="midband-inner"><div class="midband-copy">'
            f'<p class="eyebrow" style="color:{mb_color}">{mb["eyebrow"]}</p>'
            f'<h2>{mb["heading"]}</h2><p>{mb["text"]}</p>'
            f'<button class="btn" type="button" data-open-popup>'
            f'{mb["button"]}</button></div>'
            f'<div class="midband-art" aria-hidden="true"><span>{art}</span></div>'
            f'</div>{WAVE}</section>')
    cat_links = " or ".join(f'<a href="{c["slug"]}.html">{cat}</a>'
                            for cat, c in categories().items())
    articles = (f'<section class="band"><div class="band-head">'
                f'<h2>Articles</h2><span class="see-in">See all in '
                f'{cat_links}</span></div>'
                f'<div class="grid">'
                + "".join(card(p) for p in posts[:6]) + '</section>')
    steps_cfg = cfg("steps", default=None)
    steps = ""
    if steps_cfg:
        items = "".join(
            f'<a class="card" href="{s.get("href", "#")}">'
            f'<div class="card-art" aria-hidden="true"><span>{i + 1}</span></div>'
            f'<h3>{s["title"]}</h3><p>{s["text"]}</p></a>'
            for i, s in enumerate(steps_cfg.get("items", [])))
        steps = (f'<section class="band"><div class="band-head">'
                 f'<h2>{steps_cfg.get("title", "")}</h2></div>'
                 f'<div class="grid">{items}</div></section>')
    sections = {
        "hero": hero(cfg("hero", "title"), cfg("hero", "subtitle"),
                     stream_svg(h=320)),
        "trust": trust,
        "steps": f'<main>{steps}</main>' if steps else "",
        "feature": f'<main>{main_top}</main>',
        "midband": mid,
        "articles": f'<main>{articles}</main>',
    }
    order = cfg("compose", "index",
                default=["hero", "trust", "feature", "midband", "articles"])
    return "".join(sections.get(name, "") for name in order)

def build_index(posts):
    (OUT / "index.html").write_text(
        page(f'{cfg("site", "name")} — {cfg("site", "tagline")}',
             index_body(posts)), encoding="utf-8")

def build_categories(posts):
    for cat, c in categories().items():
        secs = ""
        for sub, s in c.get("subs", {}).items():
            groups = [(sub, [p for p in posts if p["sub"] == sub and not p["child"]])]
            groups += [(ch, [p for p in posts if p["child"] == ch])
                       for ch in s.get("children", [])]
            inner = ""
            for name, items in groups:
                if not items:
                    continue
                cards = "".join(card(p) for p in items)
                inner += (f'<div class="band-head" id="{slugify(name)}">'
                          f'<h2>{name}</h2>'
                          f'<a class="see-all" href="{slugify(name)}.html">'
                          f'See all the guides &raquo;</a>'
                          f'</div><div class="grid">{cards}</div>')
            if inner:
                secs += f'<section class="band">{inner}</section>'
        body = (f'<section class="hero hero-lite">'
                f'{stream_svg(h=180)}'
                f'<div class="hero-inner">'
                f'<div class="hero-copy"><h1>{cat}</h1>'
                f'<p class="hero-sub">{c["blurb"]}</p></div></div>{WAVE}</section>'
                f'<main>{secs}</main>')
        (OUT / f'{c["slug"]}.html').write_text(
            page(f'{cat} — {cfg("site", "name")}', body, c["blurb"]),
            encoding="utf-8")

def build_subcategories(posts):
    pages = []
    for cat, c in categories().items():
        for sub, s in c.get("subs", {}).items():
            items = [p for p in posts if p["sub"] == sub]
            pages.append((sub, s.get("blurb", c["blurb"]), items))
            for ch in s.get("children", []):
                child_items = [p for p in posts if p["child"] == ch]
                blurb = cfg("children", ch, "blurb", default="")
                pages.append((ch, blurb, child_items))
    for name, blurb, items in pages:
        cards = "".join(card(p) for p in items)
        body = (f'<section class="hero hero-lite">'
                f'{stream_svg(h=180)}'
                f'<div class="hero-inner">'
                f'<div class="hero-copy"><h1>{name}</h1>'
                f'<p class="hero-sub">{blurb}</p></div></div>{WAVE}</section>'
                f'<main><section class="band">'
                f'<div class="grid">{cards}</div></section></main>')
        (OUT / f'{slugify(name)}.html').write_text(
            page(f'{name} — {cfg("site", "name")}', body,
                 blurb or cfg("site", "tagline")), encoding="utf-8")
    return len(pages)

def build_posts(posts):
    initials = cfg("author", "initials", default="")
    bio = cfg("author", "bio", default="")
    for p in posts:
        more = [q for q in posts if q["category"] == p["category"]
                and q is not p][:3]
        more_html = "".join(card(q) for q in more)
        proj = p.get("project", cfg("site", "name"))
        author_card = ""
        if bio:
            author_card = (
                f'<div class="author-card"><span class="avatar avatar-big" '
                f'aria-hidden="true">{initials}</span>'
                f'<div><h2>{cfg("site", "name")}</h2><p>{bio}</p></div></div>')
        body = (
            f'<section class="hero hero-lite">'
            f'{stream_svg(h=140)}'
            f'<div class="hero-inner"></div>{WAVE}</section>'
            f'<main class="article"><h1 class="post-title ptx-shadow" '
            f'style="--pc:{shadow_color(proj)}">{p["title"]}</h1>'
            f'<div class="byline"><span class="avatar" aria-hidden="true">'
            f'{initials}</span>'
            f'<strong>{cfg("site", "name")}</strong><span class="dot">|</span>'
            f'<span>Updated {p["date"]}</span><span class="dot">|</span>'
            f'<span>{p["readtime"]} min read</span>'
            f'<a class="pill" href="{slugify(p["pill"])}.html">'
            f'{p["pill"]}</a></div>'
            f'<div class="post-body">{p["body"]}</div>'
            f'<div class="tag-row"><span class="tag tag-project ptx-shadow" '
            f'style="--pc:{shadow_color(proj)}">'
            f'Project &mdash; {proj}</span>'
            + "".join(
                f'<span class="tag" style="border-color:'
                f'{deep(tag_color(proj, t))};color:'
                f'{deep(tag_color(proj, t))}">{t}</span>'
                for t in p["tags"])
            + author_card +
            f'<section class="band"><div class="band-head"><h2>More Reading</h2>'
            f'<span class="see-in">See more in '
            f'<a href="{slugify(p["pill"])}.html">{p["pill"]}</a></span></div>'
            f'<div class="grid">{more_html}</div></section></main>')
        (OUT / f'{p["slug"]}.html').write_text(
            page(f'{p["title"]} — {cfg("site", "name")}', body,
                 p["description"]), encoding="utf-8")

def build_profile():
    pr = cfg("profile", default=None)
    if not pr:
        return 0
    accolades = "".join(
        f'<div class="card"><div class="card-art" aria-hidden="true">'
        f'<span>{a.get("glyph", "☸")}</span></div>'
        f'<h3>{a["title"]}</h3><p>{a["text"]}</p></div>'
        for a in pr.get("accolades", []))
    photo = (f'<p><img src="assets/{pr["photo"]}" alt="{pr["name"]}" '
             f'style="max-width:280px;border-radius:6px"></p>'
             if pr.get("photo") else "")
    body = (f'<section class="hero hero-lite">{stream_svg(h=140)}'
            f'<div class="hero-inner"></div>{WAVE}</section>'
            f'<main class="article"><h1 class="post-title">{pr["name"]}</h1>'
            f'<div class="post-body">{photo}<p>{pr["text"]}</p></div>'
            f'<section class="band"><div class="band-head">'
            f'<h2>Accolades</h2></div>'
            f'<div class="grid">{accolades}</div></section>'
            f'<div class="post-body"><p><a href="{pr["link"]}">'
            f'{pr["link_text"]}</a></p></div></main>')
    (OUT / "profile.html").write_text(
        page(f'{pr["name"]} — {cfg("site", "name")}', body, pr["text"][:150]),
        encoding="utf-8")
    return 1

PACK_TRUTHS = (
    "<p>The packs update in perpetuity. Buy with your email and the "
    "pack attaches to your account, where the current version is "
    "always yours. You can also buy without any account at all, and "
    "sign up for perpetual updates at any time.</p>"
    "<p>Your welcome email carries a 10% coupon, tied to one account "
    "and redeemable once; when you're logged in it fills itself in at "
    "checkout, and otherwise you can copy-paste the code. Once you own "
    "one pack, the next is 50% off, whichever it is.</p>")

def build_shop(posts):
    products = cfg("products", default=None)
    if not products:
        return 0
    cards = ""
    for slug, pr in products.items():
        price = f'<p class="price">{pr["price"]}</p>' if pr.get("price") else ""
        cards += (f'<a class="card" href="{slug}.html">'
                  f'<div class="card-art" aria-hidden="true">'
                  f'<span>{pr.get("glyph", "☀")}</span></div>'
                  f'<h3>{pr["title"]}</h3>{price}<p>{pr["blurb"]}</p></a>')
        body = (f'<section class="hero hero-lite">{stream_svg(h=140)}'
                f'<div class="hero-inner"></div>{WAVE}</section>'
                f'<main class="article"><h1 class="post-title">'
                f'{pr["title"]}</h1>'
                f'<div class="post-body"><p>{pr["text"]}</p>'
                + (f'<p class="price">{pr["price"]}</p>' if pr.get("price") else "")
                + (PACK_TRUTHS if pr.get("pack") else "")
                + '</div></main>')
        (OUT / f'{slug}.html').write_text(
            page(f'{pr["title"]} — {cfg("site", "name")}', body, pr["blurb"]),
            encoding="utf-8")
    body = (f'<section class="hero hero-lite">{stream_svg(h=180)}'
            f'<div class="hero-inner"><div class="hero-copy">'
            f'<h1>Shop</h1><p class="hero-sub">'
            f'{cfg("shop", "blurb", default="")}</p></div></div>{WAVE}</section>'
            f'<main><section class="band"><div class="grid">{cards}'
            f'</div></section>'
            f'<section class="band"><div class="post-body">{PACK_TRUTHS}'
            f'</div></section></main>')
    (OUT / "shop.html").write_text(
        page(f'Shop — {cfg("site", "name")}', body), encoding="utf-8")
    return 1 + len(products)

def build_feed(posts):
    url = cfg("site", "url", default="")
    def esc(t):
        return (t.replace("&", "&amp;").replace("<", "&lt;")
                 .replace(">", "&gt;"))
    entries = ""
    for p in posts[:22]:
        purl = f"{url}{p['slug']}.html"
        cats = "".join(
            f'<category term="{slugify(c)}" label="{esc(c)}"/>'
            for c in [p["category"], p["sub"]] + ([p["child"]] if p["child"] else []))
        entries += (
            f'<entry><title>{esc(p["title"])}</title>'
            f'<link href="{purl}"/><id>{purl}</id>'
            f'<updated>{p["date"]}T00:00:00Z</updated>'
            f'<summary>{esc(p["description"])}</summary>{cats}</entry>')
    updated = (posts[0]["date"] if posts else "2026-09-06") + "T00:00:00Z"
    feed = (f'<?xml version="1.0" encoding="utf-8"?>'
            f'<feed xmlns="http://www.w3.org/2005/Atom">'
            f'<title>{cfg("site", "name")}</title>'
            f'<subtitle>{cfg("site", "tagline")}</subtitle>'
            f'<link href="{url}"/>'
            f'<link rel="self" href="{url}atom.xml"/>'
            f'<id>{url}</id><updated>{updated}</updated>'
            f'<author><name>{cfg("site", "name")}</name></author>{entries}</feed>')
    (OUT / "atom.xml").write_text(feed, encoding="utf-8")

def main():
    global CFG, SITE_DIR, OUT
    if len(sys.argv) < 2:
        names = ", ".join(p.name for p in (ROOT / "sites").iterdir()
                          if p.is_dir())
        print(f"Usage: python publish.py <site-name>   (sites: {names})")
        return
    SITE_DIR = ROOT / "sites" / sys.argv[1]
    CFG = tomllib.loads((SITE_DIR / "site.toml").read_text(encoding="utf-8"))
    OUT = SITE_DIR / "out"
    OUT.mkdir(exist_ok=True)
    out_assets = OUT / "assets"
    if out_assets.exists():
        shutil.rmtree(out_assets)
    out_assets.mkdir()
    shutil.copy(ENGINE / "base.css", out_assets / "base.css")
    shutil.copy(ENGINE / "site.js", out_assets / "site.js")
    for f in (SITE_DIR / "theme").iterdir():
        shutil.copy(f, out_assets / ("theme.css" if f.suffix == ".css" else f.name))
    static = SITE_DIR / "static"
    if static.exists():
        shutil.copytree(static, OUT, dirs_exist_ok=True)
    posts = load_posts()
    FOOT_SVG[0] = stream_svg(h=280)
    build_index(posts)
    build_categories(posts)
    n_subs = build_subcategories(posts)
    build_posts(posts)
    n_shop = build_shop(posts)
    n_subs += n_shop + build_profile()
    build_feed(posts)
    print(f"Built {1 + len(categories()) + n_subs + len(posts)} "
          f"pages into {OUT}")

if __name__ == "__main__":
    main()
