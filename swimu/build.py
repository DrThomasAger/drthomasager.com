# swimu build — Swim University's skeleton, our content, Buddha colours.
# python build.py -> renders everything into site/

import json, re, shutil
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
POSTS, SITE, ASSETS = ROOT / "posts", ROOT / "site", ROOT / "assets"

SITE_NAME = "Dr Thomas Ager"
SMILE_URL = "https://smileprompt.ai"
MAILING_ENDPOINT = "https://buttondown.com/api/emails/embed-subscribe/drthomasager"

GOLD, SAPPHIRE, RUBY, JADE, SILVER = "#c9a227", "#8c3648", "#b4485a", "#7a6c60", "#d8a0a8"

# The real subscriber count, refreshed from Buttondown by CI (see
# ci/refresh-subscriber-count.yml). Baked into the page and also
# published as site/subscribers.json for the front-end to verify against.
SUB_COUNT = json.loads(
    (ROOT / "mailing" / "subscriber-count.json").read_text(encoding="utf-8"))["count"]

# Every article carries any number of tags (front-matter `tags:` plus its
# `subcategory`, which is folded in as a tag). A page section IS a chosen
# tag: the tag's name becomes the section title, and the section holds
# whatever carries that tag. Swap the tags listed in `subs` below and the
# hubs, section titles, tag pages, and footer all follow.
CATEGORIES = {
    "Prompt Engineering": {
        "slug": "prompt-engineering", "color": SAPPHIRE,
        "blurb": "The craft of speaking with language models — languages, prompts, and teachings.",
        "subs": {  # the tags currently visible on this hub
            "Prompt Language Development": "Building languages for speaking with AI.",
            "Free Prompts": "Prompts to take, use, and make your own.",
            "Tutorial": "Step-by-step introductions, from the beginning.",
            "Smile": "The Smile Prompt Language, written up as it grows.",
        },
    },
    "Buddhism": {
        "slug": "buddhism", "color": SILVER,
        "blurb": "The dharma as lived, written, built, and told.",
        "subs": {
            "Enlightenment": "Awakening itself — what it is, and the living view.",
            "Poetry": "Songs and poems from the path.",
            "Projects": "Things built and carried out in the dharma.",
            "Story": "Tellings from a life of practice.",
        },
    },
}

# The shop sells two things — prompt packs — each with its handbook:
# four tangible objects. Images are placeholder zones in assets/img/,
# replaced by Hanjo's generated assets (same filename, same size).
PRODUCTS = {
    "professional-prompt-pack": {
        "name": "The Professional Tier Prompt Pack", "kind": "paid",
        "img": "product-professional-pack.png", "price": "$22",
        "blurb": "Every professional prompt in one pack — a solid collection you can hold, use, and keep for life.",
    },
    "professional-handbook": {
        "name": "How To Use It — The Professional Handbook", "kind": "paid",
        "img": "product-professional-handbook.png", "price": "$22",
        "blurb": "The handbook that teaches every prompt in the pack — available as a physical copy.",
    },
    "smile-prompt-pack": {
        "name": "The Smile Prompt Pack", "kind": "paid",
        "img": "product-smile-pack.png", "price": "$22",
        "blurb": "Every Smile prompt in one pack — the language's whole collection, yours for life.",
    },
    "smile-handbook": {
        "name": "The Smile Tutorial", "kind": "paid",
        "img": "product-smile-handbook.png", "price": "$22",
        "blurb": "The tutorial handbook for the Smile Prompt Language — available as a physical copy.",
    },
}
FREEBIES = {
    "drthomasager-free-prompts": {
        "name": "DrThomasAger Free Prompts",
        "blurb": "The free DrThomasAger prompt set, sent straight to your inbox when you join the mailing list.",
    },
    "smile-free-prompts": {
        "name": "Smile Free Prompts",
        "blurb": "The free Smile prompt set, sent straight to your inbox when you join the mailing list.",
    },
}
NAV_ICONS = {
    "Prompt Engineering": "icon-prompt-engineering.png",
    "Buddhism": "icon-buddhism.png",
}
BUNDLE = {
    "slug": "both-prompt-packs", "name": "Both Prompt Packs", "price": "$33",
    "blurb": "The Professional Tier Prompt Pack and the Smile Prompt Pack together, at one kind price.",
}

HSIN_HSIN_MING = (
    "信心銘 "
    "至道無難 唯嫌揀擇 但莫憎愛 洞然明白 毫釐有差 天地懸隔 欲得現前 莫存順逆 "
    "違順相爭 是為心病 不識玄旨 徒勞念靜 圓同太虛 無欠無餘 良由取捨 所以不如 "
    "莫逐有緣 勿住空忍 一種平懷 泯然自盡 止動歸止 止更彌動 唯滯兩邊 寧知一種 "
    "一種不通 兩處失功 遣有沒有 從空背空 多言多慮 轉不相應 絕言絕慮 無處不通 "
    "歸根得旨 隨照失宗 須臾返照 勝卻前空 前空轉變 皆由妄見 不用求真 唯須息見 "
    "二見不住 慎莫追尋 纔有是非 紛然失心 二由一有 一亦莫守 一心不生 萬法無咎 "
    "無咎無法 不生不心 能隨境滅 境逐能沈 境由能境 能由境能 欲知兩段 元是一空 "
    "一空同兩 齊含萬象 不見精麁 寧有偏黨 大道體寬 無易無難 小見狐疑 轉急轉遲 "
    "執之失度 必入邪路 放之自然 體無去住 任性合道 逍遙絕惱 繫念乖真 昏沈不好 "
    "不好勞神 何用疏親 欲取一乘 勿惡六塵 六塵不惡 還同正覺 智者無為 愚人自縛 "
    "法無異法 妄自愛著 將心用心 豈非大錯 迷生寂亂 悟無好惡 一切二邊 良由斟酌 "
    "夢幻空華 何勞把捉 得失是非 一時放卻 眼若不睡 諸夢自除 心若不異 萬法一如 "
    "一如體玄 兀爾忘緣 萬法齊觀 歸復自然 泯其所以 不可方比 止動無動 動止無止 "
    "兩既不成 一何有爾 究竟窮極 不存軌則 契心平等 所作俱息 狐疑盡淨 正信調直 "
    "一切不留 無可記憶 虛明自照 不勞心力 非思量處 識情難測 真如法界 無他無自 "
    "要急相應 唯言不二 不二皆同 無不包容 十方智者 皆入此宗 宗非促延 一念萬年 "
    "無在不在 十方目前 極小同大 忘絕境界 極大同小 不見邊表 有即是無 無即是有 "
    "若不如是 必不須守 一即一切 一切即一 但能如是 何慮不畢 信心不二 不二信心 "
    "言語道斷 非去來今"
)

