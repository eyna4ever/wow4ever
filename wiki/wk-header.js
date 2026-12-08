
(function injectEliteEncyCss() {
  if (document.getElementById("wk-ency-css") || document.querySelector('link[href*="wk-ency.css"]') || document.querySelector('link[href*="wk-site.css"]')) return;  /* étape 22 : feuille unique */
  /* Étape 11 : feuilles d'index seulement. Recherche / raretés / tableaux sont dans wk-design.css. */
  if (!document.body || !document.body.classList.contains("wk-elite-ency")) return;
  const link = document.createElement("link");
  link.id = "wk-ency-css";
  link.rel = "stylesheet";
  try { link.href = new URL("wk-ency.css?v=491e21", import.meta.url).href; }
  catch { link.href = "/wk-ency.css?v=491e21"; }
  document.head.appendChild(link);
})();

(function injectEliteFicheCss() {
  if (document.getElementById("wk-fiche-css") || document.querySelector('link[href*="wk-fiche.css"]')) return;
  if (!document.body) return;
  const need = document.body.classList.contains("wk-elite-fiche")
    || document.querySelector(".v39-layout.is-entry, .wk-pilot-zone, .wk-loot");
  if (!need) return;
  if (document.querySelector('link[href*="wk-site.css"]')) { document.body.classList.add("wk-css-fiche"); return; }  /* étape 22 : feuille unique, portée fiche */
  const link = document.createElement("link");
  link.id = "wk-fiche-css";
  link.rel = "stylesheet";
  try { link.href = new URL("wk-fiche.css?v=491e34", import.meta.url).href; }
  catch { link.href = "/wk-fiche.css?v=491e34"; }
  document.head.appendChild(link);
})();

/**
 * Wowkipedia shared header behaviour (lots L1/L1b): mega-menu disclosures, mobile accordion drawer and search overlay.
 * Progressive enhancement: without JavaScript the menu stays a plain list and the magnifier links to the
 * home search. No inline script/style, no network request other than the same-origin search-index.json and, once the reader
 * types, search-detail-fr.json / search-detail-en.json, plus a prefix chunk of assets/search/ (v49: full catalog, lazy-loaded).
 */
import {prepareSearch, searchPrepared, entryTitle, localized, normalizeQuery, detailSnippet, prepareDetails, searchDetails, attachRelations, relatedSuggestions} from './ui-core.mjs?v=491e07';  // v42c: versioned URL (no stale module after an update)
import {searchCatalog, atlasHref} from './wk-search-catalog.mjs?v=fiche01-cache-v1';


const HEADER_V = '491e08';
const headerAsset = name => {
  const u = new URL('./assets/header/' + name, import.meta.url);
  u.searchParams.set('v', HEADER_V);
  return u.href;
};

/* Étape 12 : droits des écussons/panorama à vérifier. true = art actuel (défaut).
   false = n’injecte ni panorama, ni écussons Alliance/Horde, ni logo-w (pages wiki).
   Le forum (body.community) ignore l’art élite ; il prend l’en-tête DA (étape 22, lot 4). Ne pas changer ici sans un Oui de Mathieu. */
const ELITE_HEADER_ART = true;
const DA_HEADER = true;  /* étape 22 : maquettes autorisées par Mathieu (t562u/t563u) */

/* Étape 21 : au rafraîchissement / retour, un scroll résiduel (souvent
   quelques pixels, parfois proche de la hauteur de l’en-tête, puis il
   se résorbe vers 0 en ~150 ms) glisse le contenu sous l’en-tête sticky.
   On ne corrige que ce micro-écart ; un vrai rétablissement de scroll
   (page lue plus bas) est conservé. */
function settleResidualScroll() {
  if (location.hash) return;
  const el = document.querySelector('[data-wk-header]');
  const limit = Math.max(32, Math.round((el && el.getBoundingClientRect().height) || 72));
  if (window.scrollY > 0 && window.scrollY < limit) {
    // v2.css met scroll-behavior:smooth sur html : un scrollTo(0) s’animait
    // encore 150 ms, d’où le flash « on voit dessous ».
    const root = document.documentElement;
    const prev = root.style.scrollBehavior;
    root.style.scrollBehavior = 'auto';
    root.scrollTop = 0;
    if (document.body) document.body.scrollTop = 0;
    window.scrollTo(0, 0);
    root.style.scrollBehavior = prev;
  }
}
function scheduleResidualScrollSettle() {
  settleResidualScroll();
  requestAnimationFrame(() => { settleResidualScroll(); requestAnimationFrame(settleResidualScroll); });
  for (const ms of [0, 16, 50, 100]) setTimeout(settleResidualScroll, ms);
}

function enhanceEliteHeader(header) {
  if (!ELITE_HEADER_ART) return;
  if (!header || header.dataset.wkEliteArt === '1') return;
  if (!DA_HEADER && document.body?.classList.contains('community')) return;  /* étape 22 lot 4 : le forum prend l’en-tête DA (maquette 14) */
  const bar = header.querySelector('.wk-bar');
  const brand = header.querySelector('.wk-brand');
  if (!bar || !brand) return;
  header.dataset.wkEliteArt = '1';
  /* Étape 22 (t564u) : en-tête de la maquette 00. Logo à gauche dans la barre ;
     panorama et blasons passent dans le bandeau titre (.wk-da-band, CSS). */
  if (DA_HEADER) {
    header.classList.add('is-da');
    /* forum (gabarit v2) : la navigation passe après la barre, comme dans l’en-tête du wiki */
    const navIn = bar.querySelector(':scope > .wk-nav');
    if (navIn) bar.after(navIn);
    const langIn = header.querySelector('.wk-lang > span[aria-hidden="true"]:not(.v39-seg)');
    if (langIn) { langIn.className = 'v39-seg'; langIn.replaceChildren(Object.assign(document.createElement('b'), { textContent: 'FR' }), Object.assign(document.createElement('span'), { textContent: 'EN' })); }
    if (brand.querySelector('.wk-da-logo')) { const h0 = header.querySelector('.wk-heroes'); if (h0) h0.hidden = true; return; }
    const heroesDa = header.querySelector('.wk-heroes');
    if (heroesDa) heroesDa.hidden = true;
    const logoDa = document.createElement('picture');
    logoDa.className = 'wk-logo wk-da-logo';
    logoDa.setAttribute('aria-hidden', 'true');
    const srcDa = document.createElement('source');
    srcDa.type = 'image/webp';
    srcDa.srcset = new URL('./assets/da-maquettes/logo-w.webp', import.meta.url).href;
    const imgDa = document.createElement('img');
    imgDa.src = new URL('./assets/da-maquettes/logo-w.png', import.meta.url).href;
    imgDa.width = 64; imgDa.height = 64; imgDa.alt = ''; imgDa.decoding = 'async';
    logoDa.append(srcDa, imgDa);
    brand.insertBefore(logoDa, brand.firstChild);
    return;
  }
  header.classList.add('is-elite-art');

  const heroes = header.querySelector('.wk-heroes');
  if (heroes) {
    heroes.hidden = true;
    heroes.setAttribute('aria-hidden', 'true');
  }

  const pic = (webp, png, width, height, className, fetchPriority) => {
    const picture = document.createElement('picture');
    const source = document.createElement('source');
    source.type = 'image/webp';
    source.srcset = webp;
    const img = document.createElement('img');
    img.src = png;
    img.width = width;
    img.height = height;
    img.alt = '';
    img.decoding = 'async';
    img.className = className;
    if (fetchPriority) img.fetchPriority = fetchPriority;
    picture.append(source, img);
    return picture;
  };

  const panorama = document.createElement('div');
  panorama.className = 'wk-header-panorama';
  panorama.setAttribute('aria-hidden', 'true');
  const panPic = pic(
    headerAsset('panorama-alliance-horde.webp'),
    headerAsset('panorama-alliance-horde.png'),
    2172, 178, 'wk-header-panorama-img', 'low'
  );
  panorama.append(panPic);
  header.insertBefore(panorama, bar);
  panPic.querySelector('img').addEventListener('load', () => {
    window.dispatchEvent(new Event('resize'));
  }, {once: true});

  const crest = (name, cls, w, h) => {
    const el = pic(headerAsset(name + '.webp'), headerAsset(name + '.png'), w, h, 'wk-crest-img');
    el.className = 'wk-crest ' + cls;
    el.setAttribute('aria-hidden', 'true');
    return el;
  };
  const alliance = crest('ecusson-alliance', 'wk-crest-alliance', 182, 225);
  const horde = crest('ecusson-horde', 'wk-crest-horde', 175, 217);
  const logo = pic(headerAsset('logo-w.webp'), headerAsset('logo-w.png'), 188, 161, 'wk-logo-w');
  logo.className = 'wk-logo';
  logo.setAttribute('aria-hidden', 'true');
  brand.insertBefore(logo, brand.firstChild);

  const search = bar.querySelector('.wk-search-open, .v39-search');
  const tools = bar.querySelector('.wk-tools');
  const left = document.createElement('div');
  left.className = 'wk-art-side wk-art-left';
  const right = document.createElement('div');
  right.className = 'wk-art-side wk-art-right';
  left.append(alliance);
  if (search) left.append(search);
  if (tools) right.append(tools);
  right.append(horde);
  bar.insertBefore(left, brand);
  bar.append(right);
}

