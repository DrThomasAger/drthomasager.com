"""Build hanjopurebuddha.com into site/.

    python3 build.py

Reads every teacher folder under teachers/<slug>/ and renders:
  site/index.html                 the guru browsing grid
  site/gurus/<slug>/index.html    that teacher's archive viewer, data embedded
  site/gurus/<slug>/items.json    the raw data, for anyone who wants it
  site/gurus/<slug>/quotes.json
  site/gurus/<slug>/meta.json

A teacher folder holds:
  meta.json       name, dates, places, one-line, portrait, copyright statement,
                  confidence legend; see teachers/ug-krishnamurti/meta.json
  items.json      the media catalogue (video, audio, text, image, archive, community)
  quotes.json     the quotes, each with book, chapter, confidence, sources
  timeline.md     a markdown table | Date | Event | Place | of life events
  *.md            any prose files, copied through as-is
  catalogue/      the researchers' full reports, copied through as-is
"""
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent
import sys
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))  # smilecompose sits beside this file, also when another build loads it
TEACHERS = ROOT / "teachers"
SITE = ROOT / "site"
TPL = ROOT / "templates"


def read_json(p, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def read_events(p):
    events = []
    if not p.exists():
        return events
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith("|") and not line.startswith("| Date") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3:
                events.append({"date": cells[0], "event": cells[1], "place": cells[2]})
    return events



SONG_PARTS = ("STYLE", "LYRICS", "SOURCES", "RHYMES", "COUNT")
POST_PARTS = ("QUOTE", "CAPTION", "SOURCE", "LINK", "TAGS")
PART_NAMES = {"STYLE": "Style", "LYRICS": "Lyrics", "SOURCES": "Sources", "COUNT": "Count",
              "RHYMES": "Rhymes", "QUOTE": "Quotation", "CAPTION": "Caption", "SOURCE": "Source", "LINK": "Link", "TAGS": "Hashtags"}
COPYABLE = {"STYLE": "Copy style for Suno", "LYRICS": "Copy lyrics for Suno", "QUOTE": "Copy the quotation",
            "CAPTION": "Copy the caption", "TAGS": "Copy the hashtags"}


def song_html(body):
    """A reply laid out in named parts, a Suno song (STYLE, LYRICS, SOURCES,
    COUNT) or an Instagram post (QUOTE, CAPTION, SOURCE, LINK, TAGS), each
    part's name on a line of its own: line breaks kept, each part ready to
    copy. Returns None for any other body."""
    import html as _h
    lines = body.splitlines()
    for parts, must in ((SONG_PARTS, "LYRICS"), (POST_PARTS, "CAPTION")):
        marks = [i for i, l in enumerate(lines) if l.strip() in parts]
        if any(lines[i].strip() == must for i in marks):
            break
    else:
        return None
    head = "\n".join(lines[:marks[0]]).strip()
    out = [md_lite(head)] if head else []
    for n, i in enumerate(marks):
        part = lines[i].strip()
        text = "\n".join(lines[i + 1:(marks[n + 1] if n + 1 < len(marks) else len(lines))]).strip("\n")
        copy = f' <button class="btn copy" type="button" data-copy="{part.lower()}">{COPYABLE[part]}</button>' if part in COPYABLE else ""
        size = f' <span class="note">{len(text):,} characters</span>' if part in ("STYLE", "LYRICS", "CAPTION") else ""
        out.append(f'<h2>{PART_NAMES[part]}{size}{copy}</h2><pre class="song" id="song-{part.lower()}">{_h.escape(text)}</pre>')
    return "\n".join(out)


def md_lite(text):
    """A small markdown-to-HTML for the prose files: headings, paragraphs,
    lists, blockquotes, tables, links, emphasis, code."""
    import html as _h
    out, para, lst, quote, table = [], [], None, [], []
    ordered = False
    def inline(s):
        s = _h.escape(s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
        s = re.sub(r"\[([^\]]+)\]\(((?:\.\./|\./)[^)\s]+)\)", r'<a href="\2">\1</a>', s)
        s = re.sub(r"(?<![\"'>=])(https?://[^\s<)]+)", r'<a href="\1" target="_blank" rel="noopener">\1</a>', s)
        return s
    def flush():
        nonlocal para, lst, quote, table, ordered
        if para: out.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
        if lst: tag = "ol" if ordered else "ul"; out.append(f"<{tag}>" + "".join(f"<li>{inline(i)}</li>" for i in lst) + f"</{tag}>"); lst = None
        if quote: out.append("<blockquote><p>" + inline(" ".join(quote)) + "</p></blockquote>"); quote = []
        if table:
            rows = [r for r in table if not re.match(r"^\|?\s*-", r)]
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
            if cells:
                head = "".join(f"<th>{inline(c)}</th>" for c in cells[0])
                body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:])
                out.append(f'<div class="tablewrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
            table = []
    for line in text.splitlines():
        if line.startswith("#"):
            flush(); level = min(len(line) - len(line.lstrip("#")), 3); out.append(f"<h{max(level,2)}>{inline(line.lstrip('#').strip())}</h{max(level,2)}>")
        elif line.startswith("|"):
            if para or lst or quote: flush()
            table.append(line)
        elif line.startswith(">"):
            if para or lst or table: flush()
            quote.append(line.lstrip(">").strip())
        elif re.match(r"^\s*(?:[-*]|\d+\.) ", line):
            num = bool(re.match(r"^\s*\d+\. ", line))
            if para or quote or table or (lst and num != ordered): flush()
            ordered = num
            lst = (lst or []) + [re.sub(r"^\s*(?:[-*]|\d+\.) ", "", line)]
        elif not line.strip():
            flush()
        else:
            if lst is not None and line.startswith("  "):
                lst[-1] += " " + line.strip()
            elif quote and not para:
                quote.append(line.strip())
            else:
                if lst or quote or table: flush()
                para.append(line.strip())
    flush()
    return "\n".join(out)


def teacher_style(meta):
    acc = meta.get("accent"); acc_dark = meta.get("accent_dark") or acc
    css = ""
    if acc:
        css += f":root {{ --accent: {acc_dark}; }} @media (prefers-color-scheme: dark) {{ :root:not([data-theme=\"light\"]) {{ --accent: {acc}; }} }} :root[data-theme=\"dark\"] {{ --accent: {acc}; }}"
    if meta.get("display_font"):
        css += f" :root {{ --display: \"{meta['display_font']}\", Georgia, serif; }}"
    return css


def font_link(meta):
    f = meta.get("display_font")
    if not f:
        return ""
    fam = f.replace(" ", "+")
    return f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={fam}:ital,wght@0,400;0,500;0,600;1,400&display=swap">'


def embed(payload):
    return json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")


SECTIONS = ["archive", "quotes", "timeline", "people", "copyright", "sources", "about"]
SITE_CONF = read_json(ROOT / "site.json", {}) if (ROOT / "site.json").exists() else {}


def github_links(slug=None):
    """Where the archive is open on GitHub: the code and data, the teacher's folder, the media releases."""
    repo, branch, prefix = SITE_CONF.get("repo", ""), SITE_CONF.get("branch", "main"), SITE_CONF.get("prefix", "")
    if not repo:
        return {}
    base = f"https://github.com/{repo}"
    return {"code": f"{base}/tree/{branch}/{prefix}".rstrip("/"), "teacher": f"{base}/tree/{branch}/{prefix}teachers/{slug}" if slug else "",
            "releases": f"{base}/releases", "repo": base}
FORMATS = read_json(ROOT / "formats.json", {"formats": []}) if (ROOT / "formats.json").exists() else {"formats": []}


def stable_id(prefix, *parts):
    import hashlib
    return prefix + hashlib.sha1("|".join(str(p or "") for p in parts).encode("utf-8")).hexdigest()[:8]


def give_ids(events, people):
    for e in events:
        e.setdefault("id", stable_id("ev", e.get("date"), e.get("event")))
    for p in people:
        p.setdefault("id", stable_id("p", p.get("name")))


def apply_edits(data, edits):
    """Overlay hand edits (edits.json) on the merged datasets. data is a dict of
    dataset name -> list of records with ids, plus 'meta' -> dict."""
    for ds in ("quotes", "items", "events", "people"):
        e = edits.get(ds) or {}
        recs = data.get(ds, [])
        removed = set(e.get("remove") or [])
        recs = [r for r in recs if r.get("id") not in removed]
        upd = e.get("update") or {}
        for r in recs:
            if r.get("id") in upd:
                r.update(upd[r["id"]])
                r["edited"] = True
        have = {r.get("id") for r in recs}
        for a in e.get("add") or []:
            if a.get("id") and a["id"] not in have:
                a = dict(a); a["added"] = True
                recs.append(a)
        data[ds] = recs
    for k, v in (edits.get("meta") or {}).items():
        data["meta"][k] = v
    return data


def front_matter(text):
    """Split '---\nkey: value\n---\nbody' into (dict, body)."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    fm = {}
    for line in text[3:end].strip().splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm, text[end + 4:].lstrip("\n")


def edit_url(slug, filename, new=False):
    repo, branch, prefix = SITE_CONF.get("repo", ""), SITE_CONF.get("branch", "main"), SITE_CONF.get("prefix", "")
    if not repo:
        return ""
    kind = "new" if new else "edit"
    return f"https://github.com/{repo}/{kind}/{branch}/{prefix}teachers/{slug}/{filename}"
VERDICT_RANK = {"corroborated-primary": 0, "corroborated-secondary": 1, "primary-source": 2, "multi-source": 3, "single-source": 4, "disputed": 6, "not-found": 7, "not-ug": 9}


def esc(s):
    import html as _h
    return _h.escape(str(s if s is not None else ""))


RULED_OUT = ("not-ug", "disputed", "not-found")
DOCTYPE = '<!DOCTYPE html>\n<html lang="en">\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'


def write_page(path, html):
    """Every page opens with a doctype, its language, its encoding and a
    viewport, so phones render it at their own width and search engines read it as mobile ready."""
    path.write_text(html if html.lstrip().lower().startswith("<!doctype") else DOCTYPE + html, encoding="utf-8")


def page_url(slug, rel=""):
    base = (SITE_CONF.get("gurus_url") or "").rstrip("/")
    return f"{base}/{slug}/{rel}" if base else ""


def seo_head(title, desc, url, og_type="website", ld=None, keywords=""):
    """The tags a search engine and a link preview read: description,
    canonical address, Open Graph, and schema.org data as JSON-LD."""
    h = []
    if keywords:
        h.append(f'<meta name="keywords" content="{esc(keywords)}">')
    if url:
        h += [f'<link rel="canonical" href="{esc(url)}">', f'<meta property="og:url" content="{esc(url)}">']
    h += [f'<meta property="og:title" content="{esc(title)}">', f'<meta property="og:type" content="{og_type}">', '<meta name="twitter:card" content="summary">']
    if desc:
        h.append(f'<meta property="og:description" content="{esc(desc)}">')
    for block in ld or []:
        h.append('<script type="application/ld+json">' + embed(block) + "</script>")
    return "\n".join(h)


def crumbs_ld(pairs):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(pairs) if u]}


def plain_text(md, n=158):
    """The first prose paragraph of a markdown body, without its marks, cut at a word near n characters."""
    for block in re.split(r"\n\s*\n", md):
        b = block.strip()
        if not b or b[0] in "#>|-*!<" or b.startswith("1."):
            continue
        s = re.sub(r"[*_`]|\[([^\]]+)\]\([^)]+\)", lambda m: m.group(1) or "", b)
        s = re.sub(r"\s+", " ", s).strip()
        return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(",.;:") + "…"
    return ""


def faq_of(md):
    """Questions and answers from a section headed 'Questions people ask':
    each ### heading (or a bold line) ending in ? is a question, the text under it the answer."""
    m = re.search(r"(?ms)^##\s+Questions people ask\s*$(.*?)(?=^##\s|\Z)", md)
    if not m:
        return []
    out, q, ans = [], None, []
    for line in m.group(1).splitlines():
        h = re.match(r"^(?:###\s+|\*\*)(.+?\?)(?:\*\*)?\s*$", line.strip())
        if h:
            if q and ans:
                out.append((q, " ".join(ans)))
            q, ans = h.group(1).strip("* "), []
        elif q and line.strip():
            ans.append(re.sub(r"^>\s*|[*_`]", "", line.strip()))
    if q and ans:
        out.append((q, " ".join(ans)))
    return out


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def phrase_score(ph):
    """Search worth of one phrase: demand (1 to 5) times the room left by competition (6 minus 1 to 5)."""
    return num(ph.get("demand")) * (6 - num(ph.get("competition")))


def read_pillars(folder, quotes, comps):
    """The content pillars of pillars.json, each with its quotations (by tag),
    its essay (pillars/<slug>.md), its search research (seo/<slug>.json) and
    its compositions, ranked by the search worth of its five best phrases."""
    pf = folder / "pillars.json"
    if not pf.exists():
        return []
    ps = read_json(pf, {}).get("pillars", [])
    good = [q for q in quotes if q.get("verdict") not in RULED_OUT]
    for p in ps:
        p["quotes"] = [q for q in good if set(q.get("tags") or []) & set(p["tags"])]
        ef = folder / "pillars" / f"{p['slug']}.md"
        p["essay_fm"], p["essay"] = front_matter(ef.read_text(encoding="utf-8")) if ef.exists() else ({}, "")
        seo = read_json(folder / "seo" / f"{p['slug']}.json", {})
        p["phrases"] = sorted(seo.get("phrases") or [], key=lambda x: -phrase_score(x))
        p["searched"] = seo.get("searched") or []
        p["score"] = round(sum(phrase_score(x) for x in p["phrases"][:5]), 1)
        p["comps"] = [c for c in comps if c.get("pillar") == p["slug"]]
        p["description"] = p["essay_fm"].get("description") or p.get("description") or plain_text(p["essay"]) or f"{p['title']}: the verified words gathered on this theme."
    ps.sort(key=lambda p: (-p["score"], -len(p["quotes"])))
    for i, p in enumerate(ps):
        p["rank"] = i + 1
    return ps


def forum_conf(meta):
    """The forum: GitHub issues of the repository carrying the teacher's forum label."""
    f = meta.get("forum") or {}
    repo = f.get("repo") or SITE_CONF.get("repo", "")
    return {"repo": repo, "label": f.get("label", ""), "prefix": f.get("theme_label_prefix", ""), "template": f.get("template", "")} if repo and f.get("label") else None


def new_thread_url(fc, theme="", title=""):
    from urllib.parse import quote as _q
    labels = ",".join(x for x in (fc["label"], (fc["prefix"] + theme) if theme else "") if x)
    q = f"labels={_q(labels)}" + (f"&template={_q(fc['template'])}" if fc["template"] else "") + (f"&title={_q(title)}" if title else "")
    return f"https://github.com/{fc['repo']}/issues/new?{q}"


SECTION_SEO = {
    "archive": ("Archive of recordings, books and photographs", "{name}: an archive of {n_i} recordings, books, transcripts and photographs, each with where it was found."),
    "quotes": ("Quotes", "{n_q} quotations of {name}, each traced to its book and chapter, with how well it is verified."),
    "timeline": ("Life and timeline", "The life of {name}, dated event by event, with places and sources."),
    "people": ("People", "Everyone in the record of {name}'s life, with where each one appears."),
    "copyright": ("Copyright of his words", "What {name} said about the ownership of his own words, and how this archive follows it."),
    "sources": ("Sources", "Every source cited in the {name} archive, grouped by where it was published."),
    "about": ("About this archive", "How the {name} archive was gathered and verified, and how to use or copy it."),
}


def served(file_name, p, comps):
    """The link to the piece a search phrase was written for, from the file name the research names."""
    stem = pathlib.Path(str(file_name or "")).stem
    if not stem:
        return ""
    if stem == p["slug"] or "pillars" in str(file_name):
        return f'<a href="./">this page</a>'
    c = next((x for x in comps if x["name"] == stem), None)
    return f'<a href="../../compositions/{c["name"]}/">{esc(c["title"])}</a>' if c else ""


FORUM_JS = r"""<script>
(function () {
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  document.querySelectorAll('section.forum[data-repo]').forEach(async s => {
    const box = s.querySelector('.threads');
    try {
      const r = await fetch(`https://api.github.com/repos/${s.dataset.repo}/issues?state=all&per_page=30&labels=${encodeURIComponent(s.dataset.labels)}`);
      if (!r.ok) throw new Error(r.status);
      const xs = (await r.json()).filter(x => !x.pull_request);
      box.innerHTML = xs.length ? xs.map(x => `<a class="thread" href="${s.dataset.forum}?t=${x.number}"><b>${esc(x.title)}</b><span class="note">${x.comments} repl${x.comments === 1 ? 'y' : 'ies'} · ${esc(x.user && x.user.login)} · ${esc((x.updated_at || '').slice(0, 10))}</span></a>`).join('')
        : '<p class="note">No threads on this theme yet.</p>';
    } catch (e) { box.innerHTML = '<p class="note">The threads did not load here. They are all open on GitHub.</p>'; }
  });
})();
</script>"""


def forum_box(fc, forum_href, theme="", theme_title="", new_title=""):
    if not fc:
        return ""
    labels = ",".join(x for x in (fc["label"], (fc["prefix"] + theme) if theme else "") if x)
    on = f" on {esc(theme_title)}" if theme_title else ""
    return (f'<section class="forum" data-repo="{esc(fc["repo"])}" data-labels="{esc(labels)}" data-forum="{esc(forum_href)}">'
            f'<h2>Discussion{on}</h2><div class="threads"><p class="note">Loading the threads…</p></div>'
            f'<div class="row"><a class="btn primary" href="{esc(new_thread_url(fc, theme, new_title))}" target="_blank" rel="noopener">Start a thread{on}</a>'
            f'<a class="btn" href="{esc(forum_href)}">The whole forum</a></div>'
            f'<p class="note">Threads live as GitHub issues of the open archive, so writing one needs a free GitHub account. Reading needs nothing.</p></section>' + FORUM_JS)


FORUM_PAGE_JS = r"""<script>
(function () {
  const F = /*__FORUM__*/;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const api = (p) => fetch('https://api.github.com/repos/' + F.repo + p, { headers: { Accept: 'application/vnd.github.html+json' } }).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });
  const list = document.getElementById('forum-list'), view = document.getElementById('forum-thread'), chips = document.getElementById('forum-chips');
  const themeOf = x => (x.labels || []).map(l => l.name).filter(n => n.startsWith(F.prefix) && n !== F.label).map(n => n.slice(F.prefix.length));
  let all = [], on = '';
  const draw = () => {
    const xs = on ? all.filter(x => themeOf(x).includes(on)) : all;
    list.innerHTML = xs.length ? xs.map(x => `<a class="thread" href="?t=${x.number}"><b>${esc(x.title)}</b><span class="note">${themeOf(x).map(t => esc((F.themes[t] || {}).title || t)).join(', ')}${themeOf(x).length ? ' · ' : ''}${x.comments} repl${x.comments === 1 ? 'y' : 'ies'} · ${esc(x.user && x.user.login)} · ${esc((x.updated_at || '').slice(0, 10))}${x.state === 'closed' ? ' · closed' : ''}</span></a>`).join('')
      : '<p class="note">No threads here yet. Start the first one with a button above.</p>';
    document.getElementById('forum-new').href = on ? F.themes[on].new : F.new;
  };
  chips.innerHTML = '<button type="button" class="on" data-t="">All themes</button>' + Object.entries(F.themes).map(([k, v]) => `<button type="button" data-t="${esc(k)}">${esc(v.title)}</button>`).join('');
  chips.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; on = b.dataset.t; chips.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); draw(); });
  const t = new URLSearchParams(location.search).get('t');
  if (t) {
    list.parentElement.hidden = true; view.hidden = false;
    Promise.all([api('/issues/' + encodeURIComponent(t)), api('/issues/' + encodeURIComponent(t) + '/comments?per_page=100')]).then(([x, cs]) => {
      document.title = x.title + ' · ' + document.title;
      const post = (p) => `<div class="post"><div class="by">${esc(p.user && p.user.login)} · ${esc((p.created_at || '').slice(0, 10))}</div>${p.body_html || '<p class="note">(no text)</p>'}</div>`;
      view.innerHTML = `<p class="note"><a href="./">← every thread</a></p><h2>${esc(x.title)}</h2><p class="note">${themeOf(x).map(k => `<a href="../themes/${esc(k)}/">${esc((F.themes[k] || {}).title || k)}</a>`).join(' · ')}</p>` + post(x) + cs.map(post).join('') + `<div class="row"><a class="btn primary" href="${esc(x.html_url)}#new_comment_field" target="_blank" rel="noopener">Reply on GitHub</a><a class="btn" href="./">Every thread</a></div>`;
    }).catch(() => { view.innerHTML = '<p class="note">This thread did not load. <a href="https://github.com/' + F.repo + '/issues/' + encodeURIComponent(t) + '">Open it on GitHub</a>.</p>'; });
  } else {
    api('/issues?state=all&per_page=100&labels=' + encodeURIComponent(F.label)).then(xs => { all = xs.filter(x => !x.pull_request); draw(); })
      .catch(() => { list.innerHTML = '<p class="note">The threads did not load here. <a href="https://github.com/' + F.repo + '/issues?q=label%3A' + encodeURIComponent(F.label) + '">They are all open on GitHub</a>.</p>'; });
  }
})();
</script>"""


def build_teacher(folder, out_root=None):
    """Render one teacher as a small site under <out_root>/<slug>/:
    index.html (home), <section>/index.html for each section of the browser,
    quotes/<id>/index.html for every quote, plus the data files."""
    out_root = out_root or (SITE / "gurus")
    slug = folder.name
    meta = read_json(folder / "meta.json", {})
    items = read_json(folder / "items.json", [])
    quotes = read_json(folder / "quotes.json", [])
    meta["events"] = read_events(folder / "timeline.md")
    events = read_json(folder / "events.json", [])
    people = read_json(folder / "people.json", [])
    integrity = read_json(folder / "integrity.json", {})
    if integrity:
        integrity = {"summary": integrity.get("summary", {})}
    meta["slug"] = slug
    give_ids(events, people)
    edits = read_json(folder / "edits.json", {})
    edited = apply_edits({"quotes": quotes, "items": items, "events": events, "people": people, "meta": meta}, edits)
    quotes, items, events, people, meta = edited["quotes"], edited["items"], edited["events"], edited["people"], edited["meta"]
    n_edits = sum(len((edits.get(ds) or {}).get(k) or []) for ds in ("quotes", "items", "events", "people") for k in ("update", "add", "remove")) + len(edits.get("meta") or {})
    out = out_root / slug
    out.mkdir(parents=True, exist_ok=True)
    name, dates, one = meta.get("name", slug), meta.get("dates", ""), meta.get("one_line", "")
    insta = (meta.get("instagram") or "").strip().lstrip("@")
    insta_url = f"https://www.instagram.com/{insta}/" if insta else ""
    cv = folder / "copyright-view.md"
    copyright_html = md_lite(cv.read_text(encoding="utf-8")) if cv.exists() else "<p>No statement recorded yet.</p>"
    common = {"__NAME__": name, "__DATES__": dates, "__ONELINE__": one, "__FONT_LINK__": font_link(meta), "/*__TEACHER_STYLE__*/": teacher_style(meta)}
    fc = forum_conf(meta)
    home_url = page_url(slug)
    about = {"@type": "Person", "name": name, **({"sameAs": meta["same_as"]} if meta.get("same_as") else {})}

    # compositions, read first so the theme pages and the quote pages can name them
    comps = []
    for f in sorted((folder / "compositions").glob("*.md")) if (folder / "compositions").is_dir() else []:
        fm, body = front_matter(f.read_text(encoding="utf-8"))
        cname = f.stem
        title = fm.get("title") or cname.replace("-", " ")
        inner = re.match(r"(?s)\A\s*---\r?\n(.*?)\r?\n---\r?\n", body)  # a blog post's own front matter
        if inner:
            desc = re.search(r"^description:\s*(.+)$", inner.group(1), re.M)
            if desc and not fm.get("description"):
                fm["description"] = desc.group(1).strip()
            body = (f"*{desc.group(1).strip()}*\n\n" if desc else "") + body[inner.end():]
        first = body.lstrip().splitlines()[0] if body.strip() else ""
        if first.lstrip("# ").strip() == title.strip():
            body = body.lstrip()[len(first):].lstrip("\n")
        comps.append({"name": cname, "title": title, "format": fm.get("format", ""), "topic": fm.get("topic", ""), "date": fm.get("date", ""), "model": " and ".join(a.strip() for a in (fm.get("authors") or ", ".join(SITE_CONF.get("authors") or [])).split(", ")),
                      "pillar": fm.get("pillar", ""), "description": fm.get("description") or plain_text(body), "keywords": fm.get("keywords", ""), "file": f, "body": body})
    pillars = read_pillars(folder, quotes, comps)
    pmap = {p["slug"]: p for p in pillars}
    q_pillars = {}
    for p in pillars:
        for q in p["quotes"]:
            q_pillars.setdefault(q["id"], []).append(p)

    # section pages
    tpl = (TPL / "teacher.html").read_text(encoding="utf-8")
    data = embed({"items": items, "quotes": quotes, "meta": meta, "events": events, "people": people, "integrity": integrity})
    for sec in SECTIONS:
        html = tpl.replace("/*__DATA__*/", data).replace("__COPYRIGHT_HTML__", copyright_html).replace("__INITIAL_TAB__", sec)
        stitle, sdesc = SECTION_SEO.get(sec, (sec.title(), ""))
        html = html.replace("__SECTION_TITLE__", esc(stitle)).replace("__HEAD__", f'<meta name="description" content="{esc(sdesc.format(name=name, n_q=len(quotes), n_i=len(items)))}">\n'
                            + seo_head(f"{name} · {stitle}", sdesc.format(name=name, n_q=len(quotes), n_i=len(items)), page_url(slug, sec + "/"), ld=[crumbs_ld([(name, home_url), (stitle, page_url(slug, sec + "/"))])]))
        for k, v in common.items():
            html = html.replace(k, v)
        d = out / sec; d.mkdir(exist_ok=True)
        write_page(d / "index.html", html)

    # quote pages
    qtpl = (TPL / "quote.html").read_text(encoding="utf-8")
    ordered = sorted(quotes, key=lambda q: (VERDICT_RANK.get(q.get("verdict"), 5), q.get("book") or "", q.get("id")))
    for i, q in enumerate(ordered):
        d = out / "quotes" / q["id"]; d.mkdir(parents=True, exist_ok=True)
        v = q.get("verdict") or ""
        cls = "good" if v.startswith("corroborated-primary") else "ok" if v in ("corroborated-secondary", "primary-source") else "warn" if v in ("multi-source", "single-source") else "bad"
        pills = f'<span class="pill {cls}">{esc(v)}</span><span class="pill">{esc(q.get("kind") or "verbatim")}</span><span class="pill">confidence {esc(q.get("confidence"))}</span>' + (f'<span>{esc(q.get("year"))}</span>' if q.get("year") else "")
        prev_q = ordered[i - 1] if i > 0 else None
        next_q = ordered[i + 1] if i + 1 < len(ordered) else None
        html = qtpl
        short = q["text"] if len(q["text"]) <= 64 else q["text"][:64].rsplit(" ", 1)[0].rstrip(",.;:") + "…"
        qurl = page_url(slug, f"quotes/{q['id']}/")
        qld = {"@context": "https://schema.org", "@type": "Quotation", "text": q["text"], "creator": about, "url": qurl,
               **({"isPartOf": {"@type": "Book", "name": q["book"]}} if q.get("book") and q["book"] != "unassigned" else {})}
        ths = q_pillars.get(q["id"], [])
        html = (html.replace("__QTITLE__", esc(f"“{short}” · {name} quote")).replace("__HEAD__", seo_head(f"“{short}” · {name}", q["text"][:158], qurl, "article", [qld]))
                    .replace("__THEMES__", ('<div class="row note">Theme' + ("s" if len(ths) > 1 else "") + ": " + " · ".join(f'<a href="../../themes/{p["slug"]}/">{esc(p["title"])}</a>' for p in ths) + "</div>") if ths else ""))
        for k, v2 in common.items():
            html = html.replace(k, v2)
        html = (html.replace("__ID__", esc(q["id"])).replace("__SLUG__", esc(slug)).replace("__TEXT__", esc(q["text"])).replace("__TEXT_SHORT__", esc(q["text"][:150]))
                    .replace("__TEXT_JSON__", json.dumps(q["text"]))
                    .replace("__BOOK__", esc(q.get("book") or "unassigned")).replace("__CHAPTER__", (", " + esc(q["chapter"])) if q.get("chapter") else "")
                    .replace("__PILLS__", pills)
                    .replace("__NOTE__", f'<p class="note">{esc(q["note"])}</p>' if q.get("note") else "")
                    .replace("__SOURCES__", "".join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(u)}</a></li>' for u in q.get("sources") or []) or "<li>No source recorded.</li>")
                    .replace("__INSTAGRAM_BTN__", f'<a class="btn primary" href="{insta_url}" target="_blank" rel="noopener">@{esc(insta)} on Instagram</a>' if insta else "")
                    .replace("__PREV__", f'<a href="../{prev_q["id"]}/">← previous</a>' if prev_q else "")
                    .replace("__NEXT__", f'<a href="../{next_q["id"]}/">next →</a>' if next_q else ""))
        write_page(d / "index.html", html)

    for n, d in (("items.json", items), ("quotes.json", quotes), ("events.json", events), ("people.json", people), ("meta.json", {k: v for k, v in meta.items() if k != "events"})):
        (out / n).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    for n in ("integrity.json", "download-manifest.json", "fetch.sh", "LICENSE", "edits.json"):
        if (folder / n).exists():
            shutil.copy(folder / n, out / n)
    shutil.copy(ROOT / "formats.json", out / "formats.json") if (ROOT / "formats.json").exists() else None

    # compose and edit pages
    tool_data = embed({"quotes": quotes, "items": items, "events": events, "people": people,
                       "meta": {k: v for k, v in meta.items() if k != "events"}, "edits": edits, "formats": FORMATS,
                       "site": SITE_CONF, "slug": slug,
                       "edit_urls": {"edits": edit_url(slug, "edits.json"), "compositions_new": edit_url(slug, "compositions", new=True),
                                     "formats": (f"https://github.com/{SITE_CONF.get('repo')}/edit/{SITE_CONF.get('branch','main')}/{SITE_CONF.get('prefix','')}formats.json" if SITE_CONF.get("repo") else ""),
                                     "posts_new": (f"https://github.com/{SITE_CONF.get('posts_repo')}/new/{SITE_CONF.get('branch','main')}/{SITE_CONF.get('posts_path','posts')}" if SITE_CONF.get("posts_repo") else "")}})
    import smilecompose
    compose_data = embed({"quotes": quotes, "meta": {k: v for k, v in meta.items() if k != "events"}, "formats": FORMATS, "texts": smilecompose.module_texts(), "edits": edits,
                          "site": SITE_CONF, "slug": slug, "edit_urls": json.loads(tool_data.replace("<\\/", "</"))["edit_urls"]})
    for page, tname, payload in (("compose", "compose.html", compose_data), ("edit", "editor.html", tool_data)):
        tp = TPL / tname
        if tp.exists():
            html = tp.read_text(encoding="utf-8").replace("/*__TOOL_DATA__*/", payload)
            for k, v in common.items():
                html = html.replace(k, v)
            d = out / page; d.mkdir(exist_ok=True)
            write_page(d / "index.html", html)

    # compositions: teachers/<slug>/compositions/*.md -> compositions/<name>/
    ctpl = (TPL / "composition.html").read_text(encoding="utf-8") if (TPL / "composition.html").exists() else ""
    LD_TYPE = {"Blog post": "BlogPosting", "Book with chapters": "Book"}
    def page(crumb_pairs, title, page_title, body, head, after="", fmt="", topic="", date="", model="", editurl="", footnav=""):
        html = ctpl
        for k, v in common.items():
            html = html.replace(k, v)
        crumb = " · ".join(f'<a href="{h}">{esc(n)}</a>' if h else esc(n) for n, h in crumb_pairs)
        return (html.replace("__PAGE_TITLE__", esc(page_title)).replace("__HEAD__", head).replace("__CRUMB__", crumb).replace("__TITLE__", esc(title))
                    .replace("__BODY__", body).replace("__AFTER__", after).replace("__FOOTNAV__", footnav)
                    .replace("__FMT__", esc(fmt)).replace("__TOPIC__", esc(topic)).replace("__DATE__", esc(date)).replace("__MODEL__", esc(model)).replace("__EDIT__", editurl))
    def strip_meta_row(html):  # theme, index and forum pages carry no composition details row
        return re.sub(r'\n  <div class="row" style="margin:8px 0 18px">.*?</div>\n', "\n", html, count=1, flags=re.S)
    forum_href_from2 = "../../forum/"
    for c in comps:
        if not ctpl:
            break
        p = pmap.get(c["pillar"])
        curl = page_url(slug, f"compositions/{c['name']}/")
        ptitle = c["title"] if name.split()[-1].lower() in c["title"].lower() else f"{c['title']} · {name}"
        kind = LD_TYPE.get(c["format"], "CreativeWork")
        ld = [{"@context": "https://schema.org", "@type": kind, ("headline" if kind == "BlogPosting" else "name"): c["title"], "description": c["description"],
               "datePublished": c["date"], "url": curl, "about": about, "inLanguage": "en", **({"keywords": c["keywords"]} if c["keywords"] else {}),
               "author": [{"@type": "Person" if i == 0 else "Organization", "name": a} for i, a in enumerate(SITE_CONF.get("authors") or [])], **({"isPartOf": {"@type": "CollectionPage", "name": p["title"], "url": page_url(slug, f"themes/{p['slug']}/")}} if p else {})},
              crumbs_ld([(name, home_url)] + ([("Themes", page_url(slug, "themes/")), (p["title"], page_url(slug, f"themes/{p['slug']}/"))] if p else []) + [(c["title"], curl)])]
        faq = faq_of(c["body"])
        if faq:
            ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q_, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q_, a_ in faq]})
        head = f'<meta name="description" content="{esc(c["description"])}">\n' + seo_head(ptitle, c["description"], curl, "article", ld, c["keywords"])
        after = ""
        if p:
            sib = [x for x in p["comps"] if x["name"] != c["name"]]
            after += (f'<h2>More on {esc(p["title"])}</h2><div class="cards">' + "".join(f'<a class="card" href="../{x["name"]}/"><span class="rank">{esc(x["format"])}</span><b>{esc(x["title"])}</b><span class="note">{esc(x["description"][:140])}</span></a>' for x in sib)
                      + f'<a class="card" href="../../themes/{p["slug"]}/"><span class="rank">theme</span><b>{esc(p["title"])}</b><span class="note">Every piece and every quotation on this theme.</span></a></div>')
        after += forum_box(fc, forum_href_from2, c["pillar"] if p else "", p["title"] if p else "", f"On “{c['title']}”")
        crumb = [("gurus", "../../../"), (name, "../../")] + ([("themes", "../../themes/"), (p["title"], f"../../themes/{p['slug']}/")] if p else [("composition", "")])
        html = page(crumb, c["title"], ptitle, song_html(c["body"]) or md_lite(c["body"]), head, after, c["format"], c["topic"], c["date"], c["model"],
                    edit_url(slug, f"compositions/{c['file'].name}"), '<a href="../../compose/">Compose another</a> · <a href="../../themes/">Every theme</a> · <a href="../../quotes/">All quotes</a> · <a href="../../forum/">Forum</a>')
        d = out / "compositions" / c["name"]; d.mkdir(parents=True, exist_ok=True)
        write_page(d / "index.html", html)
        shutil.copy(c["file"], d / c["file"].name)

    # themes: one page per content pillar, and the ranked list of them
    if ctpl and pillars:
        turl = page_url(slug, "themes/")
        for p in pillars:
            purl = page_url(slug, f"themes/{p['slug']}/")
            kw = p["essay_fm"].get("keywords") or ", ".join(p.get("keywords") or [])
            body = md_lite(p["essay"]) if p["essay"] else f"<p>{esc(p['description'])}</p>"
            groups = (("Articles", [x for x in p["comps"] if x["format"] == "Blog post"]), ("Books", [x for x in p["comps"] if x["format"] == "Book with chapters"]),
                      ("Songs, collections and posts", [x for x in p["comps"] if x["format"] not in ("Blog post", "Book with chapters")]))
            for gname, xs in groups:
                if xs:
                    body += f'<h2>{gname}</h2><div class="cards">' + "".join(f'<a class="card" href="../../compositions/{x["name"]}/"><b>{esc(x["title"])}</b><span class="note">{esc(x["description"][:160])}</span></a>' for x in xs) + "</div>"
            qs = sorted(p["quotes"], key=lambda q: (VERDICT_RANK.get(q.get("verdict"), 5), q.get("book") or ""))
            body += f'<h2>Every quotation on this theme ({len(qs)})</h2>'
            body += "".join(f'<blockquote><a href="../../quotes/{q["id"]}/" style="color:inherit;text-decoration:none">{esc(q["text"])}</a></blockquote><p><em>{esc(q.get("book") or "")}</em></p>' for q in qs)
            if p["phrases"]:
                body += ('<h2>What people search for on this theme</h2><p class="note">From the search research behind these pages, ranked by demand and by how much room the pages answering it now leave. Each phrase links to the piece written for it.</p>'
                         '<div class="tablewrap"><table><thead><tr><th>Search phrase</th><th>Demand</th><th>Competition</th><th>Answered by</th></tr></thead><tbody>'
                         + "".join(f'<tr><td>{esc(ph.get("phrase"))}</td><td>{esc(ph.get("demand"))}</td><td>{esc(ph.get("competition"))}</td><td>{served(ph.get("served_by"), p, comps)}</td></tr>' for ph in p["phrases"][:16])
                         + "</tbody></table></div>")
            ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": f"{name} on {p['title']}", "description": p["description"], "url": purl, "about": about, "inLanguage": "en",
                   "hasPart": [{"@type": LD_TYPE.get(x["format"], "CreativeWork"), "name": x["title"], "url": page_url(slug, f"compositions/{x['name']}/")} for x in p["comps"]]},
                  crumbs_ld([(name, home_url), ("Themes", turl), (p["title"], purl)])]
            ptitle = p["essay_fm"].get("title") or f"{name} on {p['title']}"
            head = f'<meta name="description" content="{esc(p["description"])}">\n' + seo_head(ptitle, p["description"], purl, "website", ld, kw)
            html = page([("gurus", "../../../"), (name, "../../"), ("themes", "../")], ptitle, ptitle if name.split()[-1] in ptitle else f"{ptitle} · {name}", body, head,
                        forum_box(fc, "../../forum/", p["slug"], p["title"]), footnav='<a href="../">Every theme</a> · <a href="../../quotes/">All quotes</a> · <a href="../../compose/">Compose from these words</a>')
            d = out / "themes" / p["slug"]; d.mkdir(parents=True, exist_ok=True)
            write_page(d / "index.html", strip_meta_row(html))
        body = (f'<p>{esc(name)}\'s words gathered by theme. Each theme has an essay, articles written for the questions people search for, a book, '
                f'every verified quotation tagged with it, and its own thread of the forum. The themes are ranked by the search research behind them, the most searched and least answered first.</p><div class="cards">'
                + "".join(f'<a class="card" href="{p["slug"]}/"><span class="rank">#{p["rank"]} · search worth {p["score"]:g} · {len(p["quotes"])} quotations · {len(p["comps"])} pieces</span><b>{esc(p["title"])}</b><span class="note">{esc(p["description"])}</span>'
                          + (f'<span class="note">Most searched: {esc(p["phrases"][0].get("phrase"))}</span>' if p["phrases"] else "") + "</a>" for p in pillars) + "</div>")
        tdesc = f"{name}'s teaching in {len(pillars)} themes, {', '.join(p['title'] for p in pillars[:4])} and more, each with articles, a book and every verified quotation."
        ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": f"{name} by theme", "description": tdesc, "url": turl, "about": about,
               "hasPart": [{"@type": "CollectionPage", "name": p["title"], "url": page_url(slug, f"themes/{p['slug']}/")} for p in pillars]}, crumbs_ld([(name, home_url), ("Themes", turl)])]
        html = page([("gurus", "../../"), (name, "../")], f"{name} by theme", f"{name} by theme: {', '.join(p['title'] for p in pillars[:3])}", body,
                    f'<meta name="description" content="{esc(tdesc)}">\n' + seo_head(f"{name} by theme", tdesc, turl, "website", ld), forum_box(fc, "../forum/"),
                    footnav='<a href="../quotes/">All quotes</a> · <a href="../forum/">Forum</a> · <a href="../compose/">Compose</a>')
        (out / "themes").mkdir(exist_ok=True)
        write_page(out / "themes" / "index.html", strip_meta_row(html))

    # forum: the threads of the teacher's forum label, read from GitHub in the visitor's browser
    if ctpl and fc:
        furl = page_url(slug, "forum/")
        fdata = {"repo": fc["repo"], "label": fc["label"], "prefix": fc["prefix"], "new": new_thread_url(fc),
                 "themes": {p["slug"]: {"title": p["title"], "new": new_thread_url(fc, p["slug"])} for p in pillars}}
        body = (f'<p>A place to talk about {esc(name)} and his words with others: what he said, what happened to him, what it does to you to read him. '
                f'Every thread is a GitHub issue of the open archive, so anyone can read here without an account, and writing a thread or a reply needs a free GitHub account.</p>'
                f'<div class="row"><a class="btn primary" id="forum-new" href="{esc(fdata["new"])}" target="_blank" rel="noopener">Start a thread</a>'
                f'<a class="btn" href="https://github.com/{esc(fc["repo"])}/issues?q=label%3A{esc(fc["label"])}" target="_blank" rel="noopener">Open the forum on GitHub</a></div>'
                '<div><div class="chips" id="forum-chips"></div><div id="forum-list"><p class="note">Loading the threads…</p></div></div><div id="forum-thread" hidden></div>'
                + FORUM_PAGE_JS.replace("/*__FORUM__*/", embed(fdata)))
        fdesc = f"The {name} forum: open threads on his words, the natural state, thought, the body, fear, death and more. Read freely, write with a GitHub account."
        ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": f"{name} forum", "description": fdesc, "url": furl, "about": about}, crumbs_ld([(name, home_url), ("Forum", furl)])]
        html = page([("gurus", "../../"), (name, "../")], f"{name} forum", f"{name} forum · discuss his words", body,
                    f'<meta name="description" content="{esc(fdesc)}">\n' + seo_head(f"{name} forum", fdesc, furl, "website", ld),
                    footnav='<a href="../themes/">Every theme</a> · <a href="../quotes/">All quotes</a>')
        (out / "forum").mkdir(exist_ok=True)
        write_page(out / "forum" / "index.html", strip_meta_row(html))

    for md in folder.glob("*.md"):
        shutil.copy(md, out / md.name)
    if (folder / "catalogue").is_dir():
        shutil.copytree(folder / "catalogue", out / "catalogue", dirs_exist_ok=True)
    # home
    htpl = (TPL / "home.html").read_text(encoding="utf-8")
    counts = {m: sum(1 for i in items if i.get("medium") == m) for m in ("video", "audio", "text", "image", "archive", "community")}
    doors = [("quotes/", "Quotes", len(quotes), "his words" if meta.get("pronoun", "their") == "his" else "their words, by source"),
             ("archive/", "Archive", len(items), "video, audio, text, image, archive, community"),
             ("timeline/", "Life", len(events) or len(meta["events"]), "dated events with sources"),
             ("people/", "People", len(people), "everyone in the record"),
             ("copyright/", "Copyright", "", "their position on their words"),
             ("sources/", "Sources", "", "every cited URL, by host"),
             ("about/", "About", "", "how this was gathered"),
             *([("themes/", "Themes", len(pillars), "articles, books and quotations by theme")] if pillars else []),
             *([("forum/", "Forum", "", "talk about the words with others")] if fc else []),
             ("compose/", "Compose", "", "recompose the words into a song, a book, a post"),
             ("edit/", "Edit", n_edits or "", "change any record; the site applies it")]
    doors_html = "".join(f'<a class="door" href="{h}"><b>{t}</b><span class="n">{n}</span><span>{d}</span></a>' for h, t, n, d in doors)
    def clean_note(q):
        n = (q.get("note") or "").lower()
        return not any(w in n for w in ("bhatt", "editor", "not u.g.", "not ug", "publisher", "narrat", "reported speech", "disputed", "not found", "jiddu", "paraphrase", "foreword", "not roberts", "not her", "interviewer", "reviewer", "preamble"))
    featured = [q for q in ordered if 60 <= len(q["text"]) <= 260 and q.get("kind", "verbatim") == "verbatim" and clean_note(q)][:6] or ordered[:6]
    feat_html = "".join(f'<a class="q" href="quotes/{q["id"]}/"><blockquote>{esc(q["text"])}</blockquote><div class="meta"><span>{esc(q.get("book") or "")}</span><span class="pill">{esc(q.get("verdict") or "")}</span></div></a>' for q in featured)
    evs = [{"date": e.get("date"), "event": e.get("event"), "place": e.get("place")} for e in (events or meta["events"])][:10]
    ev_html = "".join(f'<div class="event"><div class="when">{esc(e["date"])}</div><p>{esc(e["event"])}</p><div class="when">{esc(e["place"])}</div></div>' for e in evs)
    lead_q = meta.get("lead_quote") or (featured[0]["text"] if featured else "")
    lead_src = meta.get("lead_quote_source") or (featured[0].get("book") if (not meta.get("lead_quote") and featured) else "")
    statement = f'<blockquote class="statement">{esc(lead_q)}<span class="src">{esc(lead_src)}</span></blockquote>' if lead_q else ""
    portrait = f'<figure class="portrait"><img src="{esc(meta["portrait"])}" alt="{esc(name)}" loading="lazy"><figcaption class="credit">{esc(meta.get("portrait_credit") or "")}</figcaption></figure>' if meta.get("portrait") else ""
    html = htpl
    for k, v in common.items():
        html = html.replace(k, v)
    html = (html.replace("__BORN__", esc(meta.get("born") or "")).replace("__DIED__", esc(meta.get("died") or ""))
                .replace("__STATEMENT__", statement).replace("__PORTRAIT__", portrait).replace("__DOORS__", doors_html)
                .replace("__FEATURED__", feat_html or "<p>Quotes are being gathered.</p>").replace("__EVENTS__", ev_html or "<p>The chronology is being gathered.</p>")
                .replace("__INSTAGRAM_BTN__", f'<a class="btn primary" href="{insta_url}" target="_blank" rel="noopener">@{esc(insta)} on Instagram</a>' if insta else "")
                .replace("__SEO_TITLE__", esc(meta.get("seo_title") or name))
                .replace("__HEAD__", seo_head(meta.get("seo_title") or name, one, home_url, "profile", [{"@context": "https://schema.org", **about, "description": one, **({"birthDate": meta["birth_date"]} if meta.get("birth_date") else {}), **({"deathDate": meta["death_date"]} if meta.get("death_date") else {}), "url": home_url}]))
                .replace("__COMPOSITIONS__", (("<h2>By theme</h2><div class=\"quotes\">" + "".join(f'<a class="q" href="themes/{p["slug"]}/"><blockquote>{esc(p["title"])}</blockquote><div class="meta"><span>{len(p["comps"])} pieces</span><span>{len(p["quotes"])} quotations</span></div></a>' for p in pillars) + "</div>") if pillars else "") + ("<h2>Compositions</h2><div class=\"quotes\">" + "".join(f'<a class="q" href="compositions/{c["name"]}/"><blockquote>{esc(c["title"])}</blockquote><div class="meta"><span>{esc(c["format"])}</span><span>{esc(c["topic"])}</span><span>{esc(c["date"])}</span></div></a>' for c in comps) + "</div>") if comps else "")
                .replace("__INSTAGRAM_FOOT__", f'Daily quotes at <a href="{insta_url}" target="_blank" rel="noopener">@{esc(insta)}</a>.' if insta else "")
                .replace("__GITHUB_FOOT__", gh_foot(slug, meta)))
    write_page(out / "index.html", html)

    return {"slug": slug, "meta": {k: v for k, v in meta.items() if k != "events"}, "counts": counts, "items": len(items), "quotes": len(quotes), "people": len(people), "events": len(events) or len(meta["events"]), "pages": 1 + len(SECTIONS) + len(quotes)}


