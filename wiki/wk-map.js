// Wowkipedia : carte interactive de zone. Module sans dépendance, compatible CSP (script-src 'self', style-src 'self') :
// les positions passent par le CSSOM (element.style), jamais par un attribut style dans le HTML.
// V49.1 MM08 : chargement différé, zoom, formes distinctes des couleurs, grille SVG de repli, aucun repère inventé.
// V49.1 elite-06 : sur les pages FR, les noms de repères utilisent n_fr / n.fr uniquement s’ils existent (sources officielles ou données FR déjà présentes). Pas de traduction inventée.
const T = {
  fr: { roles: { giver: 'Donne une quête', ender: 'Reçoit une quête', target: 'Cible de quête', dropper: 'Porte un objet de quête', holder: 'Contient un objet de quête' },
        kinds: { npc: 'PNJ', object: 'Objet du décor', creature: 'Créature', vendor: 'Vendeur', trainer: 'Maître', herb: 'Plante', ore: 'Gisement', instance: 'Entrée d’instance' },
        pos: 'position', given: 'Quêtes données', ended: 'Quêtes à rendre', here: n => n > 1 ? `${n} repères ici` : '1 repère', more: n => `+ ${n} autres repères proches`,
        pinNote: '', close: 'Fermer', fail: 'La carte n’a pas pu être chargée. La liste des repères reste disponible ci-dessous.',
        empty: 'Aucune coordonnée documentée pour cette carte. Aucun repère n’est affiché.',
        quests: n => n > 1 ? `${n} quêtes` : `${n} quête`, marker: 'Repère',
        zoomIn: 'Zoom avant', zoomOut: 'Zoom arrière', zoomReset: 'Réinitialiser le zoom',
        openSheet: 'Voir sur la fiche' },
  en: { roles: { giver: 'Gives a quest', ender: 'Takes a quest', target: 'Quest target', dropper: 'Carries a quest item', holder: 'Holds a quest item' },
        kinds: { npc: 'NPC', object: 'World object', creature: 'Creature', vendor: 'Vendor', trainer: 'Trainer', herb: 'Herb node', ore: 'Ore node', instance: 'Instance entrance' },
        pos: 'position', given: 'Quests given', ended: 'Quests to turn in', here: n => n > 1 ? `${n} markers here` : '1 marker', more: n => `+ ${n} more markers nearby`,
        pinNote: '', close: 'Close', fail: 'The map could not be loaded. The list of markers is still available below.',
        empty: 'No documented coordinates for this map. No marker is shown.',
        quests: n => n > 1 ? `${n} quests` : `${n} quest`, marker: 'Marker',
        zoomIn: 'Zoom in', zoomOut: 'Zoom out', zoomReset: 'Reset zoom',
        openSheet: 'See on this sheet' },
};
const ORDER = ['giver', 'ender', 'target', 'dropper', 'holder'];
const NEAR = 2.5;
const MAX_LIST = 8;
const ZMIN = 1;
const ZMAX = 3;
const ZSTEP = 0.5;

(function loadEliteMapChrome() {
  if (typeof document === 'undefined') return;
  if (document.querySelector('link[href*="wk-site.css"]')) { if (document.body) document.body.classList.add('wk-css-tools'); return; }  /* étape 22 : feuille unique, portée outils */
  if (document.querySelector('link[href*="wk-tools.css"]')) return;
  const l = document.createElement('link');
  l.rel = 'stylesheet';
  l.href = new URL('wk-tools.css?v=491e21', import.meta.url).href;
  document.head.append(l);
})();


function pinName(p, lang) {
  // Official/existing FR only: n_fr or n.fr. Never invent a translation.
  if (p && p.n && typeof p.n === 'object') return p.n[lang] || p.n.fr || p.n.en || '';
  if (lang === 'fr' && p && p.n_fr) return p.n_fr;
  return (p && p.n) || '';
}
function pinNameEn(p) {
  if (p && p.n && typeof p.n === 'object') return p.n.en || p.n.fr || '';
  return (p && p.n) || '';
}

function el(tag, attrs = {}, text) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text != null) e.textContent = text;
  return e;
}
function mainRole(roles) {
  for (const r of ORDER) if (roles.includes(r)) return r === 'holder' ? 'dropper' : r;
  return 'target';
}
function shapeFor(role, kind) {
  if (kind === 'herb' || kind === 'ore') return 'diamond';
  if (kind === 'instance') return 'triangle';
  if (kind === 'vendor' || kind === 'trainer') return 'square';
  if (role === 'ender') return 'square';
  if (role === 'target') return 'diamond';
  if (role === 'dropper' || role === 'holder') return 'triangle';
  return 'circle';
}