def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

def sub_lineage(name):
    for cat, c in CATEGORIES.items():
        if name in c["subs"]:
            return cat
    raise ValueError(f"Unknown subcategory: {name}")

def load_posts():
    posts = []
    for f in sorted(POSTS.glob("*.md")):
        raw = f.read_text(encoding="utf-8")
        m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", raw, re.S)
        meta = dict(re.findall(r"^(\w+):\s*(.+)$", m.group(1), re.M))
        cat = sub_lineage(meta["subcategory"])
        tags = {t.strip() for t in meta.get("tags", "").split(",") if t.strip()}
        tags.add(meta["subcategory"])
        posts.append({**meta, "category": cat, "tags": tags,
                      "slug": slugify(meta["title"]),
                      "body": markdown.markdown(m.group(2), extensions=["extra"])})
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts

def cat_color(cat):
    return CATEGORIES[cat]["color"]

# ---------------- shared pieces ----------------

WAVE_PATH = ("M0 20 Q 30 0 60 20 T 120 20 T 180 20 T 240 20 T 300 20 "
             "T 360 20 T 420 20 T 480 20 T 540 20 T 600 20 T 660 20 "
             "T 720 20 L 720 0 L 0 0 Z")

def wave(color):
    """A scalloped edge whose bumps carry `color` downward onto what follows."""
    return (f'<div class="wave" aria-hidden="true">'
            f'<svg viewBox="0 0 720 20" preserveAspectRatio="none">'
            f'<path d="{WAVE_PATH}" fill="{color}"/></svg></div>')

WAVE_BLACK = None  # set after helpers

def sheet_svg(label="FREE PROMPTS", glyph="(-:"):
    """The freebie prompt-sheet stack — white pages, gold header band."""
    return f'''<svg viewBox="0 0 200 200" role="img" aria-label="{label} sheet">
<g transform="rotate(8 100 100)"><rect x="38" y="26" width="124" height="158" rx="6" fill="#e8e6e0"/></g>
<g transform="rotate(-6 100 100)"><rect x="34" y="22" width="124" height="158" rx="6" fill="#f2f0ea"/></g>
<rect x="38" y="18" width="124" height="164" rx="6" fill="#ffffff" stroke="#e6e4de"/>
<rect x="38" y="18" width="124" height="30" rx="6" fill="#b4485a"/>
<rect x="38" y="36" width="124" height="12" fill="#b4485a"/>
<text x="100" y="39" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="#2a211c">{label}</text>
<text x="100" y="86" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="26" fill="#2a211c">{glyph}</text>
<g fill="#d9d6cf">
<rect x="52" y="104" width="96" height="6" rx="3"/><rect x="52" y="118" width="80" height="6" rx="3"/>
<rect x="52" y="132" width="90" height="6" rx="3"/><rect x="52" y="146" width="70" height="6" rx="3"/>
<rect x="52" y="160" width="84" height="6" rx="3"/></g>
<circle cx="146" cy="160" r="10" fill="#8c3648"/>
<text x="146" y="164" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10" fill="#fff">✓</text>
</svg>'''

def award_svg(glyph, size=13):
    """A magnificent award — gold medallion held by laurel branches,
    ribbon tails falling below, the emblem standing in the center."""
    return f'''<svg viewBox="0 0 160 160" class="award-medal" role="img">
<defs>
<radialGradient id="aw-gold" cx="38%" cy="32%">
<stop offset="0%" stop-color="#e8c9a8"/><stop offset="55%" stop-color="#b4485a"/>
<stop offset="100%" stop-color="#bf9a33"/></radialGradient>
</defs>
<path d="M62 108 L54 148 L74 136 L80 152 L86 136 L106 148 L98 108 Z" fill="#2a211c"/>
<path d="M66 110 L60 140 L74 132 Z" fill="#b4485a" opacity=".55"/>
<path d="M94 110 L100 140 L86 132 Z" fill="#b4485a" opacity=".55"/>
<g stroke="#bf9a33" stroke-width="3" fill="none">
<path d="M30 96 C 18 76, 20 48, 40 30"/>
<path d="M130 96 C 142 76, 140 48, 120 30"/>
</g>
<g fill="#b4485a">
<ellipse cx="27" cy="88" rx="9" ry="4.5" transform="rotate(-58 27 88)"/>
<ellipse cx="21" cy="72" rx="9" ry="4.5" transform="rotate(-78 21 72)"/>
<ellipse cx="21" cy="55" rx="9" ry="4.5" transform="rotate(-96 21 55)"/>
<ellipse cx="27" cy="39" rx="9" ry="4.5" transform="rotate(-118 27 39)"/>
<ellipse cx="133" cy="88" rx="9" ry="4.5" transform="rotate(58 133 88)"/>
<ellipse cx="139" cy="72" rx="9" ry="4.5" transform="rotate(78 139 72)"/>
<ellipse cx="139" cy="55" rx="9" ry="4.5" transform="rotate(96 139 55)"/>
<ellipse cx="133" cy="39" rx="9" ry="4.5" transform="rotate(118 133 39)"/>
</g>
<circle cx="80" cy="66" r="44" fill="url(#aw-gold)" stroke="#bf9a33" stroke-width="3"/>
<circle cx="80" cy="66" r="35" fill="none" stroke="#2a211c" stroke-width="2" opacity=".85"/>
<circle cx="80" cy="66" r="31" fill="none" stroke="#ffffff" stroke-width="1" opacity=".5"/>
<text x="80" y="{66 + size * 0.36:.0f}" text-anchor="middle"
 font-family="Segoe UI, sans-serif" font-weight="700" font-size="{size}"
 fill="#2a211c">{glyph}</text>
<circle cx="63" cy="46" r="10" fill="#ffffff" opacity=".35"/>
</svg>'''