/* Étape 11 : plus de préchargement du panorama décoratif (fetchpriority=low). */


function decorateResult(link, {thumb, category, type} = {}, indexURL) {
  link.setAttribute('role', 'option');
  if (category) link.dataset.cat = category;
  if (type) link.dataset.type = type;
  // Étape 06 : icônes fonctionnelles seulement (pas de vignette d'ambiance).
  const ico = document.createElement('span');
  ico.className = 'wk-result-ico';
  ico.setAttribute('aria-hidden', 'true');
  if (type) ico.dataset.type = type;
  if (category) ico.dataset.cat = category;
  link.prepend(ico);
}

function syncCombobox(input, resultsEl, open) {
  if (!input) return;
  input.setAttribute('aria-expanded', open ? 'true' : 'false');
  const active = resultsEl?.querySelector('a:focus, [role="option"][aria-selected="true"]');
  if (active?.id) input.setAttribute('aria-activedescendant', active.id);
  else input.removeAttribute('aria-activedescendant');
}


const header = document.querySelector('[data-wk-header]');
if (header && !header.dataset.wkReady) {
  enhanceEliteHeader(header);
  header.dataset.wkReady = '1';
  const lang = header.dataset.lang === 'en' ? 'en' : 'fr';
  const t = (fr, en) => lang === 'en' ? en : fr;
  const nav = header.querySelector('#wk-nav');
  const burger = header.querySelector('#wk-menu-toggle');
  const tops = [...header.querySelectorAll('.wk-has-panel > .wk-top')];
  const mobile = window.matchMedia('(max-width: 1220px)')  /* same breakpoint as site.css (drawer) */;
  header.classList.add('is-enhanced');
  scheduleResidualScrollSettle();
  /* Étape 19 : la nav v13 remplace le menu après coup ; ne pas écrire sur des nœuds
     détachés ou des panneaux absents (sinon closePanels lance et l’overlay recherche ne s’ouvre pas). */
  if (burger) burger.hidden = false;

  const panelOf = button => document.getElementById(button.getAttribute('aria-controls'));
  const setPanel = (button, open) => {
    if (!button || !button.isConnected) return;
    button.setAttribute('aria-expanded', String(open));
    const panel = panelOf(button);
    if (panel) panel.hidden = !open;
    button.parentElement?.classList.toggle('is-open', open);
  };
  const closePanels = except => tops.forEach(button => { if (button !== except) setPanel(button, false); });
  const setDrawer = open => {
    if (open) header.style.setProperty('--wk-bar', `${Math.round(header.getBoundingClientRect().bottom)}px`);
    if (burger) {
      burger.setAttribute('aria-expanded', String(open));
      const lab = burger.querySelector('.visually-hidden');
      if (lab) lab.textContent = open ? t('Fermer le menu', 'Close menu') : t('Menu', 'Menu');
    }
    nav?.classList.toggle('is-open', open);
    document.documentElement.classList.toggle('wk-drawer-open', open);
    if (!open) closePanels();
  };
  if (burger) {
    const lab = burger.querySelector('.visually-hidden');
    if (lab) lab.textContent = t('Menu', 'Menu');
  }

  tops.forEach(button => {
    button.addEventListener('click', () => {
      const open = button.getAttribute('aria-expanded') !== 'true';
      // Desktop mega-menu and mobile accordion alike: one panel open at a time.
      closePanels(button);
      setPanel(button, open);
    });
  });
  burger?.addEventListener('click', () => setDrawer(burger.getAttribute('aria-expanded') !== 'true'));
  mobile.addEventListener?.('change', () => { setDrawer(false); closePanels(); });

  // Escape closes the innermost open layer and returns focus to its trigger.
  header.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    const open = tops.find(button => button.getAttribute('aria-expanded') === 'true');
    if (open) { setPanel(open, false); open.focus(); event.preventDefault(); return; }
    if (nav.classList.contains('is-open')) { setDrawer(false); burger.focus(); event.preventDefault(); }
  });
  // Desktop: leaving the menu (focus or click elsewhere) closes the open panel.
  header.addEventListener('focusout', event => {
    if (mobile.matches) return;
    tops.forEach(button => { if (!event.relatedTarget || !button.parentElement.contains(event.relatedTarget)) setPanel(button, false); });
  });
  document.addEventListener('click', event => {
    if (!header.contains(event.target)) { closePanels(); if (nav.classList.contains('is-open')) setDrawer(false); }
  });
  // Mobile drawer: keep Tab inside the header while the drawer is open.
  header.addEventListener('keydown', event => {
    if (event.key !== 'Tab' || !mobile.matches || !nav.classList.contains('is-open')) return;
    const items = [burger, ...nav.querySelectorAll('a[href], button')].filter(node => node.offsetParent !== null);
    const first = items[0], last = items[items.length - 1];
    if (event.shiftKey && document.activeElement === first) { last.focus(); event.preventDefault(); }
    else if (!event.shiftKey && document.activeElement === last) { first.focus(); event.preventDefault(); }
  });

  // ---- v42b / elite-04: arriving on an anchor opens any parent <details>, marks the hit and keeps it in view ----------
  const reveal = () => {
    let id = '';
    try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    const target = id && document.getElementById(id);
    if (!target) return;
    for (let node = target; node; node = node.parentElement) if (node.tagName === 'DETAILS') node.open = true;
    document.querySelectorAll('.wk-hit').forEach(node => node.classList.remove('wk-hit'));
    target.classList.add('wk-hit');
    const place = () => target.scrollIntoView({behavior: 'instant', block: target.tagName === 'DETAILS' || target.offsetHeight > innerHeight / 2 ? 'start' : 'center'});
    place();
    // images and fonts loading above the target move it: keep it in place for 2.5 s, unless the reader scrolls first
    if (typeof ResizeObserver !== 'function') return;
    const watch = new ResizeObserver(place), stop = () => { watch.disconnect(); ['wheel', 'touchstart', 'keydown'].forEach(e => removeEventListener(e, stop)); };
    watch.observe(document.body); ['wheel', 'touchstart', 'keydown'].forEach(e => addEventListener(e, stop, {passive: true}));
    setTimeout(stop, 2500);
  };
  reveal();
  window.addEventListener('hashchange', reveal);
  if (document.readyState !== 'complete') window.addEventListener('load', reveal, {once: true});  // re-centre once images have their size

  // ---- Search overlay -------------------------------------------------------------------------
  const overlay = document.getElementById('wk-search');
  const opener = header.querySelector('[data-wk-search-open]');
  const input = document.getElementById('wk-search-input');
  const results = document.getElementById('wk-search-results');
  const status = document.getElementById('wk-search-status');
  const allLink = document.getElementById('wk-search-all');
  const registry = overlay?.dataset.registry ?? '';
  const preview = overlay?.querySelector('form')?.hasAttribute('data-preview');
  const SEARCH_V = 'fiche01-cache-v1';
  const searchAsset = path => { const u = new URL(path, import.meta.url); u.searchParams.set('v', SEARCH_V); return u; };
  const indexURL = searchAsset('search-index.json');
  const detailURL = searchAsset(`search-detail-${lang}.json`);  // v42b: detailed entries, loaded when the reader types
  let index = null, prepared = null, loading = null, lastFocus = null, timer = 0;
  let details = null, detailLoading = null, dtype = -1, dlimit = 20, dquery = '', pcat = '', pquery = '';

  const getJSON = url => fetch(url, {credentials: 'same-origin'})
    .then(response => response.ok ? response.json() : Promise.reject(new Error(String(response.status))));
  const relURL = searchAsset('search-relations.json');  // v45 mm3: published relations only
  const stampPageCategories = () => {
    if (!details || details.failed || !index || index.failed) return;
    const cats = {};
    for (const entry of index.entries ?? []) {
      const path = localized(entry.url, lang);
      if (path) cats[path] = entry.category;
    }
    for (const page of details.pages ?? []) page.category = cats[page.path] || '';
  };
  const load = () => loading ??= Promise.all([
    getJSON(indexURL),
    getJSON(relURL).catch(() => null),
  ]).then(([data, rels]) => {
    index = data;
    attachRelations(data.entries, rels);
    prepared = prepareSearch(data.entries); // v17: normalized once
    stampPageCategories();
    return data;
  }).catch(() => { index = {categories: [], entries: [], failed: true}; return index; });

  // v17: matched terms in result titles wrapped in <mark> (DOM nodes and textContent only, no HTML parsing).
  const fold = text => text.normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase('en');
  const highlight = (node, text, terms) => {
    const folded = [...text].map(fold).join(''); // same length as text for Latin letters with accents
    const marks = [];
    if (folded.length === text.length) for (const term of terms) { let at = folded.indexOf(term); while (at !== -1 && term) { marks.push([at, at + term.length]); at = folded.indexOf(term, at + term.length); } }
    marks.sort((a, b) => a[0] - b[0]);
    let last = 0;
    for (const [start, end] of marks) {
      if (start < last) continue;
      node.append(text.slice(last, start));
      const mark = document.createElement('mark'); mark.textContent = text.slice(start, end); node.append(mark);
      last = end;
    }
    node.append(text.slice(last));
  };
  const categoryName = id => (index?.categories ?? []).find(item => item[0] === id)?.[lang === 'en' ? 2 : 1] ?? '';
  const synURL = searchAsset('search-synonyms.json');  // v45 mm2: curated FR↔EN aliases + abbreviations
  const loadDetails = () => detailLoading ??= Promise.all([
    getJSON(detailURL),
    getJSON(synURL).catch(() => null),
  ]).then(([data, synonyms]) => { details = prepareDetails(data, lang, synonyms) ?? {failed: true}; stampPageCategories(); })
    .catch(() => { details = {failed: true}; });
  // v42b: results inside the pages (NPC, creature, quest, item, material, recipe, mount…), each linking to its anchor.
  const dbox = document.createElement('div');
  dbox.className = 'wk-dresults'; dbox.hidden = true;
  results?.after(dbox);

  function midFromIndexId(id) {
    if (!id) return '';
    const m = String(id).match(/^(?:forever-)?(npc|creature|object|quest|item|spell|poi)-(\d+)$/i);
    if (m) return `${m[1].toLowerCase()}:${m[2]}`;
    if (String(id).includes(':')) return String(id);
    return '';
  }
  function injectPositionsCss() {
    if (document.querySelector('link[href*="wk-search-positions.css"]') || document.querySelector('link[href*="wk-site.css"]')) return;  /* étape 22 */
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = new URL('wk-search-positions.css?v=491e16', import.meta.url).href;
    document.head.append(link);
  }
  injectPositionsCss();
  function ficheLink(href, label) {
    if (!href) return null;
    const a = document.createElement('a');
    a.className = 'wk-result-fiche';
    a.href = href;
    a.textContent = label;
    return a;
  }
  function retargetToAtlas(link, name) {
    if (!name || !link || !link.href) return;
    const want = String(name).trim().toLowerCase();
    if (!want) return;
    searchCatalog(name, {lang, limit: 8}).then(found => {
      const hit = (found.results || []).find(r => {
        const n = (r.name || r.fr || r.en || '').trim().toLowerCase();
        return n === want && r.zid && r.id;
      });
      if (!hit) return;
      const atlas = atlasHref(hit, lang);
      if (!atlas) return;
      try { link.href = new URL(atlas + (preview && !atlas.includes('?') && atlas.endsWith('/') ? 'index.html' : ''), indexURL).href; }
      catch (e) { /* leave existing href */ }
    }).catch(() => {});
  }

  const cbox = document.createElement('div');
  cbox.className = 'wk-dresults wk-cresults'; cbox.hidden = true;
  dbox.after(cbox);
  let pageTotal = 0;
  let cquery = '', ctype = '', climit = 12;
  const renderCatalog = query => {
    const folded = normalizeQuery(query);
    if (folded !== cquery) { cquery = folded; ctype = ''; climit = 12; }
    if (folded.length < 2) { cbox.replaceChildren(); cbox.hidden = true; return; }
    searchCatalog(query, {lang, limit: climit, type: ctype}).then(found => {
      if (normalizeQuery(input.value.slice(0, 120)) !== folded) return;
      cbox.replaceChildren();
      if (found.failed || !found.total) {
        cbox.hidden = true;
        if (!pageTotal && !found.failed) status.textContent = t('Aucun résultat pour cette recherche.', 'No result for this search.');
        return;
      }
      cbox.hidden = false;
      const catn = found.total;
      if (pageTotal) status.textContent = t(`${pageTotal} fiche${pageTotal > 1 ? 's' : ''} · ${catn} dans le catalogue`, `${pageTotal} sheet${pageTotal > 1 ? 's' : ''} · ${catn} in the catalog`);
      else status.textContent = t(`${catn} résultat${catn > 1 ? 's' : ''} dans le catalogue`, `${catn} catalog result${catn > 1 ? 's' : ''}`);
      const head = document.createElement('p'); head.className = 'wk-dhead';
      head.textContent = t('Dans le catalogue : PNJ, créatures, quêtes, objets, recettes, montures…', 'In the catalog: NPCs, creatures, quests, items, recipes, mounts…');
      const bar = document.createElement('div'); bar.className = 'wk-dfilters'; bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', t('Filtrer par type', 'Filter by type'));
      const chip = (label, value, n) => {
        const button = document.createElement('button'); button.type = 'button'; button.className = 'wk-dfilter';
        button.setAttribute('aria-pressed', String(ctype === value)); button.textContent = `${label} (${n})`;
        button.addEventListener('click', () => { ctype = ctype === value ? '' : value; climit = 12; renderCatalog(input.value.slice(0, 120)); cbox.querySelector('[aria-pressed="true"]')?.focus(); });
        bar.append(button);
      };
      chip(t('Tous', 'All'), '', found.total);
      const labels = found.types || {};
      for (const [typ, n] of Object.entries(found.counts || {}).sort((a, b) => b[1] - a[1])) {
        const lab = (labels[typ] && labels[typ][lang]) || typ;
        chip(lab, typ, n);
      }
      const list = document.createElement('ul'); list.className = 'wk-search-results wk-dlist'; list.setAttribute('aria-label', t('Résultats du catalogue', 'Catalog results'));
      for (const item of found.results) {
        const li = document.createElement('li');
        const link = document.createElement(item.href ? 'a' : 'div');
        if (item.href) {
          link.href = new URL(item.href + (preview && item.href.indexOf('?') < 0 && item.href.endsWith('/') ? 'index.html' : ''), indexURL).href;
        } else {
          link.setAttribute('aria-disabled', 'true');
        }
        link.className = item.href ? 'wk-result' : 'wk-result is-nolink';
        if (item.id) link.dataset.wkId = item.id;
        link.id = `wk-opt-c-${found.results.indexOf(item)}`;
        decorateResult(link, {type: item.type}, indexURL);
        const kind = document.createElement('span'); kind.className = 'wk-result-cat'; kind.textContent = item.typeLabel;
        const title = document.createElement('strong'); highlight(title, item.name, found.terms);
        const bits = [];
        if (item.zone) bits.push(item.zone);
        if (item.location && item.location !== item.zone) bits.push(item.location);
        if (item.utility) bits.push(item.utility);
        if (!item.href && item.type === 'npc') bits.push(t('position non documentée', 'undocumented position'));
        const text = document.createElement('span'); text.className = 'wk-result-text'; text.textContent = bits.join(' · ');
        link.append(kind, title, text);
        const sheet = item.sheetHref && item.href && item.sheetHref !== item.href ? ficheLink(new URL(item.sheetHref + (preview && item.sheetHref.endsWith('/') ? 'index.html' : ''), indexURL).href, t('Fiche', 'Sheet')) : null;
        if (sheet) li.append(link, sheet); else li.append(link);
        list.append(li);
      }
      cbox.append(head, bar, list);
      if (found.total > found.results.length) {
        const more = document.createElement('button'); more.type = 'button'; more.className = 'wk-dmore';
        more.textContent = t(`Afficher plus (${found.total - found.results.length} de plus)`, `Show more (${found.total - found.results.length} more)`);
        more.addEventListener('click', () => { climit += 20; renderCatalog(input.value.slice(0, 120)); });
        cbox.append(more);
      }
    }).catch(() => { cbox.replaceChildren(); cbox.hidden = true; });
  };
  const plural = (n, fr, en) => t(`${n} ${fr}${n > 1 ? 's' : ''}`, `${n} ${en}${n > 1 ? 's' : ''}`);
  const renderDetails = query => {
    dbox.replaceChildren(); dbox.hidden = true;
    const folded = normalizeQuery(query);
    if (folded !== dquery) { dquery = folded; dtype = -1; dlimit = 20; }
    if (folded.length < 2) return;
    if (!details) { loadDetails().then(() => { if (normalizeQuery(input.value.slice(0, 120)) === folded) renderDetails(query); }); return; }
    if (details.failed) return;
    const found = searchDetails(details, {query, type: dtype, limit: dlimit, category: pcat});
    const pages = pageTotal ? plural(pageTotal, 'page', 'page') : t('aucune page', 'no page');
    if (found.total) {
      status.textContent = t(`${pages} · ${found.total} élément${found.total > 1 ? 's' : ''} dans les pages`, `${pages} · ${found.total} item${found.total > 1 ? 's' : ''} inside pages`);
      if (found.corrected?.length) status.textContent += t(` · Résultats pour « ${found.corrected.map(pair => pair[1]).join(' ')} »`, ` · Results for “${found.corrected.map(pair => pair[1]).join(' ')}”`);
    }
    if (!found.total) return;
    dbox.hidden = false;
    const head = document.createElement('p'); head.className = 'wk-dhead';
    head.textContent = t('Dans les pages : PNJ, objets, quêtes, matériaux, recettes…', 'Inside pages: NPCs, items, quests, materials, recipes…');
    const bar = document.createElement('div'); bar.className = 'wk-dfilters'; bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', t('Filtrer par type', 'Filter by type'));
    const chip = (label, value, n) => {
      const button = document.createElement('button'); button.type = 'button'; button.className = 'wk-dfilter';
      button.setAttribute('aria-pressed', String(dtype === value)); button.textContent = `${label} (${n})`;
      button.addEventListener('click', () => { dtype = dtype === value ? -1 : value; dlimit = 20; renderDetails(input.value.slice(0, 120)); dbox.querySelector('[aria-pressed="true"]')?.focus(); });
      bar.append(button);
    };
    chip(t('Tous', 'All'), -1, found.total);
    for (const [type, n] of Object.entries(found.counts).sort((a, b) => b[1] - a[1])) chip(details.types[type].label, Number(type), n);
    const list = document.createElement('ul'); list.className = 'wk-search-results wk-dlist'; list.setAttribute('aria-label', t('Résultats dans les pages', 'Results inside pages'));
    for (const item of found.results) {
      const page = details.pages[item.page];
      const li = document.createElement('li'); const link = document.createElement('a');
      link.href = new URL(page.path + (preview ? 'index.html' : '') + '#' + item.anchor, indexURL).href;
      link.className = 'wk-result';
      link.id = `wk-opt-d-${found.results.indexOf(item)}`;
      const mid = midFromIndexId(item.anchor);
      if (mid) link.dataset.wkId = mid;
      decorateResult(link, {type: String(item.type)}, indexURL);
      const kind = document.createElement('span'); kind.className = 'wk-result-cat'; kind.textContent = details.types[item.type].label;
      const title = document.createElement('strong'); highlight(title, item.name, found.terms);
      const text = document.createElement('span'); text.className = 'wk-result-text'; text.textContent = [detailSnippet(item, found.terms), page.title].filter(Boolean).join(' — ');
      link.append(kind, title, text); li.append(link); list.append(li);
      retargetToAtlas(link, item.name);
    }
    dbox.append(head, bar, list);
    if (found.shown > found.results.length) {
      const more = document.createElement('button'); more.type = 'button'; more.className = 'wk-dmore';
      more.textContent = t(`Afficher plus (${found.shown - found.results.length} de plus)`, `Show more (${found.shown - found.results.length} more)`);
      more.addEventListener('click', () => { dlimit += 30; renderDetails(input.value.slice(0, 120)); });
      dbox.append(more);
    }
  };
  const pbar = document.createElement('div');
  pbar.className = 'wk-dfilters';
  pbar.hidden = true;
  pbar.setAttribute('role', 'group');
  pbar.setAttribute('aria-label', t('Filtrer par catégorie', 'Filter by category'));
  results?.before(pbar);

  const render = () => {
    if (!overlay || (overlay.hidden && !inline)) return;
    const query = input.value.slice(0, 120);
    const foldedQuery = normalizeQuery(query);
    if (foldedQuery !== pquery) { pquery = foldedQuery; pcat = ''; }
    results.replaceChildren();
    pbar.replaceChildren();
    pbar.hidden = true;
    if (allLink?.parentElement) allLink.parentElement.hidden = true;
    if (!foldedQuery) { status.textContent = ''; dbox.replaceChildren(); dbox.hidden = true; cbox.replaceChildren(); cbox.hidden = true; return; }
    if (!index) { status.textContent = t('Chargement…', 'Loading…'); load().then(render); return; }
    if (index.failed) { status.textContent = t('Recherche indisponible pour le moment. Appuyez sur Entrée pour chercher dans le registre.', 'Search is unavailable right now. Press Enter to search the registry.'); return; }
    const {total, results: found, terms, corrected = [], counts = {}} = searchPrepared(prepared, {query, lang, limit: 8, category: pcat});
    pageTotal = total;
    status.textContent = total ? t(`${total} résultat${total > 1 ? 's' : ''}`, `${total} result${total > 1 ? 's' : ''}`) : t('Recherche dans le catalogue…', 'Searching the catalog…');
    // v45: typo tolerance — say which word was used instead of the typed one.
    if (total && corrected.length) status.textContent += t(` · Résultats pour « ${corrected.map(pair => pair[1]).join(' ')} »`, ` · Results for “${corrected.map(pair => pair[1]).join(' ')}”`);
    const catKeys = Object.keys(counts);
    if (catKeys.length) {
      pbar.hidden = false;
      const unfilteredTotal = Object.values(counts).reduce((a, b) => a + b, 0);
      const chip = (label, value, n) => {
        const button = document.createElement('button'); button.type = 'button'; button.className = 'wk-dfilter';
        button.setAttribute('aria-pressed', String(pcat === value)); button.textContent = `${label} (${n})`;
        button.addEventListener('click', () => { pcat = pcat === value ? '' : value; dlimit = 20; render(); pbar.querySelector('[aria-pressed="true"]')?.focus(); });
        pbar.append(button);
      };
      chip(t('Tous', 'All'), '', unfilteredTotal);
      for (const id of catKeys.sort((a, b) => counts[b] - counts[a] || a.localeCompare(b))) {
        chip(categoryName(id), id, counts[id]);
      }
    }
    const shownIds = found.map(entry => entry.id);
    for (const entry of found) {
      const path = localized(entry.url, lang);
      if (!/^(fr|en)\/[a-z0-9-]+\/[a-z0-9-]+\/$/.test(path)) continue;
      const item = document.createElement('li');
      const link = document.createElement('a');
      link.href = new URL(path + (preview ? 'index.html' : ''), indexURL).href;
      link.className = 'wk-result';
      link.id = `wk-opt-p-${entry.id}`;
      const pmid = midFromIndexId(entry.id);
      if (pmid) link.dataset.wkId = pmid;
      decorateResult(link, {thumb: entry.thumb, category: entry.category}, indexURL);
      const kind = document.createElement('span'); kind.className = 'wk-result-cat'; kind.textContent = categoryName(entry.category);
      const title = document.createElement('strong'); highlight(title, entryTitle(entry, lang), terms);
      const text = document.createElement('span'); text.className = 'wk-result-text'; text.textContent = localized(entry.description, lang);
      link.append(kind, title, text);
      retargetToAtlas(link, entryTitle(entry, lang));
      item.append(link);
      const related = relatedSuggestions(entry, index.entries, {limit: 3, exclude: shownIds});
      if (related.length) {
        const rel = document.createElement('div');
        rel.className = 'wk-related';
        const lab = document.createElement('span');
        lab.className = 'wk-related-label';
        lab.textContent = t('Fiches liées', 'Related entries');
        rel.append(lab);
        for (const other of related) {
          const rpath = localized(other.url, lang);
          if (!/^(fr|en)\/[a-z0-9-]+\/[a-z0-9-]+\/$/.test(rpath)) continue;
          const a = document.createElement('a');
          a.className = 'wk-related-chip';
          a.href = new URL(rpath + (preview ? 'index.html' : ''), indexURL).href;
          a.textContent = entryTitle(other, lang);
          rel.append(a);
        }
        item.append(rel);
      }
      results.append(item);
    }
    renderCatalog(query);
    if (total && !preview && !inline) {
      // "Tout le wiki" (/fr/wiki/, /en/wiki/) holds the full registry with filters; ?q= pre-fills its search.
      allLink.href = `${registry}?q=${encodeURIComponent(query)}#catalog-section`;
      if (allLink?.parentElement) allLink.parentElement.hidden = false;
    }
    renderDetails(query);
    syncCombobox(input, results, Boolean(foldedQuery));
  };

  // v42c (t412u/t413u): on « Tout le wiki » (/fr/wiki/, /en/wiki/) the search is shown IN the page, not as an overlay, so
  // a reader who lands there (icon tapped before the script ran, old tab, no-JS form) can type and see the same results.
  const box = overlay?.querySelector('.wk-search-box');
  const homeMount = document.getElementById('wk-home-search');
  const inline = !!(overlay && box && ((registry && new URL(registry, location.href).pathname === location.pathname) || homeMount));
  if (inline && box) {
    if (homeMount) {
      homeMount.querySelectorAll('.v39-hero-search, .wk-home-search-fallback').forEach(node => { node.hidden = true; });
      homeMount.append(box);
      box.classList.add('wk-search-inline', 'wk-search-home');
    } else {
      const anchor = document.querySelector('.v2-index .v2-lede') ?? document.querySelector('main h1');
      if (anchor) { anchor.after(box); box.classList.add('wk-search-inline'); }
    }
    const closer = box.querySelector('.wk-search-close');
    if (closer) closer.hidden = true;
    overlay.hidden = true;
  }
  const focusables = () => [...overlay.querySelectorAll('input, button, a[href]')].filter(node => node.offsetParent !== null || node === input);
  const openSearch = (restoring = false) => {
    if (!overlay) return;
    if (inline) {
      if (!restoring) { input.focus({preventScroll: true}); box.scrollIntoView({behavior: 'instant', block: 'start'}); }
      load().then(render);
      return;
    }
    setDrawer(false); closePanels();
    lastFocus = document.activeElement;
    overlay.hidden = false;
    document.documentElement.classList.add('wk-search-open');
    opener.setAttribute('aria-expanded', 'true');
    input.focus();
    load().then(render);
  };
  const closeSearch = () => {
    if (!overlay || overlay.hidden || inline) return;
    overlay.hidden = true;
    document.documentElement.classList.remove('wk-search-open');
    opener.setAttribute('aria-expanded', 'false');
    (lastFocus && document.contains(lastFocus) ? lastFocus : opener).focus();
  };
  const restoreSearch = () => {
    const saved = history.state?.wkSearchReturn;
    if (!input || typeof saved !== 'string' || !saved.trim()) return false;
    input.value = saved.slice(0, 120);
    openSearch(true);
    return true;
  };
  window.addEventListener('pageshow', ev => {
    if (ev.persisted && !restoreSearch()) closeSearch();
  });
  if (overlay) {
    opener.setAttribute('role', 'button');
    opener.setAttribute('aria-haspopup', 'dialog');
    opener.setAttribute('aria-expanded', 'false');
    opener.setAttribute('aria-controls', 'wk-search');
    opener.addEventListener('click', event => { event.preventDefault(); openSearch(); });
    opener.addEventListener('keydown', event => { if (event.key === ' ') { event.preventDefault(); openSearch(); } });
    overlay.querySelectorAll('[data-wk-search-close]').forEach(node => node.addEventListener('click', closeSearch));
    // v17: results while typing — immediate once the index is in memory, short debounce otherwise.
    input.addEventListener('input', () => { clearTimeout(timer); if (prepared) render(); else timer = setTimeout(render, 60); });
    // v17: fetch the index as soon as the reader shows intent (touch, hover, focus), before the overlay opens.
    for (const type of ['pointerdown', 'touchstart', 'mouseenter', 'focus']) opener.addEventListener(type, () => { load(); }, {once: true, passive: true});
    (inline ? box : overlay).addEventListener('keydown', event => {
      if (event.key === 'Escape') {
        event.preventDefault();
        if (inline) {
          if (input.value) { input.value = ''; render(); }
          else input.blur();
          syncCombobox(input, results, false);
          return;
        }
        closeSearch();
        return;
      }
      const links = [...results.querySelectorAll('a.wk-result'), ...cbox.querySelectorAll('a.wk-result'), ...dbox.querySelectorAll('a.wk-result')];
      if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        if (!links.length) return;
        const at = links.indexOf(document.activeElement);
        const next = event.key === 'ArrowDown' ? (at + 1) % links.length : (at <= 0 ? -1 : at - 1);
        const target = next === -1 ? input : links[next];
        target.focus();
        for (const a of links) a.setAttribute('aria-selected', a === target ? 'true' : 'false');
        syncCombobox(input, results, true);
        event.preventDefault();
        return;
      }
      if (event.key === 'Tab' && !inline) {
        const items = focusables();
        const first = items[0], last = items[items.length - 1];
        if (event.shiftKey && document.activeElement === first) { last.focus(); event.preventDefault(); }
        else if (!event.shiftKey && document.activeElement === last) { first.focus(); event.preventDefault(); }
      }
    });
    if (preview) overlay.querySelector('form').addEventListener('submit', event => event.preventDefault());
    // v42b: with JavaScript, Enter keeps the instant results (the registry page has no text filter).
    else box.querySelector('form').addEventListener('submit', event => { event.preventDefault(); render(); (results.querySelector('a') ?? dbox.querySelector('a'))?.focus(); });
    // v42b: the home search box and any other wiki search form open the same instant search with their words.
    document.querySelectorAll('form[role="search"]').forEach(form => {
      if (box.contains(form)) return;
      form.addEventListener('submit', event => {
        const words = String(new FormData(form).get('q') ?? '').slice(0, 120);
        event.preventDefault(); openSearch(); input.value = words; render();
      });
    });
    // v42b: "Tout le wiki" and the no-JS form fallback arrive with ?q= : reopen the instant search with those words.
    const asked = new URLSearchParams(location.search).get('q');
    const onAtlas = document.getElementById('wk-atlas-root') || new URLSearchParams(location.search).has('z') || new URLSearchParams(location.search).has('m');
    // elite-05: ?q= on the Atlas is the map search, not a request to reopen the site overlay.
    if (!restoreSearch() && asked && asked.trim() && !onAtlas) { input.value = asked.slice(0, 120); openSearch(); }
    // v42b: a result inside the current page only changes the hash — close the search so the target shows.
    // Catalog results live in cbox (not dbox): without this, a same-page hash click leaves the overlay open.
    const onSearchResultClick = event => {
      const link = event.target instanceof Element && event.target.closest('a[href]');
      if (!link || event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey ||
        event.altKey || event.shiftKey || (link.target && link.target !== '_self') || link.hasAttribute('download')) return;
      const to = new URL(link.href, location.href);
      if (to.origin === location.origin && (to.pathname !== location.pathname || to.search !== location.search)) {
        // Keep the query only on this history entry, not in the URL or cross-tab storage.
        try { history.replaceState({ ...history.state, wkSearchReturn: input.value.slice(0, 120) }, ''); }
        catch { /* Navigation still works where history state is unavailable. */ }
      }
      closeSearch();
      // hashchange does not fire when the hash is already the same; still open <details> and scroll.
      requestAnimationFrame(() => reveal());
    };
    results?.addEventListener('click', onSearchResultClick);
    dbox.addEventListener('click', onSearchResultClick);
    cbox.addEventListener('click', onSearchResultClick);
    allLink?.addEventListener('click', onSearchResultClick);
    input.placeholder = t('Un PNJ, un objet, une quête, une zone…', 'An NPC, an item, a quest, a zone…');
    const hint = document.getElementById('wk-search-hint');
    if (hint) hint.textContent = inline ? t('Tapez un mot : pages publiées et ce qu’elles contiennent (PNJ, objets, quêtes…).', 'Type a word: published pages and what they contain (NPCs, items, quests…).')
      : t('Pages publiées et ce qu’elles contiennent (PNJ, objets, quêtes…). Échap pour fermer.', 'Published pages and what they contain (NPCs, items, quests…). Esc to close.');
    // "/" opens the search from anywhere except text fields.
    document.addEventListener('keydown', event => {
      if (event.key !== '/' || event.ctrlKey || event.metaKey || event.altKey || (!overlay.hidden && !inline)) return;
      const target = event.target;
      if (target instanceof HTMLElement && (target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName))) return;
      event.preventDefault();
      openSearch();
    });
  }
}

