"""Map the rhymes of a song: python3 rhymemap.py <song.md>   (pip install pronouncing)
End rhymes: each sung line's last word against the next three sung lines' last words.
Internal rhymes: rhyming words inside one sung line. The same word repeated is refrain, not rhyme.
Prints the scheme, every rhyme, a SCORE (all pairs, repeats counted) and distinct rhyme pairs
(each pair of words once), the fairer measure when a mantra repeats."""
import re, sys
import pronouncing as P

def rpart(w):
    w = re.sub(r"[^a-z']", "", w.lower()).strip("'")
    if not w: return None
    ph = P.phones_for_word(w)
    if ph: return P.rhyming_part(ph[0])
    return "~" + w[-3:] if len(w) > 3 else None

def rhyme(a, b):
    if not a or not b: return False
    if re.sub(r"[^a-z']", "", a.lower()) == re.sub(r"[^a-z']", "", b.lower()): return False
    ra, rb = rpart(a), rpart(b)
    return bool(ra) and ra == rb

t = open(sys.argv[1], encoding="utf-8").read()
ly = re.split(r"\n(?:SOURCES|RHYMES|COUNT)\n", t.split("\nLYRICS\n")[1])[0]
lines = [l.strip().strip('"“”') for l in ly.splitlines() if l.strip() and not l.strip().startswith("[")]
last = [(re.findall(r"[A-Za-z']+", l) or [""])[-1] for l in lines]
end_pairs, internal = [], []
for i in range(len(lines)):
    for j in range(i + 1, min(i + 4, len(lines))):
        if rhyme(last[i], last[j]): end_pairs.append((i, j, last[i], last[j]))
    ws, seen = re.findall(r"[A-Za-z']+", lines[i]), set()
    for x in range(len(ws)):
        for y in range(x + 1, len(ws)):
            if len(ws[x]) > 2 and len(ws[y]) > 2 and rhyme(ws[x], ws[y]) and (ws[x].lower(), ws[y].lower()) not in seen:
                seen.add((ws[x].lower(), ws[y].lower())); internal.append((i, ws[x], ws[y]))
letters, scheme, groups = "ABCDEFGHIJKLMNOPQRSTUVWXYZ", [], {}
for w in last:
    r = rpart(w) or w
    groups.setdefault(r, letters[len(groups) % 26]); scheme.append(groups[r])
uniq = {tuple(sorted((a.lower(), b.lower()))) for _, _, a, b in end_pairs} | {tuple(sorted((a.lower(), b.lower()))) for _, a, b in internal}
print("lines", len(lines), " end-rhyme pairs", len(end_pairs), " internal rhymes", len(internal),
      " SCORE", len(end_pairs) + len(internal), " distinct rhyme pairs", len(uniq))
print("scheme", "".join(scheme))
for i, j, a, b in end_pairs: print(f"  end   {i+1:>3}-{j+1:<3} {a} / {b}")
for i, a, b in internal: print(f"  inner {i+1:>3}     {a} / {b}   ({lines[i][:70]})")