AWARDS = [
    ("award-phd.png", "Ph.D in Artificial Intelligence",
     "Advanced Research in Machine Intelligence"),
    ("award-winning-prompts.png", "Award Winning Prompts",
     "Recognized for Excellence in Prompt Engineering"),
    ("award-monk.png", "Former Theravada Buddhist Monk",
     "Ordained in the Theravada Buddhist Tradition"),
]

def shape(img, cls, style):
    """A floating surreal form — free in space, never inside a scene."""
    return (f'<div class="shape {cls}" style="{style}">'
            f'<img src="assets/img/{img}.png" alt=""></div>')

CARD_HUES = ["#b4485a", "#3a2e26", "#8c3648", "#7a6c60", "#6b4a3a", "#d8a0a8"]

def card_art(p, k):
    """An illustrated 16:9 tile for a post card — colored ground,
    floating circles, the post's glyph standing large."""
    bg = CARD_HUES[k % len(CARD_HUES)]
    ink = "#ffffff" if bg not in ("#b4485a", "#c9c9cf") else "#2a211c"
    return f'''<div class="card-art"><svg viewBox="0 0 320 180" role="img" aria-label="{p["title"]}">
<rect width="320" height="180" fill="{bg}"/>
<g fill="{ink}" opacity=".12">
<circle cx="40" cy="140" r="26"/><circle cx="280" cy="36" r="34"/>
<circle cx="250" cy="150" r="14"/><circle cx="90" cy="30" r="12"/></g>
<circle cx="160" cy="90" r="46" fill="{ink}" opacity=".16"/>
<text x="160" y="106" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="44" fill="{ink}">{p.get("glyph", "☸")}</text>
</svg></div>'''

def nicon(name):
    return f'<img src="assets/img/{name}.png" alt="" aria-hidden="true">'

def header():
    return f'''<div class="nav-wrap"><header class="navbar">
<a class="brand" href="index.html">
<img class="logo-mark" src="assets/img/logo-mark.png" alt="The Prompt Doctor logomark">
<span><span class="brand-name">Dr Thomas Ager</span>
<span class="brand-sub">The Prompt Doctor</span></span>
</a>
<nav>
<a href="prompt-engineering.html">{nicon("icon-prompt-engineering")}Prompt Engineering</a>
<a href="buddhism.html">{nicon("icon-buddhism")}Buddhism</a>
<a href="shop.html">{nicon("icon-shop")}Shop</a>
<a href="{SMILE_URL}">{nicon("icon-smile")}Smile</a>
<a href="about.html">{nicon("icon-about")}About</a>
</nav>
<div class="nav-right">
<a class="login" href="login.html">{nicon("icon-login")}Login</a>
<button class="btn btn-sm btn-rose join-trigger"><img class="bicon" src="assets/img/icon-join.png" alt="">Join Now</button>
</div></header></div>'''

def popup():
    # Their popup anatomy exactly: headline, Name, Email, one gold button,
    # the never-share line. Everything is ticked by default; a dropdown
    # opens to subscribe/unsubscribe the DrThomasAger or Smile list.
    boxes = (
        '<details class="list-picker"><summary>Choose your lists</summary>'
        '<label class="tick"><input type="checkbox" name="tag" value="drthomasager" checked> DrThomasAger</label>'
        '<label class="tick"><input type="checkbox" name="tag" value="smile" checked> Smile</label>'
        '</details>')
    return f'''<div class="popup-veil" id="popup" hidden>
<div class="popup-card">
<button class="popup-close" aria-label="Close">×</button>
<div class="popup-pane-art"><img src="assets/img/free-prompts-book.png" alt="The book of free prompts"></div>
<div class="popup-pane-form">
<h2>Don't Forget Your FREE Prompts.</h2>
<form method="post" action="{MAILING_ENDPOINT}" target="_blank">
<input type="text" name="metadata-name" placeholder="Name">
<input type="email" name="email" required placeholder="Email">
{boxes}
<button type="submit" class="btn btn-md">Send Them To Me</button>
</form>
<p class="popup-note" style="text-align:center;">We'll never share your info with anyone.</p>
</div>
</div></div>
<script>
(function() {{
  var veil = document.getElementById('popup');
  document.querySelectorAll('.join-trigger').forEach(function(b) {{
    b.addEventListener('click', function() {{ veil.hidden = false; }});
  }});
  veil.querySelector('.popup-close').addEventListener('click', function() {{ veil.hidden = true; }});
  veil.addEventListener('click', function(e) {{ if (e.target === veil) veil.hidden = true; }});
  document.addEventListener('keydown', function(e) {{ if (e.key === 'Escape') veil.hidden = true; }});

  /* ---- The subscriber count that truly rises. ----
     Baked count: {SUB_COUNT}. On submit the number rises by one at
     once (the delight), and the page remembers what it now expects.
     On every visit it checks the published subscribers.json — the
     real count, refreshed from the mailing provider by CI. Only when
     the real count reaches the expectation does the memory clear:
     the rise has become permanent, held by the number itself. */
  var BAKED = {SUB_COUNT};
  var EXPECT_KEY = 'dta-sub-expected';
  var el = document.getElementById('sub-count');
  function shown() {{
    var exp = Number(localStorage.getItem(EXPECT_KEY) || 0);
    return Math.max(BAKED, exp);
  }}
  if (el) el.textContent = shown();
  fetch('subscribers.json', {{cache: 'no-store'}}).then(function(r) {{
    return r.json();
  }}).then(function(d) {{
    var real = Number(d.count) || 0;
    var exp = Number(localStorage.getItem(EXPECT_KEY) || 0);
    if (exp && real >= exp) localStorage.removeItem(EXPECT_KEY); /* permanent now */
    if (el) el.textContent = Math.max(real, Number(localStorage.getItem(EXPECT_KEY) || 0));
  }}).catch(function() {{}});
  var form = veil.querySelector('form');
  if (form) form.addEventListener('submit', function() {{
    var next = shown() + 1;
    localStorage.setItem(EXPECT_KEY, String(next));
    if (el) el.textContent = next;
  }});
}})();
</script>'''