/**
 * v39 (test UI) — tiroir « Catégories » sur téléphone/tablette, raccourci de recherche de l'accueil, section courante
 * surlignée (onglets + « Sur cette page »). Amélioration progressive : sans JavaScript, l'arbre reste en bas de page et
 * les onglets sont de simples ancres. Aucun script ni style en ligne (CSP script-src 'self'), aucune requête réseau.
 */
if (document.body?.classList.contains('v39')) {
  const root = document.documentElement;
  const header = document.querySelector('[data-wk-header]');
  const setHead = () => { if (header) root.style.setProperty('--v39-head', `${Math.round(header.getBoundingClientRect().height)}px`); settleResidualScroll(); };
  setHead(); window.addEventListener('resize', setHead, {passive: true}); window.addEventListener('pageshow', setHead); window.addEventListener('pageshow', scheduleResidualScrollSettle);

  // ---- Tiroir des catégories ----
  const side = document.getElementById('v39-side');
  const toggle = document.querySelector('.v39-side-toggle');
  const closer = side?.querySelector('.v39-side-close');
  const backdrop = document.querySelector('.v39-backdrop');
  const drawer = window.matchMedia('(max-width: 1220px)');
  if (side && toggle && closer && backdrop) {
    const fr = (header?.dataset.lang ?? 'fr') !== 'en';
    toggle.hidden = false; closer.hidden = false;
    const isOpen = () => side.classList.contains('is-open');
    const setOpen = (open, refocus = true) => {
      toggle.setAttribute('aria-expanded', String(open));
      side.classList.toggle('is-open', open);
      backdrop.hidden = !open;
      root.classList.toggle('v39-side-open', open);
      if (open) {
        side.setAttribute('role', 'dialog'); side.setAttribute('aria-modal', 'true');
        const cur = side.querySelector('[aria-current="page"]');
        if (cur) side.scrollTop = Math.max(0, cur.offsetTop - side.clientHeight / 2);
        closer.focus({preventScroll: true});
      } else {
        side.removeAttribute('role'); side.removeAttribute('aria-modal');
        if (refocus) toggle.focus();
      }
    };
    closer.setAttribute('aria-label', fr ? "Fermer l’encyclopédie" : 'Close the encyclopedia');
    toggle.addEventListener('click', () => setOpen(true));
    closer.addEventListener('click', () => setOpen(false));
    backdrop.addEventListener('click', () => setOpen(false));
    side.addEventListener('keydown', event => {
      if (!isOpen()) return;
      if (event.key === 'Escape') { event.preventDefault(); setOpen(false); return; }
      if (event.key !== 'Tab') return;
      const items = [...side.querySelectorAll('a[href], button, summary')].filter(node => node.offsetParent !== null || node === closer);
      const first = items[0], last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) { last.focus(); event.preventDefault(); }
      else if (!event.shiftKey && document.activeElement === last) { first.focus(); event.preventDefault(); }
    });
    drawer.addEventListener?.('change', () => { if (!drawer.matches && isOpen()) setOpen(false, false); });
    // Bureau : la page courante visible dans l'arbre (colonne collante qui défile seule).
    // Bureau : faire défiler l'arbre (colonne collante) seulement si la page courante est sous le bas de la colonne.
    if (!drawer.matches) { const cur = side.querySelector('[aria-current="page"]'); if (cur && cur.offsetTop + cur.offsetHeight > side.clientHeight - 24) side.scrollTop = cur.offsetTop + cur.offsetHeight - side.clientHeight + 120; }
  }

  // ---- Tiroir du sommaire (colonne droite) ----
  const rail = document.getElementById('wk-rail');
  const railBtn = document.querySelector('.wk-rail-toggle');
  const railCloser = rail?.querySelector('.wk-rail-close');
  if (rail && railBtn && railCloser && backdrop) {
    const fr = (header?.dataset.lang ?? 'fr') !== 'en';
    railBtn.hidden = false; railCloser.hidden = false;
    const isRailOpen = () => rail.classList.contains('is-open');
    const setRail = (open, refocus = true) => {
      if (open && side?.classList.contains('is-open')) {
        toggle?.setAttribute('aria-expanded', 'false');
        side.classList.remove('is-open');
        side.removeAttribute('role'); side.removeAttribute('aria-modal');
        root.classList.remove('v39-side-open');
      }
      railBtn.setAttribute('aria-expanded', String(open));
      rail.classList.toggle('is-open', open);
      backdrop.hidden = !open;
      root.classList.toggle('v39-rail-open', open);
      if (open) {
        rail.setAttribute('role', 'dialog'); rail.setAttribute('aria-modal', 'true');
        railCloser.focus({preventScroll: true});
      } else {
        rail.removeAttribute('role'); rail.removeAttribute('aria-modal');
        if (refocus) railBtn.focus();
      }
    };
    railCloser.setAttribute('aria-label', fr ? 'Fermer le sommaire' : 'Close contents');
    railBtn.addEventListener('click', () => setRail(true));
    railCloser.addEventListener('click', () => setRail(false));
    backdrop.addEventListener('click', () => { if (isRailOpen()) setRail(false); });
    rail.addEventListener('keydown', event => {
      if (!isRailOpen()) return;
      if (event.key === 'Escape') { event.preventDefault(); setRail(false); return; }
      if (event.key !== 'Tab') return;
      const items = [...rail.querySelectorAll('a[href], button')].filter(node => node.offsetParent !== null || node === railCloser);
      const first = items[0], last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) { last.focus(); event.preventDefault(); }
      else if (!event.shiftKey && document.activeElement === last) { first.focus(); event.preventDefault(); }
    });
    drawer.addEventListener?.('change', () => { if (!drawer.matches && isRailOpen()) setRail(false, false); });
    // Close the left drawer when opening it if the rail is open (shared backdrop).
    if (toggle && side) {
      toggle.addEventListener('click', () => {
        if (isRailOpen()) {
          railBtn.setAttribute('aria-expanded', 'false');
          rail.classList.remove('is-open');
          rail.removeAttribute('role'); rail.removeAttribute('aria-modal');
          root.classList.remove('v39-rail-open');
        }
      });
    }
  }

  // ---- Recherche de l'accueil : ouvre la recherche instantanée de l'en-tête ----
  const opener = document.querySelector('[data-wk-search-open]');
  document.querySelectorAll('[data-v39-search]').forEach(link => link.addEventListener('click', event => {
    if (!opener || !document.getElementById('wk-search')) return;
    event.preventDefault(); opener.click();
  }));

  // ---- Section courante ----
  const links = [...document.querySelectorAll('.v39-tabs a[href^="#"], .v39-toc a[href^="#"]')];
  const targets = [...new Set(links.map(link => decodeURIComponent(link.hash.slice(1))))].map(id => document.getElementById(id)).filter(Boolean);
  if (targets.length && 'IntersectionObserver' in window) {
    const strip = document.querySelector('.v39-tabs ul');
    const visible = new Set();
    const mark = id => {
      for (const link of links) {
        const on = link.hash.slice(1) === id;
        link.classList.toggle('is-active', on);
        if (on) link.setAttribute('aria-current', 'location'); else link.removeAttribute('aria-current');
        if (on && strip && strip.contains(link)) strip.scrollLeft = Math.max(0, link.offsetLeft - strip.clientWidth / 3);
      }
    };
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) entry.isIntersecting ? visible.add(entry.target) : visible.delete(entry.target);
      const first = targets.find(node => visible.has(node));
      if (first) mark(first.id);
    }, {rootMargin: '-140px 0px -55% 0px'});
    targets.forEach(node => observer.observe(node));
  }
}

