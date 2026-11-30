"""The Mailing Steward — hourly caretaker of the Buttondown list.

Greets new subscribers, sends the seven-day invitations, and emails
newly published posts. See README.md in this folder for the thought.
"""
import json, sys, time, urllib.request, urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
API = "https://api.buttondown.com/v1"
KEY = (HERE / "key.txt").read_text().strip()
STATE_FILE = HERE / "state.json"
LOG_FILE = HERE / "steward.log"
FEED_URL = "https://drthomasager.github.io/drthomasager.com/atom.xml"
LOCAL_FEED = HERE.parent.parent / "site" / "atom.xml"
SITE_URL = "https://drthomasager.github.io/drthomasager.com/"
INVITE_DAYS = 7

# ---- The four approved texts (bodies mirror the files in ../) ----

SIGNOFF = ("\n\n---\n\n**Leaving is one click.** "
           "[Unsubscribe here]({{ unsubscribe_url }}) any time — "
           "no questions, only blessings.")

WELCOME_MAIN = {
    "subject": "Welcome — your first letter from Dr Thomas Ager (-:",
    "body": (
        "Hello, and welcome.\n\n"
        "You've just joined the mailing list at drthomasager.com — my "
        "personal writing home. Thank you for the trust of your inbox.\n\n"
        "Here is what will arrive from me:\n\n"
        "- **Every new piece of writing**, as it is published.\n"
        "- **Nothing else.** No promotions, no forwarding of your "
        "address, no noise.\n\n"
        "If you chose specific projects when you signed up, only those "
        "will arrive.\n\n"
        "To begin, a few pieces you might enjoy right now:\n\n"
        f"1. [What Is Smile?]({SITE_URL}what-is-smile.html)\n"
        f"2. [What Is a Prompt Language?]({SITE_URL}what-is-a-prompt-language.html)\n"
        f"3. [I Was a Monk for Three Months in Chiang Mai, Thailand]"
        f"({SITE_URL}i-was-a-monk-for-three-months-in-chiang-mai-thailand.html)\n\n"
        "Your library, with the free guide for using Smile, is at "
        "[https://accounts.smileprompt.ai/library](https://accounts.smileprompt.ai/library) "
        "once you make a password.\n\n"
        "May this writing be of benefit to you.\n\nDr Thomas Ager"
        + SIGNOFF),
}

WELCOME_SMILE = {
    "subject": "Welcome to the Smile list (-:",
    "body": (
        "Hello, and welcome to the Smile mailing list.\n\n"
        "Smile is a prompt language written in emoticons, developed in "
        "the open at drthomasager.com alongside Smile Chat, the "
        "conversation rig it runs in. You've chosen to follow it, and "
        "I'm glad you're here.\n\n"
        "What will arrive:\n\n"
        "- **Every new Smile post**, as the language and the chat grow.\n"
        "- **Nothing else** on this list.\n\n"
        f"A good first door: [What Is Smile?]({SITE_URL}what-is-smile.html)\n\n"
        "Your library, with the free guide for using Smile, is at "
        "[https://accounts.smileprompt.ai/library](https://accounts.smileprompt.ai/library) "
        "once you make a password.\n\n"
        "May the language serve you well.\n\nDr Thomas Ager"
        + SIGNOFF),
}

INVITE_SMILE = {
    "subject": "An invitation — the Smile list (-:",
    "body": (
        "Hello again.\n\n"
        "A week ago you joined my writing list at drthomasager.com — "
        "thank you for being here.\n\n"
        "There is one more room in this house you might enjoy. "
        "**Smile** is a prompt language written in emoticons, and it "
        "has its own sub-list on this same mailing engine: every post "
        "documenting the language and Smile Chat as they grow, "
        "arriving on their own.\n\n"
        "If that calls to you, reply to this email with the word "
        "*Smile* and I'll add you — or join again at "
        f"[drthomasager.com]({SITE_URL}) with the Smile box ticked.\n\n"
        "And if not, nothing changes; your writing keeps arriving as "
        "before.\n\nDr Thomas Ager" + SIGNOFF),
}

