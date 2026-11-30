"""Score pages of the locally served site with Google Lighthouse.

Runs the Lighthouse SEO, accessibility and best-practices audits on each
page given (or on a default set), prints each score, and lists every audit
that scored below 1 with its explanation. Reports are kept in
lighthouse-reports/ beside this file.

    python score_pages.py                     the default pages
    python score_pages.py index.html x.html   named pages
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lighthouse-reports")
BASE = "http://127.0.0.1:8844/"
DEFAULT = ["index.html", "prompt-engineering.html", "smile.html",
           "what-is-a-prompt-language.html"]
CATEGORIES = "seo,accessibility,best-practices,performance"


def score(page):
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, page.replace("/", "_") + ".json")
    cmd = ["lighthouse.cmd", BASE + page, "--quiet",
           "--only-categories=" + CATEGORIES,
           "--chrome-flags=--headless=new --no-sandbox",
           "--output=json", "--output-path=" + out]
    subprocess.run(cmd, check=False, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, timeout=333)
    with open(out, encoding="utf-8") as f:
        r = json.load(f)
    print("\n==", page)
    for key, cat in r["categories"].items():
        s = cat["score"]
        print(f"   {key:16} {'none' if s is None else round(s * 100)}")
        for ref in cat["auditRefs"]:
            a = r["audits"][ref["id"]]
            if a.get("score") is not None and a["score"] < 1:
                print(f"      - {a['id']}  ({a['title']})")
                items = (a.get("details") or {}).get("items") or []
                for it in items[:4]:
                    node = it.get("node") or {}
                    txt = node.get("snippet") or it.get("url") or ""
                    if txt:
                        print(f"          {txt[:150]}")
    return r


if __name__ == "__main__":
    pages = sys.argv[1:] or DEFAULT
    for p in pages:
        score(p)
