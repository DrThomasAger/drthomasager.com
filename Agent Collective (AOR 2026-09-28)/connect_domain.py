"""Finish connecting drthomasager.com once its DNS points at GitHub.

Waits until drthomasager.com resolves to GitHub Pages' addresses, then
1. tells the GitHub repository that drthomasager.com is its domain
2. changes SITE_URL in build.py to https://drthomasager.com/
3. adds the new addresses of already-sent posts to the Mailing
   Steward's memory, so no post is emailed a second time
4. rebuilds, commits build.py and site, and pushes
5. waits for the certificate and turns on HTTPS
6. confirms the site and the collective post answer on the domain

Every step is written to connect_domain.log beside this file.
"""
import datetime, json, os, re, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOG = os.path.join(HERE, "connect_domain.log")
GH = r"C:\Users\hanjo\Claude\tools\ghcli\bin\gh.exe"
REPO = "DrThomasAger/drthomasager.com"
DOMAIN = "drthomasager.com"
OLD = "https://drthomasager.github.io/drthomasager.com/"
NEW = "https://drthomasager.com/"
GITHUB_IPS = {"185.199.108.153", "185.199.109.153",
              "185.199.110.153", "185.199.111.153"}
STATE = os.path.join(ROOT, "mailing", "steward", "state.json")


def log(*a):
    line = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + chr(10))


def run(cmd, **k):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, **k)
    return r.returncode, (r.stdout + r.stderr).strip()


def resolved():
    """The A records of the domain as the public resolvers see them."""
    found = set()
    for server in ("8.8.8.8", "1.1.1.1"):
        code, out = run(["nslookup", "-type=A", DOMAIN, server])
        tail = out.split("Name:")[-1] if "Name:" in out else ""
        found |= set(re.findall(r"\d+\.\d+\.\d+\.\d+", tail))
    return found


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=22) as r:
        return r.status, r.read().decode("utf-8", "replace")


def main():
    hours = float(sys.argv[1]) if len(sys.argv) > 1 else 11
    end = time.time() + hours * 3600
    log("waiting for", DOMAIN, "to resolve to GitHub Pages, for up to", hours, "hours")
    n = 0
    while True:
        ips = resolved()
        if ips and ips <= GITHUB_IPS:
            log("the domain resolves to GitHub Pages", sorted(ips))
            break
        if n % 11 == 0:
            log("still resolving to", sorted(ips))
        n += 1
        if time.time() > end:
            log("ENDING, the domain did not change within the wait")
            return 4
        time.sleep(55)

    code, out = run([GH, "api", "-X", "PUT", f"repos/{REPO}/pages",
                     "-f", f"cname={DOMAIN}"])
    log("set the repository's domain", code, out[:200])

    b = os.path.join(ROOT, "build.py")
    s = open(b, encoding="utf-8").read()
    if OLD in s:
        s = s.replace(f'SITE_URL = "{OLD}"', f'SITE_URL = "{NEW}"')
        open(b, "w", encoding="utf-8", newline="").write(s)
        log("SITE_URL changed to", NEW)

    if os.path.exists(STATE):
        st = json.load(open(STATE, encoding="utf-8"))
        sent = st.get("sent_posts", [])
        extra = [u.replace(OLD, NEW) for u in sent if u.startswith(OLD)]
        st["sent_posts"] = sent + [u for u in extra if u not in sent]
        json.dump(st, open(STATE, "w", encoding="utf-8"), indent=1)
        log("the Mailing Steward's memory now has", len(st["sent_posts"]), "addresses")

    log(*run([sys.executable, "build.py"]))
    run(["git", "add", "build.py", "site"])
    msg = ("Serve the site from drthomasager.com" + chr(10) + chr(10)
           + "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>")
    log(*run(["git", "commit", "-q", "-m", msg]))
    log(*run(["git", "push", "origin", "main"]))

    ok = False
    for i in range(66):
        time.sleep(44)
        code, out = run([GH, "api", "-X", "PUT", f"repos/{REPO}/pages",
                         "-F", "https_enforced=true"])
        try:
            status, text = get(NEW + "what-is-an-ai-agent-agentic-llm-definition.html")
            if status == 200 and "pattern of cause and effect" in text:
                ok = True
                log("HTTPS answers on the domain with the collective post", "https setting reply", code, out[:120])
                if code == 0:
                    break
        except Exception as e:
            log("not yet", type(e).__name__, str(e)[:120], "https setting reply", code, out[:120])
    for path in ("", "sitemap.xml", "robots.txt", "atom.xml", "shop.html"):
        try:
            log(get(NEW + path)[0], NEW + path)
        except Exception as e:
            log("no answer", NEW + path, e)
    log("COMPLETE" if ok else "ENDING with the domain pointed and HTTPS still to be confirmed")
    return 0 if ok else 5


if __name__ == "__main__":
    sys.exit(main())