def smile_ad(heading, text):
    return f'''<div class="wave" aria-hidden="true" style="transform:scaleY(-1);"><svg viewBox="0 0 720 20" preserveAspectRatio="none"><path d="{WAVE_PATH}" fill="#2a211c"/></svg></div>
<section class="band-black" style="margin-top:-1px;"><div class="hero-row">
<div class="hero-copy">
<div class="eyebrow gold">SMILE</div>
<h2 style="color:#fff;margin-bottom:.8rem;">{heading}</h2>
<p style="opacity:.88;margin-bottom:1.2rem;">{text}</p>
<a class="btn btn-lg" href="{SMILE_URL}">Visit smileprompt.ai</a>
<small style="display:block;margin-top:1rem;opacity:.75;"><strong>Smile is free to use!</strong> The Smile Prompt Pack goes deeper.</small>
</div>
<div class="hero-art"><a href="{SMILE_URL}">{phone_svg()}</a></div>
</div></section>
{wave("#2a211c")}'''

def footer():
    cols = ""
    for cat, c in CATEGORIES.items():
        subs = "".join(
            f'<a href="{slugify(s)}.html">{s}</a>' for s in c["subs"])
        cols += (f'<div><a class="head" href="{c["slug"]}.html">'
                 f'<span class="fdot" style="background:{c["color"]}"></span>{cat}</a>{subs}</div>')
    shop_col = (
        '<div><a class="head" href="shop.html">Shop</a>'
        + "".join(f'<a href="{slug}.html">{p["name"]}</a>' for slug, p in FREEBIES.items())
        + "".join(f'<a href="{slug}.html">{p["name"]}</a>' for slug, p in PRODUCTS.items())
        + '<a href="login.html">Prompt Login</a></div>')
    company_col = (
        '<div><span class="head">Company</span>'
        '<a href="about.html">About</a>'
        f'<a href="{SMILE_URL}">Smile</a>'
        '<a href="index.html">Home</a></div>')
    return f'''<div class="wave" aria-hidden="true" style="transform:scaleY(-1);"><svg viewBox="0 0 720 20" preserveAspectRatio="none"><path d="{WAVE_PATH}" fill="#2a211c"/></svg></div>
<footer style="margin-top:-1px;"><div class="container">
<div class="hero-row" style="padding:1.5rem 0 2.5rem;">
<div class="hero-copy">
<div class="eyebrow gold">SMILE</div>
<h2 style="color:#fff;margin-bottom:.8rem;">Prompting Help When You Need It.</h2>
<p style="opacity:.85;margin-bottom:1.2rem;">Smile is a prompt language whose sections open with a smile. Learn it, use it, and bring goodwill into everything you write to AI.</p>
<a class="btn btn-md" href="{SMILE_URL}">Visit smileprompt.ai</a>
<small style="display:block;margin-top:1rem;opacity:.75;"><strong>Smile is free to use!</strong> The Smile Prompt Pack goes deeper.</small>
</div>
<div class="hero-art" style="flex-basis:14rem;"><a href="{SMILE_URL}">{phone_svg()}</a></div>
</div>
<div class="foot-grid">{cols}{shop_col}{company_col}</div>
<div class="foot-close">
<img class="buddha-eyes" src="assets/buddha_eyes.png" alt="Buddha eyes">
<div class="hhm notranslate" translate="no" lang="zh" aria-label="Hsin Hsin Ming, the original Chinese">{HSIN_HSIN_MING}</div>
</div></div>
<div class="foot-legal">&copy; 2026 {SITE_NAME}. May this writing benefit all beings.</div>
</footer>'''

