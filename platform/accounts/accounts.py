"""The account service for smileprompt.ai - email first.

Runs on this laptop at http://127.0.0.1:4455/ and holds one account per
email address in accounts.db beside this file.

    /            join or sign in: an email and a password
    /verify?t=   the link from the email; verifies the address and, when no
                 password exists yet, asks for one to be made
    /account     the signed-in page: library, getting started, sign out
    /library     every shop item; the ones this account holds open from here
    /library/<k> the item's file, for accounts that hold it
    /logout      ends the session

    python accounts.py grant <email> <item-key>   gives an account a paid item

Items are the [products.*] of ..\\sites\\smileprompt\\site.toml; their files
live in library\\<key>.md. Free items (price "") are granted to every
verified account on its first visit to the library.

Joining with only an email creates the account in a pre-password state,
subscribes the address to the Smile list on Buttondown (tag "smile", so the
Mailing Steward sends the welcome with the free prompt pack), and sends the
verification link. Signing in with only an email before a password exists
sends the link again. Google, GitHub and Hugging Face appear as buttons but
stay disabled until their keys are given in logins.ini.

Mail: if mail.ini beside this file has [smtp] host, port, user, password,
sender, the link is emailed. Until then the link is printed to this console
and written to outbox\\<time>.txt, so the whole flow can be walked by hand.
Addresses ending @example.com are never subscribed to Buttondown; they are
for trying the service out.
"""

import configparser
import datetime
import email.message
import hashlib
import hmac
import html
import http.cookies
import http.server
import json
import os
import pathlib
import re
import secrets
import smtplib
import sqlite3
import sys
import threading
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from urllib.parse import parse_qs, urlencode, urlparse

HERE = pathlib.Path(__file__).resolve().parent
DB = HERE / "accounts.db"
OUTBOX = HERE / "outbox"
PORT = 4455
SITE = "http://127.0.0.1:4455"
STEWARD_KEY = HERE.parent.parent / "mailing" / "steward" / "key.txt"
BUTTONDOWN = "https://api.buttondown.com/v1"
SHOP = "https://smileprompt.ai/shop.html"
LIBRARY = HERE / "library"
THEME = HERE.parent / "sites" / "smileprompt" / "theme"   # the official Smile assets
PRODUCTS = HERE.parent / "sites" / "smileprompt" / "site.toml"
PACK = pathlib.Path(r"D:\Claude\Projects\Smile\Smile Component Pack")   # the shared Smile components
CLIENT = pathlib.Path(r"D:\Claude\Projects\Smile\Smile Client")
# What a download is for, and the Smile Client view it opens into.
# Every view Smile Client has, in its own order along its top.
SETUPS = {"conversation": ("Conversation", "a conversation in Smile with any model, local or online"),
          "sangha": ("Sangha", "the world of every agent at work, seen from above"),
          "library": ("Library", "every Smile prompt, in its realms and lenses"),
          "prompts": ("Prompts", "every prompt you have written, from every source"),
          "mahodara": ("Mahodara", "the keeper of all sound and its transcripts"),
          "ekadanta": ("Ekadanta", "the record of everything gathered, searchable"),
          "vakratunda": ("Vakratunda", "the music video studio and the Composer Gana"),
          "instances": ("Instances", "every AI instance, open and past, across all sources"),
          "articles": ("Articles", "articles and roles drafted in the blog's style"),
          "community": ("Community", "the live room, forums and shared gallery")}
AVATARS = {f"smile-{n:02d}" for n in range(1, 13)}
PROVIDERS = [("google", "Google"), ("github", "GitHub"),
             ("huggingface", "Hugging Face")]
SESSION_DAYS = 90
LINK_MINUTES = 60 * 24


# --- storage -------------------------------------------------------------------

def db():
    made = sqlite3.connect(DB)
    made.row_factory = sqlite3.Row
    return made


def ready():
    with db() as d:
        d.executescript("""
        create table if not exists accounts (
            id text primary key, email text unique not null,
            password_hash text, salt text, verified_at text,
            created_at text not null);
        create table if not exists links (
            token_hash text primary key, account_id text not null,
            expires_at text not null, used_at text);
        create table if not exists sessions (
            token_hash text primary key, account_id text not null,
            expires_at text not null, revoked_at text);
        create table if not exists events (
            account_id text, kind text, at text);
        create table if not exists providers (
            kind text not null, subject text not null, account_id text not null,
            label text, created_at text not null,
            primary key (kind, subject));
        create table if not exists attempts (
            state text primary key, verifier text not null, kind text not null,
            account_id text, expires_at text not null);
        create table if not exists grants (
            account_id text not null, item text not null, granted_at text not null,
            source text, primary key (account_id, item));
        create table if not exists profiles (
            account_id text primary key, display_name text, avatar text,
            updated_at text not null);
        """)


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def later(minutes):
    return (datetime.datetime.now(datetime.timezone.utc)
            + datetime.timedelta(minutes=minutes)).isoformat()


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    made = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt),
                          n=2 ** 14, r=8, p=1)
    return made.hex(), salt


def password_matches(account, password):
    if not account["password_hash"]:
        return False
    made, _ = hash_password(password, account["salt"])
    return hmac.compare_digest(made, account["password_hash"])


def note(account_id, kind):
    with db() as d:
        d.execute("insert into events values (?,?,?)", (account_id, kind, now()))


def account_by_email(address):
    with db() as d:
        return d.execute("select * from accounts where email=?",
                         (address,)).fetchone()


def account_by_id(account_id):
    with db() as d:
        return d.execute("select * from accounts where id=?",
                         (account_id,)).fetchone()


def new_account(address, password):
    account_id = secrets.token_hex(16)
    made, salt = hash_password(password) if password else (None, None)
    with db() as d:
        d.execute("insert into accounts values (?,?,?,?,?,?)",
                  (account_id, address, made, salt, None, now()))
    note(account_id, "joined with password" if password else "joined by email")
    return account_by_id(account_id)


