/* Étape 22 (t564u/t565u) : fonctions de la maquette 00 — cloche (vraies actualités et guides datés,
   « Nouveau » mémorisé dans localStorage), menu compte (vrai /account/ du forum) et favoris (étoile, localStorage,
   page « Mes favoris »). Aucun cookie, aucun appel tiers, aucune donnée inventée. */
const ROOT = new URL('.', import.meta.url);
const V = '491e37';
const lang = (document.documentElement.lang || 'fr').toLowerCase().startsWith('en') ? 'en' : 'fr';
const T = (fr, en) => (lang === 'en' ? en : fr);
const FAV_KEY = 'wk-da-favoris';
const SEEN_KEY = 'wk-da-vu';
const NS = 'http://www.w3.org/2000/svg';
const ICON = {
  bell: '<path d="M6 16.5V11a6 6 0 1 1 12 0v5.5l1.5 2h-15z"/><path d="M10 20.5a2.2 2.2 0 0 0 4 0"/>',
  user: '<circle cx="12" cy="8.5" r="3.8"/><path d="M4.8 20c1.2-3.6 4-5.4 7.2-5.4s6 1.8 7.2 5.4"/>',
  star: '<path d="m12 3.6 2.6 5.3 5.8.8-4.2 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8-4.2-4.1 5.8-.8z"/>',
};
function svg(name) {
  const s = document.createElementNS(NS, 'svg');
  s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true'); s.setAttribute('focusable', 'false');
  s.innerHTML = ICON[name];
  return s;
}
function el(tag, cls, text) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text != null) n.textContent = text;
  return n;
}
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* stockage indisponible */ } },
};
const getJSON = (name) => fetch(new URL(name + '?v=' + V, ROOT).href, { credentials: 'same-origin' }).then((r) => (r.ok ? r.json() : [])).catch(() => []);
const fmtDate = (iso) => { try { return new Date(iso + 'T12:00:00').toLocaleDateString(lang === 'en' ? 'en-GB' : 'fr-FR', { day: 'numeric', month: 'short', year: 'numeric' }); } catch { return iso; } };

/* ---------- popovers de l'en-tête ---------- */
const pops = [];
function popover(id, btn, panel) {
  btn.setAttribute('aria-expanded', 'false');
  btn.setAttribute('aria-controls', id);
  panel.id = id; panel.hidden = true;
  const set = (open) => { panel.hidden = !open; btn.setAttribute('aria-expanded', String(open)); btn.classList.toggle('is-open', open); };
  btn.addEventListener('click', (e) => { e.stopPropagation(); const open = panel.hidden; pops.forEach((p) => p(false)); set(open); if (open) btn.dispatchEvent(new CustomEvent('wk-da-open')); });
  panel.addEventListener('click', (e) => e.stopPropagation());
  pops.push(set);
  return set;
}
document.addEventListener('click', () => pops.forEach((p) => p(false)));
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') pops.forEach((p) => p(false)); });

