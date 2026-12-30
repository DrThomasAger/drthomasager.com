// Scrungle Tech. Tabs, the comic reader, the art gallery, the mantra player, the prompts and the power sigil maker.
// Every word quoted here is from Dr. Hanjo Purebuddha's book Scrungle Tech.
(function () {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // ------------------------------------------------------------------ tabs
  const TABS = ['story', 'comics', 'art', 'music', 'prompts', 'shop', 'join'];
  function show(id) {
    if (!TABS.includes(id)) id = 'story';
    TABS.forEach(t => { const p = document.getElementById(t); if (p) p.hidden = t !== id; });
    $$('.tab').forEach(a => a.setAttribute('aria-selected', String(a.dataset.tab === id)));
    $('#addr').textContent = id;
    document.title = (id === 'story' ? '' : id[0].toUpperCase() + id.slice(1) + ' · ') + 'Scrungle Tech';
  }
  window.addEventListener('hashchange', () => { show(location.hash.slice(1)); window.scrollTo({ top: 0 }); });
  show(location.hash.slice(1));

  // ------------------------------------------------------------------ sigils
  // The vowels and repeated letters of an intention are removed, and the letters left are joined by one line around a
  // wheel of the 26 letters. A small circle marks the start and a short bar marks the end.
  const COLORS = [['#39ff14', '#000'], ['#ff2bd6', '#000'], ['#ffd23f', '#000'], ['#9b6bff', '#000'], ['#000', '#fff']];
  const reduce = text => {
    const seen = new Set(), out = [];
    for (const ch of String(text).toUpperCase()) if (/[B-DF-HJ-NP-TV-Z]/.test(ch) && !seen.has(ch)) { seen.add(ch); out.push(ch); }
    return out;
  };
  const pointOf = (ch, r = 70) => { const i = ch.charCodeAt(0) - 65, a = -Math.PI / 2 + i * 2 * Math.PI / 26; return [100 + r * Math.cos(a), 100 + r * Math.sin(a)]; };
  function sigilParts(text) {
    const letters = reduce(text);
    const pts = letters.map(c => pointOf(c));
    return { letters, pts };
  }
  function sigilSVG(text, [ink, ground] = COLORS[0], { bg = true, ring = true } = {}) {
    const { pts } = sigilParts(text);
    let body = '';
    if (pts.length) {
      body += `<polyline points="${pts.map(p => p.map(n => n.toFixed(1)).join(',')).join(' ')}" fill="none" stroke="${ink}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>`;
      const [sx, sy] = pts[0]; body += `<circle cx="${sx.toFixed(1)}" cy="${sy.toFixed(1)}" r="9" fill="none" stroke="${ink}" stroke-width="5"/>`;
      const [ex, ey] = pts[pts.length - 1], [px, py] = pts.length > 1 ? pts[pts.length - 2] : [100, 100];
      const dx = ex - px, dy = ey - py, len = Math.hypot(dx, dy) || 1, nx = -dy / len * 11, ny = dx / len * 11;
      body += `<line x1="${(ex + nx).toFixed(1)}" y1="${(ey + ny).toFixed(1)}" x2="${(ex - nx).toFixed(1)}" y2="${(ey - ny).toFixed(1)}" stroke="${ink}" stroke-width="7" stroke-linecap="round"/>`;
    }
    const rings = ring ? `<circle cx="100" cy="100" r="92" fill="none" stroke="${ink}" stroke-width="4"/><circle cx="100" cy="100" r="84" fill="none" stroke="${ink}" stroke-width="1.5" stroke-dasharray="3 5"/>` : '';
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img" aria-label="Power sigil for ${esc(text)}">${bg ? `<rect width="200" height="200" fill="${ground}"/>` : ''}${rings}${body}</svg>`;
  }

  // ------------------------------------------------------------------ comics
  const BOOKS = [
    { id: 'three-cheeses', title: 'Scrungle Tech: The Three Cheeses', sub: 'Book 1', img: 'assets/transmission.jpg', bg: 'linear-gradient(160deg,#ff2bd6,#2b145c 55%,#0a0614)', pages: [
      { h: 'Scrungle Tech', cells: [
        { cls: 'wide art', img: 'assets/transmission.jpg', big: 'SCRUNGLE TECH', light: true },
        { cls: 'dots', cap: 'The definitive illustrated guide to gamer cheesing your way to Buddhahood in this lifetime.' },
        { cls: 'dots g', cap: 'Written for the benefit of all beings by an ex-professional pro gamer coach, Dr. Hanjo Purebuddha.' }] },
      { h: 'Optimal moves', cells: [
        { cls: 'wide dots', big: 'Reality has optimal moves.' },
        { cls: 'art', img: 'assets/hanjo.jpg', say: 'I have cheesed my entire life.' },
        { cls: 'dots v', cap: 'Cheese is when you do something that gets you a result no matter what people believe you should do.' }] },
      { h: 'Who you are', cells: [
        { cls: 'dots', big: 'You are not the character.' },
        { cls: 'dots g', big: 'You are not the player.' },
        { cls: 'wide dots v', big: 'You are the game engine.', light: true, cap: 'Enlightenment is recognizing you are the game engine of reality.' }] },
      { h: 'Cheese 1', cells: [
        { cls: 'wide dots', big: 'Cheese 1 · Meditate 24/7' },
        { cls: 'art', img: 'assets/hanjo.jpg', cap: 'I did my meditation on a gamer chair, playing games, or walking around the neighborhood.' },
        { cls: 'dots g', cap: 'All you have to do is sincerely try every moment to do what you can in that moment. All you need is intention.' }] },
      { h: 'Cheese 2', cells: [
        { cls: 'wide dots v', big: 'Cheese 2 · Resolve', light: true },
        { cls: 'wide dots', say: '“I resolve to become fully enlightened as quickly as possible for the benefit of all beings.”', cap: 'If you actually say it often enough it will become for real and then your entire life will change for the better.' }] },
      { h: 'Cheese 3', cells: [
        { cls: 'wide dots', big: 'Cheese 3 · Wholesome States' },
        { cls: 'art', img: 'assets/rainbow_heart.png', cap: 'May all beings be filled with loving kindness.' },
        { cls: 'dots g', cap: 'Wholesome states are states free from greed, aversion and ignorance.' }] },
      { h: 'Scrungle', cells: [
        { cls: 'wide dots v', big: 'What is scrungle?', light: true },
        { cls: 'dots', cap: 'Scrungle is the gap between a conceptual overlay and the perfect clarity and definition of the unborn mind.' },
        { cls: 'dots g', cap: 'The first time you play a new game, your understanding of it is scrungled. As you play more, the scrungle diminishes.' }] },
      { h: 'Win condition', cells: [
        { cls: 'wide art', img: 'assets/transmission.jpg', big: 'GG', light: true },
        { cls: 'wide dots', cap: 'Freedom from dukkha is the win condition of the game engine of reality.' }] },
    ] },
    { id: 'oracle', title: 'The Oracle And The Gamer', sub: 'Book 2', bg: 'linear-gradient(160deg,#5fe0ff,#1b1440 60%,#05030c)', soon: true },
    { id: 'toons', title: 'Scrungle Toons', sub: 'Book 3', bg: 'linear-gradient(160deg,#ffd23f,#ff4a2b 55%,#200606)', soon: true },
  ];
  const shelf = $('#shelf');
  shelf.innerHTML = BOOKS.map(b => `<button class="book" type="button" data-book="${b.id}" ${b.soon ? 'aria-disabled="true"' : ''}>
      <div class="cover" style="background:${b.bg}">${b.img ? `<img src="${b.img}" alt="">` : ''}${b.soon ? '<i class="soon">IN THE STUDIO</i>' : ''}
        <b>${esc(b.title)}</b><span>${esc(b.sub)} · Dr. Hanjo Purebuddha</span></div>
      <span class="meta">${b.soon ? 'Being drawn now' : b.pages.length + ' pages · Read now'}</span></button>`).join('');
  let book = null, at = 0;
  const cellHTML = c => `<div class="cell ${c.cls}" ${c.img ? `style="background-image:url('${c.img}')"` : ''}>
      ${c.say ? `<div class="say">${esc(c.say)}</div>` : ''}${c.big ? `<div class="big${c.light ? ' light' : ''}">${esc(c.big)}</div>` : ''}${c.cap ? `<div class="cap">${esc(c.cap)}</div>` : ''}</div>`;
  function drawPage() {
    const p = book.pages[at];
    $('#r-page').innerHTML = `<div class="ph"><span>${esc(book.title)}</span><span>${esc(p.h)}</span></div><div class="cells">${p.cells.map(cellHTML).join('')}</div><div class="pf">${at + 1}</div>`;
    $('#r-count').textContent = `Page ${at + 1} of ${book.pages.length}`;
    $('#r-prev').disabled = at === 0; $('#r-next').disabled = at === book.pages.length - 1;
    $('#r-bar').style.width = ((at + 1) / book.pages.length * 100) + '%';
  }
  function openBook(id) {
    const b = BOOKS.find(x => x.id === id); if (!b || b.soon) return;
    book = b; at = 0; $('#r-title').textContent = b.title; shelf.hidden = true; $('#reader').hidden = false; drawPage();
  }
  shelf.addEventListener('click', e => { const b = e.target.closest('.book'); if (b) openBook(b.dataset.book); });
  $('#r-back').onclick = () => { $('#reader').hidden = true; shelf.hidden = false; };
  const turn = d => { if (!book) return; at = Math.max(0, Math.min(book.pages.length - 1, at + d)); drawPage(); };
  $('#r-prev').onclick = () => turn(-1); $('#r-next').onclick = () => turn(1);
  document.addEventListener('keydown', e => { if ($('#comics').hidden || $('#reader').hidden) return; if (e.key === 'ArrowRight') turn(1); if (e.key === 'ArrowLeft') turn(-1); });
  let x0 = null; $('#r-page').addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, { passive: true });
  $('#r-page').addEventListener('touchend', e => { if (x0 == null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) turn(dx < 0 ? 1 : -1); x0 = null; });

  // ------------------------------------------------------------------ art
  const ART = [
    { img: 'assets/transmission.jpg', name: 'Transmission' },
    { img: 'assets/rainbow_heart.png', name: 'Rainbow Heart' },
    { sigil: 'May all beings be filled with loving kindness', c: 0, name: 'Sigil of Loving Kindness' },
    { sigil: 'May all beings be free from all suffering', c: 1, name: 'Sigil of Compassion' },
    { sigil: 'May all beings be joyous and have evermore joy', c: 2, name: 'Sigil of Sympathetic Joy' },
    { sigil: 'All beings are the heirs of their own karma', c: 3, name: 'Sigil of Equanimity' },
    { sigil: 'I am the game engine', c: 0, name: 'Sigil of the Game Engine' },
    { sigil: 'Remove all obstacles', c: 2, name: 'Sigil of Ganesha, Remover of Obstacles' },
  ];
  const artHTML = a => a.img ? `<img src="${a.img}" alt="${esc(a.name)}">` : sigilSVG(a.sigil, [COLORS[a.c][0], '#000']);
  $('#gallery').innerHTML = ART.map((a, i) => `<button class="piece" type="button" data-i="${i}">${artHTML(a)}<span>${esc(a.name)}</span></button>`).join('');
  const lb = $('#lightbox');
  $('#gallery').addEventListener('click', e => { const p = e.target.closest('.piece'); if (!p) return; const a = ART[+p.dataset.i];
    $('#lb-body').innerHTML = artHTML(a); $('#lb-cap').textContent = a.name; lb.showModal ? lb.showModal() : lb.setAttribute('open', ''); });
  $('#lb-close').onclick = () => lb.close ? lb.close() : lb.removeAttribute('open');
  lb.addEventListener('click', e => { if (e.target === lb) lb.close(); });

  // ------------------------------------------------------------------ music
  const TRACKS = [
    { name: 'Loving Kindness', hz: 136.1, lines: ['May all beings be filled with loving kindness.', 'May all beings feel unconditional love and kindness for all beings.', 'May I be filled with loving kindness.'] },
    { name: 'Compassion', hz: 144, lines: ['May all beings be free from all suffering.', 'May all beings be free from sickness, ill health and pain.', 'May I be free from all suffering.'] },
    { name: 'Sympathetic Joy', hz: 153, lines: ['May all beings be joyous and have evermore joy.', 'May all beings be happy and may their happiness ever increase.', 'May I be joyous and have evermore joy.'] },
    { name: 'Equanimity', hz: 128, lines: ['All beings are the heirs of their own karma.'] },
    { name: 'Resolve', hz: 110, lines: ['I resolve to become fully enlightened as quickly as possible for the benefit of all beings.'] },
  ];
  let ac = null, master = null, analyser = null, drone = [], strikeTimer = null, eqTimer = null, track = 0, line = 0, playing = false;
  $('#m-tracks').innerHTML = TRACKS.map((t, i) => `<li data-i="${i}">${esc(t.name)} · ${t.hz} Hz</li>`).join('');
  const markTrack = () => { $$('#m-tracks li').forEach(li => li.classList.toggle('on', +li.dataset.i === track));
    $('#m-name').textContent = `Track ${track + 1} · ${TRACKS[track].name}`; $('#m-line').textContent = TRACKS[track].lines[line % TRACKS[track].lines.length]; };
  markTrack();
  function strike() {
    const t = TRACKS[track], now = ac.currentTime;
    [[1, .5], [2.71, .22], [5.4, .09], [8.9, .04]].forEach(([m, g]) => {
      const o = ac.createOscillator(), v = ac.createGain(); o.type = 'sine'; o.frequency.value = t.hz * 2 * m;
      v.gain.setValueAtTime(0, now); v.gain.linearRampToValueAtTime(g, now + .02); v.gain.exponentialRampToValueAtTime(.0005, now + 9);
      o.connect(v).connect(master); o.start(now); o.stop(now + 9.2);
    });
    $('#m-line').textContent = t.lines[line++ % t.lines.length];
  }
  function startDrone() {
    const t = TRACKS[track];
    drone.forEach(n => { try { n.stop(); } catch (e) {} }); drone = [];
    [[t.hz, .16], [t.hz * 1.5, .05], [t.hz / 2, .12]].forEach(([f, g]) => {
      const o = ac.createOscillator(), v = ac.createGain(), lfo = ac.createOscillator(), lg = ac.createGain();
      o.type = 'sine'; o.frequency.value = f; v.gain.value = g; lfo.frequency.value = .13; lg.gain.value = g * .4;
      lfo.connect(lg).connect(v.gain); o.connect(v).connect(master); o.start(); lfo.start(); drone.push(o, lfo);
    });
  }
  function play() {
    if (!ac) { ac = new (window.AudioContext || window.webkitAudioContext)(); master = ac.createGain(); analyser = ac.createAnalyser(); analyser.fftSize = 64; master.connect(analyser).connect(ac.destination); }
    ac.resume(); master.gain.value = $('#m-vol').value / 100 * .6; startDrone(); strike(); strikeTimer = setInterval(strike, 7000);
    const bars = $$('.eq i'), data = new Uint8Array(analyser.frequencyBinCount);
    eqTimer = setInterval(() => { analyser.getByteFrequencyData(data); bars.forEach((b, i) => { b.style.height = (6 + data[i + 1] / 255 * 40) + 'px'; }); }, 90);
    playing = true; $('#m-play').textContent = '❚❚ Pause';
  }
  function stop() { clearInterval(strikeTimer); clearInterval(eqTimer); drone.forEach(n => { try { n.stop(); } catch (e) {} }); drone = []; $$('.eq i').forEach(b => { b.style.height = '6px'; }); playing = false; $('#m-play').textContent = '▶ Play'; }
  $('#m-play').onclick = () => playing ? stop() : play();
  const pick = i => { const was = playing; if (was) stop(); track = i; line = 0; markTrack(); if (was) play(); };
  $('#m-next').onclick = () => pick((track + 1) % TRACKS.length);
  $('#m-tracks').addEventListener('click', e => { const li = e.target.closest('li'); if (li) pick(+li.dataset.i); });
  $('#m-vol').oninput = () => { if (master) master.gain.value = $('#m-vol').value / 100 * .6; };
  window.addEventListener('hashchange', () => { if (location.hash !== '#music' && playing) stop(); });

  // ------------------------------------------------------------------ prompts
  const PROMPTS = [
    ['Resolve', 'I resolve to become fully enlightened as quickly as possible for the benefit of all beings.', 'The super hardcore mantra. Your resolution is your mantra.'],
    ['Resolve', 'I vow to become fully enlightened as soon as possible for the benefit of all beings in all timelines.', 'There is more reality than our timeline.'],
    ['Resolve', 'Infinite Creator, I resolve to become completely free from dukkha in this lifetime so that nothing remains as quickly as possible for the benefit of all beings.', 'Adding Infinite Creator before a manifestation makes it infinitely more powerful.'],
    ['Vows', 'I vow to be wholesome always in all actions.', 'Watch for where you stumble. Keep saying it until it rings clear as a bell.'],
    ['Vows', 'I vow to arouse new wholesome states and maintain those wholesome states when appropriate no matter the situation.', ''],
    ['Vows', 'May everything in my body, speech and mind always be wholesome and happy.', 'If a vow is too much, wish yourself wholesomeness and happiness.'],
    ['Vows', 'I vow to do what benefits me as all beings.', ''],
    ['Release', 'Infinite Creator Source I release greed for [thing you have greed for] for the benefit of all beings in all timelines.', 'Greed is when you want more of something than what you have in the present moment.'],
    ['Release', 'Infinite creator source I release aversion to [thing you have aversion to] for the benefit of all beings in all timelines.', 'Aversion is when you want less of something than what you have in the present moment.'],
    ['Release', 'Infinite Creator Source I release ignorance of no-self for the benefit of all beings in all timelines.', 'Ignorance is when you are separate from the present moment through concepts.'],
    ['Release', 'Infinite Creator Source I release ignorance of impermanence for the benefit of all beings in all timelines.', ''],
    ['Release', 'Infinite Creator Source I release ignorance of dukkha for the benefit of all beings in all timelines.', ''],
    ['Godly Abodes', 'May I be filled with loving kindness.', 'Start with I so you feel what it is like. Love for yourself to feel it.'],
    ['Godly Abodes', 'May I be free from all suffering.', 'Compassion for yourself to feel peace.'],
    ['Godly Abodes', 'May I be joyous and have evermore joy.', 'Joy to know what it feels like.'],
    ['Godly Abodes', 'All beings are the heirs of their own karma.', 'Equanimity to not be attached.'],
    ['Godly Abodes', 'May all beings be filled with loving kindness.', ''],
    ['Godly Abodes', 'May all beings be free from all suffering.', ''],
    ['Godly Abodes', 'May all beings be joyous and have evermore joy.', ''],
    ['Clear', 'Infinite creator source, fill all objects in the room with energy that benefits all beings in all timelines.', ''],
    ['Clear', 'Infinite creator, clear my house of anything that does not benefit all beings in all timelines.', ''],
    ['Clear', 'Infinite creator source, may I be clear of all energy and influences that do not benefit all beings in all timelines.', 'Clear your energy every time you come back from anywhere.'],
    ['Invite', 'Infinite creator source I invite purely beneficial loving beings to inhabit this vessel for the benefit of all beings in all timelines.', 'Say this once you buy something, for yourself, your home and anything else.'],
    ['Invite', 'I invite purely beneficial loving beings to inhabit [Name of item you are looking at].', ''],
    ['Invite', 'I invite purely beneficial loving beings to inhabit everything I own and am inside of always.', 'Say it out loud.'],
    ['Invite', 'Infinite Creator Source I invite resonant beneficial beings to delight in this offering for the benefit of all beings in all timelines.', 'Bless your food to be eaten by beings.'],
    ['Sovereignty', 'May I be free from karmic infringement.', ''],
    ['Sovereignty', 'May all beings be free from karmic infringement.', ''],
    ['Sovereignty', '[Name of person] is the heir of their own karma.', 'For every person who arises in your mind, until no new people arise.'],
    ['Sovereignty', 'I release my dependent connection with [Name of person] for the benefit of all beings. I am open to connecting with them again only if it is has no potential of dependent structures. I will be sovereign in relationship to [Name of person].', ''],
    ['Purpose', 'Infinite creator source in every moment I am always choosing to fulfill the highest purpose my soul has for this incarnation for the benefit of all beings in all timelines.', 'Inhabit the archetypes resonant with your soul.'],
    ['Questions', 'Who am I? Who inhabits this body? Who is reading this? Who is thinking this thought right now? What is aware? Who is aware? Who is asking this question?', 'No-self. Repeat the questions without finding an answer.'],
    ['Questions', 'What makes the thing I’m seeing separate from anything else? What is creating boundaries? Is there anything stable for more than even one moment? Is there anything in my control at all?', 'Impermanence.'],
    ['Questions', 'What do I want more of? What do I want less of? What am I avoiding? What is taking me out of the present moment? What am I attached to?', 'Dukkha.'],
  ];
  const groups = ['All', ...new Set(PROMPTS.map(p => p[0]))];
  let group = 'All';
  $('#p-filters').innerHTML = groups.map(g => `<button type="button" data-g="${esc(g)}" aria-pressed="${g === 'All'}">${esc(g)}</button>`).join('');
  const promptHTML = ([tag, text, why], i) => {
    const parts = text.split(/(\[[^\]]+\])/);
    const body = parts.map(s => /^\[.+\]$/.test(s) ? `<input class="fill" data-slot="${esc(s)}" placeholder="${esc(s.slice(1, -1))}" aria-label="${esc(s.slice(1, -1))}">` : esc(s)).join('');
    return `<article class="prompt" data-i="${i}" data-g="${esc(tag)}"><span class="tag">${esc(tag)}</span><q>${body}</q>${why ? `<p class="why">${esc(why)}</p>` : ''}
      <div class="row"><button class="btn small" type="button" data-act="copy">Copy</button><button class="btn small ghost" type="button" data-act="say">Say it</button><span class="done"></span></div></article>`;
  };
  $('#p-list').innerHTML = PROMPTS.map(promptHTML).join('');
  $('#p-filters').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; group = b.dataset.g;
    $$('#p-filters button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    $$('.prompt').forEach(p => { p.hidden = group !== 'All' && p.dataset.g !== group; }); });
  const filled = card => { const vals = {}; $$('.fill', card).forEach(f => { if (f.value.trim()) vals[f.dataset.slot] = f.value.trim(); });
    return PROMPTS[+card.dataset.i][1].replace(/\[[^\]]+\]/g, s => vals[s] || s); };
  $('#p-list').addEventListener('input', e => { if (!e.target.classList.contains('fill')) return; const card = e.target.closest('.prompt');
    $$('.fill', card).forEach(f => { if (f !== e.target && f.dataset.slot === e.target.dataset.slot) f.value = e.target.value; }); });
  $('#p-list').addEventListener('click', async e => {
    const b = e.target.closest('[data-act]'); if (!b) return; const card = b.closest('.prompt'), text = filled(card), done = $('.done', card);
    if (b.dataset.act === 'copy') { try { await navigator.clipboard.writeText(text); done.textContent = 'Copied'; } catch (err) { done.textContent = 'Select the words to copy them'; } }
    else if ('speechSynthesis' in window) { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(text); u.rate = .9; speechSynthesis.speak(u); done.textContent = 'Saying it'; }
    setTimeout(() => { done.textContent = ''; }, 2200);
  });

  // ------------------------------------------------------------------ sigil maker and shop
  let color = 0;
  $('#s-colors').innerHTML = COLORS.map((c, i) => `<button type="button" data-c="${i}" style="background:${c[0]}" aria-label="Colour ${i + 1}" aria-pressed="${i === 0}"></button>`).join('');
  const intention = () => $('#s-text').value.trim() || 'I am the game engine';
  function drawMaker() {
    const t = intention(), c = COLORS[color];
    $('#s-big').innerHTML = sigilSVG(t, [c[0], c[0] === '#000' ? '#fff' : '#000']);
    $('#s-letters').textContent = sigilParts(t).letters.join('') || 'type some letters';
    $('#mk-sticker').innerHTML = sigilSVG(t, ['#000', '#ece8f7'], { bg: false });
    $('#mk-shirt').innerHTML = sigilSVG(t, [c[0] === '#000' ? '#fff' : c[0], '#000'], { bg: false });
    $('#mk-mug').innerHTML = sigilSVG(t, ['#2b145c', '#fff'], { bg: false });
  }
  $('#s-text').addEventListener('input', drawMaker);
  $('#s-colors').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; color = +b.dataset.c;
    $$('#s-colors button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); drawMaker(); });
  $$('.item-art[data-sigil]').forEach((el, i) => { el.innerHTML = sigilSVG(el.dataset.sigil, [COLORS[i % 4][0], '#000'], {}); });
  drawMaker();

  const slug = () => intention().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'sigil';
  const save = (blob, name) => { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); };
  const currentSVG = () => { const c = COLORS[color]; return sigilSVG(intention(), [c[0], c[0] === '#000' ? '#fff' : '#000']); };
  $('#s-svg').onclick = () => save(new Blob([currentSVG()], { type: 'image/svg+xml' }), `power-sigil-${slug()}.svg`);
  $('#s-png').onclick = () => {
    const img = new Image(), url = URL.createObjectURL(new Blob([currentSVG()], { type: 'image/svg+xml' }));
    img.onload = () => { const cv = document.createElement('canvas'); cv.width = cv.height = 2400; cv.getContext('2d').drawImage(img, 0, 0, 2400, 2400);
      URL.revokeObjectURL(url); cv.toBlob(b => save(b, `power-sigil-${slug()}.png`), 'image/png'); };
    img.src = url;
  };
  const sheet = $('#print-sheet');
  const printWith = html => { sheet.innerHTML = html; setTimeout(() => window.print(), 50); };
  $('#s-print').onclick = () => printWith(`<h2 style="font:16px sans-serif">Power sigil · ${esc(intention())}</h2><div class="grid">${Array.from({ length: 12 }, () => `<div>${sigilSVG(intention(), ['#000', '#fff'], { bg: false })}</div>`).join('')}</div>`);

  // A cube net, six 40 mm faces with glue tabs, each face carrying the sigil.
  $('#s-paper').onclick = () => {
    const s = 40, faces = [[1, 0], [0, 1], [1, 1], [2, 1], [3, 1], [1, 2]], art = sigilSVG(intention(), ['#000', '#fff'], { bg: false }).replace(/^<svg[^>]*>|<\/svg>$/g, '');
    const tabs = [[1, 0, 'L'], [1, 0, 'R'], [1, 2, 'L'], [1, 2, 'R'], [3, 1, 'R'], [0, 1, 'T'], [0, 1, 'B']].map(([x, y, side]) => {
      const X = x * s + 10, Y = y * s + 10, t = 7;
      const d = side === 'L' ? `M${X} ${Y} l${-t} ${t} v${s - 2 * t} l${t} ${t}` : side === 'R' ? `M${X + s} ${Y} l${t} ${t} v${s - 2 * t} l${-t} ${t}` : side === 'T' ? `M${X} ${Y} l${t} ${-t} h${s - 2 * t} l${t} ${t}` : `M${X} ${Y + s} l${t} ${t} h${s - 2 * t} l${t} ${-t}`;
      return `<path d="${d}" fill="#eee" stroke="#000" stroke-width=".3" stroke-dasharray="1 1"/>`; }).join('');
    const net = faces.map(([x, y]) => `<g transform="translate(${x * s + 10} ${y * s + 10})"><rect width="${s}" height="${s}" fill="#fff" stroke="#000" stroke-width=".4"/><g transform="translate(4 4) scale(${(s - 8) / 200})">${art}</g></g>`).join('');
    printWith(`<div class="net"><h2 style="font:16px sans-serif">Paper statuette · ${esc(intention())} · cut on the solid lines, fold on the shared edges, glue the grey tabs</h2><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 140" width="180mm" height="140mm">${tabs}${net}</svg></div>`);
  };

  // An STL token, 40 mm across and 2 mm thick, with the sigil line and ring raised 1.4 mm on top.
  $('#s-stl').onclick = () => {
    const tris = [], R = 20, T = 2, H = 1.4, W = 1.6, k = 40 / 200;
    const tri = (a, b, c) => tris.push([a, b, c]);
    const quad = (a, b, c, d) => { tri(a, b, c); tri(a, c, d); };
    const N = 64;
    for (let i = 0; i < N; i++) {
      const a0 = i / N * 2 * Math.PI, a1 = (i + 1) / N * 2 * Math.PI;
      const p0 = [R * Math.cos(a0), R * Math.sin(a0)], p1 = [R * Math.cos(a1), R * Math.sin(a1)];
      tri([0, 0, T], [p0[0], p0[1], T], [p1[0], p1[1], T]); tri([0, 0, 0], [p1[0], p1[1], 0], [p0[0], p0[1], 0]);
      quad([p0[0], p0[1], 0], [p1[0], p1[1], 0], [p1[0], p1[1], T], [p0[0], p0[1], T]);
    }
    const bar = (x0, y0, x1, y1) => {
      const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, nx = -dy / L * W / 2, ny = dx / L * W / 2;
      const ex = dx / L * W / 2, ey = dy / L * W / 2; x0 -= ex; y0 -= ey; x1 += ex; y1 += ey;
      const b = [[x0 + nx, y0 + ny], [x1 + nx, y1 + ny], [x1 - nx, y1 - ny], [x0 - nx, y0 - ny]];
      const lo = b.map(([x, y]) => [x, y, T]), hi = b.map(([x, y]) => [x, y, T + H]);
      quad(hi[0], hi[1], hi[2], hi[3]); quad(lo[3], lo[2], lo[1], lo[0]);
      for (let j = 0; j < 4; j++) quad(lo[j], lo[(j + 1) % 4], hi[(j + 1) % 4], hi[j]);
    };
    const toMM = ([x, y]) => [(x - 100) * k, (100 - y) * k];
    const pts = sigilParts(intention()).pts.map(toMM);
    for (let i = 1; i < pts.length; i++) bar(pts[i - 1][0], pts[i - 1][1], pts[i][0], pts[i][1]);
    const rr = 92 * k;
    for (let i = 0; i < 48; i++) { const a0 = i / 48 * 2 * Math.PI, a1 = (i + 1) / 48 * 2 * Math.PI; bar(rr * Math.cos(a0), rr * Math.sin(a0), rr * Math.cos(a1), rr * Math.sin(a1)); }
    if (pts.length) { const [cx, cy] = pts[0]; for (let i = 0; i < 16; i++) { const a0 = i / 16 * 2 * Math.PI, a1 = (i + 1) / 16 * 2 * Math.PI, r = 9 * k; bar(cx + r * Math.cos(a0), cy + r * Math.sin(a0), cx + r * Math.cos(a1), cy + r * Math.sin(a1)); } }
    const f = n => n.toFixed(4);
    const stl = `solid power_sigil\n${tris.map(([a, b, c]) => `facet normal 0 0 0\nouter loop\nvertex ${a.map(f).join(' ')}\nvertex ${b.map(f).join(' ')}\nvertex ${c.map(f).join(' ')}\nendloop\nendfacet`).join('\n')}\nendsolid power_sigil\n`;
    save(new Blob([stl], { type: 'model/stl' }), `power-sigil-${slug()}.stl`);
  };
  $$('[data-go]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); location.hash = '#shop'; const b = document.getElementById(a.dataset.go);
    setTimeout(() => { $('#s-text').scrollIntoView({ behavior: 'smooth', block: 'center' }); b.focus(); }, 60); }));

  // test hooks, read by the headful check
  window.ScrungleTech = { reduce, sigilParts, sigilSVG, show, BOOKS, PROMPTS, TRACKS };
})();