// v46 mm2 (t441u): component calculator + recipe filters on the profession recipe pages. No HTML change: the page path decides; the module checks it again against crafting-data.json.
if (/\/(fr\/metiers\/recettes-(?!et-plans-avances)|en\/professions\/[a-z-]+-recipes\/)/.test(location.pathname) && document.querySelector('article.v2-article')) import('./wk-crafting.mjs?v=491e37');

// v47 mm2 (t447u): leveling builder (its own page only) + one extra link in the « Plus » menu. The page path decides; the module checks #wk-lvl-root again.
if (/\/(fr\/guides\/generateur-de-leveling|en\/guides\/leveling-builder)\//.test(location.pathname) && document.getElementById('wk-lvl-root')) import('./wk-leveling.mjs?v=491e37');
{
  const list = document.querySelector('#wk-panel-plus .v2-panel-list');
  if (list && !list.querySelector('[data-wk-lvl]')) {
    const en = document.documentElement.lang === 'en';
    const guides = [...list.children].find(item => /\/guides\/$/.test(item.querySelector('a')?.getAttribute('href') || ''));
    const li = document.createElement('li'), a = document.createElement('a'), label = document.createElement('span');
    a.href = new URL(en ? 'en/guides/leveling-builder/' : 'fr/guides/generateur-de-leveling/', import.meta.url).pathname;
    a.setAttribute('data-wk-lvl', '');
    label.className = 'wk-label'; label.textContent = en ? 'Leveling builder' : 'Générateur de leveling';
    a.append(label); li.append(a);
    guides ? guides.after(li) : list.append(li);
  }
}

// v48 mm2 (t450u): talent builder (its own page only) + one extra link in the « Plus » menu, after the leveling link.
if (/\/(fr\/guides\/simulateur-de-talents|en\/guides\/talent-builder)\//.test(location.pathname) && document.getElementById('wk-tal-root')) import('./wk-talents.mjs?v=491e37');
{
  const list = document.querySelector('#wk-panel-plus .v2-panel-list');
  if (list && !list.querySelector('[data-wk-tal]')) {
    const en = document.documentElement.lang === 'en';
    const anchor = list.querySelector('[data-wk-lvl]')?.closest('li') || [...list.children].find(item => /\/guides\/$/.test(item.querySelector('a')?.getAttribute('href') || ''));
    const li = document.createElement('li'), a = document.createElement('a'), label = document.createElement('span');
    a.href = new URL(en ? 'en/guides/talent-builder/' : 'fr/guides/simulateur-de-talents/', import.meta.url).pathname;
    a.setAttribute('data-wk-tal', '');
    label.className = 'wk-label'; label.textContent = en ? 'Talent builder' : 'Simulateur de talents';
    a.append(label); li.append(a);
    anchor ? anchor.after(li) : list.append(li);
  }
}

// v49 mm2 (t455u): world atlas (its own page only) + one extra link in the « Plus » menu, after the talent link.
if (/\/(fr\/guides\/atlas-mondial|en\/guides\/world-atlas)\//.test(location.pathname) && document.getElementById('wk-atlas-root')) import('./wk-atlas.mjs?v=fiche01-atlas-v1');
{
  const list = document.querySelector('#wk-panel-plus .v2-panel-list');
  if (list && !list.querySelector('[data-wk-atlas]')) {
    const en = document.documentElement.lang === 'en';
    const anchor = list.querySelector('[data-wk-tal]')?.closest('li') || list.querySelector('[data-wk-lvl]')?.closest('li') || [...list.children].find(item => /\/guides\/$/.test(item.querySelector('a')?.getAttribute('href') || ''));
    const li = document.createElement('li'), a = document.createElement('a'), label = document.createElement('span');
    a.href = new URL(en ? 'en/guides/world-atlas/' : 'fr/guides/atlas-mondial/', import.meta.url).pathname;
    a.setAttribute('data-wk-atlas', '');
    label.className = 'wk-label'; label.textContent = en ? 'World atlas' : 'Atlas mondial';
    a.append(label); li.append(a);
    anchor ? anchor.after(li) : list.append(li);
  }
}


const encyForm = document.querySelector('[data-wk-ency-filter]');
if (encyForm && !encyForm.dataset.wkReady) {
  encyForm.dataset.wkReady = '1';
  const input = encyForm.querySelector('#wk-ency-filter');
  const status = document.querySelector('.wk-ency-filter-status');
  const groups = [...document.querySelectorAll('[data-ency-group]')];
  const lang = document.documentElement.lang === 'en' ? 'en' : 'fr';
  const apply = () => {
    const query = (input.value || '').trim().toLowerCase();
    let shown = 0, total = 0;
    for (const group of groups) {
      let visible = 0;
      for (const item of group.querySelectorAll('[data-ency-item]')) {
        total += 1;
        const ok = !query || (item.getAttribute('data-ency-item') || '').includes(query);
        item.hidden = !ok;
        if (ok) { visible += 1; shown += 1; }
      }
      group.hidden = Boolean(query) && visible === 0;
    }
    if (status) {
      status.textContent = query
        ? (lang === 'en' ? `${shown} of ${total} sheets` : `${shown} fiche${shown > 1 ? 's' : ''} sur ${total}`)
        : '';
    }
  };
  input.addEventListener('input', apply);
  encyForm.addEventListener('submit', event => { event.preventDefault(); apply(); });
}


function enhanceEliteFiches() {
  const isFiche = Boolean(document.querySelector(".v39-layout.is-entry") || document.body.classList.contains("wk-pilot-zone"));
  if (!isFiche || document.body.classList.contains("wk-elite-ency")) return;
  document.body.classList.add("wk-elite-fiche");

  const qualityOf = (text) => {
    const n = String(text || "").trim().toLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
    if (!n) return null;
    if (n === "mediocre" || n === "poor") return "0";
    if (n === "commun" || n === "common") return "1";
    if (n === "inhabituel" || n === "uncommon") return "2";
    if (n === "rare") return "3";
    if (n === "epique" || n === "epic") return "4";
    if (n === "legendaire" || n === "legendary") return "5";
    if (n === "artefact" || n === "artifact") return "6";
    if (n === "heritage" || n === "heirloom") return "7";
    return null;
  };
  document.querySelectorAll(".wk-title-chips .wk-ds-chip").forEach((chip) => {
    if (chip.hasAttribute("data-q")) return;
    const q = qualityOf(chip.textContent);
    if (q !== null) chip.setAttribute("data-q", q);
  });

  document.querySelectorAll("main table").forEach((table) => {
    if (table.closest(".wk-table-wrap, .wk-loot, .wk-map")) return;
    const wrap = document.createElement("div");
    wrap.className = "wk-table-wrap";
    table.parentNode.insertBefore(wrap, table);
    wrap.appendChild(table);
  });

  const glance = document.querySelector(".wk-panel-glance");
  if (glance && !glance.dataset.wkGlanceCollapsible) {
    const heading = glance.querySelector("h2");
    if (heading && !heading.querySelector(".wk-glance-toggle")) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "wk-glance-toggle";
      btn.setAttribute("aria-expanded", "true");
      const bodyId = (glance.id || "donnees-cles") + "-body";
      const rows = glance.querySelector(".wk-key-rows, .wk-glance-body");
      if (rows && !rows.id) rows.id = bodyId;
      btn.setAttribute("aria-controls", rows && rows.id ? rows.id : bodyId);
      btn.textContent = heading.textContent.trim() || "Données clés";
      heading.textContent = "";
      heading.appendChild(btn);
      glance.dataset.wkGlanceCollapsible = "1";
      btn.addEventListener("click", () => {
        if (window.matchMedia("(min-width: 900px)").matches) return;
        const collapsed = glance.classList.toggle("is-collapsed");
        btn.setAttribute("aria-expanded", collapsed ? "false" : "true");
      });
    }
  }

  const tip = document.getElementById("wk-elite-tip") || document.createElement("div");
  if (!tip.id) {
    tip.id = "wk-elite-tip";
    tip.setAttribute("role", "tooltip");
    tip.hidden = true;
    document.body.appendChild(tip);
  }
  const hideTip = () => { tip.hidden = true; tip.textContent = ""; };
  const showTip = (el) => {
    const text = el.getAttribute("data-wk-tip");
    if (!text) return;
    tip.textContent = text;
    tip.hidden = false;
    const r = el.getBoundingClientRect();
    const tw = tip.offsetWidth || 180;
    const th = tip.offsetHeight || 40;
    let left = Math.min(window.innerWidth - tw - 8, Math.max(8, r.left));
    let top = r.bottom + 8;
    if (top + th > window.innerHeight - 8) top = Math.max(8, r.top - th - 8);
    tip.style.left = left + "px";
    tip.style.top = top + "px";
  };
  const bindTips = (root) => {
    root.querySelectorAll(".wk-loot-rate[title], .wk-loot [title], .wk-map [title], .wk-map-pins [title]").forEach((el) => {
      if (el.dataset.wkTip) return;
      const text = el.getAttribute("title");
      if (!text) return;
      el.setAttribute("data-wk-tip", text);
      el.removeAttribute("title");
      if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "0");
      el.setAttribute("aria-describedby", "wk-elite-tip");
    });
  };
  bindTips(document);
  document.addEventListener("focusin", (ev) => {
    const el = ev.target.closest && ev.target.closest("[data-wk-tip]");
    if (el) showTip(el);
  });
  document.addEventListener("pointerdown", (ev) => {
    const el = ev.target.closest && ev.target.closest("[data-wk-tip]");
    if (el) showTip(el);
    else hideTip();
  });
  document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") hideTip(); });
  document.addEventListener("focusout", (ev) => {
    if (!ev.relatedTarget || !ev.relatedTarget.closest || !ev.relatedTarget.closest("[data-wk-tip], #wk-elite-tip")) hideTip();
  });
  const loot = document.querySelector(".wk-loot");
  if (loot) {
    const obs = new MutationObserver(() => bindTips(loot));
    obs.observe(loot, { childList: true, subtree: true });
  }
}

enhanceEliteFiches();

/* V49.1 theme-global : coquille + 4 densités sur toutes les pages, composant partagé. */
(function loadEliteShell() {
  if (document.querySelector("script[src*=\"wk-elite-shell.js\"]")) return;
  const s = document.createElement("script");
  s.src = new URL("wk-elite-shell.js?v=491e21", import.meta.url).href;
  (document.body || document.documentElement).appendChild(s);
})();

import('./wk-nav-v13.js?v=491e37');
(function loadZoneBestiary() {
  const path = (typeof location !== 'undefined' && location.pathname) || '';
  const m = path.match(/\/zones\/([^/]+)/);
  if (!m || /^(liste-des-zones|zones-forever|lieux-nommes-acces|named-places-access|zone-list|forever-zones)?$/.test(m[1])) return;
  import('./wk-zone-bestiaire.js?v=491e37');
})();


import('./wk-da.js?v=491e37');  /* étape 22 : cloche, compte, favoris (maquette 00) */