def page(title, description, body):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="google" content="notranslate">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
{header()}
{body}
{footer()}
{popup()}
</body>
</html>'''

FREE_CTA = ('<button class="btn btn-lg join-trigger">'
            '<img class="bicon" src="assets/img/icon-free-prompts.png" alt="">'
            'Send Me The Free Prompts</button>')

def book_object():
    """The free prompts as a solid thing standing on its plinth."""
    return ('<div class="hero-object join-trigger" style="cursor:pointer;">'
            '<img class="book" src="assets/img/free-prompts-book.png" '
            'alt="The book of free prompts">'
            '<img class="plinth" src="assets/img/book-plinth.png" alt="">'
            '</div>')

def freebie_band(cat=None, h="h2"):
    which = f"{cat} " if cat else ""
    return f'''<section class="band-black" style="padding:2.6rem 0 2.2rem;">
{shape("shape-crystal-2", "b", "right:2%;top:8%;width:9rem;")}
<div class="hero-row">
<div class="hero-copy">
<{h} style="font-size:1.9rem;margin-bottom:.8rem;">Save Time And Effort With Our FREE {which}Prompts</{h}>
<p style="opacity:.9;margin-bottom:1.2rem;">Get this FREE prompt set to make your writing to AI clear and kind. You'll never stare at a blank prompt again with these easy-to-use prompts.</p>
{FREE_CTA}
</div>
<div class="hero-art">{book_object()}</div>
</div></section>
{wave("#2a211c")}'''

def post_card(p, k=0):
    return (f'<a href="{p["slug"]}.html" class="post-card" style="--pc:{cat_color(p["category"])}">'
            f'{card_art(p, k)}'
            f'<h3>{p["title"]}</h3><p>{p["description"]}</p></a>')

def product_mini(slug, p):
    """Homepage / Featured Products card: image + title only."""
    return (f'<a href="{slug}.html" class="product-card" style="padding:1.4rem;">'
            f'<img class="product-img" src="assets/img/{p["img"]}" alt="{p["name"]}">'
            f'<h3 style="font-size:1rem;">{p["name"]}</h3></a>')

def product_card(slug, p):
    """Shop-index card: image, title, description, Learn More. No price."""
    return (f'<a href="{slug}.html" class="product-card">'
            f'<img class="product-img" src="assets/img/{p["img"]}" alt="{p["name"]}">'
            f'<h3>{p["name"]}</h3><p>{p["blurb"]}</p>'
            f'<span class="btn btn-md btn-dark" style="margin-top:.4rem;">Learn More</span></a>')

def phone_svg():
    """A drawn phone holding a Smile screen — the ad-band image slot."""
    return '''<svg viewBox="0 0 220 300" role="img" aria-label="Smile on a phone">
<rect x="55" y="10" width="110" height="220" rx="18" fill="#ffffff" stroke="#e6e4de"/>
<rect x="63" y="30" width="94" height="44" rx="6" fill="#2a211c"/>
<text x="110" y="58" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="18" fill="#b4485a">(-:</text>
<rect x="63" y="84" width="94" height="16" rx="8" fill="#b4485a"/>
<text x="110" y="96" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="9" font-weight="700" fill="#2a211c">Open a Section</text>
<g fill="#e6e4de">
<rect x="63" y="112" width="94" height="7" rx="3"/><rect x="63" y="126" width="78" height="7" rx="3"/>
<rect x="63" y="140" width="88" height="7" rx="3"/><rect x="63" y="154" width="64" height="7" rx="3"/></g>
<rect x="63" y="172" width="94" height="16" rx="8" fill="#8c3648"/>
<text x="110" y="184" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="9" font-weight="700" fill="#2a211c">:-) Close It</text>
<circle cx="110" cy="215" r="8" fill="#e6e4de"/>
<path d="M30 250 Q 60 230 110 244 Q 165 258 195 242 L 195 300 L 30 300 Z" fill="#c9c9cf" opacity=".5"/>
</svg>'''

# ---------------- pages ----------------

def build_index(posts):
    cards = "".join(post_card(p, k) for k, p in enumerate(posts))
    products = "".join(product_mini(s, p) for s, p in PRODUCTS.items())
    cat_links = " or ".join(
        f'<a href="{c["slug"]}.html">{cat}</a>' for cat, c in CATEGORIES.items())
    body = f'''<section class="band-black" style="padding:4rem 0 3rem;">
{shape("shape-artistic-1", "a", "left:-3%;top:12%;width:16rem;opacity:.9;")}
{shape("shape-crystal-1", "b", "right:-2%;top:6%;width:13rem;")}
{shape("shape-digital-2", "c", "right:26%;bottom:4%;width:8rem;")}
<div class="hero-row">
<div class="hero-copy">
<h1 style="margin-bottom:1rem;">Stop Struggling With AI Prompts.</h1>
<p style="opacity:.9;margin-bottom:1.4rem;font-size:1.08rem;">Get our proven prompt sets to make speaking with AI clear and kind while keeping every reply useful.</p>
{FREE_CTA}
</div>
<div class="hero-art">{book_object()}</div>
</div></section>
{wave("#2a211c")}
<section class="band-quiet trust"><div class="container">
<div class="awards-row">
{"".join(f'<div class="award"><img src="assets/img/{img}" alt="{t}"><div class="award-title">{t}</div><div class="award-sub">{sub}</div></div>' for img, t, sub in AWARDS)}
</div>
<div class="trust-grid">
<div class="trust-tile"><div class="stat-num">11 Years</div>
<div class="stat-label">Researching &amp; Practicing Artificial Intelligence
<span class="stat-sub">Ph.D in Natural Language Processing</span>
<span class="stat-sub">Interpretable Vector Spaces of Neural Networks</span>
<span class="stat-sub">Semantic Vector Space Directions for Small Interpretable Classifiers Built from Neural Networks</span>
</div></div>
<div class="trust-tile"><div class="stat-num">5 Years</div>
<div class="stat-label">Prompt Engineering
<span class="stat-sub">Long-context multi-turn agentic prompt engineering</span>
<span class="stat-sub">Local LLM (DeepSeek, Qwen, Gemma) &amp; Foundation Model Prompts (Claude, ChatGPT, Kimi, Gemini)</span>
</div></div>
<div class="trust-tile"><div class="stat-num">12 Years</div>
<div class="stat-label">On the Spiritual Path
<span class="stat-sub">Enlightened 11th November 2020 (Free from intrinsic dukkha)</span>
<span class="stat-sub">Met my twin flame partner on the 11th June 2021</span>
<span class="stat-sub">Monk for three months in Thai Forest Tradition (Dhammakaya during 2025)</span>
</div></div>
</div></div></section>
<section>
{shape("shape-spiritual-1", "a", "left:1%;bottom:6%;width:11rem;opacity:.85;")}
{shape("shape-fusion-1", "b", "right:0;top:10%;width:12rem;opacity:.85;")}
<div class="hero-row">
<div class="hero-art" style="order:-1;"><img src="assets/img/product-professional-pack.png" alt="The Professional Tier Prompt Pack" style="filter:drop-shadow(0 18px 28px rgba(36,28,23,.35));"></div>
<div class="hero-copy" style="text-align:center;">
<div class="eyebrow">HANDBOOKS AND PROMPT PACKS</div>
<h2 style="margin-bottom:.8rem;">Perfect Prompts Made Simple.</h2>
<p style="margin-bottom:1.4rem;color:var(--muted);">Skip years of trial and error. Get straight answers about writing to AI, right the first time.</p>
<a class="btn btn-lg btn-dark" href="shop.html"><img class="bicon" src="assets/img/icon-show-everything.png" alt="">Show Me Everything</a>
</div>
</div>
<div class="container" style="margin-top:2.5rem;"><div class="grid-2">{products}</div></div>
</section>
{smile_ad("Speak to AI With a Smile.", "Smile is a prompt language built from emoticons — the faces are the delimiters, and their features are the syntax. Every section opens with goodwill.")}
<section><div class="container">
<div class="sec-head"><h2>Articles</h2>
<div class="see-all">See all in {cat_links}</div></div>
<div class="post-grid">{cards}</div>
</div></section>'''
    return page(f"{SITE_NAME} — Prompts and Dharma",
                "Writing on prompt engineering and Buddhism, with free prompts by email.", body)

def build_hub(cat, c, posts):
    sections = ""
    for sub, blurb in c["subs"].items():
        sub_posts = [p for p in posts if sub in p["tags"]]
        if not sub_posts:
            continue  # their hubs show only sections that hold guides
        grid = "".join(post_card(p, k) for k, p in enumerate(sub_posts))
        sections += f'''<div class="sec-head" style="margin-top:2.5rem;"><h2>{sub}</h2>
