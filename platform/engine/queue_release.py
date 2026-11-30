"""Queue module — posts wait in order, and publish on the rhythm.

In the site owner's words: "Blog posts are published every 3 days,
and I manage the queue so that the most timely blogs (like most
recent, relevant etc) are published first. Smile blogs are according
to update and development schedule."

Each site has a queue/ folder of waiting .md posts and an order.txt
naming them top-to-bottom, first line publishes next. Reordering is
editing order.txt. A site whose site.toml sets every_days = 0 under
[publishing] releases only
when run with --release (the development-schedule rhythm).

Usage:
    python queue_release.py <site-name>            check, release if due
    python queue_release.py <site-name> --release  release now
    python queue_release.py <site-name> --status   show the queue
"""
import json, shutil, sys, tomllib
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).parent.parent

def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "drthomasager"
    site = ROOT / "sites" / name
    cfg = tomllib.loads((site / "site.toml").read_text(encoding="utf-8"))
    every = cfg.get("publishing", {}).get("every_days", 3)
    queue = site / "queue"
    queue.mkdir(exist_ok=True)
    order_file = queue / "order.txt"
    order = ([l.strip() for l in order_file.read_text().splitlines()
              if l.strip() and not l.startswith("#")]
             if order_file.exists() else [])
    order = [n for n in order if (queue / n).exists()]
    state_f = site / "queue_state.json"
    st = json.loads(state_f.read_text()) if state_f.exists() else {}

    if "--status" in sys.argv:
        print(f"{name}: every {every} days; last release "
              f"{st.get('last_release', 'never')}; queued: "
              + (", ".join(order) if order else "empty"))
        return

    if not order:
        print("queue empty; nothing to release")
        return

    due = "--release" in sys.argv
    if not due and every > 0:
        last = st.get("last_release")
        due = (not last or
               date.fromisoformat(last) + timedelta(days=every)
               <= date.today())
    if not due:
        print("not yet due")
        return

    nxt = order[0]
    shutil.move(str(queue / nxt), str(site / "posts" / nxt))
    order_file.write_text("\n".join(order[1:]) + "\n")
    st["last_release"] = date.today().isoformat()
    state_f.write_text(json.dumps(st, indent=1))
    import subprocess
    subprocess.run([sys.executable,
                    str(Path(__file__).parent / "publish.py"), name],
                   check=True)
    print(f"released {nxt} and rebuilt {name}")

if __name__ == "__main__":
    main()
