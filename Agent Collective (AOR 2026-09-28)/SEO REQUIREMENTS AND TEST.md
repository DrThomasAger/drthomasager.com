# SEO requirements and the end-to-end test

Written 2026-09-28 from the search engines' own documentation and
from measurements of the live site.

## What the search engines state

- Google Search Essentials, https://developers.google.com/search/docs/essentials,
  says a page meeting every requirement and best practice may still
  go uncrawled, unindexed or unserved.
- Google's guide for new sites, https://developers.google.com/search/docs/fundamentals/get-on-google,
  says noticing a new site can take a few weeks.
- IndexNow, https://www.indexnow.org/documentation, which Bing uses,
  confirms receipt of an address and leaves indexing open. Its key
  file must sit at the root of the host.

So ranking is measured after publishing. Each step below has a
reading that confirms it.

## The requirements, and where the site is on each

| Requirement | State on 2026-09-28 |
|---|---|
| Pages reachable with a 200 reply | Reached on the GitHub Pages address |
| The site served from its own domain | drthomasager.com serves the registrar's parking page |
| robots.txt and sitemap.xml | Written by the build |
| A canonical address on every page | Present |
| Title and description on every page | Present |
| Structured data | Article data with the three authors on posts, WebSite data on the index |
| Lighthouse SEO, accessibility and best practices | 100 on every page scored |
| Lighthouse performance | 99 to 100 |
| Internal links between related posts | Every agent post links to the collective post and to two or three others |
| Registration with Google Search Console and Bing Webmaster Tools | Awaits Hanjo's login |
| Links from other sites | None yet. The paper on arXiv, PhilArchive and Zenodo would each link to the site |

## The end-to-end test

| Step | Reading that confirms it |
|---|---|
| 1. The page is reachable | Its address returns 200 with the post's text |
| 2. The search engine is invited | The sitemap is accepted in Search Console and Bing Webmaster Tools |
| 3. The page is indexed | URL Inspection in Search Console reports it as indexed |
| 4. The page appears for phrases | The performance report lists phrases, impressions and position for the page |
| 5. The funnel functions | A sign-up from a post arrives in Buttondown with the tag `agent-paper-2026` |

## What Lighthouse's SEO score covers

Title, description, crawlable links, a valid robots file, readable
link text, language, status code and image descriptions. It gives no
reading on ranking, competition or search volume.
