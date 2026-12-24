"""Integrity check for a teacher folder.

    python3 integrity.py

Reads items.json, quotes.json, events.json, people.json beside this
script and writes integrity-report.md and integrity.json. Checks:
schema (required keys, types), URL well-formedness, duplicate URLs and
near-duplicate titles/quotes, years inside the life span, missing
sources, items whose only source is themselves, Jiddu Krishnamurti
contamination (names and J.K. host names), empty tags, confidence
values, quotes with no book, quotes attributed to editors, every quoted line
of a composition against the quotations it lists (and the 50 word limit
where the words are reserved), and the per-host distribution of sources.
"""
import json
import pathlib
import re
from collections import Counter, defaultdict

HERE = pathlib.Path(__file__).resolve().parent
LIFE = (1918, 2026)
JK_MARKERS = ["jiddu", "kfoundation.org", "jkrishnamurti.org", "kfa.org", "kfionline", "krishnamurti foundation"]
URL_RE = re.compile(r"^https?://[^\s/]+\.[^\s/]+(/\S*)?$")
REQUIRED_ITEM = ["id", "medium", "title", "tags", "confidence", "sources"]
REQUIRED_QUOTE = ["id", "text", "book", "confidence", "sources"]


def load(name):
    p = HERE / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def key(s):
    return re.sub(r"\W+", "", (s or "").lower())


issues = defaultdict(list)
recorded_conflicts = []  # sources disagree on a date; both are given on the timeline, not an error
items, quotes, events, people = load("items.json"), load("quotes.json"), load("events.json"), load("people.json")

# ---- items
urls = Counter()
titles = Counter()
for it in items:
    for k in REQUIRED_ITEM:
        if k not in it:
            issues["item-missing-key"].append((it.get("id"), k))
    if it.get("url") and not URL_RE.match(it["url"]):
        issues["item-bad-url"].append((it["id"], it["url"]))
    for s in it.get("sources") or []:
        if not URL_RE.match(s):
            issues["item-bad-source-url"].append((it["id"], s))
    if not it.get("sources"):
        issues["item-no-sources"].append((it["id"], it["title"]))
    elif it.get("url") and set(it["sources"]) == {it["url"]}:
        pass  # the item's own page is its source; counted in summary below
    y = it.get("year")
    if isinstance(y, int) and not (LIFE[0] <= y <= LIFE[1]):
        issues["item-year-out-of-range"].append((it["id"], y))
    if it.get("confidence") not in ("S", "T", "lead"):
        issues["item-bad-confidence"].append((it["id"], it.get("confidence")))
    if len(it.get("tags") or []) < 3:
        issues["item-thin-tags"].append((it["id"], it["title"]))
    blob = " ".join(str(it.get(k) or "") for k in ("title", "description", "url")).lower()
    if "jk-contamination" not in (it.get("reviewed") or []) and any(m in blob for m in JK_MARKERS) and "not jiddu" not in blob and "u.g." not in blob and "ug " not in blob:
        issues["item-possible-jk-contamination"].append((it["id"], it["title"]))
    if it.get("url"):  # the same address in the same kind of record; distinct works may share a listing page
        urls[(it["url"], (it.get("format") or "").lower(), key(it["title"])[:40])] += 1
    if not it.get("duplicate_of") and "duplicate-title" not in (it.get("reviewed") or []):
        titles[key(it["title"])] += 1
for u, n in urls.items():
    if n > 1:
        issues["item-duplicate-url"].append((u[0], u[1], n))
for t, n in titles.items():
    if n > 1:
        issues["item-duplicate-title"].append((t[:60], n))

