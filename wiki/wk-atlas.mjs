// Wowkipedia : Atlas mondial. Module sans dépendance, compatible CSP (script-src 'self', style-src 'self').
// Réutilise el / T de wk-map.js. Les positions et le zoom passent par le CSSOM, jamais par un attribut style.
import { el } from './wk-map.js?v=491e37';
import { locationsInMap, recordsForMap } from './wk-atlas-zone-data.mjs?v=atlas-zone-v1';

const ROOT = new URL('.', import.meta.url);
const BOX = document.getElementById('wk-atlas-root');
const VER = '491e16';
const MIN_Z = 1, MAX_Z = 6;

const I18N = {
  fr: {
    zone: 'Zone', search: 'Rechercher un nom', searchPh: 'Nom en français ou en anglais',
    filters: 'Légende et filtres', documented: n => `${n} dans cette zone`,
    zoneCats: { npc: 'PNJ et créatures', treasure: 'Objets et points interactifs' }, loadingZone: 'Chargement des repères…',
    zoomIn: 'Zoom avant', zoomOut: 'Zoom arrière', zoomReset: 'Réinitialiser le zoom',
    xy: 'Coordonnées', noCoords: 'hors carte',
    loadFail: 'Cette zone n’a pas pu être chargée. Réessaie, ou choisis une autre zone.',
    none: 'Aucun repère documenté dans cette zone pour les filtres choisis.',
    noneZone: 'Aucun repère documenté dans cette zone.',
    here: n => n > 1 ? `${n} repères ici` : '1 repère',
    more: n => `+ ${n} autres repères`,
    close: 'Fermer', pos: 'Position', noPos: '',
    level: 'Niveau', services: 'Services', given: 'Quêtes données', ended: 'Quêtes à rendre',
    sheet: 'Voir la fiche', zoneSheet: 'Fiche de la zone',
    status: { confirmed: 'Confirmé', estimated: '', 'forever-db': 'Source : forever-db (GPL-3.0).', unavailable: '' },
    continents: { kalimdor: 'Kalimdor', 'eastern-kingdoms': 'Royaumes de l’Est', other: 'Autres' },
    locs: n => n > 1 ? `${n} positions connues` : '1 position connue',
    hits: n => n ? `${n} résultat${n > 1 ? 's' : ''}` : 'Aucun résultat',
    unlocated: 'Sans position',
    inZone: 'Se trouve dans cette zone.',
    noPin: 'La position précise sur la carte n’est pas documentée dans les sources publiées. Aucun pion n’est inventé.',
    possibleArea: 'Zone possible (position précise non documentée).',
    openAnchor: 'Voir dans la fiche de zone',
    focusOnly: (name, n, conf) => `${name} : ${n} position${n > 1 ? 's' : ''}. ${conf} Affichage limité à cette entrée. Aucun repère inventé.`,
    clearFocus: 'Revenir à la zone (repères publiés)',
    alsoMaps: n => n > 1 ? `Aussi présent dans ${n} autres zones.` : 'Aussi présent dans une autre zone.',
    noZone: 'La zone et la position précise ne sont pas documentées dans les sources publiées. Aucun pion n’est inventé.',
    credit: 'Carte : images du jeu World of Warcraft: Forever © Blizzard Entertainment, client 1.60.1.70862.',
  },
  en: {
    zone: 'Zone', search: 'Search a name', searchPh: 'Name in French or English',
    filters: 'Legend and filters', documented: n => `${n} in this zone`,
    zoneCats: { npc: 'NPCs and creatures', treasure: 'Objects and interactables' }, loadingZone: 'Loading map markers…',
    zoomIn: 'Zoom in', zoomOut: 'Zoom out', zoomReset: 'Reset zoom',
    xy: 'Coordinates', noCoords: 'off the map',
    loadFail: 'This zone could not be loaded. Try again, or pick another zone.',
    none: 'No documented marker in this zone for the selected filters.',
    noneZone: 'No documented marker in this zone.',
    here: n => n > 1 ? `${n} markers here` : '1 marker',
    more: n => `+ ${n} more markers`,
    close: 'Close', pos: 'Position', noPos: '',
    level: 'Level', services: 'Services', given: 'Quests given', ended: 'Quests to turn in',
    sheet: 'Open the sheet', zoneSheet: 'Zone sheet',
    status: { confirmed: 'Confirmed', estimated: '', 'forever-db': 'Source: forever-db (GPL-3.0).', unavailable: '' },
    continents: { kalimdor: 'Kalimdor', 'eastern-kingdoms': 'Eastern Kingdoms', other: 'Other' },
    locs: n => n > 1 ? `${n} known positions` : '1 known position',
    hits: n => n ? `${n} result${n > 1 ? 's' : ''}` : 'No results',
    unlocated: 'No position',
    inZone: 'Found in this zone.',
    noPin: 'The precise map position is not documented in the published sources. No pin is invented.',
    possibleArea: 'Possible area (precise position not documented).',
    openAnchor: 'Open in the zone sheet',
    focusOnly: (name, n, conf) => `${name}: ${n} position${n > 1 ? 's' : ''}. ${conf} Display limited to this entry. No marker is invented.`,
    clearFocus: 'Back to the zone (published markers)',
    alsoMaps: n => n > 1 ? `Also present in ${n} other zones.` : 'Also present in another zone.',
    noZone: 'The zone and the precise position are not documented in the published sources. No pin is invented.',
    credit: 'Map: World of Warcraft: Forever game images © Blizzard Entertainment, client 1.60.1.70862.',
  },
};

