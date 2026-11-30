# Swim University — Template Anatomy (read directly from raw HTML, 2026-08-29)

All 303 sitemap pages are downloaded in `pages/`, plus the four Shopify
product pages as `pages/product__*.html`. Slimmed (script/style-stripped)
exemplars of each unique template live as `slim__*.html`. The `all-urls.txt`
file holds every sitemap URL. Everything below was read from the markup
itself, not from summaries.

## The shared skeleton (every page on www)

- Header `#navbar.blue500-bg`: logo, Pool Care, Hot Tubs, Shop (external
  subdomain), App, About; right side: cart, search (/find/), Login
  (external), **Join Now** button (`pool-newsletter-form-trigger` — the
  mailing popup, no inline form anywhere).
- Mobile menu `#mobile` + `#overlay`: search form, Cart/Login/Join tiles,
  then the five nav links with icons.
- Footer `footer.blue500-bg.bubbles-bg.wave-top`: FIRST an App ad band
  (eyebrow `h4.orange200`, `h2` headline "Pool Help When You Need It.",
  paragraph, store badges, price small-print, phone illustration), THEN
  four `footer-menu` columns (Pool Care subs / Hot Tub subs / Shop items /
  Company), THEN icon + copyright + Amazon disclosure + five social icons.
- Section grammar: `blue500-bg bubbles-bg wave-bottom|wave-both|wave-top`
  hero/ad bands; `gray200-bg` quiet bands; buttons
  `btn btn-{xs,lg,xl} btn-orange hover-down`; cards
  `a.col-md-4.post-card` = image `img-fluid rounded` + `h3.h5.gray700` +
  `p.small.gray600`; eyebrow labels are `h4 orange400` (light bg) or
  `orange200` (dark bg) in ALL CAPS.

## Homepage (`slim__home.html` — read in full)

hero (h1 + p + freebie trigger button + illustration) → trust band
("Trusted By … Since 2006", 4 stat tiles: icon + number + label) →
Books & Courses section (eyebrow BOOKS AND COURSES, h2 "Perfect Water
Made Simple.", reviews strip image, Show Me Everything → shop, 2×2
product image grid) → App ad band (dark, badges, "$49.99 a year") →
Articles (h2 + "See all in Pool Care or Hot Tubs", 12 post-cards) →
footer.

## Category hub (`slim__hot-tubs.html` — read in full)

Hidden `h1.d-none` ("Hot Tub Care"). Visible: freebie band (h2 "Save
Time And Money With Our FREE Hot Tub Cheat Sheet", paragraph, trigger
button, cheat-sheet stack image) → per subcategory: h2 + "See all the
guides »" + card grid (9–13 cards) → footer. NO mid-page ad; the App ad
is only the footer band.

## Subcategory archive (`slim__hot-tub-care__hot-tub-water-chemistry.html`)

Hero band: h1 subcategory name + one intro paragraph. Then ONE flat grid
of all post-cards. Footer.

## Article (`slim__cloudy-pool-water.html`)

Freebie band (same as hub's, smaller) → `article.container-800`: h1,
byline rail (avatar, name, "Updated {date}", "{n} min read",
subcategory chip `category-chip category-chip-sm category-chip-outline`)
→ body in WP block classes (`wp-block-paragraph`, `wp-block-heading`,
`wp-block-list`), answer-first opening paragraph, embedded YouTube,
inline "Our Pick" product callouts (lasso-display: badge, image, title,
description, button "Get the Book") → ends with "Key Takeaways" h2 +
list → author card (avatar, name, bio, links to /about/) → "Featured
Products" section (h2 + "Shop All", the 2×2 product grid) → "More
Reading" (h2 + "See more in {subcategory}", 6 post-cards) → footer.

## Shop index (`slim__shop.html` — Shopify, same skeleton)

Hero band: h1 "Books and Courses" + one paragraph. Then 2×2
`col-md-6` cards: image, `h2.h3` title, paragraph, "Learn More" button.
Footer (flat-link variant of the four columns).

## Product page (`slim__product__pool-care-handbook.html` + `__main-only`)

Hero: h1-styled promise line, subtext, video, Order Now + Options
buttons, trust chips row (One-Time Purchase / Money-Back / Trusted Since
2006 / Free Shipping) → "covers every type" icon row → product section:
gallery w/ thumbnails left; right: h1 name, big green price, star
rating, persuasion copy + bullet list, 3 icon facts, qty + Order Now
form → video tour band → dark "STOP OVERPAYING" band: testimonial cards
left, "The Math is Simple" line-item table right → 3-part system
columns w/ "Reader insight" quote boxes → CHOOSE YOUR EDITION pricing
band (3 tiers, middle "Most Popular" pill) → reviews → FAQ grid
(col-md-6 h3.h4 + p) → closing dark band w/ CTA.

## Freebie lander (`slim__pool-care-cheat-sheet.html` — read in full)

Own page template, keeps site header/footer. Hero (h1 FREE offer, image
of the freebie, trigger button, check-chips "100% Free!") → "WHAT
YOU'LL GET FOR FREE" 3 feature cards → dark "IS THIS FOR YOU?" bullet
band → "THE MATH IS SIMPLE" 3 price tiles ($236/$80/$0-highlighted) →
"Why Free? What's The Catch?" honest paragraph + weekly-email
disclosure → FAQ grid → closing dark band. Every CTA is the same popup
trigger class.

## Paid course lander (`slim__pool-winterization-course.html` — read in full)

NO site nav — standalone: dark hero (logo, h1 promise, video, "Buy Now
For Only $98", "One-time payment. No subscription. 100% money-back
guarantee.") → persuasion copy + bold-led bullet rundown of lessons →
gray testimonial band → "Here's What You Get" checklists (lesson titles
with minutes; PDFs listed) → founder band (photo + story) → FAQ grid →
closing CTA band. Buy links go straight to a Shopify cart URL.

## Template census (by WP body class over all 303 pages)

266 articles (one template) · category/subcategory archives ·
cheat-sheet landers (pool, hot tub, salt water) · course landers
(winterization, money) · bundle pages ×2 · app lander + pool-plan
lander · about · brand · podcast ×2 · live · find (search) · 7 default
pages (legal etc.) · home.