async function buildBell(tools, before) {
  const wrap = el('div', 'wk-da-pop wk-da-bell');
  const btn = el('button', 'wk-da-icobtn');
  btn.type = 'button';
  btn.append(svg('bell'), el('span', 'visually-hidden', T('Notifications : dernières actualités', 'Notifications: latest news')));
  const badge = el('span', 'wk-da-badge'); badge.hidden = true; badge.setAttribute('aria-hidden', 'true');
  btn.append(badge);
  const panel = el('div', 'wk-da-popover');
  panel.setAttribute('role', 'region');
  panel.setAttribute('aria-label', T('Dernières actualités et mises à jour', 'Latest news and updates'));
  wrap.append(btn, panel);
  tools.insertBefore(wrap, before);
  popover('wk-da-bell-panel', btn, panel);
  const [news, guides] = await Promise.all([getJSON(`data/da-actualites-${lang}.json`), getJSON(`data/da-guides-${lang}.json`)]);
  const items = [...news.map((n) => ({ ...n, k: n.c || T('Actualité', 'News') })), ...guides.filter((g) => g.d).map((g) => ({ ...g, k: T('Guide', 'Guide') }))]
    .sort((a, b) => (b.d || '').localeCompare(a.d || '')).slice(0, 8);
  const latest = items[0]?.d || '';
  let seen = store.get(SEEN_KEY, null);
  if (!seen && latest) { const d = new Date(latest + 'T12:00:00'); d.setDate(d.getDate() - 7); seen = d.toISOString().slice(0, 10); }
  const fresh = items.filter((i) => i.d && i.d > (seen || '')).length;
  if (fresh) { badge.hidden = false; badge.textContent = fresh > 9 ? '9+' : String(fresh); btn.querySelector('.visually-hidden').textContent += T(` (${fresh} nouveau${fresh > 1 ? 'x' : ''})`, ` (${fresh} new)`); }
  const h = el('p', 'wk-da-pop-title', T('Actualités et mises à jour', 'News and updates'));
  const ul = el('ul', 'wk-da-pop-list');
  for (const i of items) {
    const li = el('li');
    const a = el('a'); a.href = i.u;
    const top = el('span', 'wk-da-pop-meta');
    top.append(el('span', 'wk-da-pop-cat', i.k));
    if (i.d && i.d > (seen || '')) top.append(el('span', 'wk-da-new', T('Nouveau', 'New')));
    const tm = el('time', null, i.d ? fmtDate(i.d) : ''); if (i.d) tm.dateTime = i.d;
    top.append(tm);
    a.append(top, el('span', 'wk-da-pop-t', i.t));
    li.append(a); ul.append(li);
  }
  if (!items.length) ul.append(el('li', 'wk-da-pop-empty', T('Aucune actualité disponible.', 'No news available.')));
  const all = el('a', 'wk-da-pop-all', T('Voir toutes les actualités →', 'See all news →'));
  all.href = `/${lang}/${lang === 'en' ? 'news' : 'actualites'}/`;
  panel.append(h, ul, all);
  btn.addEventListener('wk-da-open', () => { if (latest) store.set(SEEN_KEY, latest); badge.hidden = true; });
}

function buildAccount(tools, before) {
  const wrap = el('div', 'wk-da-pop wk-da-account');
  const btn = el('button', 'wk-da-icobtn');
  btn.type = 'button';
  btn.append(svg('user'), el('span', 'visually-hidden', T('Compte et favoris', 'Account and favourites')));
  const panel = el('div', 'wk-da-popover is-small');
  const ul = el('ul', 'wk-da-pop-list is-menu');
  const add = (href, label, icon, community) => {
    const li = el('li'); const a = el('a'); a.href = href;
    if (community) a.setAttribute('data-community-link', '');
    a.append(svg(icon), el('span', null, label)); li.append(a); ul.append(li);
  };
  add('/account/', T('Mon compte (connexion Discord)', 'My account (Discord sign-in)'), 'user', true);
  add(`/${lang}/${lang === 'en' ? 'favourites' : 'favoris'}/`, T('Mes favoris', 'My favourites') + ` (${store.get(FAV_KEY, []).length})`, 'star');
  panel.append(ul);
  wrap.append(btn, panel);
  tools.insertBefore(wrap, before);
  popover('wk-da-account-panel', btn, panel);
}

