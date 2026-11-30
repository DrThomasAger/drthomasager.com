# platform, the reusable engine beneath the websites

A complete remake from scratch, in its own contained folder. Nothing
outside this folder is touched. The live site, swimu, and the running
Mailing Steward all continue exactly as they were.

## The idea this folder holds

One engine, any number of site folders. The engine owns all behavior
and structure. A site folder owns only its identity and content. A new
website for any project, any person, any mailing-list/blog/passive
income wish, is a new folder under `sites/`, never new code.

## The intended modules (built one at a time, each confirmed first)

1. **Publisher** (this build), markdown posts in, finished website
   out. Structure css lives in the engine; every appearance decision
   lives in the site folder's theme.
2. **Mailing**, the generalized steward: lists, enrollment rules,
   welcome emails, invitations, sales cadence, all per-site config.
3. **Queue**, ordered waiting posts released on the site's rhythm
   (every 3 days for DrThomasAger, development schedule for Smile).
4. **Shop**, products, purchasing truths, coupon handling.
5. **Accounts**, the one identity across sites; needs a running
   service; its own design conversation before building.

## The proof of the architecture

The same engine builds two different websites from two different site
folders with zero engine changes between them:

- `sites/drthomasager/`, the DrThomasAger site, its existing design
  carried over whole (Ink theme, Vajradhatu weave, Buddha eyes and
  Hsin Hsin Ming footer), its six posts as content.
- `sites/smileprompt/`, the smileprompt.ai site, built by the same
  engine. (A first proof of reuse, `sites/brookside/`, was deleted once
  smileprompt existed.)

## Use

    python engine/publish.py drthomasager
    python engine/publish.py smileprompt

Output renders into `sites/<name>/out/`.

## Assumptions made in this build

- Python 3.11+ (tomllib) and the `markdown` package.
- Site config is one `site.toml` per site; categories, projects,
  palette, footer, and section texts all live there.
- The engine's `base.css` is structure only; a site's `theme/` css is
  appearance only. A site without some config section (projects,
  feature band, Hsin Hsin Ming) simply renders without it.
- This is exploratory until blessed. Deleting this folder loses no
  knowledge that this README does not name.
