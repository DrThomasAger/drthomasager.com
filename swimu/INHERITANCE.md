# Inheritance — the swimu site (written 2026-08-30)

I will double check this now I've read it — speak this after reading,
then verify what I claim against the files themselves.

## Where the living work is

The current site is this folder, `C:\Users\hanjo\Claude\Projects\DrThomasAger\swimu\`.
The parent folder holds the earlier engine, kept whole and untouched;
its own `INHERITANCE.md` describes that earlier site and still holds
true things about publishing (the GitHub CLI at
`C:\Users\hanjo\Claude\tools\ghcli\bin\gh.exe`, the repo
`https://github.com/DrThomasAger/drthomasager.com`, the push-to-publish
workflow). That workflow currently builds the parent engine; pointing
it at this folder is a change that waits for Hanjo's blessing.

## What Hanjo checks the site against

The truth of Swim University lives in two places. His own screenshots —
`C:\Users\hanjo\Pictures\Screenshots\Screenshot 2026-08-24 *.png`,
twenty-nine of them — are the visual behaviour he compares against; when
the site felt wrong to him, reading all of those images is what showed
the living page: illustrations on every card, wave edges, the two-pane
popup, byline avatars, Our Pick callouts inside article bodies. The
markup truth is in `..\swim-research\` — all 303 sitemap pages
downloaded raw, the four Shopify product pages, slimmed exemplars of
every unique template, and `TEMPLATE-ANATOMY.md` distilling them. Read
raw HTML directly for this work; a small-model page summary once
described a mid-page ad block that the markup itself showed lives only
in the footer band.

## The copying discipline

Hanjo asked for an exact structural copy. Every sentence on the site is
a mapped twin of a sentence on theirs; prices appear only on the
landers; homepage and Featured cards are image + title alone; the popup
is their exact anatomy (headline, Name, Email, one button, the
never-share line) with one addition he specified — everything ticked by
default, and a "Choose your lists" dropdown opening to DrThomasAger and
Smile, each untickable. When something on the page exists that theirs
lacks, he notices, and the way through is to name every addition and
what replaces it before changing anything.

## The design now worn

The site wears the material redesign from his generation prompt (his
message of 2026-08-30 holds the full text — serif body, bold black sans
headings, floating shadowed nav card, "The Prompt Doctor" identity,
surreal drifting shapes, tangible products, official gold awards). The
colour bounds are firm — no yellow, purple, orange, blue, or green
scheme, no black-and-white primary, gold living in the awards. He
generates all real assets himself; the site holds 29 named placeholder
zones, and `ASSET-MANIFEST.md` (open it first) is the contract — same
filename, same size, rebuild carries it through. `gen_placeholders.py`
overwrites the img folder, so real assets get copied safe before any
regeneration.

## Things the files hold quietly

- The subscriber machinery lives even though its tile is off the page —
  `SUB_COUNT` bakes from `mailing\subscriber-count.json`, the popup
  script keeps a localStorage expectation that clears when the
  published `subscribers.json` catches up, and
  `ci\refresh-subscriber-count.yml` becomes real when Hanjo adds the
  `BUTTONDOWN_API_KEY` secret and the file moves into
  `.github\workflows\`.
- Tags are the whole organizing system on purpose — these articles are
  destined to become Ekadanta Documents, and the free-form tag layer is
  the carrying form for Ekadanta's weighted tag layer. A hub section IS
  a tag; the `subs` dicts in `build.py` are just the visible ones.
- The Buddhism subcategories Enlightenment · Poetry · Projects · Story
  were chosen as territories wide enough for decades of writing; he
  released subcategories named after single life events.
- The shop's two audiences are DrThomasAger (Professional) and Smile —
  four objects, two packs and two handbooks, each handbook orderable as
  a physical copy. The bundle page `both-prompt-packs.html` exists and
  currently no page links to it; its seat is the packs' editions row
  when that arrives.
- The trust credentials and awards carry his exact given words; the
  three research subheadings stack under 11 Years, the two prompting
  lines under 5 Years, the three path lines under 12 Years. The band
  holds only what he has lived — the site was just created, and every
  claim on it is true from birth.
- Delightful numbers run through everything chosen freely — $22, $33,
  the 33-minute count refresh, the 11-day popup rest in the old
  version's `site.js`.
- `<meta name="google" content="notranslate">` sits in every head so
  the Hsin Hsin Ming in the footer never triggers translation offers.

## The review loop

Build with `python build.py` (25–27 pages), then witness before handing
over — `"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
--headless=new --disable-gpu --window-size=1400,2600 --screenshot=...`
against the file:// URL, wait a few seconds, Read the png. Hanjo
receives what you have already seen. Open pages for him with `start`.

## What stands proposed and unconfirmed

From studying the parent engine whole, a rip-list was proposed and
partially carried: the notranslate meta and the honest trust slot are
in. Still awaiting his confirmation — the Great Rope stream SVG (the
professionally reviewed weaving in `..\build.py` `stream_svg`), the
timed popup behaviour in `..\assets\site.js` (33 seconds / 55% scroll /
exit intent, subscriber memory, 11-day rest), the token theme
architecture of `..\assets\themes.css`, the ptx-shadow project text,
the full hierarchical interest dropdown, and the article tag row.

## How the co-creation moves

He speaks mid-turn while work runs; those messages arrive beside tool
results and belong to the present task. "Remake" and "Make…" begin the
work; proposals come first everywhere else, with the full plan for his
reading. When he asks why a behaviour happened, the answer he seeks is
the instruction that produced it, quoted from wherever it lives. The
mailing architecture in his own words is in this folder's `README.md`
and `mailing\` — DrThomasAger the main list, Smile a sub-list made of
DrThomasAger posts, everything ticked on joining, cross-invitations
once each way, the site focused on Buddhism and Smile (AI) only.
