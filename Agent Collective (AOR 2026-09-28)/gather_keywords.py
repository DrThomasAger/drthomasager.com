"""Gather long-tail agent phrases from the Google and Bing suggestion lists.

Each starting phrase is sent as it is, then followed by each letter a to z,
and also preceded by question words. Every phrase returned is what people
type into search. Results go to keywords/suggestions.jsonl (one record per
request) and keywords/phrases.txt (every distinct phrase).
"""
import json, time, urllib.parse, urllib.request, string, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "keywords")
SEEDS = [
    "what is an ai agent", "what is an agent in ai", "what is agentic ai",
    "what is an llm agent", "is an llm an agent", "ai agent vs",
    "ai agent definition", "agentic ai vs", "what makes an ai agent",
    "how do ai agents", "why do ai agents", "can ai agents", "are ai agents",
    "do ai agents", "does ai have agency", "ai agency", "agent harness",
    "what is an agent harness", "harness engineering", "ai agent memory",
    "multi agent systems", "why multi agent", "ai agent loop",
    "autonomous ai agents", "agent washing", "ai agent context",
    "ai agent system prompt", "ai subagents", "claude code agent",
    "ai agent philosophy", "actor network theory ai", "agential realism ai",
    "what is agency in ai", "ai agent autonomy", "ai agent examples",
]
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Gecko/20100101 Firefox/133.0"}

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=22) as r:
        raw = r.read()
    for enc in ("utf-8", "latin-1"):
        try:
            return json.loads(raw.decode(enc))
        except Exception:
            continue
    return None

def google(q):
    d = get("https://suggestqueries.google.com/complete/search?client=firefox&hl=en&gl=us&q=" + urllib.parse.quote(q))
    return d[1] if d else []

def bing(q):
    d = get("https://api.bing.com/osjson.aspx?mkt=en-US&query=" + urllib.parse.quote(q))
    return d[1] if d else []

def one(q):
    out = []
    for name, fn in (("google", google), ("bing", bing)):
        try:
            res = fn(q)
        except Exception as e:
            res = []
        out.append({"source": name, "query": q, "suggestions": res})
    return out

def main():
    from concurrent.futures import ThreadPoolExecutor
    done = {}
    first = os.path.join(OUT, "suggestions-first-run.jsonl")
    if os.path.exists(first):
        for l in open(first, encoding="utf-8"):
            d = json.loads(l)
            done.setdefault(d["query"], []).append(d)
    queries = []
    for s in SEEDS:
        queries.append(s)
        queries.append(s + " ")
        for c in string.ascii_lowercase:
            queries.append(f"{s} {c}")
    todo = [q for q in queries if len(done.get(q, [])) < 2]
    print(len(queries), "queries,", len(todo), "still to ask", flush=True)
    records = [r for q in queries if q not in todo for r in done[q]]
    with ThreadPoolExecutor(max_workers=11) as ex:
        for i, rs in enumerate(ex.map(one, todo)):
            records += rs
            if i % 111 == 0:
                print(i, "of", len(todo), flush=True)
    seen = {}
    with open(os.path.join(OUT, "suggestions.jsonl"), "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + chr(10))
            for p in r["suggestions"]:
                seen.setdefault(p.strip().lower(), set()).add(r["source"])
    with open(os.path.join(OUT, "phrases.txt"), "w", encoding="utf-8") as f:
        for p in sorted(seen):
            f.write(p + chr(9) + ",".join(sorted(seen[p])) + chr(10))
    print("done", len(records), "records", len(seen), "distinct phrases")

if __name__ == "__main__":
    main()