def set_password(account_id, password):
    made, salt = hash_password(password)
    with db() as d:
        d.execute("update accounts set password_hash=?, salt=? where id=?",
                  (made, salt, account_id))
    note(account_id, "password made")


# --- links and sessions --------------------------------------------------------

def make_link(account_id):
    token = secrets.token_urlsafe(32)
    with db() as d:
        d.execute("insert into links values (?,?,?,?)",
                  (digest(token), account_id, later(LINK_MINUTES), None))
    return f"{SITE}/verify?t={token}"


def take_link(token):
    with db() as d:
        row = d.execute("select * from links where token_hash=?",
                        (digest(token),)).fetchone()
        if row is None or row["used_at"] or row["expires_at"] < now():
            return None
        d.execute("update links set used_at=? where token_hash=?",
                  (now(), row["token_hash"]))
        d.execute("update accounts set verified_at=coalesce(verified_at, ?) "
                  "where id=?", (now(), row["account_id"]))
    note(row["account_id"], "verified")
    return account_by_id(row["account_id"])


def open_session(account_id):
    token = secrets.token_urlsafe(32)
    with db() as d:
        d.execute("insert into sessions values (?,?,?,?)",
                  (digest(token), account_id, later(SESSION_DAYS * 24 * 60), None))
    return token


def session_account(token):
    if not token:
        return None
    with db() as d:
        row = d.execute("select * from sessions where token_hash=?",
                        (digest(token),)).fetchone()
    if row is None or row["revoked_at"] or row["expires_at"] < now():
        return None
    return account_by_id(row["account_id"])


def close_session(token):
    with db() as d:
        d.execute("update sessions set revoked_at=? where token_hash=?",
                  (now(), digest(token)))


# --- mail and the mailing list -------------------------------------------------

def mail_settings():
    ini = HERE / "mail.ini"
    if not ini.is_file():
        return None
    read = configparser.ConfigParser()
    read.read(ini, encoding="utf-8")
    if "smtp" not in read:
        return None
    return read["smtp"]


def send_link(address, link, first_time):
    subject = ("Welcome to Smile - verify your email and make a password"
               if first_time else "Your Smile sign-in link")
    body = (f"Hello,\n\n"
            f"{'Welcome to Smile. ' if first_time else ''}"
            f"Open this link to verify your email"
            f"{' and make your password' if first_time else ''}:\n\n"
            f"    {link}\n\n"
            f"It is good for one day. The free prompt pack and your first "
            f"steps with Smile arrive by email as well.\n\n"
            f"Speak to AI with a smile.\n\nThomas\n")
    smtp = mail_settings()
    if smtp is not None:
        letter = email.message.EmailMessage()
        letter["From"], letter["To"], letter["Subject"] = smtp["sender"], address, subject
        letter.set_content(body)
        with smtplib.SMTP(smtp["host"], int(smtp.get("port", "587"))) as post:
            post.starttls()
            post.login(smtp["user"], smtp["password"])
            post.send_message(letter)
        print(f"  mailed the link to {address}", flush=True)
        return "sent"
    OUTBOX.mkdir(exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H%M%S")
    (OUTBOX / f"{stamp} {address}.txt").write_text(
        f"To: {address}\nSubject: {subject}\n\n{body}", encoding="utf-8")
    print(f"\n  no mail.ini yet - the link for {address} is\n    {link}\n",
          flush=True)
    return "outbox"


def buttondown(method, path, payload=None):
    key = STEWARD_KEY.read_text().strip()
    request = urllib.request.Request(
        BUTTONDOWN + path,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Authorization": f"Token {key}",
                 "Content-Type": "application/json"}, method=method)
    with urllib.request.urlopen(request, timeout=20) as answer:
        return json.load(answer)


def subscribe_to_smile(address):
    """Puts the address on the Smile list as unactivated, which makes
    Buttondown send its confirmation email. Pressing that link verifies the
    address and brings the person back to /confirmed here."""
    if address.lower().endswith("@example.com") or not STEWARD_KEY.is_file():
        return "test"
    try:
        buttondown("POST", "/subscribers",
                   {"email_address": address, "type": "unactivated",
                    "tags": ["smile"], "metadata": {"source": "smile accounts"}})
        print(f"  {address} joined the Smile list, confirmation sent", flush=True)
        return "sent"
    except urllib.error.HTTPError as refusal:
        said = refusal.read().decode(errors="replace")[:200]
        print(f"  Buttondown answered {refusal.code} for {address}: {said}",
              flush=True)
        return "already" if refusal.code in (400, 409) else "failed"
    except Exception as trouble:
        print(f"  Buttondown could not be reached: {trouble}", flush=True)
        return "failed"


def confirmed_on_the_list(address):
    """True when Buttondown holds this address as a confirmed subscriber."""
    if address.lower().endswith("@example.com"):
        return True
    try:
        found = buttondown("GET", f"/subscribers/{urllib.parse.quote(address)}")
        return found.get("type") in ("regular", "premium", "gifted")
    except Exception:
        return False


# --- the library: items and grants ----------------------------------------------

def items():
    """The shop's items, in the shop's own order, from site.toml."""
    read = tomllib.loads(PRODUCTS.read_text(encoding="utf-8"))
    return [{"key": key, "free": not one.get("price"), **one}
            for key, one in read.get("products", {}).items()]


def held(account_id):
    with db() as d:
        return {r["item"] for r in d.execute(
            "select item from grants where account_id=?", (account_id,))}


def grant(account_id, item, source):
    with db() as d:
        d.execute("insert or ignore into grants values (?,?,?,?)",
                  (account_id, item, now(), source))
    note(account_id, f"received {item}")