<div class="see-all"><a href="{slugify(sub)}.html">See all the guides &#187;</a></div></div>
<div class="post-grid">{grid}</div>'''
    body = f'''{freebie_band(cat)}
<section><div class="container">
<h1 style="position:absolute;left:-999rem;">{cat}</h1>
{sections}
</div></section>'''
    return page(f"{cat} — {SITE_NAME}", c["blurb"], body)

def build_sub(cat, sub, blurb, posts):
    sub_posts = [p for p in posts if sub in p["tags"]]
    grid = ("".join(post_card(p, k) for k, p in enumerate(sub_posts))
            if sub_posts else
            f'<p style="color:var(--muted);">Writing for {sub} is on its way.</p>')
    body = f'''<section class="band-black hero" style="padding:3rem 0 2.6rem;">
<div class="container-900"><h1>{sub}</h1><p>{blurb}</p></div></section>
{wave("#2a211c")}
<section><div class="container"><div class="post-grid">{grid}</div></div></section>'''
    return page(f"{sub} — {SITE_NAME}", blurb, body)

def build_article(p, posts):
    color = cat_color(p["category"])
    others = [q for q in posts if q["slug"] != p["slug"] and q["category"] == p["category"]]
    more = "".join(post_card(q, k) for k, q in enumerate(others[:6])) or \
        '<p style="color:var(--muted);">More writing is on its way.</p>'
    featured = "".join(product_mini(s, pr) for s, pr in PRODUCTS.items())
    # Our Pick — the pack belonging to this article's audience, standing
    # inside the body after its opening, as on the reference site.
    pack_slug = ("smile-prompt-pack" if p["category"] == "Prompt Engineering"
                 else "professional-prompt-pack")
    pack = PRODUCTS[pack_slug]
    ourpick = (f'<div class="ourpick"><div class="op-badge">Our Pick</div>'
               f'<div class="op-art"><img src="assets/img/{pack["img"]}" alt="{pack["name"]}"></div>'
               f'<div class="op-body"><h3>{pack["name"]}</h3><p>{pack["blurb"]}</p>'
               f'<a class="btn btn-md" href="{pack_slug}.html">Get the Pack</a></div></div>')
    body_html = p["body"]
    first_break = body_html.find("</p>")
    if first_break != -1:
        cut = first_break + 4
        body_html = body_html[:cut] + ourpick + body_html[cut:]
    body = f'''{freebie_band()}
<article class="container-800" style="--pc:{color}">
<h1>{p["title"]}</h1>
<div class="byline">
<span class="byline-avatar">☸</span>
<strong>{SITE_NAME}</strong><span class="divider">·</span>
<span>{p["date"]}</span><span class="divider">·</span>
<span>{p["readtime"]} min read</span><span class="divider">·</span>
<a class="chip" href="{slugify(p["subcategory"])}.html">{p["subcategory"]}</a>
</div>
{body_html}
<a href="about.html" class="author-card">
<div class="a-mark">☸</div>
<div><h3>{SITE_NAME}</h3>
<p>Writing on prompt engineering and Buddhism — languages for speaking with AI, and the dharma written plainly. May it benefit all beings.</p></div>
</a>
</article>
<section style="padding-top:0;"><div class="container">
<div class="sec-head"><h2>Featured Prompts</h2>
<div class="see-all"><a href="shop.html">Shop All</a></div></div>
<div class="grid-2">{featured}</div>
</div></section>
<section style="padding-top:0;"><div class="container">
<div class="sec-head"><h2>More Reading</h2>
<div class="see-all">See more in <a href="{slugify(p["subcategory"])}.html">{p["subcategory"]}</a></div></div>
<div class="post-grid">{more}</div>
</div></section>'''
    return page(f'{p["title"]} — {SITE_NAME}', p["description"], body)

def build_shop():
    products = "".join(product_card(s, p) for s, p in PRODUCTS.items())
    body = f'''<section class="band-black hero" style="padding:3rem 0 2.6rem;">