if (!BOX) { /* page without the atlas root: nothing to do (import is guarded by the header, but stay safe) */ }
else setup();

function setup() {
  const lang = BOX.getAttribute('data-lang') === 'en' ? 'en' : 'fr';
  const t = I18N[lang];
  const mem = new Map();
  let catalog, searchIndex, current = null, markers = [], view = { s: 1, x: 0, y: 0 };
  let selected = null, redrawQueued = false;
  let focusId = null, posIndexPromise = null;
  let zoneRequest = 0, focusRequest = 0, zoneReady = false;
  const mutedCats = new Set();

  const bar = el('div', { class: 'wk-atlas-bar' });
  const zoneLab = el('label', {});
  zoneLab.append(el('span', {}, t.zone));
  const sel = el('select', { id: 'wk-atlas-zone', 'aria-label': t.zone });
  zoneLab.append(sel);
  const searchWrap = el('div', { class: 'wk-atlas-search' });
  const searchLab = el('label', { for: 'wk-atlas-q' }, t.search);
  const q = el('input', { id: 'wk-atlas-q', type: 'search', autocomplete: 'off', 'aria-label': t.search, placeholder: t.searchPh });
  const hits = el('ul', { class: 'wk-atlas-hits', hidden: '', role: 'listbox' });
  searchWrap.append(searchLab, q, hits);
  bar.append(zoneLab, searchWrap);

  const filters = el('fieldset', { class: 'wk-map-filters' });
  filters.append(el('legend', {}, t.filters));

  const mapBox = el('div', { class: 'wk-map' });
  const frame = el('div', { class: 'wk-map-frame', role: 'group', 'aria-label': t.zone });
  const stage = el('div', { class: 'wk-map-stage' });
  const tiles = el('div', { class: 'wk-map-tiles' });
  const pins = el('div', { class: 'wk-map-pins' });
  const possible = el('div', { class: 'wk-map-possible', hidden: '', 'aria-hidden': 'true' });
  stage.append(tiles, possible, pins);
  const zoomBox = el('div', { class: 'wk-atlas-zoom' });
  const btnIn = el('button', { type: 'button', 'aria-label': t.zoomIn }, '+');
  const btnOut = el('button', { type: 'button', 'aria-label': t.zoomOut }, '−');
  const btnReset = el('button', { type: 'button', 'aria-label': t.zoomReset }, '1:1');
  zoomBox.append(btnIn, btnOut, btnReset);
  const xy = el('div', { class: 'wk-atlas-xy', 'aria-live': 'off' }, `${t.xy} —`);
  const wrap = el('div', { class: 'wk-atlas-stage-wrap' });
  frame.append(stage, zoomBox, xy);
  wrap.append(frame);
  const card = el('div', { class: 'wk-map-card', 'aria-live': 'polite', hidden: '' });
  const msg = el('p', { class: 'wk-atlas-msg', role: 'status' });
  const credit = el('p', { class: 'wk-map-credit' }, t.credit);
  const zoneLink = el('p', { class: 'wk-atlas-msg' });
  mapBox.append(filters, wrap, card, msg, zoneLink, credit);

  const filterBanner = el('div', { class: 'wk-atlas-focus', hidden: '', role: 'status' });
  BOX.replaceChildren(bar, filterBanner, mapBox);

  let frenchNames = {};
  let frenchNamesJob;
  function loadFrenchNames() {
    return frenchNamesJob ??= fetch(new URL('assets/atlas/fiche01-noms-fr.json', ROOT), {
      credentials: 'same-origin', cache: 'no-cache',
    }).then(res => res.ok ? res.json() : {}).then(data => {
      if (data && typeof data === 'object') frenchNames = data;
    }).catch(() => { /* Keep source labels if the optional index is unavailable. */ });
  }

  function frenchName(id) {
    const key = String(id ?? '').replace(/^creature:/, 'npc:');
    return Object.hasOwn(frenchNames, key) && typeof frenchNames[key] === 'string' ? frenchNames[key] : '';
  }

  function categoryName(id) {
    const name = catalog.categories.find(c => c.id === id)?.name;
    return t.zoneCats[id] || name?.[lang] || name?.en || id;
  }

  function nameOf(rec) {
    if (lang === 'fr' && frenchName(rec.id)) return frenchName(rec.id);
    const n = rec.name || rec.n || {};
    return n[lang] || n.fr || n.en || rec.id;
  }
  function cellSize(scale) {
    if (scale >= 5) return 0;
    if (scale >= 3.5) return 1.2;
    if (scale >= 2.2) return 2.5;
    if (scale >= 1.5) return 4.5;
    return 8;
  }
  function applyView() {
    const r = frame.getBoundingClientRect();
    const w = r.width, h = r.height;
    if (!w || !h) return;
    const s = view.s;
    if (s <= 1) { view.s = 1; view.x = 0; view.y = 0; }
    else {
      view.x = Math.min(0, Math.max(w - w * s, view.x));
      view.y = Math.min(0, Math.max(h - h * s, view.y));
    }
    stage.style.transform = `translate(${view.x}px,${view.y}px) scale(${view.s})`;
    stage.style.transformOrigin = '0 0';
    BOX.style.setProperty('--wk-atlas-zoom', String(view.s));
  }
  function zoomAt(cx, cy, next) {
    next = Math.max(MIN_Z, Math.min(MAX_Z, next));
    const r = frame.getBoundingClientRect();
    const px = cx - r.left, py = cy - r.top;
    const mx = (px - view.x) / view.s, my = (py - view.y) / view.s;
    view.s = next;
    view.x = px - mx * view.s;
    view.y = py - my * view.s;
    applyView();
    queueDraw();
  }
  function pctFromEvent(e) {
    const r = frame.getBoundingClientRect();
    const px = ((e.clientX - r.left) - view.x) / view.s / r.width * 100;
    const py = ((e.clientY - r.top) - view.y) / view.s / r.height * 100;
    return { x: px, y: py };
  }
  function fmtXY(p) {
    if (p.x < 0 || p.y < 0 || p.x > 100 || p.y > 100) return `${t.xy} · ${t.noCoords}`;
    return `${t.xy} ${p.x.toFixed(1)}, ${p.y.toFixed(1)}`;
  }

  const pts = new Map();
  let moved = 0;
  frame.addEventListener('pointerdown', e => {
    if (e.target.closest('.wk-atlas-zoom')) return;
    frame.setPointerCapture(e.pointerId);
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    moved = 0;
  });
  frame.addEventListener('pointermove', e => {
    const p = pctFromEvent(e);
    xy.textContent = fmtXY(p);
    if (!pts.has(e.pointerId)) return;
    if (pts.size === 1 && view.s > 1) {
      const prev = pts.get(e.pointerId);
      const dx = e.clientX - prev.x, dy = e.clientY - prev.y;
      moved += Math.hypot(dx, dy);
      view.x += dx; view.y += dy;
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      applyView();
    } else if (pts.size === 2) {
      const arr = [...pts.entries()];
      const other = arr[0][0] === e.pointerId ? arr[1][1] : arr[0][1];
      const prev = pts.get(e.pointerId);
      const d0 = Math.hypot(prev.x - other.x, prev.y - other.y);
      const d1 = Math.hypot(e.clientX - other.x, e.clientY - other.y);
      if (d0 > 0 && d1 > 0) {
        const midX = (e.clientX + other.x) / 2, midY = (e.clientY + other.y) / 2;
        zoomAt(midX, midY, view.s * (d1 / d0));
        moved += 8;
      }
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    }
  });
  function endPtr(e) {
    const was = moved;
    pts.delete(e.pointerId);
    if (e.type === 'pointerup' && was <= 8 && pts.size === 0) {
      const top = document.elementFromPoint(e.clientX, e.clientY);
      const pin = top && top.closest && top.closest('.wk-pin');
      if (pin && frame.contains(pin) && !e.target.closest('.wk-atlas-zoom')) pin.click();
    }
  }
  frame.addEventListener('pointerup', endPtr);
  frame.addEventListener('pointercancel', e => { pts.delete(e.pointerId); });
  frame.addEventListener('wheel', e => {
    e.preventDefault();
    zoomAt(e.clientX, e.clientY, view.s * (e.deltaY < 0 ? 1.18 : 0.85));
  }, { passive: false });
  btnIn.addEventListener('click', () => {
    const r = frame.getBoundingClientRect();
    zoomAt(r.left + r.width / 2, r.top + r.height / 2, view.s * 1.4);
  });
  btnOut.addEventListener('click', () => {
    const r = frame.getBoundingClientRect();
    zoomAt(r.left + r.width / 2, r.top + r.height / 2, view.s / 1.4);
  });
  btnReset.addEventListener('click', () => { view = { s: 1, x: 0, y: 0 }; applyView(); queueDraw(); });

  function onCats() {
    return new Set([...filters.querySelectorAll('input[data-cat]:checked')].map(i => i.getAttribute('data-cat')));
  }

  function cluster(points, size) {
    if (!size) return points.map(p => ({ x: p.x, y: p.y, items: [p] }));
    const buckets = new Map();
    for (const p of points) {
      const k = `${Math.floor(p.x / size)}:${Math.floor(p.y / size)}`;
      const b = buckets.get(k);
      if (b) b.push(p); else buckets.set(k, [p]);
    }
    const out = [];
    for (const items of buckets.values()) {
      let x = 0, y = 0;
      for (const p of items) { x += p.x; y += p.y; }
      out.push({ x: x / items.length, y: y / items.length, items });
    }
    const limit = 2.6;
    const merged = [];
    const used = new Set();
    for (let i = 0; i < out.length; i++) {
      if (used.has(i)) continue;
      let acc = out[i];
      for (let j = i + 1; j < out.length; j++) {
        if (used.has(j)) continue;
        if (Math.hypot(acc.x - out[j].x, acc.y - out[j].y) <= limit) {
          const items = acc.items.concat(out[j].items);
          let x = 0, y = 0;
          for (const p of items) { x += p.x; y += p.y; }
          acc = { x: x / items.length, y: y / items.length, items };
          used.add(j);
        }
      }
      merged.push(acc);
    }
    return merged;
  }

  function statusLabel(s) { return t.status[s] || t.status.unavailable; }

  function openCard(items, anchor) {
    for (const b of pins.querySelectorAll('.wk-pin')) b.setAttribute('aria-pressed', b === anchor ? 'true' : 'false');
    card.replaceChildren();
    const head = el('div', { class: 'wk-card-head' });
    head.append(el('strong', {}, t.here(items.length)));
    const close = el('button', { type: 'button' }, t.close);
    close.addEventListener('click', () => { card.hidden = true; setPossibleArea(false); if (anchor) anchor.setAttribute('aria-pressed', 'false'); });
    head.append(close);
    card.append(head);
    const seen = new Set();
    const unique = [];
    for (const it of items) {
      if (seen.has(it.rec.id)) continue;
      seen.add(it.rec.id);
      unique.push(it);
    }
    const cap = 8;
    unique.slice(0, cap).forEach((it, i) => card.append(entry(it, i === 0 && unique.length === 1)));
    if (unique.length > cap) card.append(el('p', {}, t.more(unique.length - cap)));
    card.hidden = false;
    setPossibleArea(false);
    card.scrollTop = 0;
    selected = unique[0] && unique[0].rec.id;
  }

  function entry(it, open) {
    const rec = it.rec, loc = it.loc;
    const d = el('details');
    if (open) d.open = true;
    const s = el('summary');
    s.append(el('span', { class: 'wk-map-n' }, nameOf(rec)));
    s.append(el('small', {}, categoryName(rec.category)));
    d.append(s);
    const st = el('p');
    st.append(el('span', { class: 'wk-atlas-status', 'data-s': rec.status || 'estimated' }, statusLabel(rec.status)));
    d.append(st);
    if (loc && loc.x != null) d.append(el('p', {}, `${t.pos} ${Number(loc.x).toFixed(1)}, ${Number(loc.y).toFixed(1)}`));
    else d.append(el('p', {}, t.noPos));
    const nLoc = (rec.locations || []).length;
    if (nLoc > 1) d.append(el('p', {}, t.locs(nLoc)));
    const lv = rec.level;
    if (lv && (lv.min != null || lv.max != null)) {
      const a = lv.min, b = lv.max;
      d.append(el('p', {}, `${t.level} : ${a != null && b != null && a !== b ? a + '–' + b : (a ?? b)}`));
    }
    if (rec.services && rec.services.length) d.append(el('p', {}, `${t.services} : ${rec.services.join(' · ')}`));
    const qst = rec.quests || {};
    for (const [key, label] of [['given', t.given], ['ended', t.ended]]) {
      const list = [...new Set((qst[key] || []).filter(Boolean))];
      if (list.length) d.append(el('p', {}, `${label} : ${list.join(' · ')}`));
    }
    const href = rec.sheet && rec.sheet.u && rec.sheet.u[lang];
    if (href) {
      const a = el('a', { class: 'wk-atlas-sheet', href: new URL(href, ROOT).pathname }, t.sheet);
      d.append(a);
    }
    return d;
  }

  function draw() {
    if (!current || !zoneReady) return;
    const on = onCats();
    const points = [];
    for (const rec of markers) {
      if (focusId && rec.id !== focusId) continue;
      if (!on.has(rec.category) && !(focusId && rec.id === focusId)) continue;
      for (const loc of locationsInMap(rec.locations, current.map)) {
        points.push({ x: loc.x, y: loc.y, rec, loc });
      }
    }
    pins.replaceChildren();
    if (!points.length) {
      msg.textContent = markers.length ? t.none : t.noneZone;
      return;
    }
    msg.textContent = '';
    const groups = cluster(points, cellSize(view.s));
    for (const g of groups) {
      const many = g.items.length > 1;
      const rec = g.items[0].rec;
      const label = many ? String(g.items.length) : '';
      const b = el('button', {
        type: 'button', class: 'wk-pin',
        'data-cat': many ? 'cluster' : rec.category,
        'aria-pressed': selected === rec.id && !many ? 'true' : 'false',
        'aria-label': many ? t.here(g.items.length) : `${nameOf(rec)}, ${t.pos} ${g.x.toFixed(1)}, ${g.y.toFixed(1)}`,
      }, many ? label : '');
      if (many) b.setAttribute('data-cluster', '');
      b.style.left = g.x + '%';
      b.style.top = g.y + '%';
      b.addEventListener('click', ev => {
        if (moved > 8) { ev.preventDefault(); return; }
        if (many && view.s < MAX_Z - 0.2 && g.items.length > 8) {
          const r = frame.getBoundingClientRect();
          const cx = r.left + (g.x / 100) * r.width * view.s + view.x;
          const cy = r.top + (g.y / 100) * r.height * view.s + view.y;
          zoomAt(cx, cy, Math.min(MAX_Z, view.s * 1.8));
        }
        openCard(g.items, b);
      });
      pins.append(b);
    }
  }
  function queueDraw() {
    if (redrawQueued) return;
    redrawQueued = true;
    requestAnimationFrame(() => { redrawQueued = false; draw(); });
  }

  function buildTiles(zone) {
    const info = zone.tiles;
    frame.className = 'wk-map-frame ' + info.frame;
    tiles.className = 'wk-map-tiles ' + info.grid;
    tiles.replaceChildren();
    for (let r = 0; r < info.rows; r++) {
      for (let c = 0; c < info.cols; c++) {
        const tileDir = lang === 'fr' ? `assets/carte/${zone.map}/fr` : `assets/carte/${zone.map}`;
        const tileV = lang === 'fr' ? '491e07' : info.tile_v;
        const img = el('img', {
          src: new URL(`${tileDir}/r${r}-c${c}.webp?v=${tileV}`, ROOT).pathname,
          alt: '', width: '256', height: '256', loading: 'eager', decoding: 'async',
        });
        tiles.append(img);
      }
    }
  }

  function updateZoneLink(zone) {
    zoneLink.replaceChildren();
    const href = zone.u && zone.u[lang];
    if (!href) return;
    const a = el('a', { class: 'wk-atlas-sheet', href: new URL(href, ROOT).pathname }, `${t.zoneSheet} : ${zone.name[lang] || zone.name.en}`);
    zoneLink.append(a);
  }

  async function cachedFetch(rel) {
    const url = new URL(`${rel}?v=${VER}`, ROOT);
    const key = url.href;
    if (mem.has(key)) return mem.get(key);
    const job = (async () => {
      try {
        if (self.caches) {
          const cache = await caches.open('wk-atlas-v49');
          let res = await cache.match(url);
          if (!res) {
            res = await fetch(url, { credentials: 'same-origin' });
            if (res.ok) await cache.put(url, res.clone());
          }
          if (!res.ok) throw new Error(res.status);
          return res.json();
        }
      } catch (e) { /* repli mémoire après un fetch simple */ }
      const res = await fetch(url, { credentials: 'same-origin' });
      if (!res.ok) throw new Error(res.status);
      return res.json();
    })();
    mem.set(key, job);
    job.catch(() => mem.delete(key));
    return job;
  }



  async function loadPositionIndex() {
    if (!posIndexPromise) {
      posIndexPromise = cachedFetch('assets/atlas/positions-forever-491e16/index.json').catch(() => ({ entities: {} }));
    }
    return posIndexPromise;
  }

  function loadZonePositions(mapId) {
    return cachedFetch('assets/atlas/positions-forever-491e16/' + mapId + '.json');
  }

  async function loadPositionRecord(mid) {
    if (!mid) return null;
    const index = await loadPositionIndex();
    const maps = (index && index.entities && index.entities[mid]) || [];
    if (!maps.length) return null;
    let rec = null;
    const locs = [];
    for (const mapId of maps) {
      const chunk = await loadZonePositions(mapId).catch(() => null);
      const ent = chunk?.entities?.[mid];
      const positions = locationsInMap(ent?.locations, mapId);
      if (!ent || !positions.length) continue;
      if (!rec) rec = Object.assign({}, ent, { locations: [] });
      locs.push(...positions);
    }
    if (!rec || !locs.length) return null;
    rec.locations = locs;
    rec.source = rec.source || 'forever-db';
    rec.confidence = rec.confidence || 'forever-db';
    return rec;
  }

  let lastFocusLocs = null;
  function focusViewOnLocations(locs) {
    if (locs) lastFocusLocs = locs;
    const pts = (locs || []).filter(L => current && L.map === current.map && L.x != null && L.y != null);
    if (!pts.length) return;
    const r = frame.getBoundingClientRect();
    if (!r.width || !r.height) return;
    const xs = pts.map(p => p.x), ys = pts.map(p => p.y);
    const minX = Math.min.apply(null, xs), maxX = Math.max.apply(null, xs);
    const minY = Math.min.apply(null, ys), maxY = Math.max.apply(null, ys);
    const cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
    const span = Math.max(maxX - minX, maxY - minY, 4);
    const need = Math.max(span + 12, 8);
    const next = Math.max(MIN_Z, Math.min(MAX_Z, 100 / need));
    view.s = next;
    view.x = r.width / 2 - (cx / 100) * r.width * view.s;
    view.y = r.height / 2 - (cy / 100) * r.height * view.s;
    applyView();
  }

  function positionToRec(ent) {
    return {
      id: ent.id,
      kind: ent.kind,
      category: ent.category || 'npc',
      name: ent.name || {},
      status: ent.confidence || ent.source || 'forever-db',
      locations: ent.locations || [],
      source: ent.source,
      credit: ent.credit,
    };
  }

  function injectFocus(ent) {
    if (!ent || !ent.locations || !ent.locations.length) return null;
    const rec = positionToRec(ent);
    if (!markers.some(m => m.id === rec.id)) markers = markers.concat([rec]);
    else markers = markers.map(m => m.id === rec.id ? Object.assign({}, m, { locations: rec.locations, status: rec.status, name: rec.name, category: rec.category }) : m);
    focusId = rec.id;
    filters.disabled = true;
    BOX.classList.add('is-focus');
    showFocusBanner(rec);
    return rec;
  }

  function clearFocus() {
    focusId = null;
    lastFocusLocs = null;
    filters.disabled = false;
    BOX.classList.remove('is-focus');
    filterBanner.hidden = true;
    filterBanner.replaceChildren();
  }

  function showFocusBanner(rec) {
    const n = (rec.locations || []).filter(L => current && L.map === current.map && L.x != null).length || (rec.locations || []).length;
    const conf = statusLabel(rec.status || rec.source || 'forever-db');
    filterBanner.replaceChildren();
    filterBanner.append(el('p', {}, t.focusOnly(nameOf(rec), n, conf)));
    const otherMaps = new Set((rec.locations || []).map(L => L.map).filter(m => !current || m !== current.map));
    if (otherMaps.size) filterBanner.append(el('p', {}, t.alsoMaps(otherMaps.size)));
    const clear = el('button', { type: 'button', class: 'wk-atlas-clear-focus' }, t.clearFocus);
    clear.addEventListener('click', async () => {
      ++focusRequest;
      clearFocus();
      const url = new URL(location.href);
      url.searchParams.delete('m');
      url.searchParams.delete('q');
      history.replaceState(null, '', url);
      if (current) await loadZone(current.map);
    });
    filterBanner.append(clear);
    filterBanner.hidden = false;
  }

  function showUndocumented(mid, query) {
    clearFocus();
    setPossibleArea(false);
    if (pins) pins.replaceChildren();
    card.replaceChildren();
    const head = el('div', { class: 'wk-card-head' });
    head.append(el('strong', {}, (lang === 'fr' && frenchName(mid)) || (query && query.trim()) || mid));
    const close = el('button', { type: 'button' }, t.close);
    close.addEventListener('click', () => { card.hidden = true; });
    head.append(close);
    card.append(head);
    card.append(el('p', {}, t.noZone));
    card.hidden = false;
    const url = new URL(location.href);
    url.searchParams.delete('z');
    url.searchParams.set('m', mid);
    if (query) url.searchParams.set('q', query);
    history.replaceState(null, '', url);
  }

  async function applySearchFocus(mid, query, zone) {
    const request = ++focusRequest;
    const ent = await loadPositionRecord(mid);
    if (request !== focusRequest) return;
    if (ent && ent.locations && ent.locations.length) {
      const wantMap = zone && zone.map;
      const onWant = wantMap && ent.locations.some(L => L.map === wantMap);
      if (!onWant) {
        const next = catalog.zones.find(z => z.map === ent.locations[0].map);
        if (next) zone = next;
      }
      if (!zone) { showUndocumented(mid, query); return false; }
      if (!await loadZone(zone.map) || request !== focusRequest) return;
      const rec = injectFocus(ent);
      focusViewOnLocations(rec.locations);
      draw();
      const loc = rec.locations.find(L => L.map === zone.map) || rec.locations[0];
      openCard([{ rec, loc }], null);
      const url = new URL(location.href);
      url.searchParams.set('z', zone.id);
      url.searchParams.set('m', mid);
      if (query) url.searchParams.set('q', query);
      history.replaceState(null, '', url);
      wrap.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      requestAnimationFrame(() => {
        requestAnimationFrame(() => {
          if (request !== focusRequest || focusId !== mid) return;
          focusViewOnLocations(rec.locations); applyView(); draw();
        });
      });
      return true;
    }
    if (zone) {
      clearFocus();
      if (!await loadZone(zone.map) || request !== focusRequest) return;
      showFocusFallback(mid, query, zone);
      return false;
    }
    showUndocumented(mid, query);
    return false;
  }

  async function loadZone(mapId) {
    const zone = catalog.zones.find(z => z.map === Number(mapId));
    if (!zone) return false;
    const request = ++zoneRequest;
    current = zone;
    zoneReady = false;
    markers = [];
    pins.replaceChildren();
    refreshLegend();
    sel.value = String(zone.map);
    view = { s: 1, x: 0, y: 0 };
    buildTiles(zone);
    applyView();
    updateZoneLink(zone);
    card.hidden = true;
    setPossibleArea(false);
    msg.textContent = t.loadingZone;
    try {
      const data = await loadZonePositions(zone.map);
      if (request !== zoneRequest) return false;
      markers = recordsForMap(data, zone.map);
      zoneReady = true;
      const url = new URL(location.href);
      url.searchParams.set('z', zone.id);
      history.replaceState(null, '', url);
      refreshLegend();
      draw();
      return true;
    } catch (e) {
      if (request === zoneRequest) msg.textContent = t.loadFail;
      return false;
    }
  }

  function setPossibleArea(on) {
    // Only the official loaded zone, never a guessed sub-area.
    possible.hidden = !on;
    possible.setAttribute('aria-hidden', on ? 'false' : 'true');
    if (on) {
      possible.setAttribute('role', 'img');
      possible.setAttribute('aria-label', t.possibleArea);
    } else {
      possible.removeAttribute('role');
      possible.removeAttribute('aria-label');
    }
  }

  function showFocusFallback(mid, query, zone) {
    const title = (lang === 'fr' && frenchName(mid)) || (query && query.trim()) || mid;
    card.replaceChildren();
    const head = el('div', { class: 'wk-card-head' });
    head.append(el('strong', {}, title));
    const close = el('button', { type: 'button' }, t.close);
    close.addEventListener('click', () => { card.hidden = true; setPossibleArea(false); });
    head.append(close);
    card.append(head);
    card.append(el('p', {}, t.inZone));
    card.append(el('p', {}, t.noPin));
    const href = zone && zone.u && zone.u[lang];
    if (href) {
      let path = href;
      if (mid && mid.startsWith('npc:')) path = href + '#npc-' + mid.slice(4);
      const u = new URL(path, ROOT);
      card.append(el('a', { class: 'wk-atlas-sheet', href: u.pathname + u.hash }, t.openAnchor));
    }
    card.hidden = false;
    setPossibleArea(true);
    const url = new URL(location.href);
    if (zone && zone.id) url.searchParams.set('z', zone.id);
    url.searchParams.set('m', mid);
    if (query) url.searchParams.set('q', query);
    history.replaceState(null, '', url);
    BOX.scrollIntoView({ block: 'start' });
  }

  function fillZones() {
    const groups = { kalimdor: [], 'eastern-kingdoms': [], other: [] };
    for (const z of catalog.zones) {
      const key = groups[z.continent] ? z.continent : 'other';
      groups[key].push(z);
    }
    sel.replaceChildren();
    for (const [key, list] of Object.entries(groups)) {
      if (!list.length) continue;
      const og = el('optgroup', { label: t.continents[key] });
      for (const z of list) og.append(el('option', { value: String(z.map) }, z.name[lang] || z.name.en));
      sel.append(og);
    }
  }

  function refreshLegend() {
    const counts = new Map();
    for (const rec of markers) counts.set(rec.category, (counts.get(rec.category) || 0) + 1);
    for (const lab of filters.querySelectorAll('label[data-cat]')) {
      const id = lab.dataset.cat;
      const n = counts.get(id) || 0;
      const input = lab.querySelector('input');
      const badge = lab.querySelector('small');
      input.checked = n > 0 && !mutedCats.has(id);
      input.disabled = !n;
      lab.hidden = !n;
      lab.classList.toggle('is-empty', !n);
      badge.textContent = String(n);
      badge.title = t.documented(n);
    }
  }

  function fillFilters() {
    for (const c of catalog.categories) {
      const lab = el('label', { 'data-cat': c.id, hidden: '', class: 'is-empty' });
      const inp = el('input', { type: 'checkbox', 'data-cat': c.id, disabled: '' });
      const sw = el('span', { class: 'wk-swatch', 'data-cat': c.id, 'aria-hidden': 'true' });
      lab.append(inp, sw, el('span', {}, categoryName(c.id)), el('small', { class: 'wk-atlas-count' }));
      inp.addEventListener('change', () => {
        if (inp.checked) mutedCats.delete(c.id);
        else mutedCats.add(c.id);
        queueDraw();
      });
      filters.append(lab);
    }
  }

  function fold(s) { return (s || '').toLocaleLowerCase(lang); }

  async function ensureSearch() {
    if (searchIndex) return searchIndex;
    searchIndex = (await cachedFetch(catalog.search)).markers || [];
    return searchIndex;
  }

  async function runSearch() {
    const needle = fold(q.value.trim());
    hits.replaceChildren();
    if (needle.length < 2) { hits.hidden = true; return; }
    const [all] = await Promise.all([ensureSearch(), loadFrenchNames()]);
    if (needle !== fold(q.value.trim())) return;
    const found = [];
    for (const m of all) {
      const n = m.n || {};
      if (fold(n.fr).includes(needle) || fold(n.en).includes(needle) || fold(frenchName(m.id)).includes(needle)) found.push(m);
      if (found.length >= 20) break;
    }
    if (!found.length) {
      hits.append(el('li', {}, t.hits(0)));
      hits.hidden = false;
      return;
    }
    for (const m of found) {
      const li = el('li', { role: 'option' });
      const b = el('button', { type: 'button' });
      const title = nameOf(m);
      b.append(el('span', {}, title));
      const zid = (m.m && m.m[0]) || null;
      const z = zid && catalog.zones.find(z => z.map === zid);
      const cat = (catalog.categories.find(c => c.id === m.c) || {}).name || {};
      const where = z ? (z.name[lang] || z.name.en) : t.unlocated;
      b.append(el('small', {}, `${cat[lang] || cat.en || m.c} · ${where}`));
      b.addEventListener('click', async () => {
        hits.hidden = true;
        q.value = title;
        if (m.id) {
          const z = zid && catalog.zones.find(z => z.map === zid);
          await applySearchFocus(m.id, title, z);
        } else if (zid) await loadZone(zid);
        else {
          card.replaceChildren();
          card.append(entry({ rec: { id: m.id, name: m.n, category: m.c, status: m.s, sheet: m.u ? { u: m.u } : null, locations: [] }, loc: null }, true));
          const close = el('button', { type: 'button' }, t.close);
          close.addEventListener('click', () => { card.hidden = true; });
          const head = el('div', { class: 'wk-card-head' });
          head.append(el('strong', {}, title), close);
          card.insertBefore(head, card.firstChild);
          card.hidden = false;
        }
      });
      li.append(b); hits.append(li);
    }
    hits.hidden = false;
  }
  q.addEventListener('input', () => { runSearch(); });
  q.addEventListener('focus', () => { ensureSearch(); });
  document.addEventListener('click', ev => { if (!searchWrap.contains(ev.target)) hits.hidden = true; });
  BOX.addEventListener('keydown', e => {
    if (e.key === 'Escape') { card.hidden = true; hits.hidden = true; setPossibleArea(false); }
  });
  sel.addEventListener('change', async () => {
    const request = ++focusRequest;
    const mapId = Number(sel.value);
    const previousFocus = focusId;
    clearFocus();
    const url = new URL(location.href);
    url.searchParams.delete('m');
    url.searchParams.delete('q');
    history.replaceState(null, '', url);
    if (!await loadZone(mapId) || request !== focusRequest || !previousFocus) return;
    const ent = markers.find(rec => rec.id === previousFocus);
    if (ent) {
      injectFocus(ent);
      url.searchParams.set('z', current.id);
      url.searchParams.set('m', previousFocus);
      history.replaceState(null, '', url);
      draw();
    }
  });
  function refitMap() {
    applyView();
    if (focusId && lastFocusLocs) focusViewOnLocations(lastFocusLocs);
  }
  window.addEventListener('resize', refitMap);
  window.addEventListener('pageshow', refitMap);
  if (typeof ResizeObserver === 'function') {
    let lastW = 0, lastH = 0;
    new ResizeObserver(() => {
      const r = frame.getBoundingClientRect();
      if (!r.width || !r.height) return;
      if (r.width === lastW && r.height === lastH) return;
      lastW = r.width; lastH = r.height;
      refitMap();
    }).observe(frame);
  }

  (async () => {
    try {
      [catalog] = await Promise.all([cachedFetch('atlas-data.json'), lang === 'fr' && loadFrenchNames()]);
    } catch (e) {
      msg.textContent = t.loadFail;
      return;
    }
    fillZones();
    fillFilters();
    const params = new URLSearchParams(location.search);
    const want = params.get('z');
    const mid = params.get('m');
    const zoneFromZ = want ? catalog.zones.find(z => z.id === want || String(z.map) === want) : null;
    const q0 = params.get('q');
    if (q0) { q.value = q0; }
    // Search → Atlas: pin from forever-db when it exists; otherwise the possible-area
    // veil on a known zone. Never invent a coordinate or a default zone for a missing pin.
    if (mid) {
      await applySearchFocus(mid, q0, zoneFromZ);
    } else {
      const zone = zoneFromZ || catalog.zones.find(z => z.id === 'durotar') || catalog.zones[0];
      await loadZone(zone.map);
      if (q0) runSearch();
    }
  })();
}