# ---- quotes
qkeys = Counter()
for q in quotes:
    for k in REQUIRED_QUOTE:
        if k not in q:
            issues["quote-missing-key"].append((q.get("id"), k))
    if not q.get("sources"):
        issues["quote-no-sources"].append((q["id"], q["text"][:60]))
    for s in q.get("sources") or []:
        if not URL_RE.match(s):
            issues["quote-bad-source-url"].append((q["id"], s))
    if q.get("book") in (None, "", "unassigned"):
        issues["quote-unassigned-book"].append((q["id"], q["text"][:60]))
    if q.get("confidence") not in ("S", "T"):
        issues["quote-bad-confidence"].append((q["id"], q.get("confidence")))
    note = (q.get("note") or "").lower()
    rev = set(q.get("reviewed") or [])
    settled = q.get("verdict") in ("not-ug", "not-found", "disputed") or q.get("kind") == "paraphrase" and q.get("verdict") != "corroborated-primary"
    if not settled and "flagged-not-ug-or-editor" not in rev and any(w in note for w in ("editor", "bhatt's own", "not ug", "not u.g.", "newland quoting", "misattribut", "foreword", "not roberts", "not her words", "interviewer", "publisher blurb", "reviewer")):
        issues["quote-flagged-not-ug-or-editor"].append((q["id"], q["text"][:60]))
    if "jk-contamination" not in rev and ("jiddu" in note or any(m in " ".join(q.get("sources") or []).lower() for m in JK_MARKERS)):
        issues["quote-possible-jk-contamination"].append((q["id"], q["text"][:60]))
    if len(q.get("text", "")) < 25 and "very-short" not in rev:
        issues["quote-very-short"].append((q["id"], q["text"]))
    k = key(q["text"])[:80]
    if not q.get("duplicate_of") and not q.get("same_passage_as"):
        qkeys[k] += 1
for k, n in qkeys.items():
    if n > 1:
        issues["quote-near-duplicate"].append((k[:60], n))

# ---- events / people
for e in events:
    y = e.get("year")
    if isinstance(y, int) and not (LIFE[0] - 1 <= y <= LIFE[1]):
        issues["event-year-out-of-range"].append((e.get("date"), y))
    if not e.get("sources"):
        issues["event-no-sources"].append((e.get("date"), (e.get("event") or "")[:60]))
    if e.get("confidence") == "conflict":
        recorded_conflicts.append((e.get("date"), (e.get("event") or "")[:60]))
for p in people:
    if not p.get("sources"):
        issues["person-no-sources"].append((p.get("name"),))

# ---- source host distribution
hosts = Counter()
for it in items:
    for s in it.get("sources") or []:
        m = re.match(r"https?://(?:www\.)?([^/]+)", s)
        if m: hosts[m.group(1)] += 1
for q in quotes:
    for s in q.get("sources") or []:
        m = re.match(r"https?://(?:www\.)?([^/]+)", s)
        if m: hosts[m.group(1)] += 1

# ---- compositions: every quoted line is found word for word in a listed quotation
def norm(s):
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s).strip().lower()


meta = load("meta.json") or {}
edits = load("edits.json") or {}
qtext = {q["id"]: [q.get("text") or ""] for q in quotes}
for qid, ch in ((edits.get("quotes") or {}).get("update") or {}).items():
    if ch.get("text"):
        qtext.setdefault(qid, []).append(ch["text"])
