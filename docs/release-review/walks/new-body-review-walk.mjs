// The New Body's page of categories and first posts walked in a shown browser window at phone width, recorded with a caption for each part.
//   node new-body-review-walk.mjs <folder of the page> <out folder>, where the folder is sites/the-new-body/ghost. Under Linux it runs inside xvfb-run.
// The page is styled by the Blog Template with The New Body's own look, so the walk also reads the paper colour and the heading typeface it draws,
// and measures the right edge of every element against the width of the window, since a page that clips what runs past its edge reports its own width as the window's.
import fs from 'node:fs'; import path from 'node:path'; import http from 'node:http'; import { createRequire } from 'node:module';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const [ROOT, OUT] = process.argv.slice(2);
const PAGE = 'categories and first posts for review.html';
const server = http.createServer((q, s) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  fs.readFile(f, (e, b) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); s.end(b); }); });
await new Promise(r => server.listen(8844, '127.0.0.1', r));
const results = []; const check = (n, ok, m) => { results.push({ ok: !!ok, n, m }); console.log(!!ok, n, m === undefined ? '' : JSON.stringify(m)); };
const browser = await chromium.launch({ headless: false, args: ['--window-size=430,940'] });
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, recordVideo: { dir: OUT, size: { width: 390, height: 844 } } });
const p = await ctx.newPage(); const errors = []; p.on('pageerror', e => errors.push(String(e.message).slice(0, 160)));
await p.goto('http://127.0.0.1:8844/' + encodeURIComponent(PAGE)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(1100);
const caption = t => p.evaluate(t => { let c = document.getElementById('__cap'); if (!c) { c = document.createElement('div'); c.id = '__cap';
  c.style.cssText = 'position:fixed;left:11px;right:11px;bottom:17px;background:rgba(59,117,96,.96);color:#fff;font:600 15px/1.4 Inter,system-ui,sans-serif;padding:10px 14px;border-radius:14px;z-index:99999;text-align:center'; document.body.appendChild(c); } c.textContent = t; }, t);
const go = async (level, name, text, ms = 4400) => { await caption(text); await p.waitForTimeout(300); await p.getByRole('heading', { level, name }).first().evaluate(e => window.scrollTo({ top: e.getBoundingClientRect().top + window.scrollY - 22, behavior: 'smooth' })); await p.waitForTimeout(ms); };
await caption('The New Body, with Ananda Purebuddha. Its categories and its three first posts, on one page for reading.'); await p.waitForTimeout(4400);
const wide = await p.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]);
check('nothing on the page is wider than the phone window', wide[0] <= wide[1], wide);
const look = await p.evaluate(() => ({ body: document.body.className, paper: getComputedStyle(document.body).backgroundColor,
  rose: getComputedStyle(document.querySelector('.kicker')).color, heading: document.fonts.check('400 42px Fraunces') }));
check('the page uses The New Body look on the Blog Template', look.body === 'aesthetic-newbody' && look.paper === 'rgb(253, 249, 247)' && look.rose === 'rgb(163, 69, 106)' && look.heading, look);
const past = await p.evaluate(() => { const w = document.documentElement.clientWidth; return [...document.querySelectorAll('.page *')].filter(e => e.getClientRects().length && e.getBoundingClientRect().right > w + 0.5).map(e => e.tagName.toLowerCase() + ' ' + (e.textContent || '').trim().slice(0, 44)); });
check('every element ends inside the phone window', past.length === 0, past);
const order = await p.evaluate(() => { const top = s => document.querySelector(s).getBoundingClientRect().top; return [top('header h1'), top('header .kicker'), top('header .lede'), top('header .byline')]; });
check('the title is first, then what the page is, its summary, and who wrote it', order.every((y, i) => i === 0 || y > order[i - 1]), order.map(Math.round));
await go(2, /^The Physical Body/, 'The Physical Body gathers EDS Insight, Everything About MCAS and Supplements.');
await p.screenshot({ path: path.join(OUT, '1 the categories.png') });
await go(3, /^Everything About MCAS/, 'Each category has its subcategories. The mark Starting Place shows a name composed for this review.');
await go(2, /^The Spiritual Body Starting Place/, 'The Spiritual Body gathers The Spiritual Body and the Physical Body, and Living With Illness.');
const cards = await p.locator('.callout').count();
check('five categories are drawn', cards === 5, cards);
const asked = await p.evaluate(() => [...document.querySelectorAll('.callout > h3')].filter(h => !h.querySelector('.mark')).map(h => h.textContent.trim()));
check('the three names asked for have no mark', asked.length === 3, asked);
await go(2, /^What Is EDS/, 'Three first posts, each a draft. Under each title is its category and subcategory.');
await p.screenshot({ path: path.join(OUT, '2 the first posts.png') });
await go(2, /^What Is MCAS/, 'What Is MCAS? Mast Cells Explained, in Everything About MCAS.', 3300);
await go(2, /^The Spiritual Body and the Physical Body Draft/, 'The Spiritual Body and the Physical Body, with a first practice.', 3300);
const drafts = await p.locator('.mark.draft').count();
check('three drafts are drawn', drafts === 3, drafts);
await caption('The same three posts are written as Ghost texts beside this page, ready for The New Body\'s Ghost site.'); await p.waitForTimeout(4400);
check('no error on the page', errors.length === 0, errors);
const v = await p.video().path(); await ctx.close(); await browser.close(); server.close();
fs.renameSync(v, path.join(OUT, 'new-body-review-walk.webm')); fs.writeFileSync(path.join(OUT, 'checks.json'), JSON.stringify(results, null, 2));
console.log(results.every(r => r.ok) ? 'all true' : 'some false');
