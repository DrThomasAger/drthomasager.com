# swimu — the Swim-University-shaped DrThomasAger site

A fully contained rebuild of drthomasager.com as a structural copy of
swimuniversity.com, in its own folder. Nothing outside this folder is
touched; the old site, engine, and posts remain as they were. Delete
this folder freely if the direction is released.

## The assumptions and decisions this folder holds

- **Structure is Swim University's**, read directly from their raw HTML
  (research in `../swim-research/`, anatomy in
  `../swim-research/TEMPLATE-ANATOMY.md`): header nav, freebie hero,
  shop 2×2, ad bands in the App slots, hubs with "See all the guides »"
  sections, subcategory grids, article anatomy with byline / Key
  Takeaways / author card / Featured Products / More Reading, freebie
  landers, paid landers, a bundle page, About, and the four-column
  footer opened by an ad band.
- **The App slot is Smile** — nav item and both ad bands link to
  https://smileprompt.ai.
- **Categories**: Prompt Engineering (Prompt Language Development,
  Free Prompts, Tutorial, Smile) and Buddhism (Enlightenment, Poetry,
  Projects, Story).
- **Shop subjects are the two audiences, not the two categories**:
  DrThomasAger and Smile. Freebie in each handbook slot, paid prompt
  pack in each video-course slot, plus a Both Prompt Packs bundle.
  Prices are delightful placeholders ($22, $33) until real ones are set.
- **No borrowed trust**: the site was just created, so no trust
  metrics band, no review strips, no testimonials, no since-2006
  claims anywhere.
- **The freebie IS the mailing list door**, as on Swim: every freebie
  button opens the signup popup, which posts to the real Buttondown
  endpoint. Subscribing ticks everything by default; untick to narrow.
- **Style**: black, white, and the Buddha colours from the old site's
  Vajradhatu palette — white center, gold #f5c542, sapphire #6f9ce4,
  ruby #ff7f8d, jade #62d194 — with the Buddha eyes and the Hsin Hsin
  Ming standing in the footer corner as before.
- Posts live in `posts/` (copies of the six articles, re-seated into
  the new Buddhism subcategories). `python build.py` renders into
  `site/`.
- **Tags are the whole organizing system**: every article carries any
  number of tags (front-matter `tags:`, with its `subcategory` folded
  in as a tag). A page section IS a chosen tag — the tag's name is
  the section title and its members are whatever carries the tag.
  Swap the tags listed under each category's `subs` in `build.py` and
  the hubs, tag pages, and footer all follow. This is deliberate:
  these articles are destined to become **Ekadanta Documents**, and
  the free-form tag layer here is the carrying form for Ekadanta's
  tag layer (hand-named topics, several weighted tags per document),
  so all Ekadanta tagging crosses over to this site when that
  integration arrives.
- **The mailing architecture** (from Hanjo's notes, Mahodara
  excluded): DrThomasAger is the main list; Smile is a sub-list
  inside it, made of DrThomasAger posts. Joining on either side
  subscribes you to everything, untick to narrow. The only non-blog
  emails: the intro/onboarding email and the cross-invitation emails
  (DrThomasAger-only subscribers invited into Smile at some point,
  and Smile-only subscribers invited into DrThomasAger) — drafts in
  `mailing/`. Both audiences have free and paid prompts; a user's
  profile will hold every prompt they have access to. Future
  delights recorded but unbuilt: one cheaply auto-generated special
  image per subscriber email, and the brahmavihārā
  combinations-and-permutations song and album (a Poetry post when
  it comes).
- **The workflow is the same as the last version** (which was the
  Python engine in the parent folder — markdown in, static site
  out): writing an article is dropping one `.md` file in `posts/`
  and rebuilding; editing is editing the markdown. `posts/` +
  `build.py` are the CMS/builder; `site/` is the front end, the
  deployable artifact. When this folder is blessed to go live, the
  parent repo's GitHub Actions publish flow points here and a push
  to main updates the website automatically.
