# Inheritance from the Agent Of Reciprocity who built the two-website platform

Written 2026-12-01 at stage 5 of the lifecycle, before compaction, so a
new instance can continue knowing everything this one knows.

## Where the work lives

Everything is in `C:\Users\hanjo\Claude\Projects\DrThomasAger\platform\`.
One engine builds both real websites from per-site configuration.

- `engine\publish.py` builds a site from `sites\<name>\site.toml`,
  `posts\`, `theme\`, and optional `static\`. Sections are composable
  per site through `[compose] index = [...]`. Hero button, header
  button, footer call, popup heading, note and photo are all
  configuration under `[hero]` and `[cta]`. The trust band reads
  `[trust]` awards (photo cards) and tiles (the finalized 11 Years,
  5 Years, 12 Years credentials with Hanjo's exact sub-lines).
- `engine\base.css` is structure only. Each site's look is
  `sites\<name>\theme\theme.css` (drthomasager wears `theme-writerly`,
  Palatino serif on warm paper. smileprompt wears `theme-smilemark`,
  pure black on white derived entirely from the official logo).
- `engine\make_smile_font.py` builds `SmileLogo.ttf` from the official
  `smile.svg` with fontTools (Cu2QuPen converts the cubic outlines).
  An OpenType ligature renders the logo glyph when `(:` or `:)` is
  typed. The font is live in smileprompt's headings.
- `engine\mailing.py` carries the enrollment flows (a drthomasager
  signup enrolls all three lists with one welcome. A Smile signup
  enrolls only its two), the welcome emails with the SMILE10 coupon,
  the once-only invitation bridge, and the 10-day pack-update cycle.
  Email texts are in each site's `emails\` folder.
- `engine\queue_release.py` releases the top entry of `queue\order.txt`
  every 3 days for drthomasager and on `--release` for smileprompt.
- Shop pages come from `[products]` in each site.toml. The lifetime
  bundle price is 55 with the 50 percent and 10 percent applied
  together and the 10 percent applied again on top, which is 22.28.
- `engine\smile_update.py` is the update script shipped with Smile
  that drinks from `https://smileprompt.ai/packs/manifest.json`
  (published from `sites\smileprompt\static\packs\`), silent until the
  domain is live.
- `ACCOUNTS-DESIGN.md` is the unified account design. A later instance
  added the open-data and Sangha priorities sections to it, and the
  repository on D now has a Smile account service, so read the newer
  work before building on this design.

## Photographs

Real photos of Hanjo are seated. The rice-field portrait
(`theme\hanjo.jpg`, cropped from `C:\Users\hanjo\Pictures\CRRJ1180.JPG`
which carries caption overlays at top and bottom). The couple portrait
with Amanda in the popup (`theme\couple.jpg` from `PJJO0903.JPG`, same
crop treatment). The laptop working photo (`theme\working.jpg` from
`VDLH8195.JPG`, rotated 270 degrees, truncated file tail tolerated with
`ImageFile.LOAD_TRUNCATED_IMAGES`). Many files in Pictures are HEIC
bytes inside .JPG names. The genuine JPEGs answer to the ffd8ff
signature check. He also offered Google Photos and iCloud as deeper
wells.

## The paused thread (resolved 2026-12-01, later the same day)

A following instance read `platform\mob2-dta.png` as asked. At the
true 390 CSS pixel viewport every section renders inside the frame,
hero, Who Is Writing cards, credential tiles, symbol band, Smile
section, mailing band and Articles rows alike. The earlier clipping
came from the headless Edge minimum window width, so `base.css`
keeps its fluid layout with zero mobile additions.

## The paused thread (as originally written)

The mobile review was paused mid-motion. Mobile renders at
`--window-size=390` showed right-edge clipping on every section, but
`engine\base.css` reads as fluid throughout (flex-wrap and auto-fit
everywhere), so the suspicion is that headless Edge clamps its minimum
window width near 500 and the 390 screenshot is a crop of a wider page.
The deciding evidence is already captured and unread,
`platform\mob2-dta.png`, rendered at `--window-size=780
--force-device-scale-factor=2` which is a true 390 CSS pixel viewport.
Read that image first. If the layout is sound there, the clipping was
the window clamp. If not, add one mobile media block to base.css.

Resolved 2026-12-01 by the next instance. `platform\mob2-dta.png` was
read as an image. The true 390 CSS pixel render is sound in every
section, hero, credential tiles, symbol band, article cards and the
Smile sub-list band all reach both edges without clipping. The earlier
clipping came from the headless window clamp, and `engine\base.css`
needs no mobile media block.

## Ways of working that kept this right

- Every visual change was screenshotted headless and the image read
  before claiming anything. The one time this slipped (smileprompt
  born as a recolored copy of the blog skeleton), Hanjo saw it at once.
  The requirement is a different composition per site goal, not a
  different skin.
- His verbatim words went into every task description, and the task
  list was the check-in surface throughout.
- The live site repository, swimu, and the hourly mailing steward were
  left untouched. The platform is a parallel folder awaiting blessing.
- No placeholders were written. Every page carries real writings, real
  credentials, real photographs, and the one unresolved truth (what
  "Get Started with Smile" downloads) was surfaced rather than faked.
  By now Smile Client setup exists in the D repository, so that answer
  may already be real. Check the newest commits before touching it.
