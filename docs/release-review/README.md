# Release and manual review

Everything one cloud session made for this project, between 25 October and
24 December 2026, in one place to check by hand before release. Each line
says where the work is, which site it belongs to, how to see it, and how it
was checked.

**The approved template is the Dr Thomas Ager Ghost theme**,
`D:\Claude\Projects\Ghost Trial\site\content\themes\blog-template`. Work
marked *older site* below was built on `build.py` and GitHub Pages, which
Hanjo named the older site on 26 November. It is kept as it is, and nothing
of it was deleted.

## Ask about any of it

In Smile Client, press **Companions**, then **Dr Thomas Ager**. The
📜 Keeper Of The Dr Thomas Ager Library answers any question about this
project from its files read whole, and the 🖋️ Scribe Of The Dr Thomas Ager
Pages changes its pages, one Apply press per change. The tutorial is
`DrThomasAger/smile-client` → `docs/companions/README.md`, with a 37 second
video.

## The features

| # | Feature | Where | Site | How to see it | Checked |
|---|---|---|---|---|---|
| 1 | Cybernetic Buddhism for AI Ethics, the Smile Portal, six sections with six live instruments | `site/cybernetic-buddhism-smile-portal/index.html` | older site | **Watch** [cybernetic-buddhism-portal-walk.mp4](cybernetic-buddhism-portal-walk.mp4), 33 s | headful walk 24 Dec, 3 of 3 true, `portal-walk-checks.json` |
| 2 | Solid gold animated letterhead, large letters, no background | `assets/blog/letterhead-gold.css`, `letterhead-gold.js` | older site | the title of the portal page, picture below | read at 1440 and 390 wide, both themes, 25 Oct |
| 3 | The portal and its article placed in the ontology, and `check.clj` taking a `:url` | `ontology/placements.edn`, `ontology/check.clj`, `site/explore.html` | both | Explore page | `bb check.clj` 25 Oct |
| 4 | The leather notebook, every word and every drawing | `requirements/notebook-2026-10-26.md`, four SVG drawings in `requirements/notebook-2026-10-26/` | records | open the markdown, drawings inline | read against enlarged crops |
| 5 | The template, one `site.toml` per site, and The New Body as the first copy | `site.toml`, `template/`, `sites/the-new-body/`, `TEMPLATE.md` | older site | `python build.py sites/the-new-body` | byte for byte rebuild of the main site, 26 Nov |
| 6 | Making with no code, buttons in Actions, double-click files, the article style with its widgets, signup and sign-in kinds | `HOW-TO.md`, `.github/workflows/`, `*.bat`, `assets/blog/widgets.*` | older site | `HOW-TO.md` with pictures | workflows run 26 Nov |
| 7 | Site Maker in Smile Client | `DrThomasAger/smile-client` → `apps/site-maker*` | older engine | Smile Client → Site Maker | 28 node checks and a headful walk, 26 Nov |
| 8 | Every guide names the Ghost theme as the approved template | top of `README.md`, `HOW-TO.md`, `TEMPLATE.md`, `template/README.md`, `sites/the-new-body/README.md` | records | open any of them | 24 Dec |
| 9 | Companions, a Helper and an Editor for each project, each on its own path | `DrThomasAger/smile-client` → `apps/companions*`, `roles/companions/` | Smile Client | **Watch** `docs/companions/companions-tutorial.mp4` there | 30 node checks and 7 headful checks, 24 Dec |

![The gold letterhead on the portal](portal-1-the-gold-letterhead.jpg)
![The animist horizon parser](portal-2-the-animist-horizon-parser.jpg)
![The steering simulator](portal-3-the-steering-simulator.jpg)

## The New Body, from a second cloud session

Ananda's blog The New Body has its categories, its three first posts, its
own look, a tutorial and its two companions written and ready for its Ghost
site, made between 26 November and 30 December 2026. **Watch**
[the-new-body-review-walk.mp4](the-new-body-review-walk.mp4), 42 s, or open
the page it walks, `sites/the-new-body/ghost/categories and first posts for review.html`.