INVITE_MAIN = {
    "subject": "An invitation — the rest of the writing (-:",
    "body": (
        "Hello again.\n\n"
        "A week ago you joined the Smile list — thank you for "
        "following the language as it grows.\n\n"
        "Smile lives inside a larger home. At **drthomasager.com** I "
        "also write on Buddhism, Machine Learning, Sacred Travel, and "
        "Videogames, and the full mailing list sends every new piece "
        "as it is published, with the choice of exactly which projects "
        "reach you.\n\n"
        "If you'd like the wider stream, reply to this email with the "
        "word *Everything* and I'll open it for you — or join at "
        f"[drthomasager.com]({SITE_URL}) and choose your projects.\n\n"
        "And if not, nothing changes; Smile keeps arriving on its "
        "own.\n\nDr Thomas Ager" + SIGNOFF),
}

# ---- Plumbing ----

def log(msg):
    line = f"{datetime.now(timezone.utc).isoformat()} {msg}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def call(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        f"{API}{path}", data=data, method=method,
        headers={"Authorization": f"Token {KEY}",
                 "Content-Type": "application/json",
                 # Buttondown asks this once per key before an email may be
                 # created with status about_to_send (seen 2026-09-10).
                 "X-Buttondown-Live-Dangerously": "true"})
    with urllib.request.urlopen(req) as r:
        body = r.read()
        return json.loads(body) if body else {}

def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"greeted": [], "invited": [], "sent_posts": [],
            "seeded": False}

def save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

def all_subscribers():
    subs, url = [], "/subscribers?page_size=100"
    while url:
        d = call("GET", url)
        subs += d.get("results", [])
        nxt = d.get("next")
        url = nxt.split("/v1", 1)[1] if nxt else None
    # Buttondown's list endpoint leaves subscriber_type as None and puts
    # the truth in `type`; unactivated addresses (confirmation not yet
    # pressed) are never greeted. The list endpoint also reports tags as
    # empty where the detail endpoint reports them, so each activated
    # subscriber's detail is read for the true tags.
    out = []
    for s in subs:
        kind = s.get("type") or s.get("subscriber_type")
        if kind not in ("regular", "premium", "unpaid"):
            continue
        detail = call("GET", f"/subscribers/{s['id']}")
        s["tags"] = detail.get("tags", s.get("tags", []))
        out.append(s)
    return out

def tag_id(name):
    """The id of a tag by name, creating the tag when it is absent.
    Buttondown's free plan accepts email `filters` on a tag id where
    it refuses `included_tags` by name (seen 2026-09-10)."""
    d = call("GET", "/tags?page_size=100")
    for t in d.get("results", []):
        if t["name"] == name:
            return t["id"]
    return call("POST", "/tags", {"name": name})["id"]

def tag_filter(names):
    return {"filters": [{"field": "subscriber.tags", "operator": "contains",
                         "value": tag_id(n)} for n in names],
            "groups": [], "predicate": "or"}

def send_to_one(sub, mail, state_note):
    """Tag the one subscriber with a solo tag, broadcast to it, untag."""
    solo = f"solo-{sub['id'][:8]}"
    tags = sub.get("tags", [])
    call("PATCH", f"/subscribers/{sub['id']}", {"tags": tags + [solo]})
    try:
        call("POST", "/emails", {
            "subject": mail["subject"], "body": mail["body"],
            "filters": tag_filter([solo]), "status": "about_to_send",
            "email_type": "private"})  # one person's letter, off the archive
        log(f"sent '{mail['subject']}' to {sub['email_address']} ({state_note})")
    finally:
        call("PATCH", f"/subscribers/{sub['id']}", {"tags": tags})

def feed_entries():
    ns = {"a": "http://www.w3.org/2005/Atom"}
    try:
        with urllib.request.urlopen(FEED_URL) as r:
            root = ET.fromstring(r.read())
    except Exception:
        if not LOCAL_FEED.exists():
            return []
        root = ET.fromstring(LOCAL_FEED.read_text(encoding="utf-8"))
    out = []
    for e in root.findall("a:entry", ns):
        out.append({
            "title": e.findtext("a:title", "", ns),
            "url": e.findtext("a:id", "", ns),
            "summary": e.findtext("a:summary", "", ns),
            "tags": [c.get("term") for c in e.findall("a:category", ns)],
        })
    return out

