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
  const draw = () => {
    const list = favs();
    root.replaceChildren();
    if (!list.length) {
      root.append(el('p', 'wk-da-empty', T('Aucun favori pour le moment. Ajoutez une fiche avec l’étoile ☆ à côté de son titre.', 'No favourites yet. Add a page with the ☆ star next to its title.')));
      return;
    }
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
  document.addEventListener('wk-da-favs', draw);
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