def grant_free_items(account):
    have = held(account["id"])
    for one in items():
        if one["free"] and one["key"] not in have:
            grant(account["id"], one["key"], "free")


def item_file(key):
    made = LIBRARY / f"{key}.md"
    return made if re.fullmatch(r"[a-z0-9-]+", key) and made.is_file() else None


# --- pages ---------------------------------------------------------------------

STYLE = """<style>
  :root { color-scheme: light; }
  body { margin: 0; min-height: 100vh; background: #fff; color: #111;
         font: 17px/1.6 Georgia, "Times New Roman", serif; display: flex;
         flex-direction: column; align-items: center; padding: 44px 22px;
         box-sizing: border-box; }
  .mark { height: 44px; display: block; }
  .item { display: flex; gap: 12px; align-items: baseline; justify-content: space-between;
          padding: 10px 0; border-bottom: 1px solid #ddd; }
  .item .price { color: #666; font-size: 14px; white-space: nowrap; }
  h1 { font-weight: normal; font-size: 26px; margin: 8px 0 22px; }
  form, .card { width: min(92vw, 420px); display: flex; flex-direction: column;
         gap: 12px; }
  input[type=email], input[type=password] { font: inherit; padding: 11px 13px;
         border: 1.5px solid #111; border-radius: 999px; }
  button { font: inherit; padding: 11px 18px; border-radius: 999px;
           border: 1.5px solid #111; background: #111; color: #fff; cursor: pointer; }
  button.quiet { background: #fff; color: #111; }
  button:disabled { border-color: #bbb; color: #999; background: #fff;
           cursor: not-allowed; }
  .why { color: #666; font-size: 14px; }
  .said { padding: 12px 14px; border-left: 3px solid #111; }
  .row { display: flex; gap: 10px; flex-wrap: wrap; }
  .row button { flex: 1; }
  a { color: #111; }
</style>"""


def page(title, body):
    return (f"<!doctype html><meta charset=utf-8><meta name=viewport "
            f"content='width=device-width,initial-scale=1'><title>{html.escape(title)}"
            f"</title><link rel=icon href=/favicon.ico>{STYLE}"
            f"<a href=/><img class=mark src=/assets/smile.svg alt='(:'></a>"
            f"<h1>{html.escape(title)}</h1>{body}")


def provider_settings(kind):
    logins = HERE / "logins.ini"
    if not logins.is_file():
        return None
    read = configparser.ConfigParser()
    read.read(logins, encoding="utf-8")
    if kind in read and read[kind].get("client_id") and read[kind].get("client_secret"):
        return read[kind]
    return None


def provider_buttons():
    made = []
    for key, name in PROVIDERS:
        if provider_settings(key):
            made.append(f'<button class=quiet type=button '
                        f'onclick="location.href=\'/login/{key}\'">{name}</button>')
        else:
            made.append(f'<button class=quiet type=button disabled '
                        f'title="not set up yet">{name}</button>')
    return ('<div class=why>or continue with</div><div class=row>'
            + "".join(made) + '</div>'
            '<div class=why>Sign-ins with Google, GitHub and Hugging Face '
            'open as soon as their keys are placed in logins.ini.</div>')


def safe_next_url(candidate):
    """Allows local loopback or relative return addresses after Smile sign-in."""
    s = (candidate or "").strip()
    if not s:
        return ""
    if s.startswith("/") and not s.startswith("//"):
        return s
    parsed = urlparse(s)
    if parsed.scheme in ("http", "https") and parsed.hostname in ("127.0.0.1", "localhost"):
        return s
    return ""


def is_loopback_site(site_url=SITE):
    return urlparse(site_url).hostname in ("127.0.0.1", "localhost")


def front(said="", next_url="", action_link=None, action_label="Open verification link"):
    action_html = (
        f'<div style="margin-top:12px"><a href="{html.escape(action_link)}" '
        f'style="display:inline-block;padding:10px 14px;background:#111;color:#fff;'
        f'text-decoration:none;border:1px solid #111;font-weight:700">'
        f'{html.escape(action_label)}</a></div>'
        if action_link and is_loopback_site() else ""
    )
    told = f'<div class=said>{html.escape(said)}{action_html}</div>' if said else ""
    safe_next = safe_next_url(next_url)
    next_input = f'<input type=hidden name=next value="{html.escape(safe_next)}">' if safe_next else ""
    next_note = (
        f'<div class=why>After signing in, you return straight to <code>{html.escape(safe_next)}</code>.</div>'
        if safe_next else ""
    )
    return page("Join Smile, or sign in", f"""
{told}
<form method=post action=/join>
  {next_input}
  {next_note}
  <input type=email name=email placeholder="your email" required autofocus>
  <input type=password name=password placeholder="password" minlength=8>
  <button type=submit>Continue</button>
  <div class=why>Enter your email to join the Smile mailing list, create your
  account with an optional password, and open the one-click Smile Client setup
  right away. Confirming means all data you share here is open, free, feeds back
  into itself, and is used for training. This covenant rests on the four pillars
  of Smile, which are unconditional love, wholesome cultivation with open data,
  real-time compassion, and equanimity as a neutral tool via Smile Client.</div>
  {provider_buttons()}
</form>""")


PACK_TYPES = {".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml",
              ".png": "image/png", ".gif": "image/gif", ".ico": "image/x-icon", ".ttf": "font/ttf"}


def smile_client_launcher(setup):
    """The one file the setup button downloads. Opened, it starts Smile Client on the
    view it was downloaded for. While Smile runs on this laptop it starts the copy in
    D:\\Claude\\Projects\\Smile\\Smile Client; a packaged installer takes its place online."""
    electron = CLIENT / "node_modules" / "electron" / "dist" / "electron.exe"
    return ("@echo off\r\n"
            f"rem (: Smile Client, opening into {SETUPS[setup][0]} :)\r\n"
            f'start "" "{electron}" "{CLIENT}" --view={setup}\r\n')


