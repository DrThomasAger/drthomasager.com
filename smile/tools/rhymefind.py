"""Runs of U.G.'s verified words that END on a rhyme for a word:
    python3 rhymefind.py fear [--max N]     (pip install pronouncing)
Prints: quote id | the run (consecutive exact words of that quotation, ready as a sung line)."""
import json, pathlib, re, sys
import pronouncing as P
word = sys.argv[1].lower(); mx = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 14
ph = P.phones_for_word(word); target = P.rhyming_part(ph[0]) if ph else None
Q = json.load(open(pathlib.Path(__file__).resolve().parents[2] / "teachers" / "ug-krishnamurti" / "quotes.json", encoding="utf-8"))
ok = [q for q in Q if q.get("verdict") in ("corroborated-primary", "corroborated-secondary", "primary-source", "multi-source") and q.get("kind") != "paraphrase"]
out = set()
for q in ok:
    toks = q["text"].split()
    for e in range(len(toks)):
        w = re.sub(r"[^a-z']", "", toks[e].lower())
        if not w or w == word: continue
        p = P.phones_for_word(w)
        if not p or P.rhyming_part(p[0]) != target: continue
        for s in range(max(0, e - mx + 1), e + 1):
            run = " ".join(toks[s:e + 1]).rstrip(",;:")
            if len(run.split()) >= 2: out.add((q["id"], run))
for i, r in sorted(out, key=lambda x: len(x[1])): print(f"{i} | {r}")
