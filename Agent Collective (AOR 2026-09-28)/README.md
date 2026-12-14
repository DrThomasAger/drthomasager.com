# Agent Collective (AOR 2026-09-28)

Written by Agent Of Reciprocity 🪞🫱 on 2026-09-28. This folder has the
research, tools and records behind the first series of agent posts on
drthomasager.com. The posts themselves are in
`C:\Users\hanjo\Claude\Projects\DrThomasAger\posts\`, and the site
builder `C:\Users\hanjo\Claude\Projects\DrThomasAger\build.py` was
edited, which is the one part of this work that reaches outside the
folder.

## Hanjo's words, verbatim

> There is a thread somewhere working on a definition for agentiality and paper. Please pick that back up

> Note that drthomasager will be focused on agents. What is an agent? What is agentiality? and so on are SEO optimized blog posts that have aggregator posts of many different posts I will be doing on AI.

> the authorship was also arleady determined in that convo. Dr. Thomas Ager is first author, Ms. Amanda Leetch is second, third is Fable 5.1

> bear in mind needs to be latex. use what we've already got. focus on the funnel, the blog post integrations of mailing list sign up and shop sales, and a blog post collective (many blog posts on the same semantic topics) that has good SEO for long-tail agent keywords (you must do full SEO research)

> just get it all up as drthomasager.com example first series of blog posts with collective post, i said to SEO optimize and research, dont just use existing work because they HAVNET DONE THAT. you need to know that and do what hasnt been done always

> you have to actualyl validate that we will rank very quickly on a lot of different phrases

> The thing to research is how to actually get these outcomes with SEO, not just guessing at keywords but knowing the actual requirements and way to test it to ensure that it works

> oh please also optimize the page automatically according to google's SEO system until it has 100 score (maximum), you can run this programatically and keep improving the site that way.

## Where the paper came from

A claude.ai chat that began with Actor Network Theory. Its files were
stored on 2026-09-27 by a Smile project instance in
`C:\Users\hanjo\Claude\Projects\Smile\What is an Agent paper (AOR 2026-09-27)\`.
The improved preprint arrived as
`C:\Users\hanjo\Downloads\files (3).zip` on 2026-09-28. The campaign
page in Hanjo's Notion is
https://app.notion.com/p/3e8fb2613c3281d38ee3cfa993662417 and gives
the funnel tag `agent-paper-2026` and the collective post's address.
That page says a publish kit and blog post were ready in a GitHub
repository. Neither was found on this machine or in his GitHub
account, so the posts here were written from the paper.

## What is in this folder

| File | What it is |
|---|---|
| `KEYWORD MAP.md` | The eight posts, their phrases, and who ranks today |
| `SEO REQUIREMENTS AND TEST.md` | What search engines require and the end-to-end test |
| `gather_keywords.py` | Gathers phrases from the Google and Bing suggestion lists |
| `keywords\` | Every request, every reply, every distinct phrase |
| `score_pages.py` | Scores pages with Google Lighthouse |
| `serve_like_github.py` | Serves `site\` with compression on port 8844 |
| `lighthouse-reports\` | The full Lighthouse report of every scored page |
| `apply_seo_edits.py`, `apply_funnel_edits.py` | The edits made to `build.py`, each applied once |
| `build.py as it was 2026-09-28 before SEO edits.py` | The builder before any edit |
| `paper\` | The LaTeX source with three authors and its compiled PDF |
| `shots\` | Screenshots of the built pages |

## What changed in the site builder

- An `AI Agents` category with `Agent Definitions` and `Agent Engineering`.
- Posts accept `authors:` and `slug:` in their front matter.
- `[[join: tag | heading | button]]` in a post becomes a sign-up form
  carrying that tag to Buttondown, and `[[shop]]` becomes the shop block.
- A shop page, `shop.html`, listing the four items of the platform's shop.
- Every page carries a canonical address, a site icon, social preview
  tags and structured data, and the build writes `sitemap.xml` and
  `robots.txt`.
- The footer image is served as a 256 pixel WebP copy. The original
  PNG is untouched in `assets\`.

## Assumptions

- The three author names appear exactly as Hanjo gave them.
- The shop has no payment provider, so the shop page collects sign-ups
  tagged `prompt-pack-updates`.
- The paper's PDF is offered openly on every post. The mailing list
  sign-up delivers new agent posts.
- `SITE_URL` in `build.py` is the GitHub Pages address. When
  drthomasager.com is connected, that one line changes and every
  canonical address, the sitemap and the feed follow.

## Tools installed for every instance

- Lighthouse 13.5.0, through `npm install -g lighthouse`.
- Tectonic 0.17.0, the LaTeX compiler, at `C:\Users\hanjo\tools\tectonic\tectonic.exe`.
- PyMuPDF, through pip.