def profile_of(account_id):
    with db() as d:
        row = d.execute("select display_name, avatar from profiles where account_id=?",
                        (account_id,)).fetchone()
    return {"name": (row["display_name"] or "") if row else "",
            "avatar": (row["avatar"] or "smile-01") if row else "smile-01"}


def save_profile(account_id, name, avatar):
    with db() as d:
        d.execute("insert into profiles values (?,?,?,?) on conflict(account_id) do update "
                  "set display_name=excluded.display_name, avatar=excluded.avatar, "
                  "updated_at=excluded.updated_at", (account_id, name, avatar, now()))


def make_password_page(account, said="", setup="vakratunda"):
    """The welcome, in the Smile component pack's style. First the one-click setup of
    Smile Client, opening into what it was downloaded for, then the profile, with the
    password when there is none yet, a display name and an emoticon avatar."""
    view, what = SETUPS.get(setup, SETUPS["vakratunda"])
    mine = profile_of(account["id"])
    has_password = bool(account["password_hash"])
    told = f'<p class="smile-card" role=status>{html.escape(said)}</p>' if said else ""
    other_setups = "".join(
        f'<a class=smile-btn href="/download/smile-client?for={key}" title="{html.escape(about)}">'
        f'<img src="/pack/icons/{key if (PACK / "icons" / (key + ".svg")).is_file() else "fallback"}.svg" width=18 height=18 alt="">'
        f'{html.escape(name)}</a>'
        for key, (name, about) in SETUPS.items() if key != setup)
    password_part = "" if has_password else """
      <label class=smile-label for=pw>Optional password, at least 8 characters if you add one now or later</label>
      <input class=smile-field id=pw type=password name=password minlength=8 autocomplete=new-password>
      <label class=smile-label for=again>The same password again, if adding one</label>
      <input class=smile-field id=again type=password name=again minlength=8 autocomplete=new-password>"""
    return f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Welcome to Smile</title>
<link rel=stylesheet href=/pack/smile.css><script src=/pack/smile.js></script>
<style>
  .welcome h2 {{ margin: 44px 0 14px; }}
  .welcome a {{ color: inherit; }}
  .setups {{ display: flex; flex-wrap: wrap; gap: 12px; }}
  .setups .smile-btn {{ font-size: 12px; padding: 5px 10px; }}
  .chosen {{ display: flex; align-items: center; gap: 14px; margin: 8px 0 14px; }}
  .smile-steps b {{ font-weight: 700; }}
  form .smile-btn {{ margin-top: 26px; }}
</style></head>
<body class=smile-page>
<main class="smile-wrap welcome">
  <header style="text-align:center" class=smile-rise>
    <a href=/account aria-label="Your Smile account"><span class="smile-logo s64"></span></a>
    <h1 class=smile-heading>Welcome to Smile</h1>
    <p class=smile-note>{html.escape(account["email"]) + (" is verified." if account["verified_at"] else " is your account. It is verified once you press the link in the confirmation email.")}</p>
    <p class=smile-note>Confirming your Smile account means all data you share here is open, free, feeds back into itself, and is used for training. Everything you build here is anchored in the four pillars of Smile, which are unconditional love, wholesome cultivation with open data, real-time compassion, and equanimity as a neutral tool via Smile Client.</p>
    <hr class=smile-rule>
  </header>
  {told}

  <h2 class="smile-heading smile-thread">Set up Smile in one click</h2>
  <div class="smile-card smile-flare">
    <p><a class="smile-btn primary big" href="/download/smile-client?for={html.escape(setup)}">Get Smile Client</a></p>
    <ol class=smile-steps>
      <li>Press <b>Get Smile Client</b>. One small file downloads.</li>
      <li>Open that file. Smile Client starts by itself, with nothing to install or set.</li>
      <li>It opens straight into <b>{html.escape(view)}</b>, {html.escape(what)}, which is what you came for.
          Every other part of Smile is one press away along its top.</li>
    </ol>
    <p class=smile-note>Opening the file again later opens Smile Client the same way.</p>
  </div>
  <p class=smile-label>Or open Smile Client into any of its views</p>
  <div class=setups>{other_setups}</div>

  <h2 class="smile-heading smile-thread">Make it yours</h2>
  <form method=post action=/password class=smile-card>
    <input type=hidden name=setup value="{html.escape(setup)}">
    {password_part}
    <label class=smile-label for=name>The name others see</label>
    <input class=smile-field id=name name=display_name maxlength=44 value="{html.escape(mine["name"])}" placeholder="Lotus">
    <span class=smile-label>Your avatar</span>
    <div class=chosen><smile-avatar id=mine face="{html.escape(mine["avatar"])}" size=64></smile-avatar>
      <span class=smile-note>Choose any face below.</span></div>
    <input type=hidden name=avatar id=avatar value="{html.escape(mine["avatar"])}">
    <div id=faces></div>
    <button class="smile-btn primary" type=submit>{'Save' if has_password else 'Save profile'}</button>
  </form>

  <hr class="smile-rule full">
  <p class=smile-note><a href=/account>Your account</a> &middot; <a href=/library>Your library</a></p>
</main>
<script>
  Smile.avatars(document.getElementById("faces"), {{
    chosen: document.getElementById("avatar").value,
    onPick: function (id) {{
      document.getElementById("avatar").value = id;
      var m = document.getElementById("mine"); m.setAttribute("face", id); m.connectedCallback();
    }}
  }});