/* ---------- favoris ---------- */
const favs = () => store.get(FAV_KEY, []);
function isFav(u) { return favs().some((f) => f.u === u); }
function toggleFav(item) {
  let list = favs();
  if (list.some((f) => f.u === item.u)) list = list.filter((f) => f.u !== item.u);
  else list.unshift({ ...item, ts: new Date().toISOString().slice(0, 10) });
  store.set(FAV_KEY, list.slice(0, 200));
  document.dispatchEvent(new CustomEvent('wk-da-favs'));
}
function starButton(item) {
  const b = el('button', 'wk-da-star');
  b.type = 'button';
  const lab = el('span', 'visually-hidden');
  b.append(svg('star'), lab);
  const sync = () => {
    const on = isFav(item.u);
    b.setAttribute('aria-pressed', String(on));
    b.classList.toggle('is-on', on);
    lab.textContent = on ? T(`Retirer « ${item.t} » des favoris`, `Remove “${item.t}” from favourites`) : T(`Ajouter « ${item.t} » aux favoris`, `Add “${item.t}” to favourites`);
  };
  b.addEventListener('click', (e) => { e.preventDefault(); toggleFav(item); });
  document.addEventListener('wk-da-favs', sync);
  sync();
  return b;
}
function addPageStar() {
  if (document.body.classList.contains('is-home') || document.body.classList.contains('community')) return;
  if (document.querySelector('[data-wk-da-favoris]')) return;
  const h1 = document.querySelector('main h1');
  if (!h1 || h1.querySelector('.wk-da-star')) return;
  const u = location.pathname.replace(/index\.html$/, '');
  const kicker = document.querySelector('main .v2-kicker, main .v2-crumbs li:nth-last-child(2) a');
  const item = { u, t: h1.textContent.replace(/\s+/g, ' ').trim(), c: kicker ? kicker.textContent.trim() : '' };
  const star = starButton(item);
  star.classList.add('wk-da-star-page');
  h1.after(star);
  const band = document.querySelector('.wk-da-band-title');
  if (band && !band.querySelector('.wk-da-star')) { const s2 = starButton(item); s2.classList.add('wk-da-star-band'); band.append(s2); }
}
function starQuickSheet() {
  document.querySelectorAll('[data-wk-da-fav-target]').forEach((box) => {
    if (box.querySelector('.wk-da-star')) return;
    const item = { u: box.getAttribute('data-wk-da-fav-target'), t: box.getAttribute('data-wk-da-fav-title') || '', c: box.getAttribute('data-wk-da-fav-cat') || '' };
    box.append(starButton(item));
  });
}
function renderFavPage() {
  const root = document.querySelector('[data-wk-da-favoris]');
  if (!root) return;
  const emptyBox = root.querySelector('.wk-da-empty');
  const cats = document.querySelector('[data-wk-da-favcats]');
  const countEl = document.querySelector('[data-wk-da-favcount]');
  let only = '';
  const draw = () => {
    const all = favs();
    const list = only ? all.filter((f) => (f.c || '\u0000') === only) : all;
    root.querySelector('.wk-da-favlist')?.remove();
    if (countEl) countEl.textContent = `(${all.length})`;
    if (cats) {
      const by = {};
      all.forEach((f) => { const c = f.c || ''; by[c] = (by[c] || 0) + 1; });
      cats.replaceChildren();
      const mk = (val, label, n) => {
        const li = el('li');
        const b = el('button', 'wk-da-sidelink' + (only === val ? ' is-current' : ''));
        b.type = 'button';
        b.setAttribute('aria-pressed', String(only === val));
        b.append(el('span', null, `${label} (${n})`), el('span', 'wk-da-chev'));
        b.addEventListener('click', () => { only = val; draw(); });
        li.append(b); cats.append(li);
      };
      if (all.length) mk('', T('Tous les favoris', 'All favourites'), all.length);
      Object.entries(by).sort((a, b) => b[1] - a[1]).forEach(([c, n]) => mk(c || '\u0000', c || T('Sans catégorie', 'Uncategorised'), n));
    }
    if (emptyBox) emptyBox.hidden = list.length > 0;
    if (!list.length) return;
    const ul = el('ul', 'wk-da-favlist');
    for (const f of list) {
      const li = el('li', 'wk-da-favitem');
      const a = el('a'); a.href = f.u;
      a.append(el('strong', null, f.t), el('span', null, [f.c, f.ts ? T('ajouté le ', 'added ') + fmtDate(f.ts) : ''].filter(Boolean).join(' · ')));
      li.append(a, starButton(f));
      ul.append(li);
    }
    root.append(ul);
  };
  document.addEventListener('wk-da-favs', () => { if (only && !favs().some((f) => (f.c || '\u0000') === only)) only = ''; draw(); });
  draw();
}