def is_smile_only(sub):
    tags = [t for t in sub.get("tags", []) if not t.startswith("solo-")]
    return tags and all(t == "smile" for t in tags)

def days_since(iso):
    then = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return (datetime.now(timezone.utc) - then).total_seconds() / 86400

# ---- One waking ----

def wake():
    state = load_state()
    if not state["seeded"]:
        state["sent_posts"] = [e["url"] for e in feed_entries()]
        state["seeded"] = True
        save_state(state)
        log(f"seeded memory with {len(state['sent_posts'])} existing posts")
    subs = all_subscribers()

    # 1 & 2. Greetings and seven-day invitations — these ride on
    # tags, which Buttondown opens at its Basic plan. On the free
    # plan the steward notes the waiting work and moves on; the
    # moment tags open, everyone waiting is greeted.
    try:
        for s in subs:
            if s["id"] in state["greeted"]:
                continue
            tags = s.get("tags", [])
            if not is_smile_only(s):
                send_to_one(s, WELCOME_MAIN, "main welcome")
            if "smile" in tags:
                send_to_one(s, WELCOME_SMILE, "smile welcome")
            state["greeted"].append(s["id"])
            save_state(state)

        for s in subs:
            if s["id"] in state["invited"]:
                continue
            if days_since(s["creation_date"]) < INVITE_DAYS:
                continue
            if is_smile_only(s):
                send_to_one(s, INVITE_MAIN, "invite to the wider list")
            elif "smile" not in s.get("tags", []):
                send_to_one(s, INVITE_SMILE, "invite to smile")
            state["invited"].append(s["id"])
            save_state(state)
    except urllib.error.HTTPError as e:
        # Tags gate the per-person greetings. Buttondown answered 403 when
        # tags were a Basic-plan feature; it now answers 422
        # (included_tags "extra_forbidden") for the same want. Either way
        # the greetings wait rather than going untagged to the whole list.
        if e.code in (403, 422):
            waiting = len([s for s in subs
                           if s["id"] not in state["greeted"]])
            log(f"greetings/invitations wait on tags — "
                f"{waiting} subscriber(s) waiting")
        else:
            raise

    # 3. New posts out to their projects
    for e in feed_entries():
        if e["url"] in state["sent_posts"]:
            continue
        body = (f"{e['summary']}\n\n[Read the whole piece — "
                f"{e['title']}]({e['url']})\n\nDr Thomas Ager" + SIGNOFF)
        mail = {"subject": e["title"], "body": body,
                "status": "about_to_send",
                "included_tags": [t for t in e["tags"] if t]}
        try:
            call("POST", "/emails", mail)
            log(f"broadcast new post '{e['title']}' to tags {e['tags']}")
        except urllib.error.HTTPError as err:
            # 403 (tags were Basic-only) or 422 (included_tags now
            # "extra_forbidden") both mean: send this post untagged, to
            # everyone, rather than failing the whole waking.
            if err.code not in (403, 422):
                raise
            del mail["included_tags"]
            call("POST", "/emails", mail)
            log(f"broadcast new post '{e['title']}' to everyone "
                f"(tags unavailable)")
        state["sent_posts"].append(e["url"])
        save_state(state)
    log(f"waking complete — {len(subs)} subscribers, "
        f"{len(state['sent_posts'])} posts in memory")

def status():
    state = load_state()
    subs = all_subscribers()
    print(f"subscribers: {len(subs)}")
    print(f"greeted: {len(state['greeted'])}  "
          f"invited: {len(state['invited'])}  "
          f"posts in memory: {len(state['sent_posts'])}")
    for s in subs:
        print(f"  {s['email_address']}  tags={s.get('tags')}  "
              f"joined {s['creation_date'][:10]}")

if __name__ == "__main__":
    if "--status" in sys.argv:
        status()
    else:
        try:
            wake()
        except urllib.error.HTTPError as e:
            log(f"HTTP {e.code} on waking: {e.read().decode()[:300]}")
            raise
