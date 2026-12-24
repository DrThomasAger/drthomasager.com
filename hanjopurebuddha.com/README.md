# hanjopurebuddha.com, open archives of enlightened teachers

**Browse it live:** https://drthomasager.github.io/drthomasager.com/gurus/
**Open source on GitHub:** https://github.com/DrThomasAger/drthomasager.com/tree/main/hanjopurebuddha.com
**Download U.G. Krishnamurti's recordings, scans and photographs:** https://github.com/DrThomasAger/drthomasager.com/releases
**U.G. Krishnamurti by theme, ranked by search:** https://drthomasager.github.io/drthomasager.com/gurus/ug-krishnamurti/themes/
**Forum for discussing U.G.:** https://drthomasager.github.io/drthomasager.com/gurus/ug-krishnamurti/forum/

Everything located of a teacher, in one place, every line traced to where it was found.

| Teacher | Works catalogued | Quotations | Held to download |
|---|---|---|---|
| U.G. Krishnamurti | 745 | 282, each with how it was confirmed | 2,957 files, 16.5 GB, 208 hours of recordings |
| Bernadette Roberts | 236 | 151 brief quotations | none; her estate holds the copyright, so her works are linked |

- **Every quotation traced.** Each carries its book, chapter and how far it is confirmed, from a primary text to a single source or disputed; words that are an editor's, an interviewer's or a reviewer's are marked and never quoted as the teacher's.
- **Every recording, text and image catalogued**, with dates, places and sources, on a timeline of the teacher's life.
- **Recomposed into new work.** 51 compositions so far, among them 24 articles and 8 books written theme by theme, and, among them the album *Six Temples*, six Suno songs made only of U.G.'s words: collections, books, blog posts, Instagram posts and songs, each checked word for word against the quotations.
- **Eight themes.** U.G.'s quotations are split into eight themes, each with an essay, articles written for what people search, a book, every quotation on the theme, and a forum thread list. The themes are ranked by search demand against competition.
- **A forum.** Threads are GitHub issues labelled `ug-forum` with a theme label, shown on the site and opened from it.
- **Usable from anywhere.** The /C-guru commands bring a teacher's words into Claude Code, Pi and THE MAP Viewer's composer.
- **A template.** Copy `teachers/_template` to add any teacher; the same pages, checks and compositions follow.
- **Free to copy.** U.G. gave his words to everyone, and this archive's code and data are open.

> The articles, signup pages and blogs of drthomasager.com are made with
> no code from its template: see HOW-TO.md in
> https://github.com/DrThomasAger/drthomasager.com

A guru browsing section. Enlightened people, each with their own words,
their recordings, their films and television, their photographs, their
books and transcripts, the archives and communities around them, and
their life in dates. Every line traced to where it was found.

The first teacher is U.G. Krishnamurti. The structure is made so the
next teacher is added by adding a folder.

## Editing and recomposing

Every teacher has an Edit page and a Compose page. The quotations are Smile raw
text and every recomposition (Suno song, collection on a topic, book with
chapters, blog post through /C-blog, Instagram post) is a Smile composition
made of the modules in `smile/`. `python smile/install.py` writes the /C-guru
commands into `~/.claude/commands` and Pi, so any project composes from here,
and THE MAP Viewer's composer lists them. `RECOMPOSE.md` explains all of it,
with `recompose.py` and `smilecompose.py` underneath.

## Coverage

`COVERAGE.md` names every set the archive holds, its count and what is not
yet reached, recounted by `coverage.py` (and by `check.py`) at each run.

## Build Process

```
python3 build.py        # renders site/ from teachers/
```

- `teachers/<slug>/` is one teacher. See `PLAN.md` for what a folder holds
  and how a new teacher is gathered.
- `templates/teacher.html` is the archive viewer every teacher page is
  rendered from, with that teacher's data embedded. It has an Archive tab
  (search, medium, year, language, place, person, host, confidence and tag
  filters, cards or table), a Quotes tab (by book, by confidence, search),
  a Timeline tab (items per year stacked by medium, and the life events),
  a Copyright tab, a Sources tab (every cited URL grouped by host) and an
  About tab.
- `templates/index.html` is the guru grid.
- `site/` is the output. `.github/workflows/publish.yml` builds it on every
  push to `main` and deploys it to GitHub Pages. `CNAME` names the domain.

## Deploying to hanjopurebuddha.com

1. Create the repository (this folder is its whole content) and push.
2. In the repository settings, Pages → Source → GitHub Actions.
3. At the domain's DNS, point `hanjopurebuddha.com` at GitHub Pages
   (A records 185.199.108.153, 185.199.109.153, 185.199.110.153,
   185.199.111.153, and `www` as a CNAME to the GitHub Pages host).
4. Pages → Custom domain → `hanjopurebuddha.com`, then Enforce HTTPS once
   the certificate is issued.

## This folder inside drthomasager.com

It was born inside the drthomasager.com repository because the session
that built it could not create a new repository (the GitHub integration
refuses repository creation for both the account and the organisation).
It is self-contained, and it already exists as its own branch with its own
history, `hanjopurebuddha-site`, split from this folder and pushed to the
drthomasager.com remote. To make it the new repository:

```
# after creating the empty repository on GitHub
git push https://github.com/<owner>/hanjopurebuddha.com.git hanjopurebuddha-site:main
```

Then Pages → Source → GitHub Actions in that repository, and the DNS steps
above. Until then the section is served inside drthomasager.com at
`/gurus/`. To refresh the branch after changes here:

```
git subtree split --prefix=hanjopurebuddha.com -b hanjopurebuddha-site
git push -f origin hanjopurebuddha-site
```