function init() {
  const header = document.querySelector('[data-wk-header]');
  const tools = header?.querySelector('.wk-tools');
  if (tools && !tools.querySelector('.wk-da-bell')) {
    const first = tools.firstElementChild;
    buildBell(tools, first);
    buildAccount(tools, first);
  }
  addPageStar();
  starQuickSheet();
  renderFavPage();
  if (document.querySelector('[data-wk-da-wloot],[data-wk-da-profs],[data-wk-da-farm]')) import('./wk-da-lot5.js?v=' + V);
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();

/* ---------- aperçu Atlas de l'accueil : zoom (+/−) ; les cases de la légende filtrent en CSS (:has) ---------- */
document.querySelectorAll('[data-wk-da-map]').forEach((map) => {
  const inner = map.querySelector('[data-wk-da-zoom]');
  const set = (d) => { const z = Math.min(3, Math.max(1, Number(inner.dataset.wkDaZoom || 1) + d)); inner.dataset.wkDaZoom = String(z); };
  map.querySelector('[data-wk-da-zoom-in]')?.addEventListener('click', () => set(1));
  map.querySelector('[data-wk-da-zoom-out]')?.addEventListener('click', () => set(-1));
});

/* ---------- lot 3 : panneaux « Fiche rapide » des pages 02 (atlas) et 03 (recherche) ---------- */
// 02 : la carte de l'atlas (wk-atlas.mjs) est déplacée dans le panneau de droite ; aucune donnée ajoutée.
const atlasQuick = document.querySelector('[data-wk-da-atlas-quick]');
if (atlasQuick) {
  const move = () => {
    const card = document.querySelector('#wk-atlas-root .wk-map-card');
    if (!card) return false;
    atlasQuick.after(card);
    card.classList.add('is-da-quick');
    return true;
  };
  if (!move()) {
    const obs = new MutationObserver(() => { if (move()) obs.disconnect(); });
    const root = document.getElementById('wk-atlas-root');
    if (root) obs.observe(root, { childList: true, subtree: true });
  }
}
// 03 : aperçu du résultat survolé ou sélectionné (texte repris du résultat lui-même).
const preview = document.querySelector('[data-wk-da-preview]');
if (preview) {
  const empty = Array.from(preview.childNodes);
  let current = null;
  const show = (link) => {
    if (!link || link === current) return;
    current = link;
    const box = document.createElement('div');
    box.className = 'wk-da-quick';
    const copy = link.cloneNode(true);
    copy.removeAttribute('id');
    copy.removeAttribute('role');
    copy.removeAttribute('aria-selected');
    copy.querySelectorAll('[id]').forEach((n) => n.removeAttribute('id'));
    copy.className = 'wk-da-quick-item';
    copy.tabIndex = -1;
    const open = document.createElement('a');
    open.className = 'wk-da-outline wk-da-quick-open';
    open.href = link.href;
    open.textContent = T('Ouvrir la fiche →', 'Open the page →');
    box.append(copy, open);
    preview.replaceChildren(box);
  };
  const reset = () => { current = null; preview.replaceChildren(...empty); };
  const results = document.getElementById('wk-search-results');
  if (results) {
    results.addEventListener('mouseover', (e) => show(e.target.closest('[role="option"]')));
    results.addEventListener('focusin', (e) => show(e.target.closest('[role="option"]')));
    new MutationObserver(() => {
      const sel = results.querySelector('[role="option"][aria-selected="true"]') || results.querySelector('[role="option"]');
      if (sel) show(sel); else reset();
    }).observe(results, { childList: true, subtree: true, attributes: true, attributeFilter: ['aria-selected'] });
  }
}

/* ---------- lot 4 : 05 bestiaire (catalogue par zone, données réelles data/zones/*-bestiaire.json) ---------- */
const best = document.querySelector('[data-wk-da-bestiary]');
if (best) {
  const L = best.dataset.lang === 'en' ? 'en' : 'fr';
  const base = best.dataset.data;
  const sel = best.querySelector('[data-wk-da-bzone]');
  const grid = best.querySelector('[data-wk-da-bgrid]');
  const status = best.querySelector('[data-wk-da-bstatus]');
  const more = best.querySelector('[data-wk-da-bmore]');
  const detail = best.querySelector('[data-wk-da-bdetail]');
  const emptyDetail = Array.from(detail.childNodes);
  const placeholders = Array.from(grid.childNodes);
  const filters = new Set();
  const ROLE = { fr: { giver: 'Donneur de quête', ender: 'Fin de quête', vendor: 'Vendeur', dropper: 'Butin', target: 'Cible de quête' },
    en: { giver: 'Quest giver', ender: 'Quest ender', vendor: 'Vendor', dropper: 'Loot', target: 'Quest target' } }[L];
  const ND = T('Non documenté', 'Not documented');
  let data = null; let list = []; let shown = 0;
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const nm = (o) => (o && o.name && (o.name[L] || o.name.fr || o.name.en)) || ND;
  const lvl = (n) => (n.levelMin == null ? ND : (n.levelMax && n.levelMax !== n.levelMin ? `${n.levelMin}–${n.levelMax}` : String(n.levelMin)));
  const pct = (v) => `${String(v).replace('.', L === 'fr' ? ',' : '.')} %`;
  const match = (n) => {
    for (const f of filters) {
      const [k, v] = f.split(':');
      if (k === 'rank' && String(n.rank) !== v) return false;
      if (k === 'role' && !(n.roles || []).includes(v)) return false;
      if (k === 'loot' && !(n.lootOfficial && n.lootOfficial.length)) return false;
    }
    return true;
  };
  const showDetail = (n, btn) => {
    grid.querySelectorAll('.wk-da-bcard.is-current').forEach((b) => b.classList.remove('is-current'));
    if (btn) btn.classList.add('is-current');
    const box = el('div', 'wk-da-quick');
    box.append(el('strong', 'wk-da-quick-name', nm(n)));
    const dl = el('dl', 'wk-da-dl');
    const row = (k, v) => { dl.append(el('dt', '', k), el('dd', '', v)); };
    row(T('Niveau', 'Level'), lvl(n));
    row(T('Rang', 'Rank'), (n.rankLabel && n.rankLabel[L]) || ND);
    row(T('Rôles', 'Roles'), (n.roles || []).map((r) => ROLE[r] || r).join(', ') || ND);
    const loc = n.locations && n.locations[0];
    row(T('Coordonnées', 'Coordinates'), loc ? `${pct(loc.x).replace(' %', '')} · ${pct(loc.y).replace(' %', '')}${n.locationCount > 1 ? T(` (${n.locationCount} points)`, ` (${n.locationCount} spots)`) : ''}` : ND);
    box.append(dl);
    const loot = (n.lootOfficial || []).slice().sort((a, b) => (b.chance ?? -1) - (a.chance ?? -1));
    const tb = el('div', 'wk-da-loottable');
    const head = el('p', 'wk-da-lt-head'); head.append(el('span', '', T('Objet', 'Item')), el('span', '', T('Taux documenté', 'Documented rate')));
    tb.append(head);
    if (!loot.length) tb.append(el('p', 'wk-da-empty-p', T('Butin officiel : Non documenté', 'Official loot: Not documented')));
    for (const l of loot.slice(0, 10)) {
      const it = data.items && data.items[l.itemId];
      const r = el('p', 'wk-da-lt-row');
      const href = it && it.href && it.href[L];
      const a = el(href ? 'a' : 'span', 'wk-da-loot-n', nm(it));
      if (href) a.href = href;
      if (it && it.quality != null) a.dataset.q = String(it.quality);
      r.append(a, el('span', 'wk-da-loot-r', l.chance == null ? ND : pct(l.chance)));
      tb.append(r);
    }
    box.append(tb);
    const href = n.href && n.href[L];
    if (href) { const a = el('a', 'wk-da-outline wk-da-quick-open', T('Ouvrir la fiche →', 'Open the page →')); a.href = href; box.append(a); }
    else box.append(el('p', 'wk-da-empty-p', T('Fiche encyclopédique : Non documenté', 'Encyclopedia page: Not documented')));
    detail.replaceChildren(box);
  };
  const card = (n) => {
    const b = el('button', 'wk-da-bcard'); b.type = 'button';
    if (n.rank != null) b.dataset.rank = String(n.rank);
    b.append(el('span', 'wk-da-bcard-pic'), el('strong', '', nm(n)), el('span', '', `${T('Niv.', 'Lvl')} ${lvl(n)} · ${(n.rankLabel && n.rankLabel[L]) || ND}`));
    b.addEventListener('click', () => showDetail(n, b));
    return b;
  };
  const render = (reset) => {
    if (!data) return;
    if (reset) { list = data.npcs.filter(match).sort((a, b) => nm(a).localeCompare(nm(b), L)); shown = 0; grid.replaceChildren(); }
    const frag = document.createDocumentFragment();
    list.slice(shown, shown + 40).forEach((n) => frag.append(card(n)));
    shown = Math.min(list.length, shown + 40);
    grid.append(frag);
    status.textContent = T(`${list.length} sur ${data.npcs.length} créatures et PNJ documentés`, `${list.length} of ${data.npcs.length} documented creatures and NPCs`);
    more.hidden = shown >= list.length;
    more.textContent = T(`Afficher plus (${list.length - shown})`, `Show more (${list.length - shown})`);
  };
  sel.addEventListener('change', async () => {
    if (!sel.value) { data = null; grid.replaceChildren(...placeholders); status.textContent = ''; more.hidden = true; detail.replaceChildren(...emptyDetail); return; }
    status.textContent = T('Chargement…', 'Loading…');
    try {
      const res = await fetch(base + sel.value + '?v=491e37', { credentials: 'same-origin' });
      data = await res.json();
      detail.replaceChildren(...emptyDetail);
      render(true);
    } catch { status.textContent = T('Données indisponibles.', 'Data unavailable.'); }
  });
  best.querySelectorAll('[data-wk-da-bf]').forEach((b) => b.addEventListener('click', () => {
    const f = b.dataset.wkDaBf;
    if (filters.has(f)) filters.delete(f); else filters.add(f);
    b.setAttribute('aria-pressed', filters.has(f) ? 'true' : 'false');
    render(true);
  }));
  more.addEventListener('click', () => render(false));
}

/* ---------- lot 4 : 13 actualités, filtre par catégorie réelle (?cat=) sur la liste existante ---------- */
const newsList = document.querySelector('.wk-news-list');
if (newsList && document.querySelector('.wk-da-layout.is-news')) {
  const links = document.querySelectorAll('.wk-da-layout.is-news [data-wk-da-cat]');
  const apply = (cat) => {
    newsList.querySelectorAll(':scope > li').forEach((li) => {
      const c = li.querySelector('.wk-ds-cat')?.textContent.trim() || '';
      li.hidden = !!cat && c !== cat;
    });
    document.querySelectorAll('.wk-da-layout.is-news .wk-da-sidelink').forEach((a) => {
      const on = a.dataset.wkDaCat !== undefined && a.dataset.wkDaCat === cat;
      a.classList.toggle('is-current', on);
      if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
  };
  links.forEach((a) => a.addEventListener('click', (e) => {
    e.preventDefault();
    const cat = a.dataset.wkDaCat || '';
    history.replaceState(null, '', cat ? `?cat=${encodeURIComponent(cat)}#articles` : location.pathname);
    apply(cat);
    if (cat) document.getElementById('articles')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }));
  apply(new URLSearchParams(location.search).get('cat') || '');
}
