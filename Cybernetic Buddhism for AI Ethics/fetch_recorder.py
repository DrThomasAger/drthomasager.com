"""Fetches every recording's Google Recorder transcript from recorder.google.com,
using the signed-in profile of the Pixel Recorder lab, and writes each one whole.

Run with the Playwright Python that watch_recorder.py uses. It reads the list
the page receives, then opens each recording's page and keeps every answer the
page receives from pixelrecorder-pa, plus the page's visible text, so the
transcript is kept whichever call carries it.
"""
import json, sys, re
from pathlib import Path
from playwright.sync_api import sync_playwright

PROFILE = Path(r"C:\Users\hanjo\Claude\Projects\Transcribe Voice Memos\pixel-recorder-lab\profile")
OUT = Path(__file__).resolve().parent / "recorder"; OUT.mkdir(exist_ok=True)
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 10**6

with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(
        str(PROFILE), headless=True, channel="chrome",
        args=["--disable-blink-features=AutomationControlled"],
        viewport={"width": 1280, "height": 900})
    pg = ctx.pages[0] if ctx.pages else ctx.new_page()
    seen = []
    def on_resp(r):
        if "pixelrecorder-pa" in r.url:
            try: seen.append({"url": r.url, "status": r.status, "body": r.text()})
            except Exception as e: seen.append({"url": r.url, "status": -1, "body": str(e)})
    pg.on("response", on_resp)

    pg.goto("https://recorder.google.com/", wait_until="networkidle", timeout=90000)
    lists = [s for s in seen if s["url"].endswith("GetRecordingList")]
    print("signed in at", pg.url, "| list answers", len(lists), flush=True)
    print("service calls seen", [(s["url"].rsplit("/", 1)[-1], s["status"], len(s["body"])) for s in seen], flush=True)
    print("page text", pg.inner_text("body")[:600].replace("\n", " | "), flush=True)
    rows = json.loads(lists[-1]["body"])[0] if lists else []
    (OUT / "list.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    print("recordings", len(rows), flush=True)

    for row in rows[:LIMIT]:
        rid, title = row[0], row[1]
        name = re.sub(r'[\\/:*?"<>|]', "_", title)
        dest = OUT / (name + ".json")
        if dest.exists():
            print("kept", title, flush=True); continue
        seen.clear()
        pg.goto("https://recorder.google.com/" + rid, wait_until="networkidle", timeout=90000)
        text = pg.inner_text("body")
        dest.write_text(json.dumps({"id": rid, "title": title, "answers": seen, "page_text": text},
                                   indent=1, ensure_ascii=False), encoding="utf-8")
        print("fetched", title, "| answers", [a["url"].rsplit("/", 1)[-1] for a in seen], flush=True)
    ctx.close()