<div class="container-900"><h1>Prompts and Guides</h1>
<p>Make prompting simple with our prompt sets. The free sets arrive by email when you join the mailing list; the packs hold everything, yours for life.</p></div></section>
{wave("#2a211c")}
<section><div class="container"><div class="grid-2">{products}</div></div></section>'''
    return page(f"Shop — {SITE_NAME}", "Free prompt sets and full prompt packs.", body)

def build_free_lander(slug, p, which):
    body = f'''<section class="band-black hero">
<div class="container-900">
<h1>Get The {p["name"]} — 100% Free</h1>
<p>Join the mailing list and the {which} free prompt set is sent straight to your inbox, ready to use the moment it arrives.</p>
<div style="max-width:15rem;margin:0 auto 1.4rem;"><img src="assets/img/free-prompts-book.png" alt="{p["name"]}" style="filter:drop-shadow(0 16px 26px rgba(0,0,0,.4));"></div>
{FREE_CTA}
<div class="trust-chips"><span>100% Free</span><span>Instant Delivery</span><span>Unsubscribe Any Time</span></div>
</div></section>
<section><div class="container">
<div class="eyebrow gold" style="text-align:center;">WHAT YOU'LL GET FOR FREE</div>
<h2 style="text-align:center;margin-bottom:2rem;">Prompts You Can Use Today.</h2>
<div class="grid-3">
<div class="feature-card"><h3>Ready to use</h3><p>Each prompt is complete — paste it in and begin. Nothing to configure, nothing to study first.</p></div>
<div class="feature-card"><h3>Explained</h3><p>Every prompt carries a short telling of what it does and when to reach for it.</p></div>
<div class="feature-card"><h3>Yours to keep</h3><p>Take them, change them, make them your own. They are given freely.</p></div>
</div>
<div style="text-align:center;margin-top:2rem;"><button class="btn btn-lg join-trigger">Send Me The Free Prompts</button></div>
</div></section>
<section class="band-quiet"><div class="container-900">
<div class="eyebrow gold">NO CATCH</div>
<h2 style="margin-bottom:1rem;">Why Free? What's The Catch?</h2>
<p>In truth, there is no catch. This site was just created, and the mailing list is new — the free prompts are the entry point, given so the work can be useful from the first day. The full <a href="{'smile-prompt-pack' if 'Smile' in which else 'professional-prompt-pack'}.html"><strong>{'Smile' if 'Smile' in which else 'Professional Tier'} Prompt Pack</strong></a> exists for those who want everything, and the free set stands whole on its own.</p>
<p style="margin-top:1rem;">When you join, you'll also receive new writing by email as it lands. Unsubscribe in one click whenever you wish; your email is never sold or shared.</p>
</div></section>
<section class="band-black" style="text-align:center;">
<div class="container-800">
<h2 style="color:#fff;margin-bottom:1rem;">The prompts are one click away.</h2>
<button class="btn btn-lg join-trigger">Send Me The Free Prompts</button>
</div></section>'''
    return page(f'{p["name"]} — {SITE_NAME}', p["blurb"], body)

def build_paid_lander(slug, p, which):
    body = f'''<section class="band-black hero">
<div class="container-900">
<h1>{p["name"]}</h1>
<p>Every {which} prompt in one place — complete, explained, and held in your account for life.</p>
<div style="max-width:16rem;margin:0 auto 1.4rem;"><img src="assets/img/{p["img"]}" alt="{p["name"]}" style="filter:drop-shadow(0 16px 26px rgba(0,0,0,.4));"></div>
<a class="btn btn-lg btn-rose" href="shop.html">Buy Now For Only {p["price"]}</a>
<div class="trust-chips"><span>One-time payment</span><span>No subscription</span><span>100% money-back guarantee</span></div>
</div></section>
<section><div class="container-800">
<h2 style="margin-bottom:1rem;">Here's What You Get With This Prompt Pack…</h2>
<p>When you purchase the pack, everything is delivered to your account instantly, and every future addition to the pack is yours without paying again.</p>
<ul class="checklist" style="margin-top:1.4rem;">
<li>The complete {which} prompt collection, each prompt whole and ready to use</li>
<li>A plain telling of what every prompt does and when to reach for it</li>
<li>All future prompts added to the pack, forever</li>
<li>Your prompts held in your account, reachable from any device</li>
</ul>
<div style="text-align:center;margin-top:2rem;"><a class="btn btn-lg" href="shop.html">Buy Now For Only {p["price"]}</a></div>
</div></section>
<section class="band-quiet"><div class="container">
<div class="eyebrow gold" style="text-align:center;">COMMON QUESTIONS</div>
<h2 style="text-align:center;margin-bottom:2rem;">Frequently Asked Questions</h2>
<div class="faq-grid">
<div><h3>How do I receive the prompts?</h3><p>Once your payment is complete, the pack opens in your account instantly, and you can return to it at any time, forever.</p></div>
<div><h3>Do I get future additions?</h3><p>Yes — buy the pack once and every prompt added to it later is included, at no further cost.</p></div>
<div><h3>Is there a money-back guarantee?</h3><p>Yes. If the pack doesn't serve you, your money returns to you in full.</p></div>
<div><h3>What's the difference from the free set?</h3><p>The free set is a whole, generous beginning. The pack holds everything — the full collection, with all that is yet to come.</p></div>
</div></div></section>
<section class="band-black" style="text-align:center;">
<div class="container-800">
<h2 style="color:#fff;margin-bottom:1rem;">Ready when you are.</h2>
<a class="btn btn-lg" href="shop.html">Buy Now For Only {p["price"]}</a>
<small style="display:block;margin-top:1rem;opacity:.75;">One-time payment. No subscription. 100% money-back guarantee.</small>
</div></section>'''
    return page(f'{p["name"]} — {SITE_NAME}', p["blurb"], body)

def build_bundle():
    body = f'''<section class="band-black hero">