function svgGrid(width = 400, height = 300) {
  const svg = el('svg', {class: 'wk-map-grid', viewBox: `0 0 ${width} ${height}`, width: String(width), height: String(height), 'aria-hidden': 'true', focusable: 'false'});
  const ns = 'http://www.w3.org/2000/svg';
  svg.setAttribute('xmlns', ns);
  const bg = document.createElementNS(ns, 'rect');
  bg.setAttribute('width', '100%'); bg.setAttribute('height', '100%'); bg.setAttribute('fill', '#0b1828');
  svg.appendChild(bg);
  for (let i = 1; i < 10; i += 1) {
    const v = document.createElementNS(ns, 'line');
    v.setAttribute('x1', String(width * i / 10)); v.setAttribute('x2', String(width * i / 10));
    v.setAttribute('y1', '0'); v.setAttribute('y2', String(height));
    v.setAttribute('stroke', '#806039'); v.setAttribute('stroke-opacity', '0.45'); v.setAttribute('stroke-width', '1');
    const h = document.createElementNS(ns, 'line');
    h.setAttribute('y1', String(height * i / 10)); h.setAttribute('y2', String(height * i / 10));
    h.setAttribute('x1', '0'); h.setAttribute('x2', String(width));
    h.setAttribute('stroke', '#806039'); h.setAttribute('stroke-opacity', '0.45'); h.setAttribute('stroke-width', '1');
    svg.appendChild(v); svg.appendChild(h);
  }
  return svg;
}

function findSheetAnchor(name) {
  if (!name) return null;
  const exact = document.getElementById(name);
  if (exact) return `#${CSS.escape ? CSS.escape(name) : name}`;
  const needle = name.toLowerCase();
  for (const node of document.querySelectorAll('[id]')) {
    const label = (node.getAttribute('data-name') || node.textContent || '').trim().toLowerCase();
    if (label === needle && node.id) return `#${node.id}`;
  }
  return null;
}

