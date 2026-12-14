# Reader

Begun 2026-10-02 by Agent Of Reciprocity, in auto mode, from Hanjo's
request in this session. This folder is exploratory and sits apart from
the live site. Nothing here is pushed or reaches drthomasager.com until
Hanjo has seen the pages and the work is joined into the site.

## The present state, 2026-10-02

Every article page has a reader with three modes, Listen (rendered
speech, each word lit as it is said), Word by word (fixation units lit
in turn) and Guide (a band moving under the line), at a pace learned
from how the person reads, set by hand per article, carried to similar
articles, and kept in the browser and with their account. The cog
drawer has the pace and four reading profiles. Photo posts, author pages,
recipes with hashes, llms.txt, markdown copies, an answer-first list and
a podcast feed with its cover come out of the same build. Nothing is
pushed. The order for taking it live is the section "Joining the Reader
into drthomasager.com" below.

On 2026-12-08 Listen was changed to light words from the audio's own
clock and to play its speech from one whole download, after it lit
nothing in the browser pane of the Claude desktop app. The chapter
"Listen in the built-in browser pane, and the tests" has the causes and
the readings.

The chapters after "How each request was met" are dated and in the order
the work happened, each one adding to the one before.

## His words, verbatim

> Integrate a reader (text to speech, also word by word w/o tts, with
> reading speed optimized for what they naturally reead, stored to their
> account if they have one, and they can manually adjust it on every
> article, if they adjust by article that takes priority and similar
> articles are given similar params for reading. Make sure the text,
> font, word spacing, letter spacing, all the kerning etc is optimized
> for readability and SEO, and will rank harder than Medium on agentic
> SEO and agentic search retrieval (ASEO)

> You can use Mahodara code. Make sure this is all clojure and can be
> REPLd.

> Also make sure mailing list, updates for any blog post, etc are all
> active, also ensure I can make media posts that are like my instagram,
> where I just share an image, sometimes with small amts of text, make
> sure I can author Dr. Thomas Ager, Ms. Amanda Leetch and also any
> model that co-created with a hash so you can replicate it exactly

> Please review Mahodara for UX and design decision you can copy re:
> interfaces, etc

## What is here

| Part | File | Runs as |
|---|---|---|
| Page builder | `src\reader\build.clj` | Clojure on the JVM |
| Speech with word times | `src\reader\speech.clj` | Clojure on the JVM |
| The reader in the page | `src\reader\reader.cljs` | ClojureScript through Scittle, no compile step |
| One definition of what a word is, and fixation units | `src\reader\words.cljc` | Clojure on the JVM and in Scittle |
| Pace as a record of facts | `src\reader\pace.cljc` | Clojure on the JVM and in Scittle |
| Which spoken word is lit, and when to look again | `src\reader\timing.cljc` | Clojure on the JVM, in Babashka and in Scittle |
| Tests of words, pace and timing | `test\reader\*_test.clj` | Babashka |
| The words check | `src\reader\check.clj` | Clojure, headless Edge |
| The one-JVM workshop | `src\reader\dev.clj` | Clojure on the JVM |
| Reader settings kept with accounts | `src\reader\prefs.clj`, data in `prefs.db` | Clojure on the JVM, port 4466 |
| Tasks | `bb.edn` | Babashka |
| Typography | `static\reader.css` | inlined into every page |
| Recipes (authorship hashes) | `recipes\<slug>.edn` | data |
| Models known by name | `models.edn` | data |
| Photo posts | `photos\<slug>.md`, images in `media\` | data |
| The built site | `out\` | served by `bb serve` |
| Screenshots of the checks | `shots\` | |

## Using it

From `C:\Users\hanjo\Claude\Projects\DrThomasAger\Reader\`

- `bb workshop` runs the pages (5577), the reader settings (4466) and an
  nREPL (7895) in one JVM of 512 MB.
- `clojure -J-Xmx512m -M -m reader.check` builds and proves the page, the
  build and the speech count the same words on every article.
- `bb build` builds every page into `out\`, using speech already rendered.
- `bb speak do-ai-agents-have-memory` renders that article's speech, then builds.
- `bb serve` serves `out\` at http://127.0.0.1:5577/
- `bb prefs` keeps signed-in readers' settings with their accounts, on
  http://127.0.0.1:4466/reader/prefs, reading the real accounts.db.
- `bb live` starts the live REPL into the page. Open
  http://127.0.0.1:5577/do-ai-agents-have-memory.html?repl and connect an
  editor's nREPL to port 1339, then evaluate in `(ns reader)`, for example
  `(set-pace! 300)`, `(start! :words)` or `@state`. Checked on 2026-10-02.
- The JVM side is REPL'd with `clojure -M:repl-any` from this folder, then
  `(require '[reader.build :as b] :reload)` and `(b/build!)`.

The libraries are global, in `C:\Users\hanjo\.clojure\deps.edn`
(commonmark 0.30.0, its tables extension, jsoup 1.23.2, added 2026-10-02
with the previous file kept as `deps.edn.before_reader_2026-10-02`).

## How each request was met

### Listen

`speech.clj` speaks to the Edge read-aloud service that the
edge-tts package uses, directly over a WebSocket in Clojure, with per-word
timing events turned on. The edge-tts command line only writes sentence
times, which is why it is not called. The build speaks each paragraph,
list item, heading and table cell, joins the mp3s, and gives every page
word its own start and end time. All 20 articles have speech. Fifteen
had it before 2026-12-08 (the first fourteen came to 16 MB), and on
2026-12-08 `bb speak` rendered the five added from 24 October to 2
December, another 25 MB, with 2100 of 2159 to 2382 of 2407 words timed
by the speech itself (96 to 99 percent), in 7 minutes 6 seconds with
the build. In the eight agent
articles every word was timed by the speech itself (546 of 546 in "Do AI
agents have memory?", 3 min 49 s of en-GB-RyanNeural). In the six older
posts 6 to 19 words each, dashes, symbols and the smile emoticons, take
the time of the word before them. In the page the audio plays and the word being said
is lit, as Mahodara's timeline viewer does. When an article has no
rendered speech the browser's own speech is used instead, lighting
words from its word timing events.

### Word by word, without speech

Fixation units (a short word with the word after it, as the eye takes
them) are lit one after another at the reader's pace, staying longer on
long words, after commas, and most at the ends of sentences, with the
average kept at the chosen pace. Guide moves a band under whole lines
instead. Clicking a word while reading moves the reading there. Escape
stops. The chapter "Guide, fixation units and the podcast cover" says
how units are cut.

### The natural pace

While no mode runs and the person is actively reading, the words of
paragraphs that pass above a quarter of the screen are counted against
the seconds of reading. At least 60 words over at least 15 seconds
becomes one measurement, kept between 80 and 600 words a minute, and the
first stretch on each page is left out. The natural pace is the median of
the latest 30, adjusted for each article's difficulty, beginning from 238
words a minute, the average for silent reading of English non-fiction.
The chapter "The shared core" has the measurements this was checked with.

### Per article and similar articles

Moving the pace slider, or pressing one of the five paces, keeps that
pace for that article, and it wins there from then on. An article
without its own pace begins from the articles the reader has set by
hand, weighted 0.7 by how close their difficulty is and 0.3 by
subcategory and tags. Checked on 2026-10-02, a pace of 333 on "AI agent
vs subagent" made "Agent harness vs scaffolding" begin at 339.

### Stored to their account

`src\reader\prefs.clj` (`bb prefs`,
http://127.0.0.1:4466/reader/prefs) knows the signed-in person from the
account service's `smile_account` cookie, reading the sessions table of
`platform\accounts\accounts.db` read only, and keeps each account's reader
settings in `Reader\prefs.db`. The page asks for them on arrival, merges
them with what the browser has (each article's newest setting wins, the
natural pace comes from whichever copy was measured more), and sends every
change back a second after it is made. Checked on 2026-10-02 against a
copy of accounts.db containing one test session for sunflower@example.com.
A pace of 311 set in one browser opened at 311 in a second, empty
browser on the same account, and a similar article began from it there.
Signed out, the page works from the browser alone and logs nothing. The
real accounts.db stayed exactly as it was.

### Typography

Literata, a variable reading face with an optical size
axis, self-hosted, 18 to 21 px depending on the screen, line height
1.62, a measure of 66 characters, letter spacing +0.006em and word
spacing +0.045em, kerning, common and contextual ligatures, optical
sizing, hyphenation with limits, `text-wrap: pretty` for paragraphs and
`balance` for headings. Headings keep the site's Cascadia Mono. Georgia
is size-adjusted as the fallback so the font arriving does not move the
text. A "Wider spacing" button switches to the WCAG 1.4.12 spacing
(line 1.8, letters 0.12em, words 0.16em) for readers who find crowded
text hard, and it is remembered. Dark mode follows the system.

### Search and agent retrieval

Every page has its canonical address,
Open Graph, BlogPosting JSON-LD with each human author as a Person,
each model as a contributor with its exact identifier, the recipe's
SHA-256, the audio, the word count, `speakable` pointing at the title and
the opening answer, and a BreadcrumbList. Every page has a markdown copy
beside it (`<slug>.md`, linked with `rel="alternate"`), and `llms.txt`
lists every article and photo with its markdown address. The opening
paragraph of each post already answers its title's question, which is
the passage answer engines quote. The article text is complete in the
HTML with no script needed. Scittle (about a megabyte) is fetched only
after the first scroll, touch, key or four quiet seconds, and the text
appears ahead of it. Lighthouse on the local server read 100 for
performance, accessibility, best practices, SEO and agentic browsing on
the article and the index, CLS 0, TBT 0. Ranking above Medium cannot be
promised by any page. What can be measured comes after Search Console,
and after drthomasager.com is connected (the GoDaddy records still
wait), since canonical addresses decide which copy is credited.

### Photo posts

A markdown file in `photos\` with `kind: photo`,
`image:` (a file in `media\`), `alt:` and the few words as its body
becomes its own page, a square tile on the index, a SocialMediaPosting
in JSON-LD, and a line in llms.txt. The image is made at 480, 800 and
1200 pixels wide. The sample is `at-the-low-table.md`, from
`platform\sites\drthomasager\theme\working.jpg`, with a caption chosen
by this instance.

### Authors and hashes

Recipes are written by
`(reader.build/write-recipe! {...})`, which computes the conversation's
hash, the post file's hash and its commit from the files themselves.
The eight agent-series posts have recipes. `authors:` in a post names people and models
alike. A name found in the post's recipe or in `models.edn` is credited
as a model with its exact id. `recipes\<slug>.edn` records the people,
the model id, the Claude Code session, the SHA-256 of the conversation
that made the post and of the post file with its commit. The page shows
the first twelve characters of the recipe file's own SHA-256, linking
to the recipe, and the full hash is in the JSON-LD and the markdown
copy. The
conversation behind the agent series, session
36b7687a-4f4a-4974-b7dd-88438b916e07, ran on `claude-fable-5-1` (477
of its 479 model entries, the other two synthetic), which is why Fable
5.1 carries that id.

A post's own `authorship:` sentence in its front matter is printed
under the byline, character for character in round brackets, the same
way build.py prints it on the main site (`<p class="authorship">`), and
a key that is absent, empty or only spaces leaves the byline as it was. On
2026-12-08 two posts carried one, diffractive-stigmergy-and-capability-cuts
and attentional-sparsification-and-competitive-sangha-tournaments, and
the other 18 articles printed none.

### Mailing list and post updates

Checked 2026-10-02 08:00. The
Mailing Steward woke every hour through the night with 2 subscribers
and 14 posts remembered, and its scheduled task was Ready. The join
forms on these pages post to the same Buttondown address with the same
tags as build.py's forms.

## The shared core (2026-10-02, after the professional review)

The review's agreed first step, built in auto mode.

- One word counter. `src\reader\words.cljc` defines what a word is
  (six white space characters only, the skipped elements, the block
  elements, the regions read). The JVM build walks jsoup with it, and
  Scittle loads it into the page before `reader.cljs`, which walks the DOM
  with it. One copy of the definition serves both.
- The check. `clojure -J-Xmx512m -M -m reader.check` builds every page,
  has headless Edge open each one from disk (no server), reads the words
  the page wrapped, and compares them with the build's words and the
  speech file's count, first and last word. On 2026-10-02, 14 of 14
  articles agree.
- Pace as a record of facts. `src\reader\pace.cljc`. A hand-set pace is
  a `:manual` fact and a measurement a `:measured` fact, each with an id
  and a time. Two records join by taking every fact once by id, so the
  browser's and the account's copies join in any order. The pace an
  article begins at is worked out from the facts. The hand-set pace on
  that article wins. Otherwise articles weighted 0.7 by closeness of
  difficulty and 0.3 by subcategory and tags give it. Otherwise the
  median of the latest 30 measurements, adjusted for difficulty. The
  browser store is now `dta-reader-v2`, and anything in the first store is
  carried over as facts (checked).
- Difficulty. The build gives each article a difficulty from mean
  word length, mean sentence length and the share of words of seven
  letters or more, against the site's medians, from 0.908 ("Are AI
  agents just prompts?") to 1.154 (the Tibetan translation post). Effort
  is difficulty to the power 0.8.
- Measuring natural pace. Words of paragraphs finished (passed above
  a quarter of the screen) over seconds of active reading, at least 60
  words and 15 seconds a sample, kept between 80 and 600 words a minute,
  the first stretch on each page left out. A simulated reader scrolling
  steadily at 260 words a minute gave samples of 244 and 296.
- Memory. On 2026-10-02 the machine had under 1 GB free, and the three
  background services were stopped by Claude Code for that reason. Every
  JVM here was run with `-J-Xmx512m`, and the check needs no server.

## The next steps of the review (2026-10-02, auto mode)

- Reading profiles. The drawer under the cog offers Standard,
  Spacious (WCAG 1.4.12), Dyslexia (10 percent larger, word spacing
  +0.35em, letter spacing +0.06em, 56 character line, no hyphenation,
  emphasis upright and underlined) and Low vision (30 percent larger, 52
  character line). The choice is kept in the browser and with the
  account, and the first store's "Wider spacing" becomes Spacious. Body
  tracking is now 0, and on the dark ground Literata's weight is 370 and
  the lit colour #7d6620, so the lit word is found at a glance.
- Listening rate. While Listen plays, the label reads like "pace (246
  words a minute, 1.7x)", the speech's own rate at the chosen pace.
- Author pages. `thomas-ager.html` and `amanda-leetch.html`, each a
  ProfilePage with a Person, stating only what the project already says
  of each person. Byline names link there with `rel=author`, and every
  article's JSON-LD author carries the page's `@id` and `url`.
- Defined terms. The definition sentence of "What is agentiality?"
  and of "What is an AI agent?" is found in each post's own text and
  marked up as a DefinedTerm in the paper's term set.
- Answer-first check. Each build writes `out\lint.txt`, the sections
  whose first sentence leans on the one before or runs past 40 words.
  Two today, in "Do AI agents have memory?" and the Flower of Life post.
  Nothing is changed by it.
- Podcast feed. `out\audio.xml`, 20 episodes on 2026-12-08, each linking its article
  and giving its markdown copy as the transcript. Apple Podcasts also
  asks for a square cover image of at least 1400 px, which is still to
  be made.
- One JVM workshop. `bb workshop` runs `reader.dev/go`, serving the
  pages gzipped on 5577, the reader settings on 4466 and an nREPL on 7895
  in one JVM of 512 MB. `(reader.dev/halt)` stops all three.
- Checked. 14 of 14 articles agree in `reader.check`. Lighthouse reads
  100 in all five categories on "What is agentiality?" and on the author
  page. Dyslexia profile seen at desktop and phone width.

## Guide, fixation units and the podcast cover (2026-10-02, auto mode)

- Word by word in fixation units. `reader.words/units`, shared by the
  build and the page, groups words as a fluent eye takes them. A word of
  three letters or fewer that ends no clause joins the word after it,
  within its block, up to three words, and a run of three short words
  ends before the third so it leads the next unit to its content word.
  "An agent is a pattern of cause and effect. It is in the loop." reads
  as "An agent | is a pattern | of cause | and effect. | It is | in the
  loop." Each unit stays lit for its words' weights at the chosen pace.
- Guide. A third button. A soft band (the lit colour, multiplied into
  the page, screened on the dark ground) lies under the line being read
  and moves on line by line at the chosen pace, the whole line staying in
  view. Lines are found from the words' positions when Guide starts.
- The bar on a phone shows the play circle, "Words", "Guide" and the
  cog on one row. The full labels return on wider screens.
- The podcast cover. `out\media\podcast-cover.jpg`, 1400 px square,
  drawn by the build from the portrait in the straw hat
  (`media\hanjo.jpg`, from the platform theme), titled "Dr Thomas Ager /
  read aloud", and named in `audio.xml`.
- Checked. Both modes at desktop and phone width with no errors,
  Lighthouse 100 in all five on the memory article with CLS 0, and 14 of
  14 articles agree in `reader.check`.

## What was taken from Mahodara (2026-10-02)

Hanjo asked, verbatim, "Please review Mahodara for UX and design decision
you can copy re: interfaces, etc". Mahodara's player is in
`C:\Users\hanjo\Claude\Projects\Transcribe Voice Memos\timeline-viewer\`
(build_players.py and build_timeline.py), and each of its decisions is
written beside its code with his words and date. Taken into the Reader:

- The play button. A circle before it is pressed. Pressed, it fills at
  once, and 140 ms later it is the pause, with nothing in between. His
  words for Mahodara, "the play button needs to be the circle before you
  click it, then flash into the filled in circle background after you
  click it, then turn into the pause button right after that, without
  animation inbetween".
- One cog. The pace and the spacing live in one drawer under a cog,
  as Mahodara's pace, silence and voices do ("that is how you access the
  speedup, speaker names, etc...").
- The slider and the five choices are one thing. Five paces from the
  reader's natural pace (x0.75 to x2, the natural one marked with a dot).
  A choice lights only when the pace is exactly its own, and the label
  always says the number, "pace (238 words a minute)".
- The word moves only when it leaves the screen, and comes back to the
  middle, so a line being read keeps its place on screen.
- The place reached belongs to the article. Stopping, leaving, and
  every fifteen seconds of reading keep it. The next visit shows it with
  a blue underline and begins there. Finishing the article lets it go.
- A pressed word is gone to. While reading, the reading moves there.
  Otherwise the word becomes the place the next reading begins (unless it
  is in a link or text is being chosen). Either way it pulses once in
  soft blue, Mahodara's "pulse blue lighter and be animated, not this raw
  flashing", once and not twice.
- On a phone the bar is a slim bar at the foot while reading, where the
  thumb is, with the drawer opening upward.
- Every control says in simple words what it does, in Mahodara's
  manner, for example "word by word - the words lit one after another at
  your pace, with no sound".

Seen and left for now. Skipping silence (rendered speech has little),
find in this transcript (the browser's own find covers an article), the
voices in the margin, the edit mode with its correction ledger, and the
dark ground with the purple shade (the site has its own palette).

Checked in Chromium at 1280 and 390 wide. Lighthouse still reads 100 in
all five categories on the article, CLS 0.

## Listen in the built-in browser pane, and the tests (2026-12-08)

Pressing Listen in the browser pane of the Claude desktop app played the
speech and lit no word. Two separate causes were found, each read
directly in the pane.

The lighting moved once per painted frame (requestAnimationFrame). A
page whose pane is out of view paints no frames, and in 1.5 seconds it
drew 0 frames while its timers ran 15 times. The lighting now follows
the audio's own clock with a timer. `reader.timing/index-at` finds the
word being said, `reader.timing/next-wait-ms` sets the timer for the
start of the next word at the listening rate, between 15 and 250 ms,
and the audio's playing, seeked and ratechange events set it again at
once.

The audio then stopped at 2.955 seconds with media error 2 (network)
while the whole file read as buffered. The pane had made 64 range
requests, and curl showed `bb serve` answering each range correctly
(206, bytes 1048576-1377935, 329359 bytes, and 1377936 bytes whole). The
speech of one article is about 1.4 MB, so Listen now fetches the mp3
once as a whole file and plays it from memory (a blob address), the
same on every server. If the audio still stops with an error, the
browser's own speech carries on from the lit word.

Rechecked in the pane. Ten seconds of Listen lit word 85 "sessions"
through word 104 "sessions", about 1.7 seconds of speech each second at
the 1.668 listening rate, with no error. An error raised on purpose at
word 105 "Training" handed over to the browser's speech, which went on
to word 107 "weights". Word by word and Guide light as before.

`reader.timing` is a .cljc file, loaded by the page through Scittle as
its own script tag and tested in Babashka, where it gives the same
answers as in the page. The tests are in `test\reader\`, 13 tests with
61 assertions across words, pace and timing, 0 failures, run from this
folder with

```
bb -cp "src;test" -e "(require 'clojure.test 'reader.words-test 'reader.pace-test 'reader.timing-test) (clojure.test/run-tests 'reader.words-test 'reader.pace-test 'reader.timing-test)"
```

The byline is tested on the JVM, since `reader.build` reads markdown
with commonmark. `test\reader\byline_test.clj` checks the authorship
sentence with an absent, empty and spaces-only key, a gentle sentence,
escaping, the order byline then authorship then making, and the two
posts that carried a sentence on 2026-12-08. It runs from this folder
with

```
clojure -Sdeps "{:paths [\"src\" \"test\"]}" -M -e "(require 'clojure.test 'reader.byline-test) (clojure.test/run-tests 'reader.byline-test)"
```

The JVM build did not start on 2026-12-01 with 1967 MB of memory free,
and on 2026-12-08 it built 20 articles and 1 photo post.

## Decisions made without Hanjo's input

- The hash is of a recipe file per post, containing the conversation's
  hash, not of the conversation itself, so a recipe can be published
  without publishing the conversation.
- en-GB-RyanNeural for the speech. Changing `speaker` in `speech.clj`
  and running `bb speak` changes it.
- Clojure covers everything new. build.py, the Mailing Steward and
  the account service remain Python and keep running the live site.
- Articles are read from the live `posts\` folder without being changed.

## Joining the Reader into drthomasager.com

Nothing below has been done. It is the order the work would go in.

1. The domain first. The six GoDaddy records (INHERITANCE.md, "The
   domain, waiting on one act") make drthomasager.com the canonical
   address. Every canonical link, the sitemap, the markdown copies and
   llms.txt then name the domain, which decides which copy of a post
   search engines and answer engines credit. `site-url` in
   `build.clj` and `SITE_URL` in `build.py` change together.
2. One page builder for posts. The Clojure build takes over article
   and photo pages, wearing the site's own header, footer, project
   colours and the Swim link grammar from build.py, and writes them into
   `site\` beside build.py's index, category and subcategory pages. The
   GitHub workflow gains a Clojure step (the setup-clojure action) before
   build.py runs. Speech is rendered here on the laptop, since it talks
   to the speech service, and the mp3 and json files are committed with
   the post (about 1.2 MB a post, well inside GitHub Pages' limits).
3. Photo posts in the feed. build.py's `feed.xml` gains photo
   entries, so the Mailing Steward emails a new photo to the list the
   same way it emails a new article, and the index shows photo tiles
   among the cards.
4. Typography across the site. Literata for reading text on every
   page, Cascadia Mono kept for headings and the interface.
5. Account settings online. The account service is planned for
   accounts.smileprompt.ai, a different site from drthomasager.com, so
   its cookie will not travel with the page there. The way across is a
   sign-in handoff. The page sends the person to
   `accounts.smileprompt.ai/reader-token?return=<page>`, the service
   returns them with a short-lived token, and the page sends that token
   to reader.prefs in a header from then on. reader.prefs then runs
   behind the same Cloudflare tunnel as the accounts service.
6. Then the measurements. Search Console and Bing Webmaster Tools
   with the sitemap, and asking answer engines the long-tail questions
   to see which pages they cite.

## What waits

- Hanjo seeing the pages, then the joining above.
- Recipes for the six older posts, which need Hanjo to say how each
  was made.