<div class="container-900">
<h1>{BUNDLE["name"]}</h1>
<p>{BUNDLE["blurb"]}</p>
<div style="max-width:16rem;margin:0 auto 1.4rem;"><img src="assets/img/product-professional-pack.png" alt="{BUNDLE["name"]}" style="filter:drop-shadow(0 16px 26px rgba(0,0,0,.4));"></div>
<a class="btn btn-lg btn-rose" href="shop.html">Buy Both For Only {BUNDLE["price"]}</a>
<div class="trust-chips"><span>One-time payment</span><span>No subscription</span><span>100% money-back guarantee</span></div>
</div></section>
<section><div class="container-800">
<h2 style="margin-bottom:1rem;">Two packs, one home.</h2>
<ul class="checklist" style="margin-top:1.4rem;">
<li>The Professional Tier Prompt Pack — the full collection</li>
<li>The Smile Prompt Pack — every Smile prompt</li>
<li>All future additions to both packs, forever</li>
<li>Everything held together in your account</li>
</ul>
<div style="text-align:center;margin-top:2rem;"><a class="btn btn-lg" href="shop.html">Buy Both For Only {BUNDLE["price"]}</a></div>
</div></section>'''
    return page(f'{BUNDLE["name"]} — {SITE_NAME}', BUNDLE["blurb"], body)

def build_about():
    products = "".join(product_mini(s, p) for s, p in PRODUCTS.items())
    body = f'''<section class="band-black hero" style="padding:3rem 0 2.6rem;">
<div class="container-900">
<h1>We Simplify Prompting and Practice.</h1>
<p>Writing that makes speaking with AI clear and brings the dharma into plain words — made to be useful from the first reading.</p>
</div></section>
<section><div class="container-800">
<h2 style="margin-bottom:1rem;">About {SITE_NAME}</h2>
<p>This site holds two streams of work. The first is prompt engineering — languages for speaking with AI, including the Smile prompt language, whose sections open with a smile. The second is Buddhism — enlightenment, poetry, projects, and story, written from a life of practice.</p>
<p style="margin-top:1rem;">Everything here is offered so that it benefits whoever finds it. The mailing list carries new writing as it lands, and the free prompt sets are given to every subscriber.</p>
</div></section>
<section class="band-quiet"><div class="container" style="text-align:center;">
<div class="eyebrow gold">PROMPTS AND GUIDES</div>
<h2 style="margin-bottom:2rem;">Perfect Prompts Made Simple.</h2>
<div class="grid-2" style="text-align:left;">{products}</div>
</div></section>
{smile_ad("Speak to AI With a Smile.", "Smile is a prompt language built from emoticons. Its home is smileprompt.ai — visit to meet it.")}'''
    return page(f"About — {SITE_NAME}",
                "About Dr Thomas Ager — prompting and practice, written plainly.", body)

def build_login():
    body = f'''<section class="band-black hero">
<div class="container-900">
<h1>Prompt Login</h1>
<p>Your account will hold every prompt you have access to — the free sets and any packs you've taken up. Accounts are on their way; joining the mailing list today reserves your place.</p>
<button class="btn btn-lg join-trigger">Join The Mailing List</button>
</div></section>'''
    return page(f"Login — {SITE_NAME}", "Prompt login — accounts are on their way.", body)

# ---------------- build ----------------

def main():
    SITE.mkdir(exist_ok=True)
    (SITE / "assets").mkdir(exist_ok=True)
    for a in ASSETS.iterdir():
        if a.is_dir():
            shutil.copytree(a, SITE / "assets" / a.name, dirs_exist_ok=True)
        else:
            shutil.copy(a, SITE / "assets" / a.name)
    (SITE / "subscribers.json").write_text(
        json.dumps({"count": SUB_COUNT}), encoding="utf-8")
    posts = load_posts()
    out = {"index.html": build_index(posts),
           "shop.html": build_shop(),
           "about.html": build_about(),
           "login.html": build_login(),
           f'{BUNDLE["slug"]}.html': build_bundle()}
    for cat, c in CATEGORIES.items():
        out[f'{c["slug"]}.html'] = build_hub(cat, c, posts)
        for sub, blurb in c["subs"].items():
            out[f"{slugify(sub)}.html"] = build_sub(cat, sub, blurb, posts)
    for p in posts:
        out[f'{p["slug"]}.html'] = build_article(p, posts)
    out["drthomasager-free-prompts.html"] = build_free_lander(
        "drthomasager-free-prompts", FREEBIES["drthomasager-free-prompts"], "DrThomasAger")
    out["smile-free-prompts.html"] = build_free_lander(
        "smile-free-prompts", FREEBIES["smile-free-prompts"], "Smile")
    for slug, prod in PRODUCTS.items():
        which = "Smile" if slug.startswith("smile") else "Professional"
        out[f"{slug}.html"] = build_paid_lander(slug, prod, which)
    for name, html in out.items():
        (SITE / name).write_text(html, encoding="utf-8")
    print(f"Built {len(out)} pages into {SITE}")

if __name__ == "__main__":
    main()