async function setup(box) {
  if (box.dataset.wkMapReady) return;
  box.dataset.wkMapReady = '1';
  const lang = box.getAttribute('data-lang') === 'en' ? 'en' : 'fr';
  const t = T[lang] || T.fr;
  const layer = box.querySelector('.wk-map-pins') || el('div', {class: 'wk-map-pins'});
  const frame = box.querySelector('.wk-map-frame');
  if (frame && !layer.parentNode) frame.appendChild(layer);
  const card = box.querySelector('.wk-map-card') || el('div', {class: 'wk-map-card', hidden: ''});
  if (!card.parentNode) box.appendChild(card);
  let data;
  try {
    const res = await fetch(box.getAttribute('data-map'), { credentials: 'same-origin' });
    if (!res.ok) throw new Error(res.status);
    data = await res.json();
  } catch (e) {
    card.hidden = false;
    card.textContent = t.fail;
    return;
  }
  const focusId = box.getAttribute('data-pin-id');
  const pinsData = (data.pins || []).filter(p => Number.isFinite(p.x) && Number.isFinite(p.y) && (!focusId || String(p.id) === String(focusId)));
  if (!pinsData.length) {
    const note = el('p', {class: 'wk-map-empty'}, t.empty);
    box.insertBefore(note, card);
    return;
  }
  const tiles = frame?.querySelector('.wk-map-tiles');
  if (tiles) {
    const imgs = [...tiles.querySelectorAll('img')];
    const onFail = () => {
      if (tiles.querySelector('.wk-map-grid')) return;
      if (imgs.length && imgs.some(img => img.naturalWidth > 0)) return;
      tiles.appendChild(svgGrid());
    };
    if (!imgs.length) tiles.appendChild(svgGrid());
    else {
      let left = imgs.length;
      for (const img of imgs) {
        if (img.complete) { left -= 1; if (!left) onFail(); }
        else {
          img.addEventListener('error', () => { left -= 1; if (!left) onFail(); }, {once: true});
          img.addEventListener('load', () => { left -= 1; if (!left) onFail(); }, {once: true});
        }
      }
    }
  } else if (frame && !frame.querySelector('.wk-map-tiles')) {
    const hold = el('div', {class: 'wk-map-tiles wk-map-tiles-fallback'});
    hold.appendChild(svgGrid());
    frame.insertBefore(hold, layer);
  }

  let scene = frame?.querySelector('.wk-map-scene');
  if (frame && !scene) {
    scene = el('div', {class: 'wk-map-scene'});
    const tilesNode = frame.querySelector('.wk-map-tiles');
    if (tilesNode) scene.appendChild(tilesNode);
    scene.appendChild(layer);
    frame.insertBefore(scene, frame.firstChild);
  }

  let zoom = 1;
  const applyZoom = () => { if (scene) scene.style.transform = `scale(${zoom})`; };
  if (frame && !frame.querySelector('.wk-map-zoom')) {
    const tools = el('div', {class: 'wk-map-zoom', role: 'group', 'aria-label': t.zoomIn});
    const mk = (label, fn) => {
      const b = el('button', {type: 'button'}, label);
      b.addEventListener('click', fn);
      return b;
    };
    tools.appendChild(mk('+', () => { zoom = Math.min(ZMAX, zoom + ZSTEP); applyZoom(); }));
    tools.lastChild.setAttribute('aria-label', t.zoomIn);
    tools.appendChild(mk('−', () => { zoom = Math.max(ZMIN, zoom - ZSTEP); applyZoom(); }));
    tools.lastChild.setAttribute('aria-label', t.zoomOut);
    tools.appendChild(mk('1:1', () => { zoom = 1; applyZoom(); }));
    tools.lastChild.setAttribute('aria-label', t.zoomReset);
    frame.appendChild(tools);
  }

  const pins = [];
  for (const p of pinsData) {
    const role = mainRole(p.r || []);
    const kind = p.k || 'npc';
    const shape = shapeFor(role, kind);
    const glyph = role === 'giver' ? '!' : role === 'ender' ? '?' : '';
    const b = el('button', { type: 'button', class: 'wk-pin', 'data-role': role, 'data-kind': kind, 'data-id': String(p.id), 'data-shape': shape, 'aria-pressed': 'false',
      'aria-label': `${pinName(p, lang) || t.marker} (${t.kinds[kind] || kind}, ${t.roles[role] || role}), ${t.pos} ${p.x}, ${p.y}` }, glyph);
    b.style.left = p.x + '%';
    b.style.top = p.y + '%';
    b.addEventListener('click', () => show(p, b));
    layer.appendChild(b);
    pins.push({ p, b, role });
  }
  function entry(p, open) {
    const q = data.quests[`${p.k}:${p.id}`] || {};
    const n = new Set([...(q.g || []), ...(q.e || [])]).size;
    const d = el('details');
    if (open) d.open = true;
    const s = el('summary');
    s.appendChild(el('span', { class: 'wk-map-n' }, pinName(p, lang) || t.marker));
    s.appendChild(el('small', {}, `${[t.kinds[p.k] || p.k, ...(p.r || []).map(r => t.roles[r] || r)].filter(Boolean).join(' · ')}${n ? ' — ' + t.quests(n) : ''}`));
    d.appendChild(s);
    d.appendChild(el('p', {}, `${t.pos} ${p.x}, ${p.y}`));
    const href = findSheetAnchor(pinNameEn(p));
    if (href) {
      const a = el('a', {href, class: 'wk-map-sheet'}, t.openSheet);
      d.appendChild(a);
    }
    for (const [key, label] of [['g', t.given], ['e', t.ended]]) {
      if (!q[key] || !q[key].length) continue;
      d.appendChild(el('p', {}, `${label} : ${[...new Set(q[key])].join(' · ')}`));
    }
    return d;
  }
  function show(p, b) {
    for (const x of pins) x.b.setAttribute('aria-pressed', x.b === b ? 'true' : 'false');
    const near = [];
    const seen = new Set([`${p.k}:${p.id}`]);
    for (const x of pins) {
      const key = `${x.p.k}:${x.p.id}`;
      const dist = Math.hypot(x.p.x - p.x, x.p.y - p.y);
      if (x.b.hidden || seen.has(key) || dist > NEAR) continue;
      seen.add(key);
      near.push([dist, x.p]);
    }
    near.sort((a, b2) => a[0] - b2[0]);
    card.replaceChildren();
    const head = el('div', { class: 'wk-card-head' });
    head.appendChild(el('strong', {}, t.here(near.length + 1)));
    const close = el('button', { type: 'button' }, t.close);
    close.addEventListener('click', () => { card.hidden = true; b.setAttribute('aria-pressed', 'false'); b.focus(); });
    head.appendChild(close);
    card.appendChild(head);
    card.appendChild(entry(p, true));
    for (const [, x] of near.slice(0, MAX_LIST - 1)) card.appendChild(entry(x, false));
    if (near.length > MAX_LIST - 1) card.appendChild(el('p', {}, t.more(near.length - (MAX_LIST - 1))));
    if (t.pinNote) card.appendChild(el('p', { class: 'wk-map-credit' }, t.pinNote));
    card.hidden = false;
    card.scrollTop = 0;
  }
  function filter() {
    const on = new Set([...box.querySelectorAll('.wk-map-filters input:checked')].map(i => i.getAttribute('data-role')));
    for (const x of pins) x.b.hidden = on.size ? !on.has(x.role) : false;
  }
  for (const i of box.querySelectorAll('.wk-map-filters input')) i.addEventListener('change', filter);
  box.addEventListener('keydown', e => { if (e.key === 'Escape' && !card.hidden) card.hidden = true; });
  filter();
}

function observe(box) {
  if (!('IntersectionObserver' in window)) { setup(box); return; }
  const io = new IntersectionObserver((entries, obs) => {
    for (const item of entries) {
      if (!item.isIntersecting) continue;
      obs.unobserve(item.target);
      setup(item.target);
    }
  }, { rootMargin: '200px 0px', threshold: 0.01 });
  io.observe(box);
}

for (const box of document.querySelectorAll('.wk-map[data-map]')) observe(box);

export { el, T, mainRole, setup, observe, shapeFor };
