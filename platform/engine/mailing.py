"""Mailing module — the platform's generalized mailing steward.

Reads each site's [mailing] configuration and emails folder, and
tends: enrollment rules, welcome emails, the invitation bridge, and
the 10-day Prompt Pack Update cycle. Built on Buttondown, degrading
gracefully on the free plan exactly as the original steward does
(tags answer 403/422 until the Basic plan; then everything wakes).

Design, in the site owner's own words:
- "The mailing list sign up on drthomasager will also sign you up to
  the smile mailing list, but you will not receive a separate mail
  for smile. You will just be welcomed to drthomasager."
- "The Smile mailing list does not sign anyone up to the DrThomasAger
  mailing list. Instead, Smile list members are invited to join it."
- "There is a Smile welcome email once they get started using Smile,
  if they choose to provide an email."
- "Both welcome emails contain a 10% off coupon for the packs."
- "There will be a prompt pack update every 10 days which includes
  the sale information and the coupon."

Usage:
    python mailing.py <site-name> --status
    python mailing.py <site-name> --wake      (one tending pass)

This module does not run on a schedule by itself. The live hourly
steward at ..\\..\\mailing\\steward\\ continues untouched; when this
platform is blessed live, the scheduled task points here instead.
"""
import json, sys, tomllib, urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).parent.parent
KEY_FILE = ROOT.parent / "mailing" / "steward" / "key.txt"
API = "https://api.buttondown.com/v1"

TAGS = {"drthomasager": "drthomasager", "smile": "smile",
        "packs": "prompt-pack-updates"}

def load_site(name):
    d = ROOT / "sites" / name
    return d, tomllib.loads((d / "site.toml").read_text(encoding="utf-8"))

def key():
    return KEY_FILE.read_text(encoding="utf-8").strip()

def call(path, payload=None, method=None):
    req = urllib.request.Request(
        f"{API}/{path}",
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Authorization": f"Token {key()}",
                 "Content-Type": "application/json"},
        method=method or ("POST" if payload is not None else "GET"))
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")

def enroll(site_cfg, email, source):
    """Enrollment rules. A DrThomasAger signup carries all three tags
    (DrThomasAger, Smile, Prompt Pack Updates) and receives only the
    DrThomasAger welcome. A Smile-side signup carries the smile and
    packs tags only; the invitation into DrThomasAger comes later by
    email, never by enrollment."""
    if source == "drthomasager":
        tags = [TAGS["drthomasager"], TAGS["smile"], TAGS["packs"]]
    else:
        tags = [TAGS["smile"], TAGS["packs"]]
    status, body = call("subscribers", {"email_address": email, "tags": tags})
    if status in (403, 422):  # free plan: no tags; subscribe plain
        status, body = call("subscribers", {"email_address": email})
    return status, body

def load_email(site_dir, name):
    f = site_dir / "emails" / f"{name}.md"
    return f.read_text(encoding="utf-8") if f.exists() else None

def state_file(site_dir):
    return site_dir / "mailing_state.json"

def load_state(site_dir):
    f = state_file(site_dir)
    return json.loads(f.read_text()) if f.exists() else {}

def save_state(site_dir, st):
    state_file(site_dir).write_text(json.dumps(st, indent=1))

def pack_update_due(site_dir, cfg):
    """The 10-day Prompt Pack Update cycle. Sends the sale email with
    the coupon to the packs tag when 10 days have passed."""
    every = cfg.get("mailing", {}).get("pack_update_days", 10)
    st = load_state(site_dir)
    last = st.get("last_pack_update")
    today = date.today()
    if last and date.fromisoformat(last) + timedelta(days=every) > today:
        return False
    return True

def send_pack_update(site_dir, cfg, dry=False):
    body = load_email(site_dir, "pack-update")
    if body is None:
        return "no pack-update email text present"
    if not pack_update_due(site_dir, cfg):
        return "not yet due"
    if dry:
        return "due; dry run, nothing sent"
    payload = {"subject": "Prompt Pack Update",
               "body": body,
               "included_tags": [TAGS["packs"]]}
    status, resp = call("emails", payload)
    if status in (403, 422):
        payload.pop("included_tags")
        status, resp = call("emails", payload)
    if 200 <= status < 300:
        st = load_state(site_dir)
        st["last_pack_update"] = date.today().isoformat()
        save_state(site_dir, st)
        return f"sent ({status})"
    return f"HTTP {status}: {resp}"

def status(site_dir, cfg):
    s, body = call("subscribers")
    n = body.get("count", "?") if isinstance(body, dict) else "?"
    due = pack_update_due(site_dir, cfg)
    return (f"subscribers: {n}; pack update due: {due}; "
            f"emails present: "
            + ", ".join(p.stem for p in (site_dir / 'emails').glob('*.md')))

def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "drthomasager"
    site_dir, cfg = load_site(name)
    if "--wake" in sys.argv:
        print(send_pack_update(site_dir, cfg))
    else:
        print(status(site_dir, cfg))

if __name__ == "__main__":
    main()