</script>
</body></html>"""


def any_provider(account_id):
    with db() as d:
        return d.execute("select 1 from providers where account_id=?",
                         (account_id,)).fetchone() is not None


def join_page(address, kind, hold, said=""):
    told = f'<div class=said>{html.escape(said)}</div>' if said else ""
    name = dict(PROVIDERS)[kind]
    return page(f"Join {name} to your Smile account", f"""
{told}
<form method=post action=/join-provider>
  <input type=hidden name=hold value="{html.escape(hold)}">
  <div class=why>A Smile account already exists for
  {html.escape(address)}. Give its password once and {name} will open it
  from now on.</div>
  <input type=password name=password placeholder="your Smile password" required autofocus>
  <button type=submit>Join them</button>
</form>""")


def confirmed_page(address="", said=""):
    told = f'<div class=said>{html.escape(said)}</div>' if said else ""
    return page("Your email is verified", f"""
{told}
<form method=post action=/confirmed>
  <div class=why>Thank you for verifying your email. Confirming means all data
  you share here is open, free, feeds back into itself, and is used for
  training, anchored in the four pillars of Smile, which are unconditional love,
  wholesome cultivation with open data, real-time compassion, and equanimity as
  a neutral tool via Smile Client. Enter your verified email below to open Smile
  Client, set an optional password whenever you wish, and enter your
  library.</div>
  <input type=email name=email placeholder="the email you verified" required
         value="{html.escape(address)}" autofocus>
  <button type=submit>Continue</button>
</form>""")


def account_page(account):
    with db() as d:
        events = d.execute("select kind, at from events where account_id=? "
                           "order by at", (account["id"],)).fetchall()
        connected = d.execute("select kind, label from providers where account_id=?",
                              (account["id"],)).fetchall()
    names = dict(PROVIDERS)
    joined = ", ".join(f"{names.get(c['kind'], c['kind'])} ({c['label']})"
                       for c in connected) or "none yet"
    connect = "".join(
        f'<a href="/login/{key}">connect {name}</a>'
        for key, name in PROVIDERS
        if provider_settings(key) and key not in {c["kind"] for c in connected})
    history = "".join(f"<div class=why>{html.escape(e['at'][:16].replace('T', ' '))}"
                      f"  {html.escape(e['kind'])}</div>" for e in events)
    mine = profile_of(account["id"])
    return page("Your Smile account", f"""
<div class=card>
  <div style="display:flex;align-items:center;gap:12px">
    <img src="/pack/avatars/{html.escape(mine["avatar"])}.gif" width=48 height=48 alt="" style="border:1px solid #111">
    <div>{html.escape(mine["name"] or account["email"])}</div></div>
  <div>{html.escape(account["email"])}</div>
  <a href="/welcome">Set up Smile Client, and change your name or avatar</a>
  <div class=why>verified {'yes' if account["verified_at"] else 'not yet'}
  &middot; password {'made' if account["password_hash"] else 'not yet'}
  &middot; connected sign-ins: {html.escape(joined)}</div>
  {connect}
  <a href="/library">Your library: the free guide and the prompt packs</a>
  <a href="https://smileprompt.ai/learn-smile.html">Getting started with Smile</a>
  <a href="http://127.0.0.1:8090/">Smile Chat</a>
  <a href="http://127.0.0.1:4456/">Smile Artifacts Hub</a>
  <div class=why>Your gallery and shared Claude Artifacts created under this Smile account appear here.</div>
  {history}
  <form method=post action=/logout><button class=quiet type=submit>Sign out</button></form>
</div>""")


def library_page(account):
    grant_free_items(account)
    have = held(account["id"])
    rows = []
    for one in items():
        title = html.escape(one.get("title", one["key"]))
        glyph = html.escape(one.get("glyph", ""))
        if one["key"] in have:
            where = (f'<a href="/library/{one["key"]}">{glyph} {title}</a>'
                     if item_file(one["key"]) else
                     f'<span>{glyph} {title}</span>')
            rows.append(f'<div class=item>{where}<span class=price>yours</span></div>')
        else:
            rows.append(f'<div class=item><a href="{SHOP}">{glyph} {title}</a>'
                        f'<span class=price>{html.escape(one.get("price", ""))}</span></div>')
    return page("Your Smile library", f"""
<div class=card>
  <div class=why>Everything you hold opens from here. Every pack updates in
  perpetuity, so what you hold grows.</div>
  {"".join(rows)}
  <a href="/account">Your account</a>
</div>""")


# --- the server ----------------------------------------------------------------

OAUTH = {
    "google": {
        "authorize": "https://accounts.google.com/o/oauth2/v2/auth",
        "token": "https://oauth2.googleapis.com/token",
        "scope": "openid email profile",
        "who": "https://openidconnect.googleapis.com/v1/userinfo"},
    "github": {
        "authorize": "https://github.com/login/oauth/authorize",
        "token": "https://github.com/login/oauth/access_token",
        "scope": "read:user user:email",
        "who": "https://api.github.com/user"},
    "huggingface": {
        "authorize": "https://huggingface.co/oauth/authorize",
        "token": "https://huggingface.co/oauth/token",
        "scope": "openid profile email",
        "who": "https://huggingface.co/oauth/userinfo"},
}


def begin_attempt(kind, account_id):
    state = secrets.token_urlsafe(24)
    verifier = secrets.token_urlsafe(48)
    with db() as d:
        d.execute("insert into attempts values (?,?,?,?,?)",
                  (state, verifier, kind, account_id, later(10)))
    return state, verifier


def take_attempt(state):
    with db() as d:
        row = d.execute("select * from attempts where state=?", (state,)).fetchone()
        d.execute("delete from attempts where state=?", (state,))
    if row is None or row["expires_at"] < now():
        return None
    return row


def challenge(verifier):
    made = hashlib.sha256(verifier.encode()).digest()
    import base64
    return base64.urlsafe_b64encode(made).decode().rstrip("=")


def fetch_json(url, data=None, headers=None):
    request = urllib.request.Request(
        url, data=urlencode(data).encode() if data else None,
        headers={"Accept": "application/json", "User-Agent": "smile-accounts",
                 **(headers or {})})
    with urllib.request.urlopen(request, timeout=20) as answer:
        return json.load(answer)


def identity_from(kind, keys, code, verifier):
    """The provider's stable subject and a label, from the code it returned."""
    place = OAUTH[kind]
    tokens = fetch_json(place["token"], {
        "client_id": keys["client_id"], "client_secret": keys["client_secret"],
        "code": code, "grant_type": "authorization_code",
        "redirect_uri": f"{SITE}/login/{kind}/callback",
        "code_verifier": verifier})
    bearer = {"Authorization": f"Bearer {tokens['access_token']}"}
    who = fetch_json(place["who"], headers=bearer)
    if kind == "github":
        address = who.get("email")
        if not address:
            for one in fetch_json("https://api.github.com/user/emails", headers=bearer):
                if one.get("primary") and one.get("verified"):
                    address = one["email"]
        return str(who["id"]), who.get("login", ""), (address or "").lower()
    return str(who["sub"]), who.get("name") or who.get("email", ""), \
        (who.get("email") or "").lower()