| # | Feature | Where | Site | How to see it | Checked |
|---|---|---|---|---|---|
| 10 | The New Body's categories, two groups, five categories and twelve subcategories, with the three names Hanjo asked for kept as he wrote them | `sites/the-new-body/site.toml` | Ghost tags | the review page, where each name composed in the session has the mark Starting Place | headful walk 30 Dec, 8 of 8 true, `new-body-walk-checks.json` |
| 11 | Three first posts as the text `Ghost Trial\publish.clj` reads, each a draft with its category, subcategory and group as tags | `sites/the-new-body/ghost/what-is-eds.md`, `what-is-mcas.md`, `the-spiritual-body-and-the-physical-body.md`, written by `to_ghost_text.clj` | Ghost | open any of the three | `bb to_ghost_text_test.clj`, 18 tests and 45 checks true, posts with Windows line ends among them, 30 Dec |
| 12 | The New Body's own look on the Blog Template, blossom white paper, plum ink, rose and sage, Fraunces at its softest and a flower between sections, day only | `sites/the-new-body/ghost/the-new-body-aesthetic.css`, a block for the Ghost theme's `assets\css\aesthetics.css` | Ghost theme | the pictures below | every tone measured at 4.5 to 1 or more on the paper and on its own wash, in `review_page_test.clj` |
| 13 | One page for reading the categories and the first posts, styled by the Blog Template with that look, each title first and the smallest text last | `sites/the-new-body/ghost/categories and first posts for review.html`, written by `review_page.clj` | records | the walk video and the pictures below | `bb review_page_test.clj`, 20 tests and 79 checks true, read at 390 and 1280 wide, 30 Dec |
| 14 | A tutorial from Ananda's words to the blog, with a double-click file that writes the Ghost texts and opens the review page | `sites/the-new-body/README.md`, section From your words to the blog, and `sites/the-new-body/ghost/Write the Ghost texts.bat` | records | read the section, with its pictures and the walk video | `bb tutorial_steps_test.clj` follows each step in a copy of the blog, 7 tests and 37 checks true, 30 Dec. The double-click file has its first press on the PC |
| 15 | A Helper and an Editor for The New Body in Smile Client's Companions, the 🧵 Weaver Of The New Body and the 🪶 Feather Of The New Body | `lib/companions.js` and `roles/companions` of [smile-client](https://github.com/DrThomasAger/smile-client), in master since pull request 19 merged on 25 Dec | Smile Client | [their walk, 34 s](https://github.com/DrThomasAger/smile-client/blob/master/docs/companions/the-new-body-companions.mp4) and `docs/companions/README.md` there | `node test/companions.test.cjs`, 48 hypotheses true on master, 30 Dec, and the headful walk of 24 Dec, 8 of 8 true |
| 16 | The walk measures the right edge of every element, since `assets/blog/blog.css` clips what passes the window and a page that clips reports the window's width as its own | `docs/release-review/walks/new-body-review-walk.mjs` | records | the check "every element ends inside the phone window" in `new-body-walk-checks.json` | read false on the page as it was, where the last link ended at 626 in a window of 390, and true after `.kept a{overflow-wrap:anywhere}`, 30 Dec |

<img src="new-body-1-the-categories.jpg" alt="The categories of The New Body at phone width" width="300"> <img src="new-body-2-the-first-posts.jpg" alt="A first post of The New Body at phone width" width="300">

![A first post of The New Body on a wide screen](new-body-3-a-first-post-on-a-wide-screen.jpg)

## What waits on the PC

- **The New Body on Ghost**, with The Ultimate Supplement Stack as its freebie,
  from `D:\Claude\Projects\Ghost Sites`. Its three first posts are ready as
  Ghost texts in `sites/the-new-body/ghost`, and its look is ready as one
  block for the theme's `assets\css\aesthetics.css`. A first Smile message
  with their location went to the same PC session on 24 December and read
  delivered. A second, with the steps for the look, the theme setting and
  the three drafts, read stored on 30 December, since that session was not
  connected at that hour and had used 0 tokens since its first start on
  19 December, so it reads both once Claude on the PC opens it. Both are
  kept beside the Ghost texts, as
  `message to the session building the Ghost site.smile` and
  `second message to the session building the Ghost site.smile`.
- **The Site Maker on Ghost**, so one description gives a new Ghost site.

Both went to the PC session *ganesha-warm-sphinx* on 24 December, in one
Smile message. That session reads disconnected until Remote Control on the
PC connects it again. `INHERITANCE.md`, entry "2026-12-24, The Approved
Template Is Ghost", has the detail.

## Walking it again

`docs/release-review/walks/portal-walk.mjs <built site folder> <out folder>`
serves the built site on port 8877, walks the portal in a shown browser
window with a caption for each part, and writes the video, the pictures and
the checks. Under Linux it runs inside `xvfb-run`.

`docs/release-review/walks/new-body-review-walk.mjs <sites/the-new-body/ghost> <out folder>`
serves the review page on port 8844 and walks it the same way at phone
width, 390 by 844, and
`ffmpeg -i new-body-review-walk.webm -vf "scale=780:1688:flags=lanczos" -c:v libx264 -pix_fmt yuv420p -movflags +faststart the-new-body-review-walk.mp4`
makes the video kept here. Each caption is written before its scroll
begins, so the words and the page agree in every frame. The walk also
measures the right edge of every element against the width of the window,
since `assets/blog/blog.css` gives `html` the declaration `overflow-x:clip`
and a page that clips reports the window's width as its own.
