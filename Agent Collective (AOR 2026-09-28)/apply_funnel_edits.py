"""Apply the funnel edits to build.py, once.

Adds the AI Agents category, a sign-up form that can sit inside a post
and carries its own mailing list tag, a shop page with the prompt packs,
and a shop link inside posts. Run after apply_seo_edits.py.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
p = ROOT / "build.py"
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70])
    s = s.replace(old, new)


# 1. the AI Agents category, first in the navigation
rep('''CATEGORIES = {
    "Prompt Engineering": {''',
    '''CATEGORIES = {
    "AI Agents": {
        "slug": "ai-agents",
        "blurb": "What an AI agent is, where its boundary sits, and how "
                 "to build with that knowledge.",
        "subs": {
            "Agent Definitions": {
                "children": [],
                "blurb": "What an agent is, what agency is, and what "
                         "agentiality is."},
            "Agent Engineering": {
                "children": [],
                "blurb": "Harness, scaffold, memory, and subagents, "
                         "read through the definition."},
        },
    },
    "Prompt Engineering": {''')

# 2. products for the shop page
rep('''def slugify(text):''',
    '''PRODUCTS = [
    {"key": "professional-prompt-pack", "glyph": "[= =]", "price": "$33",
     "title": "The Professional Tier Prompt Pack",
     "text": "The complete professional-tier prompt pack, with prompts "
             "for research, writing, and agentic work, refined in daily "
             "use and growing with every update."},
    {"key": "smile-prompt-pack", "glyph": "(-:", "price": "$22",
     "title": "The Smile Prompt Pack",
     "text": "Complete prompts written in the Smile Prompt Language, "
             "from first sections to full harnesses, growing with the "
             "language."},
    {"key": "both-packs-lifetime", "glyph": "(:", "price": "$22.28",
     "title": "Both Packs, Lifetime",
     "text": "Both prompt packs together as one lifetime membership."},
    {"key": "smile-guide", "glyph": ":)", "price": "Free",
     "title": "The Free Guide for Using Smile",
     "text": "Arrives with the welcome email when you join the mailing "
             "list, and is yours to keep."},
]

def slugify(text):''')

# 3. shortcodes inside post bodies
rep('''        body = markdown.markdown(m.group(2), extensions=["extra"])''',
    '''        body = markdown.markdown(m.group(2), extensions=["extra"])
        body = shortcodes(body, f.stem)''')

rep('''def load_posts():''',
    '''def inline_signup(idp, tag, heading, button_text):
    """A sign-up form that sits inside a post. It carries the post's
    own mailing list tag, so the list records which post a person
    joined from."""
    return (f'<aside class="post-join"><h2>{heading}</h2>'
            f'<form class="signup" id="{idp}" method="post" '
            f'action="{MAILING_ENDPOINT or "#"}" data-signup>'
            f'<input type="hidden" name="tag" value="{tag}">'
            f'<input type="text" name="metadata-name" placeholder="Name" '
            f'aria-label="Name">'
            f'<input type="email" name="email" placeholder="Email" '
            f'aria-label="Email" required>'
            f'<button type="submit" class="btn">{button_text}</button>'
            f'<p class="reassure">We\\'ll never share your info with '
            f'anyone.</p></form></aside>')

def shop_block():
    packs = "".join(
        f'<li><a href="shop.html#{pr["key"]}">{pr["title"]}</a> '
        f'<span class="price">{pr["price"]}</span></li>'
        for pr in PRODUCTS)
    return (f'<aside class="post-shop"><h2>The prompt packs</h2>'
            f'<p>The prompts these agents are built with are gathered '
            f'in the shop.</p><ul>{packs}</ul>'
            f'<a class="btn" href="shop.html">Visit the Shop</a></aside>')

def shortcodes(body, stem):
    """[[join: tag | heading | button]] becomes a sign-up form and
    [[shop]] becomes the shop block."""
    count = itertools.count(1)
    def join(m):
        tag, heading, button = [x.strip() for x in m.group(1).split("|")]
        return inline_signup(f"join-{stem}-{next(count)}", tag, heading,
                             button)
    body = re.sub(r"<p>\\[\\[join:(.*?)\\]\\]</p>", join, body)
    body = body.replace("<p>[[shop]]</p>", shop_block())
    return body

def load_posts():''')

# 4. the shop page
rep('''def build_sitemap(posts, names):''',
    '''def build_shop():
    items = "".join(
        f'<div class="card shop-item" id="{pr["key"]}">'
        f'<div class="card-art" aria-hidden="true" style="color:'
        f'{deep(project_color("Smile"))}"><span>{pr["glyph"]}</span></div>'
        f'<h2 class="ptx-shadow card-title" '
        f'style="--pc:{shadow_color("Smile")}">{pr["title"]}</h2>'
        f'<p class="price">{pr["price"]}</p><p>{pr["text"]}</p></div>'
        for pr in PRODUCTS)
    blurb = ("The prompt packs and the free guide. Every pack updates "
             "in perpetuity.")
    body = (f'<section class="hero hero-lite">{stream_svg(h=180)}'
            f'<div class="hero-inner"><div class="hero-copy"><h1>Shop</h1>'
            f'<p class="hero-sub">{blurb}</p></div></div>{WAVE}</section>'
            f'<main><section class="band"><div class="grid">{items}</div>'
            f'</section><section class="band">'
            + inline_signup("shop-join", "prompt-pack-updates",
                            "Payment opens here when the shop goes live",
                            "Send Me the Opening")
            + '</section></main>')
    (SITE / "shop.html").write_text(
        page(f"Shop — {SITE_NAME}", body, blurb, path="shop.html"),
        encoding="utf-8")

def build_sitemap(posts, names):''')

rep('''    build_sitemap(posts, page_names())''',
    '''    build_shop()
    build_sitemap(posts, page_names() + ["shop"])''')

# 5. shop in the top bar and the footer
rep('''            f'<nav>{nav}</nav>\'''',
    '''            f'<nav>{nav}<a href="shop.html">Shop</a></nav>\'''')
rep('''    cols += ('<div><h3>Site</h3><a href="index.html">Home</a>\'''',
    '''    cols += ('<div><h3>Site</h3><a href="index.html">Home</a>'
             '<a href="shop.html">Shop</a>\'''')

p.write_text(s, encoding="utf-8")

c = ROOT / "assets" / "base.css"
t = c.read_text(encoding="utf-8")
if ".post-join" not in t:
    t += """
/* sign-up and shop blocks that sit inside a post */
.post-join, .post-shop {
  margin: 2.2rem 0; padding: 1.4rem 1.5rem;
  border: 1px solid var(--line); border-radius: 14px;
}
.post-join h2, .post-shop h2 { margin: 0 0 .8rem; font-size: 1.3rem; }
.post-join .signup { display: grid; gap: .6rem; max-width: 26rem; }
.post-shop ul { margin: .6rem 0 1rem 1.1rem; }
.price { font-weight: 800; font-family: var(--font-head); }
.shop-item { padding-bottom: 1rem; }
"""
    c.write_text(t, encoding="utf-8")
print("funnel edits applied to", p)