compositions_checked = 0
for f in [f for d in ("compositions", "pillars") if (HERE / d).is_dir() for f in sorted((HERE / d).glob("*.md"))]:  # a pillar essay quotes the same way
    raw = f.read_text(encoding="utf-8")
    m = re.match(r"(?s)---\r?\n(.*?)\r?\n---\r?\n(.*)", raw)
    fm, body = (m.group(1), m.group(2)) if m else ("", raw)
    ids = re.findall(r"q[0-9a-f]{8}", (re.search(r"^quotes:(.*)$", fm, re.M) or [None, ""])[1])
    ov = re.search(r"^overrides:\s*(\{.*\})\s*$", fm, re.M)
    pool = [norm(x) for i in ids for x in qtext.get(i, [])] + ([norm(v) for v in json.loads(ov.group(1)).values()] if ov else [])
    qverdict = {q["id"]: q.get("verdict") for q in quotes}
    qkind = {q["id"]: q.get("kind") for q in quotes}
    for i in ids:
        if i not in qtext:
            issues["composition_unknown_quote_id"].append((f.name, i))
        elif qverdict.get(i) in ("not-ug", "disputed", "not-found"):
            issues["composition_uses_a_quote_now_ruled_out"].append((f.name, i, qverdict[i]))
        elif qkind.get(i) == "paraphrase":
            # a paraphrase is someone else's account of what was said, never quoted as the teacher's words
            issues["composition_quotes_a_paraphrase"].append((f.name, i))
    lines = [l[1:].strip() for l in body.splitlines() if l.startswith(">")]
    if re.search(r"^LYRICS\s*$", body, re.M):
        lyr = re.split(r"^LYRICS\s*$", body, flags=re.M)[1]
        lyr = re.split(r"^(SOURCES|RHYMES|COUNT)\s*$", lyr, flags=re.M)[0]
        sung = [l.strip() for l in lyr.splitlines() if l.strip() and not l.strip().startswith("[")]
        marked = [l.strip('"\u201c\u201d') for l in sung if l[:1] in ('"', "\u201c")]
        # a song made mostly of the writer's own lines marks the teacher's in quotation marks
        lines += marked if marked else sung
    if re.search(r"^QUOTE\s*$", body, re.M):
        qb = re.split(r"^QUOTE\s*$", body, flags=re.M)[1]
        qb = re.split(r"^(CAPTION|SOURCE|LINK|TAGS)\s*$", qb, flags=re.M)[0]
        lines += [l.strip().strip('"\u201c\u201d') for l in qb.splitlines() if l.strip()]
    compositions_checked += 1
    for l in lines:
        # punctuation at the end of a part (a sung line's closing full stop) changes no word; the words must match
        parts = [norm(x).strip(" .,;:!?'\"") for x in re.split(r"\s*(?:\u2026|\.\.\.)\s*", l) if norm(x).strip(" .,;:!?'\"")]
        if parts and not any(all(p in q for p in parts) for q in pool):
            issues["composition_line_not_in_its_quotes"].append((f.name, l[:120]))
        if meta.get("rights") == "reserved" and len(l.split()) > 50:
            issues["composition_quote_over_50_words"].append((f.name, len(l.split()), l[:80]))


summary = {
    "items": len(items), "quotes": len(quotes), "events": len(events), "people": len(people),
    "items_by_medium": dict(Counter(i.get("medium") for i in items)),
    "items_by_confidence": dict(Counter(i.get("confidence") for i in items)),
    "quotes_by_confidence": dict(Counter(q.get("confidence") for q in quotes)),
    "quotes_by_verdict": dict(Counter(q.get("verdict") for q in quotes)),
    "quotes_by_book": dict(Counter(q.get("book") for q in quotes)),
    "distinct_source_hosts": len(hosts),
    "items_self_sourced_only": sum(1 for i in items if i.get("url") and set(i.get("sources") or []) == {i["url"]}),
    "items_with_second_source": sum(1 for i in items if len(set(i.get("sources") or []) - {i.get("url")}) >= 1),
    "compositions_checked": compositions_checked,
    "events_with_recorded_date_conflict": len(recorded_conflicts),
    "quotes_marked_duplicate": sum(1 for q in quotes if q.get("duplicate_of")),
    "issue_counts": {k: len(v) for k, v in sorted(issues.items())},
}
(HERE / "integrity.json").write_text(json.dumps({"summary": summary, "issues": issues, "recorded_conflicts": recorded_conflicts, "hosts": hosts.most_common()}, ensure_ascii=False, indent=1), encoding="utf-8")

lines = ["# Integrity report", "", "Generated by `integrity.py`. Re-run after every merge.", ""]
lines += ["## Summary", ""]
for k, v in summary.items():
    if k == "issue_counts":
        continue
    lines.append(f"- **{k}**: {v}")
lines += ["", "## Issues", ""]
if not issues:
    lines.append("None.")
for k, v in sorted(issues.items()):
    lines.append(f"### {k} ({len(v)})")
    for row in v[:60]:
        lines.append("- " + " · ".join(str(x) for x in row))
    if len(v) > 60:
        lines.append(f"- … and {len(v) - 60} more (see integrity.json)")
    lines.append("")
lines += ["## Sources by host", ""]
for h, n in hosts.most_common(40):
    lines.append(f"- {h}: {n}")
(HERE / "integrity-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(json.dumps(summary, indent=1))