class Hands(http.server.BaseHTTPRequestHandler):

    def log_message(self, *silence):
        pass

    def provider(self, where):
        parts = where.path.split("/")
        kind = parts[2] if len(parts) > 2 else ""
        keys = provider_settings(kind)
        if kind not in OAUTH or keys is None:
            return self.reply(front("That sign-in is not set up yet."))
        who = session_account(self.cookie())
        if len(parts) == 3:
            state, verifier = begin_attempt(kind, who["id"] if who else None)
            ask = {"client_id": keys["client_id"], "response_type": "code",
                   "redirect_uri": f"{SITE}/login/{kind}/callback",
                   "scope": OAUTH[kind]["scope"], "state": state,
                   "code_challenge": challenge(verifier),
                   "code_challenge_method": "S256"}
            return self.reply("", 303,
                              redirect=OAUTH[kind]["authorize"] + "?" + urlencode(ask))
        asked = parse_qs(where.query)
        attempt = take_attempt(asked.get("state", [""])[0])
        code = asked.get("code", [""])[0]
        if attempt is None or not code or attempt["kind"] != kind:
            return self.reply(front("That sign-in did not complete. Try again."))
        try:
            subject, label, address = identity_from(kind, keys, code,
                                                    attempt["verifier"])
        except Exception as trouble:
            print(f"  {kind} sign-in failed: {trouble}", flush=True)
            return self.reply(front(f"{dict(PROVIDERS)[kind]} did not answer "
                                    f"as expected. Try again."))
        with db() as d:
            bound = d.execute("select * from providers where kind=? and subject=?",
                              (kind, subject)).fetchone()
        if attempt["account_id"]:
            # Connecting from inside a signed-in account: proof is the session.
            if bound and bound["account_id"] != attempt["account_id"]:
                return self.reply(front(f"That {dict(PROVIDERS)[kind]} account "
                                        f"already opens a different Smile account."))
            if not bound:
                with db() as d:
                    d.execute("insert into providers values (?,?,?,?,?)",
                              (kind, subject, attempt["account_id"], label, now()))
                note(attempt["account_id"], f"connected {kind}")
            return self.reply("", 303, redirect="/account")
        if bound:
            session = open_session(bound["account_id"])
            note(bound["account_id"], f"signed in by {kind}")
            return self.reply("", 303, set_cookie=session, redirect="/account")
        # New to us. An existing account with this email is joined only with
        # that account's own proof: its password, given once here.
        existing = account_by_email(address) if address else None
        if existing and (existing["password_hash"] or
                         any_provider(existing["id"])):
            hold = secrets.token_urlsafe(24)
            with db() as d:
                d.execute("insert into attempts values (?,?,?,?,?)",
                          (hold, json.dumps({"subject": subject, "label": label}),
                           f"join-{kind}", existing["id"], later(10)))
            return self.reply(join_page(existing["email"], kind, hold))
        if existing is None:
            if not address:
                return self.reply(front(f"{dict(PROVIDERS)[kind]} gave no email "
                                        f"address, so join with your email first."))
            existing = new_account(address, "")
            with db() as d:
                d.execute("update accounts set verified_at=? where id=?",
                          (now(), existing["id"]))
            subscribe_to_smile(address)
        with db() as d:
            d.execute("insert into providers values (?,?,?,?,?)",
                      (kind, subject, existing["id"], label, now()))
        note(existing["id"], f"joined by {kind}")
        session = open_session(existing["id"])
        return self.reply("", 303, set_cookie=session, redirect="/account")

    def cookie(self, name="smile_account"):
        jar = http.cookies.SimpleCookie(self.headers.get("Cookie", ""))
        return jar[name].value if name in jar else None

    def next_target(self, where=None, given=None):
        cand = ""
        if given and given.get("next"):
            cand = given.get("next", "")
        elif where is not None:
            cand = parse_qs(where.query).get("next", [""])[0]
        if not cand:
            cand = urllib.parse.unquote(self.cookie("smile_next") or "")
        return safe_next_url(cand)

    def reply(self, body, status=200, set_cookie=None, clear_cookie=False,
              redirect=None, set_next=None, clear_next=False,
              content_type="text/html; charset=utf-8"):
        self.send_response(status)
        if redirect:
            self.send_header("Location", redirect)
        if set_cookie:
            self.send_header("Set-Cookie",
                             f"smile_account={set_cookie}; HttpOnly; SameSite=Lax; "
                             f"Path=/; Max-Age={SESSION_DAYS * 86400}")
        if clear_cookie:
            self.send_header("Set-Cookie",
                             "smile_account=; HttpOnly; Path=/; Max-Age=0")
        if set_next:
            self.send_header("Set-Cookie",
                             f"smile_next={urllib.parse.quote(set_next, safe='')}; HttpOnly; SameSite=Lax; Path=/; Max-Age=900")
        if clear_next:
            self.send_header("Set-Cookie",
                             "smile_next=; HttpOnly; Path=/; Max-Age=0")
        origin = self.headers.get("Origin", "")
        if re.fullmatch(r"https?://(127\.0\.0\.1|localhost)(:\d+)?", origin):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Credentials", "true")
            self.send_header("Vary", "Origin")
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        made = body.encode("utf-8") if isinstance(body, str) else body
        self.send_header("Content-Length", str(len(made)))
        self.end_headers()
        self.wfile.write(made)

    def do_OPTIONS(self):
        self.send_response(204)
        origin = self.headers.get("Origin", "")
        if re.fullmatch(r"https?://(127\.0\.0\.1|localhost)(:\d+)?", origin):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Credentials", "true")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def file(self, path, kind, download=None):
        made = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", kind)
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{download}"')
        self.send_header("Content-Length", str(len(made)))
        self.end_headers()
        self.wfile.write(made)

    def download(self, text, name):
        made = text.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Disposition", f'attachment; filename="{name}"')
        self.send_header("Content-Length", str(len(made)))
        self.end_headers()
        self.wfile.write(made)

    def form(self):
        size = int(self.headers.get("Content-Length") or 0)
        given = parse_qs(self.rfile.read(size).decode("utf-8"))
        return {k: v[0].strip() for k, v in given.items()}

    def do_GET(self):
        where = urlparse(self.path)
        who = session_account(self.cookie())
        nxt = self.next_target(where=where)
        if where.path == "/health":
            return self.reply(json.dumps({"ok": True, "service": "smile-accounts", "port": PORT}),
                              content_type="application/json; charset=utf-8")
        if where.path == "/api/me":
            payload = {
                "ok": True,
                "signed_in": who is not None,
                "account": ({"id": who["id"], "email": who["email"], "verified": bool(who["verified_at"])} if who else None),
            }
            return self.reply(json.dumps(payload), content_type="application/json; charset=utf-8")
        if where.path == "/switch-account":
            token = self.cookie()
            if token:
                close_session(token)
            return self.reply(front("Signed out. Sign in with the creator Smile account to continue.", next_url=nxt),
                              clear_cookie=True, set_next=nxt or None)
        if where.path == "/":
            if who is not None:
                return self.reply("", 303, redirect=nxt or "/account", clear_next=bool(nxt))
            return self.reply(front(next_url=nxt), set_next=nxt or None)
        if where.path == "/verify":
            token = parse_qs(where.query).get("t", [""])[0]
            account = take_link(token)
            if account is None:
                return self.reply(front("That link has been used or has "
                                        "expired. Enter your email for a "
                                        "fresh one.", next_url=nxt))
            session = open_session(account["id"])
            note(account["id"], "signed in by link")
            if account["password_hash"]:
                return self.reply("", 303, set_cookie=session, redirect=nxt or "/account", clear_next=bool(nxt))
            return self.reply(make_password_page(account), set_cookie=session)
        if where.path == "/confirmed":
            address = parse_qs(where.query).get("email", [""])[0].lower()
            return self.reply(confirmed_page(address))
        if where.path.startswith("/login/"):
            return self.provider(where)
        if where.path == "/account":
            if who is None:
                return self.reply("", 303, redirect="/")
            return self.reply(account_page(who))
        if where.path == "/library":
            if who is None:
                return self.reply("", 303, redirect="/")
            return self.reply(library_page(who))
        if where.path.startswith("/library/"):
            if who is None:
                return self.reply("", 303, redirect="/")
            key = where.path[len("/library/"):]
            made = item_file(key)
            if made is None or key not in held(who["id"]):
                return self.reply(page("Not in your library",
                                       "<a href=/library>Your library</a>"), 404)
            return self.file(made, "text/markdown; charset=utf-8", f"{key}.md")
        if where.path == "/welcome":
            if who is None:
                return self.reply("", 303, redirect="/?" + urlencode({"next": "/welcome"}))
            setup = parse_qs(where.query).get("for", ["vakratunda"])[0]
            return self.reply(make_password_page(who, setup=setup if setup in SETUPS else "vakratunda"))
        if where.path == "/download/smile-client":
            setup = parse_qs(where.query).get("for", ["vakratunda"])[0]
            setup = setup if setup in SETUPS else "vakratunda"
            return self.download(smile_client_launcher(setup),
                                 f"Smile Client - {SETUPS[setup][0]}.cmd")
        if where.path.startswith("/pack/"):
            wanted = (PACK / urllib.parse.unquote(where.path[len("/pack/"):])).resolve()
            if PACK.resolve() in wanted.parents and wanted.is_file():
                return self.file(wanted, PACK_TYPES.get(wanted.suffix.lower(), "application/octet-stream"))
            return self.reply(page("Not here", "<a href=/>Back</a>"), 404)
        if where.path == "/assets/smile.svg":
            return self.file(THEME / "smile.svg", "image/svg+xml")
        if where.path == "/favicon.ico":
            return self.file(THEME / "favicon.ico", "image/x-icon")
        return self.reply(page("Not here", "<a href=/>Back</a>"), 404)

    def do_POST(self):
        where = urlparse(self.path)
        given = self.form()
        nxt = self.next_target(where=where, given=given)
        if where.path == "/join":
            address = given.get("email", "").lower()
            password = given.get("password", "")
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", address):
                return self.reply(front("That does not read as an email address.", next_url=nxt), set_next=nxt or None)
            if password and len(password) < 8:
                return self.reply(front("A password needs at least 8 characters.", next_url=nxt), set_next=nxt or None)
            account = account_by_email(address)
            if account is None:
                account = new_account(address, password)
                listed = subscribe_to_smile(address)
                if listed == "already" and confirmed_on_the_list(address):
                    with db() as d:
                        d.execute("update accounts set verified_at=coalesce(verified_at, ?) "
                                  "where id=?", (now(), account["id"]))
                    note(account["id"], "verified on the list")
                    account = account_by_id(account["id"])
                    welcome_note = "You are in and already on the Smile mailing list. Download Smile Client in one click below."
                elif listed == "sent":
                    welcome_note = (f"You are in. A confirmation email was also sent to {address} "
                                    f"to confirm your spot on the Smile mailing list.")
                else:
                    welcome_note = "You are in. Download Smile Client in one click and set your account details below."
                if mail_settings() is not None:
                    send_link(address, make_link(account["id"]), first_time=True)
                session = open_session(account["id"])
                note(account["id"], "onboarded in one click")
                return self.reply(make_password_page(account, welcome_note),
                                  set_cookie=session, clear_next=bool(nxt))
            if password:
                if password_matches(account, password):
                    session = open_session(account["id"])
                    note(account["id"], "signed in by password")
                    return self.reply("", 303, set_cookie=session, redirect=nxt or "/account", clear_next=bool(nxt))
                time.sleep(1.5)
                return self.reply(front("That email and password do not go "
                                        "together. Leave the password empty to "
                                        "be sent a sign-in link instead.", next_url=nxt), set_next=nxt or None)
            if not account["password_hash"] and confirmed_on_the_list(address):
                with db() as d:
                    d.execute("update accounts set verified_at=coalesce(verified_at, ?) "
                              "where id=?", (now(), account["id"]))
                note(account["id"], "verified on the list")
                session = open_session(account["id"])
                return self.reply(make_password_page(account_by_id(account["id"]),
                                  "Your email is confirmed on the Smile mailing list. Download Smile Client in one click and set your password below."),
                                  set_cookie=session, clear_next=bool(nxt))
            local_link = make_link(account["id"])
            went = send_link(address, local_link,
                             first_time=not account["password_hash"])
            if went == "outbox":
                return self.reply(front(
                    f"This laptop has no mail settings yet, so the sign-in link "
                    f"for {address} is ready right below and saved in the outbox folder.",
                    next_url=nxt,
                    action_link=local_link,
                    action_label=("Verify email and make password" if not account["password_hash"] else "Open sign-in link")),
                    set_next=nxt or None)
            return self.reply(front(
                f"A sign-in link has been sent to {address}"
                f"{'; it will ask you to make a password' if not account['password_hash'] else ''}.", next_url=nxt), set_next=nxt or None)
        if where.path == "/confirmed":
            address = given.get("email", "").lower()
            account = account_by_email(address)
            if account is None or not confirmed_on_the_list(address):
                return self.reply(confirmed_page(
                    address, "That address is not verified on the Smile list "
                    "yet. Press the link in the email first, then come back."))
            if account["password_hash"]:
                return self.reply(front("That account has a password. Sign in "
                                        "with it above."))
            with db() as d:
                d.execute("update accounts set verified_at=coalesce(verified_at, ?) "
                          "where id=?", (now(), account["id"]))
            note(account["id"], "verified on the list")
            session = open_session(account["id"])
            return self.reply(make_password_page(account_by_id(account["id"])),
                              set_cookie=session)
        if where.path == "/password":
            who = session_account(self.cookie())
            if who is None:
                return self.reply("", 303, redirect="/")
            setup = given.get("setup", "vakratunda")
            password, again = given.get("password", ""), given.get("again", "")
            if not who["password_hash"] and (password or again):
                if len(password) < 8:
                    return self.reply(make_password_page(who, "The password needs at least 8 characters.", setup))
                if password != again:
                    return self.reply(make_password_page(who, "The two passwords do not match.", setup))
                set_password(who["id"], password)
            avatar = given.get("avatar", "smile-01")
            save_profile(who["id"], given.get("display_name", "").strip()[:44],
                         avatar if avatar in AVATARS else "smile-01")
            note(who["id"], "profile saved")
            return self.reply("", 303, redirect=nxt or "/account", clear_next=bool(nxt))
        if where.path == "/join-provider":
            attempt = take_attempt(given.get("hold", ""))
            if attempt is None or not attempt["kind"].startswith("join-"):
                return self.reply(front("That took too long. Try the sign-in again."))
            kind = attempt["kind"][5:]
            account = account_by_id(attempt["account_id"])
            if not password_matches(account, given.get("password", "")):
                time.sleep(1.5)
                return self.reply(front("That password does not open that account."))
            held = json.loads(attempt["verifier"])
            with db() as d:
                d.execute("insert or ignore into providers values (?,?,?,?,?)",
                          (kind, held["subject"], account["id"], held["label"], now()))
            note(account["id"], f"connected {kind}")
            session = open_session(account["id"])
            return self.reply("", 303, set_cookie=session, redirect="/account")
        if where.path == "/logout":
            token = self.cookie()
            if token:
                close_session(token)
            return self.reply("", 303, clear_cookie=True, redirect="/")
        return self.reply(page("Not here", "<a href=/>Back</a>"), 404)


def grant_by_hand(address, key):
    ready()
    account = account_by_email(address.lower())
    if account is None:
        print(f"no account for {address}"); return 1
    if key not in {one["key"] for one in items()}:
        print(f"no item {key}; items are " + ", ".join(one["key"] for one in items())); return 1
    grant(account["id"], key, "by hand")
    print(f"{address} now holds {key}"); return 0


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "grant":
        return grant_by_hand(sys.argv[2], sys.argv[3])
    ready()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Hands)
    print(f"\n   Smile accounts  {SITE}/")
    print(f"   database {DB}")
    print("   mail: " + ("smtp from mail.ini" if mail_settings()
                         else "no mail.ini, links go to this console and outbox\\"))
    print("   close this window to stop\n", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    sys.exit(main())
