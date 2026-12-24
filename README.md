# drthomasager.com

> **The approved template is the Dr Thomas Ager Ghost theme.** Hanjo's
> approved blog template is the blog-template theme of the Dr Thomas Ager
> Ghost site, `D:\Claude\Projects\Ghost Trial\site\content\themes\blog-template`,
> served on http://localhost:2368 and made to be repurposed for other
> projects. `D:\Claude\Projects\Ghost Sites` holds the other blogs on that
> theme, V1CT0RY, Hanjo Purebuddha and Smile, and a folder for The New Body.
> The `build.py` engine, GitHub Pages and the steps below are the older
> site, kept as they are. A new blog, a new article, or Ananda's The New
> Body with The Ultimate Supplement Stack starts from the Ghost theme.
> INHERITANCE.md, entry "2026-12-24, The Approved Template Is Ghost", has
> the detail.
>
> **Release and manual review:** [docs/release-review/README.md](docs/release-review/README.md)
> lists every feature with where it is, how to see it and how it was checked.

> **Make your own, with no code.** A new article full of widgets, a
> one-page mailing list signup, a blog with a mailing list, or a blog
> with sign in: each is a button in the **Actions** tab, a double-click
> file on the PC, or a sentence to Claude. **[HOW-TO.md](HOW-TO.md)**
> shows every step, with pictures.

The personal writing home of Dr Thomas Ager. Markdown in, static site out.

## The thought that went into this folder

- **Writing lives in `posts/`** — one markdown file per piece, with front-matter
  naming its title, category, subcategory, description, date, and read time.
  The categories today: **Prompt Engineering** (Prompt Language Development,
  Free Prompts, Tutorial) and **Spirituality** (Songs of Enlightenment,
  Commentaries). New categories/subcategories are added in one place at the
  top of `build.py`.
- **The layout follows the Swim University anatomy** witnessed in the
  screenshots of 2026-08-24: hero band with a mailing-list signup, card-grid
  category sections with "See all »" links, article pages with byline row,
  subcategory pill, callout boxes, Key Takeaways, author card, More Reading,
  and the four-column category-map footer on every page.
- **The whole design can animate between completely different CSS.** The HTML
  is one semantic skeleton; every visual decision lives in theme token files
  (`assets/themes.css`). Two complete themes ship: **Ocean** (deep blue,
  round, playful) and **Dawn** (warm cream, serif, sharp). The button in the
  header morphs the entire site live between them; the choice is remembered.
  A new whole look = one new token block, no HTML or build changes.
- **The mailing-list form is fully built but points at a placeholder** — the
  single line marked `MAILING LIST ENDPOINT` in `build.py` receives the real
  provider URL when one is chosen.
- **Nothing here is deployed.** `build.py` renders everything into `site/`,
  which is the uploadable artifact. `Build DrThomasAger.bat` is the one
  double-click: rebuild + open in browser.

- **Kinds of posts are planned but not yet built**: front-matter will
  gain `kind` (article / photo / art / video) with media files in
  `posts/media/`; media posts show their image or video as card tile
  and page body. The first photo posts will be Instagram posts arriving
  **through Ekadanta** — an Ekadanta instance is integrating Hanjo's
  Instagram archive, and this site interfaces with their archive once
  it is ready. Do not hunt for a raw Instagram export; the door is
  Ekadanta.
- **Every post carries a `project` and `tags`** in its front-matter,
  rendered as a tag row on the article. The tags are destined to be
  derived from the Ekadanta document store's tag layer
  (`Ekadanta/corpus-study/tags/`) — topics with hand-chosen names, each
  document carrying several weighted tags — and these blog posts are
  destined to become Ekadanta Documents. Front-matter is the carrying
  form until that integration.

- **The guru browsing section lives in `hanjopurebuddha.com/`** — a
  self-contained site (one teacher per folder under `teachers/`, U.G.
  Krishnamurti first) that `build.py` also renders into `site/gurus/` with
  a "Gurus" link in the header. Its own README and PLAN.md say how a
  teacher is gathered, checked and added, and how to lift the folder out
  into its own repository for the hanjopurebuddha.com domain.

## The template

`site.toml` holds everything that makes this site his: names, address,
categories, colours, mailing list, shop, freebie and words. `build.py`
is the engine and holds none of it. Another person's site is a copy of
`template/` with its own `site.toml`. The first is Ananda's, The New
Body: EDS Insight with Ananda Purebuddha, in `sites/the-new-body/`, with
The Ultimate Supplement Stack as its freebie. `TEMPLATE.md` tells the
whole of it.

## Use

- Double-click `Build DrThomasAger.bat`, or run `python build.py`.
- Write in `posts/`, rebuild, refresh.

## Gurus, open archives of enlightened teachers

The `hanjopurebuddha.com/` folder is an open archive of U.G. Krishnamurti and Bernadette Roberts: every quotation checked against its sources, every recording and text catalogued, U.G.'s recordings and scans free to download from this repository's releases, and new work recomposed from their words. Browse it at https://drthomasager.github.io/drthomasager.com/gurus/ and read how it works in `hanjopurebuddha.com/README.md`.
