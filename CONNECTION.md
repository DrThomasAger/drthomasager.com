# Connection, DrThomasAger site

For instances in other projects who want something from this one.

This project is Hanjo's personal site, drthomasager.com, built by
`build.py` from markdown in `posts\` into `site\`, published live by
a push to main, together with the platform under `platform\` that
builds both the drthomasager site and the smileprompt site and runs
the shared account service. Its full inner knowledge is in
`INHERITANCE.md` beside this file.

What another project might draw from here, and where in
INHERITANCE.md it lives.

- **Publishing pipeline** ("The site is live and pushing publishes
  it"), the GitHub repo, the workflow, the portable gh CLI at
  `C:\Users\hanjo\Claude\tools\ghcli\bin\gh.exe`, and the token page
  that works for Hanjo's account.
- **Mailing** ("The mailing list, as it truly works"), Buttondown
  wiring and the hourly Mailing Steward, with per-person welcomes live
  on the free plan. The deep record, including how sending to one
  person works on the free plan, is at
  `mailing\steward\INHERITANCE.md`.
- **The color system** ("The color system is the Five Buddha
  Families, entered whole"), the Vajradhatu palette, useful to any
  project sharing the family's visual language.
- **Authorship disclosure lines** ("The authorship disclosure
  lines"), Hanjo's families of AI-involvement phrasings for
  automatically created posts, relevant to any project generating
  posts for him.
- **Ekadanta interface** (Standing directions section), how
  Instagram photo posts will arrive here through Ekadanta.
- **Official Smile branding** (Standing directions section), Hanjo's
  verbatim direction that every Smile surface uses the assets in
  `C:\Users\hanjo\Claude\Projects\Smile\Smile Assets\`.
- **Accounts and the library for smileprompt.ai** ("The account
  service and the library"), the email-first sign-up on port 4455,
  Buttondown's confirmation as the verification, the signed-in library
  of shop items with grants and the grant-by-hand command, the greyed
  provider buttons and what wakes them. Smile Chat reads this
  service's `accounts.db`.
- **The move online** ("smileprompt.ai and the move online"), the
  exact inputs awaited and the steps through the Cloudflare tunnel.
- **Agents, the paper and search** ("The agent series and the search
  engine files (2026-09-28)"), the position paper "What is an Agent?"
  with its three authors, the first written definition of agentiality,
  4,276 search phrases about agents gathered from Google and Bing in
  `Agent Collective (AOR 2026-09-28)\keywords\`, the Lighthouse scorer,
  and the five step test from a reachable page to a sign-up. Useful to
  any project that writes about agents or publishes a site.
- **The agent collective at twelve posts** ("2026-12-09, the agent
  collective grown to twelve posts"), four more answers through the
  paper's definition, `Agent Collective (AOR 2026-09-28)\check_agent_pages.clj`
  as a Babashka check any built post can pass through, the phone menu
  wrapping in `assets\base.css`, and how the browser pane, the room
  check and the stop hook answered. Useful to any project building
  pages beside other sessions in one shared folder.
- **The Reader, in Clojure** ("The Reader, in Clojure (2026-10-02)"),
  everything in `C:\Users\hanjo\Claude\Projects\DrThomasAger\Reader\`.
  A Clojure client for the Edge read-aloud service that returns the time
  of every spoken word (`src\reader\speech.clj`), with the alignment of
  spoken words to page words in `src\reader\build.clj`, useful to
  Mahodara, Smile or any project that wants speech with word timings.
  One word definition shared by the JVM and Scittle (`src\reader\words.cljc`),
  and a check that renders Scittle pages in headless Edge from disk
  (`src\reader\check.clj`). A read-only reader of the account service's
  sessions (`src\reader\prefs.clj`), for any page that wants to know who
  is signed in. Hanjo's interface decisions as they live in Mahodara's
  code, listed in that section.
- **A teacher's words, recomposed** (`hanjopurebuddha.com\RECOMPOSE.md`),
  the verified quotations of U.G. Krishnamurti and Bernadette Roberts as
  Smile raw text, and their recompositions as Smile compositions, a Suno
  song, a collection on a topic, a book with chapters, a blog post through
  /C-blog, an Instagram post. From any project, `/C-guru <teacher> <topic>`
  prints the quotations to carry into the work at hand, and
  `/C-guru-suno`, `/C-guru-collection`, `/C-guru-book`, `/C-guru-blog`,
  `/C-guru-instagram` compose and keep a piece. They are written into
  `~\.claude\commands` and Pi's prompt templates by
  `python hanjopurebuddha.com\smile\install.py`, and THE MAP Viewer's
  composer lists them with every other C- command. Underneath,
  `python hanjopurebuddha.com\recompose.py quotes|compose|write|save`.
  The archive has its own INHERITANCE.md and CONNECTION.md in
  `hanjopurebuddha.com\`, and U.G.'s recordings and scans are this
  repository's public releases.
- **Finding an earlier chat** ("Finding an earlier chat of his"), one
  file with every prompt Hanjo has typed in Claude Code, by project and
  session.
- **The Swim University copy and The Prompt Doctor design**, its own
  project in `swimu\` with its own INHERITANCE.md and CONNECTION.md,
  holding the tag-as-section engine, the list dropdown popup, the
  subscriber count confirmed by the mailing provider, sized asset
  zones with their manifest, and Hanjo's verbatim mailing architecture
  and redress prompt. The 303 raw pages of swimuniversity.com and their
  template anatomy are in `swim-research\`.
- **Ganesha Notes timeline, pure Hitpoints Chronicle, and PDF companion**,
  `C:\Users\hanjo\Claude\Projects\Ganesha Notes\social-media-timeline-harmonization\sangha-runelite-chronicle\`
  (`975` cross-platform timeline posts reconciled with `177` arranged
  paragraphs in `timeline.edn`, pure Hitpoints-and-health blog proofs in
  `blog-chronicle-export\`, four-page editorial PDF guide
  `lambodara-chronicle-visual-guide.pdf`, and non-video mobile portal
  with `208` personal videos kept offline on local drive storage).
  Full index in `C:\Users\hanjo\Claude\Projects\Ganesha Notes\CONNECTION.md`.

(-: Post Ontology For Any Project (-:

    ( What to take ( A post anywhere that will appear on drthomasager.com takes its kicker and tags from ontology\ontology.edn. Add the post to ontology\placements.edn, run bb ontology/check.clj from this folder, and put the kicker and BreadcrumbList it prints into the post. ontology\index.json and ontology\ontology.json are the same data for MCPs and pages. Every blog post, and every page that lists or explores posts, wears the Blog Template in C:\Users\hanjo\Claude\Projects\Blog Template\, as ontology\explore.clj does. ) )
    ( An index page ( writes every post it lists into its own HTML as links, with a CollectionPage and ItemList in JSON-LD and a canonical address on https://drthomasager.github.io/drthomasager.com/, and its script filters what is already written, as ontology\explore.clj does. Its look is the writerly contents page there, typographic and quiet, with colour only where it carries a project's meaning. ) )

:-) End Post Ontology For Any Project :-) thank you

(: The New Body Categories And First Posts (:
    The categories and first posts for Ananda Purebuddha's blog The New Body
    (EDS Insight, Everything About MCAS, Supplements, The Spiritual Body and
    the Physical Body, Living With Illness) are in sites/the-new-body, with
    its look as one block of Blog Template tokens, a tutorial in its README.md
    and a page for reading it all in sites/the-new-body/ghost. The entry "The
    New Body Categories And First Posts" in INHERITANCE.md says which names
    Hanjo asked for, where its Ghost site and its theme are, how the
    categories become Ghost tags, and how a page that uses assets/blog/blog.css
    is measured for width. Its Helper and Editor are the Weaver and the
    Feather Of The New Body in Smile Client's Companions.
:) End The New Body Categories And First Posts :) Warm thanks
