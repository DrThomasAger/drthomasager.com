"""The Smile update script — the update system's software side.

In the owner's words: "an update script runs whenever the person runs
whatever they run to use Smile, so the tool and packs refresh
automatically through ordinary use. If need be, the agent or whatever
the person is using can simply be told to run the update manually.
The person's own assistant maintains their installation, with no
separate updater required."

This script ships inside Smile's install folder and is called at the
start of ordinary use (or by the person's assistant on request). It
asks the published site for the current content manifest and fetches
anything newer than what is installed. Update news itself travels as
blog posts, so this script stays silent unless something changed.

Usage:
    python smile_update.py            update if anything is newer
    python smile_update.py --check    report only, change nothing
"""
import json, sys, urllib.request
from pathlib import Path

MANIFEST_URL = "https://smileprompt.ai/packs/manifest.json"
HOME = Path(__file__).parent
INSTALLED = HOME / "installed.json"

def fetch(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read()

def main():
    check_only = "--check" in sys.argv
    try:
        manifest = json.loads(fetch(MANIFEST_URL))
    except Exception as e:
        print(f"The update spring is not reachable right now ({e}). "
              f"Smile continues exactly as installed.")
        return
    have = json.loads(INSTALLED.read_text()) if INSTALLED.exists() else {}
    fresh = {name: item for name, item in manifest.get("items", {}).items()
             if have.get(name, {}).get("version") != item["version"]}
    if not fresh:
        print("Everything is current. (:")
        return
    if check_only:
        print("Updates waiting: " + ", ".join(fresh))
        return
    for name, item in fresh.items():
        dest = HOME / item["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(fetch(item["url"]))
        have[name] = {"version": item["version"]}
        print(f"updated {name} -> {item['version']}")
    INSTALLED.write_text(json.dumps(have, indent=1))
    print("Smile is current. (:")

if __name__ == "__main__":
    main()
