"""Check a Suno song: python3 songcheck.py <song.md> [lyrics-length] [style-length]
Lyrics and style exactly the lengths asked (default 4444 and 1111), every sung line found word for word
in U.G. Krishnamurti's verified quotations. Exits 0 only when all three hold."""
import json, pathlib, re, sys
t = open(sys.argv[1], encoding="utf-8").read()
L = int(sys.argv[2]) if len(sys.argv) > 2 else 4444
S = int(sys.argv[3]) if len(sys.argv) > 3 else 1111
style = t.split("\nSTYLE\n")[1].split("\nLYRICS\n")[0].strip("\n")
lyrics = re.split(r"\n(?:SOURCES|RHYMES|COUNT)\n", t.split("\nLYRICS\n")[1])[0].strip("\n")
Q = json.load(open(pathlib.Path(__file__).resolve().parents[2] / "teachers" / "ug-krishnamurti" / "quotes.json", encoding="utf-8"))
ok = {q["id"] for q in Q if q.get("verdict") in ("corroborated-primary", "corroborated-secondary", "primary-source", "multi-source") and q.get("kind") != "paraphrase"}
norm = lambda s: re.sub(r"\s+", " ", s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')).strip().lower()
pool = [norm(q["text"]) for q in Q if q["id"] in ok]
bad = []
for l in lyrics.splitlines():
    l = l.strip()
    if not l or l.startswith("["):
        continue
    parts = [norm(p).strip(" .,;:!?'\"") for p in re.split(r"\s*(?:…|\.\.\.)\s*", l)]
    parts = [p for p in parts if p]
    if parts and not any(all(p in q for p in parts) for q in pool):
        bad.append(l)
print(f"lyrics {len(lyrics)} (want {L})  style {len(style)} (want {S})  sung lines not found {len(bad)}")
for b in bad: print("  NOT FOUND:", b)
sys.exit(0 if len(lyrics) == L and len(style) == S and not bad else 1)