def gh_foot(slug, meta):
    g = github_links(slug)
    if not g:
        return ""
    held = (TEACHERS / slug / "holdings.json").exists() and meta.get("fetch") is not False
    media = f' {esc(meta.get("name", ""))}\'s recordings, scans and photographs can be downloaded from the <a href="{g["releases"]}" target="_blank" rel="noopener">releases</a>.' if held else ""
    return (f'This archive is open source on GitHub: <a href="{g["teacher"]}" target="_blank" rel="noopener">its data and compositions</a> '
            f'and <a href="{g["code"]}" target="_blank" rel="noopener">the code that builds it</a>, free to copy for any teacher.{media}')


def build_index(cards, out_path=None, prefix="gurus/"):
    """Render the guru grid. prefix is the path from the index to the teacher
    folders ("gurus/" when the index sits at the site root, "" when the index
    sits inside the gurus folder itself)."""
    out_path = out_path or (SITE / "index.html")
    tpl = (TPL / "index.html").read_text(encoding="utf-8")
    g = github_links()
    gh = (f'<a class="gh" href="{g["code"]}" target="_blank" rel="noopener">Open source on GitHub</a> · the code, every teacher\'s data, '
          f'and <a href="{g["releases"]}" target="_blank" rel="noopener">U.G. Krishnamurti\'s recordings and scans to download</a>') if g else ""
    html = tpl.replace("/*__CARDS__*/", embed(cards)).replace("__PREFIX__", prefix).replace("__GITHUB__", gh)
    out_path.write_text(html, encoding="utf-8")


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    (SITE / ".nojekyll").write_text("")
    if (ROOT / "CNAME").exists():
        shutil.copy(ROOT / "CNAME", SITE / "CNAME")
    cards = []
    for folder in sorted(p for p in TEACHERS.iterdir() if p.is_dir() and not p.name.startswith("_")):
        card = build_teacher(folder)
        cards.append(card)
        print(f"{card['slug']}: {card['items']} items, {card['quotes']} quotes, {card['pages']} pages")
    build_index(cards)
    base = "https://hanjopurebuddha.com"
    urls = [f"{base}/"]
    for f in sorted(SITE.rglob("index.html")):
        rel = f.parent.relative_to(SITE).as_posix()
        if rel != ".":
            urls.append(f"{base}/{rel}/")
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>\n", encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n", encoding="utf-8")
    if (ROOT / "COVERAGE.md").exists():
        shutil.copy(ROOT / "COVERAGE.md", SITE / "COVERAGE.md")
    print(f"-> {SITE} ({len(urls)} urls)")


if __name__ == "__main__":
    main()
