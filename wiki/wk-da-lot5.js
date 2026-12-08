/* Étape 22, lot 5 : Butin mondial (07), Professions (08) et Routes de farm (09).
   Données réelles uniquement : data/da-world-loot.json (3 084 entrées worldLoot des fichiers de zone),
   data/da-metier-*.json (client Forever), data/da-farm.json (positions de récolte du client).
   Aucune valeur inventée : ce qui manque s'affiche « Non documenté ». Pas de style inline (CSP) : les
   positions passent par des attributs SVG. */
const V = '491e37';
const lang = (document.documentElement.lang || 'fr').toLowerCase().startsWith('en') ? 'en' : 'fr';
const T = (fr, en) => (lang === 'en' ? en : fr);
const NS = 'http://www.w3.org/2000/svg';
const ND = T('Non documenté', 'Not documented');
const nf = new Intl.NumberFormat(lang === 'en' ? 'en-GB' : 'fr-FR', { maximumFractionDigits: 2 });
const n1 = new Intl.NumberFormat(lang === 'en' ? 'en-GB' : 'fr-FR', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const fold = (s) => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[’']/g, ' ').trim();
function el(tag, cls, text) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text != null) n.textContent = text;
  return n;
}
function link(href, cls, text) { const a = el('a', cls, text); a.href = href; return a; }
const getJSON = (url) => fetch(url + (url.includes('?') ? '&' : '?') + 'v=' + V, { credentials: 'same-origin' }).then((r) => (r.ok ? r.json() : null)).catch(() => null);
const pct = (v) => (v == null ? ND : '≈ ' + nf.format(v) + ' %');
const nm = (fr, en) => (lang === 'en' && en ? en : fr);

/* Barre du bandeau : filtre local (formulaire data-wk-da-local) */
function localSearch(onQuery) {
  const form = document.querySelector('form[data-wk-da-local]');
  const input = form?.querySelector('input[name="q"]');
  const q0 = new URLSearchParams(location.search).get('q') || '';
  if (input && q0) input.value = q0;
  if (form) {
    form.addEventListener('submit', (e) => { e.preventDefault(); onQuery(input.value); });
    let t = 0;
    input.addEventListener('input', () => { clearTimeout(t); t = setTimeout(() => onQuery(input.value), 180); });
  }
  return q0;
}

/* ============================== 07 Butin mondial ============================== */
async function worldLoot(root) {
  const pre = root.dataset.pre || '../../';
  const status = root.querySelector('[data-wk-da-wstatus]');
  const rowsBox = root.querySelector('[data-wk-da-wrows]');
  const empty = root.querySelector('[data-wk-da-wempty]');
  const more = root.querySelector('[data-wk-da-wmore]');
  const zSel = root.querySelector('[data-wk-da-wzone]');
  const cSel = root.querySelector('[data-wk-da-wtype]');
  const data = await getJSON(root.dataset.data);
  if (!data) { status.textContent = T('Données indisponibles.', 'Data unavailable.'); return; }
  const items = data.items, npcs = data.npcs, zones = data.zones;
  const cls = data.classes;
  const idx = data.rows.map((r) => {
    const it = items[r[0]];
    const src = r[7].map((s) => npcs[s[0]]).filter(Boolean).map((n) => n[0] + ' ' + (n[1] || '')).join(' ');
    return fold(it[0] + ' ' + (it[1] || '') + ' ' + src);
  });
  const state = { q: '', z: '', c: '', shown: 40 };
  const rowEl = (r) => {
    const it = items[r[0]];
    const row = el('div', 'wk-da-wrow');
    const c1 = el('div', 'wk-da-wcell is-obj');
    const img = el('img', 'wk-da-wicon');
    if (it[6]) { img.src = `${pre}assets/icone-jeu-${it[6]}.webp`; img.alt = ''; img.width = 32; img.height = 32; img.loading = 'lazy'; img.decoding = 'async'; c1.append(img); }
    const name = nm(it[0], it[1]);
    const fiche = lang === 'en' ? it[5] : it[4];
    const a = fiche ? link(`${pre}${lang}/${lang === 'en' ? 'items' : 'objets'}/${fiche}/`, 'wk-da-loot-n', name) : el('span', 'wk-da-loot-n', name);
    a.dataset.q = String(it[2] ?? 1);
    const txt = el('span', 'wk-da-wtxt');
    txt.append(a, el('small', null, (cls[it[3]] ? cls[it[3]][lang === 'en' ? 1 : 0] : ND) + (data.quality?.[lang]?.[it[2]] ? ' · ' + data.quality[lang][it[2]] : '')));
    c1.append(txt);
    const c2 = el('div', 'wk-da-wcell is-src');
    const ul = el('ul', 'wk-da-wsrc');
    for (const s of r[7]) {
      const n = npcs[s[0]];
      if (!n) continue;
      const li = el('li');
      li.append(el('span', null, nm(n[0], n[1])), el('small', null, `${pct(s[1])}${s[2] != null ? ` (${s[2]}/${s[3]})` : ''}`));
      ul.append(li);
    }
    c2.append(ul);
    if (r[8] > r[7].length) c2.append(el('small', 'wk-da-wplus', T(`+ ${r[8] - r[7].length} autre(s) source(s)`, `+ ${r[8] - r[7].length} more source(s)`)));
    const c3 = el('div', 'wk-da-wcell is-prov');
    const z = zones[r[1]];
    c3.append(link(`${pre}${lang === 'en' ? z[4] : z[3]}`, 'wk-da-wzone', lang === 'en' ? z[2] : z[1]));
    const lv = r[5] == null ? ND : (r[5] === r[6] ? String(r[5]) : `${r[5]}–${r[6]}`);
    c3.append(el('small', null, T(`Niveaux ${lv} · taux pondéré ${pct(r[2])} (${r[3]}/${r[4]} victoires)`, `Levels ${lv} · weighted rate ${pct(r[2])} (${r[3]}/${r[4]} kills)`)));
    row.append(c1, c2, c3);
    return row;
  };
  const draw = () => {
    const q = fold(state.q);
    const active = q.length >= 2 || state.z !== '' || state.c !== '';
    rowsBox.replaceChildren();
    more.hidden = true;
    if (!active) {
      empty.hidden = false; rowsBox.hidden = true;
      status.textContent = '';
      return;
    }
    const terms = q.split(/\s+/).filter((w) => w.length >= 2);
    const res = [];
    data.rows.forEach((r, i) => {
      if (state.z !== '' && String(r[1]) !== state.z) return;
      if (state.c !== '' && String(items[r[0]][3]) !== state.c) return;
      if (terms.length && !terms.every((w) => idx[i].includes(w))) return;
      res.push(r);
    });
    res.sort((a, b) => (b[2] || 0) - (a[2] || 0));
    empty.hidden = res.length > 0; rowsBox.hidden = res.length === 0;
    status.textContent = T(`${nf.format(res.length)} résultat(s) sur ${nf.format(data.count)} entrées du butin mondial.`, `${nf.format(res.length)} result(s) out of ${nf.format(data.count)} world loot entries.`);
    if (!res.length) {
      empty.querySelector('.wk-da-empty-t').textContent = T('Aucun objet trouvé.', 'No item found.');
      return;
    }
    const frag = document.createDocumentFragment();
    res.slice(0, state.shown).forEach((r) => frag.append(rowEl(r)));
    rowsBox.append(frag);
    if (res.length > state.shown) { more.hidden = false; more.textContent = T(`Afficher plus (${res.length - state.shown} restants)`, `Show more (${res.length - state.shown} left)`); }
  };
  more.addEventListener('click', () => { state.shown += 40; draw(); });
  zSel.addEventListener('change', () => { state.z = zSel.value; state.shown = 40; draw(); });
  cSel.addEventListener('change', () => { state.c = cSel.value; state.shown = 40; draw(); });
  state.q = localSearch((q) => { state.q = q; state.shown = 40; draw(); });
  draw();
}

/* ============================== 08 Professions ============================== */
const ACQ = {
  trainer: T('Formateur', 'Trainer'), 'recipe-item': T('Objet recette', 'Recipe item'), reputation: T('Réputation', 'Reputation'),
  quest: T('Quête', 'Quest'), drop: T('Butin', 'Drop'), vendor: T('Vendeur', 'Vendor'), unknown: ND,
};
async function professions(root) {
  const pre = root.dataset.pre || '../../';
  const view = root.querySelector('[data-wk-da-profview]');
  const intro = view.cloneNode(true);
  const btns = [...root.querySelectorAll('[data-wk-da-prof]')];
  const cache = {};
  const state = { id: '', q: '', b: '', shown: 30 };
  const brackets = [['', T('Toutes les compétences', 'All skill levels')], ['1-75', '1–75'], ['76-150', '76–150'], ['151-225', '151–225'], ['226-300', '226–300']];
  const render = () => {
    const d = cache[state.id];
    if (!d) return;
    const page = `${pre}${d.pages[lang === 'en' ? 1 : 0]}`;
    const box = el('div', 'wk-da-profdetail');
    const head = el('div', 'wk-da-profhead');
    const h = el('h3', 'wk-da-proftitle', nm(d.fr, d.en));
    const acq = {};
    d.recipes.forEach((r) => { acq[r[3]] = (acq[r[3]] || 0) + 1; });
    const chips = el('ul', 'wk-da-chips');
    Object.entries(acq).sort((a, b) => b[1] - a[1]).forEach(([k, v]) => chips.append(el('li', null, `${ACQ[k] || k} ${nf.format(v)}`)));
    head.append(h, el('p', 'wk-da-note', T(`${nf.format(d.recipes.length)} recettes · client Forever ${d.gameVersion}`, `${nf.format(d.recipes.length)} recipes · Forever client ${d.gameVersion}`)), chips,
      link(page, 'wk-da-outline', T('Page complète des recettes →', 'Full recipe page →')));
    const tools = el('div', 'wk-da-proftools');
    const lab = el('label', 'visually-hidden', T('Compétence', 'Skill')); lab.htmlFor = 'wk-da-pbr';
    const sel = el('select', 'wk-da-nselect'); sel.id = 'wk-da-pbr';
    brackets.forEach(([v, t]) => { const o = el('option', null, t); o.value = v; if (v === state.b) o.selected = true; sel.append(o); });
    sel.addEventListener('change', () => { state.b = sel.value; state.shown = 30; render(); });
    const status = el('p', 'wk-da-bstatus'); status.setAttribute('role', 'status');
    tools.append(lab, sel, status);
    const q = fold(state.q);
    const terms = q.split(/\s+/).filter((w) => w.length >= 2);
    const [lo, hi] = state.b ? state.b.split('-').map(Number) : [0, 1e9];
    const mats = d.materials;
    const res = d.recipes.filter((r) => {
      const sk = r[2] ?? 0;
      if (state.b && (sk < lo || sk > hi)) return false;
      if (!terms.length) return true;
      const hay = fold(r[0] + ' ' + (r[1] || '') + ' ' + r[6].map((g) => (mats[g[0]] ? mats[g[0]][0] + ' ' + mats[g[0]][1] : '')).join(' '));
      return terms.every((w) => hay.includes(w));
    });
    status.textContent = T(`${nf.format(res.length)} recette(s) affichée(s)`, `${nf.format(res.length)} recipe(s) shown`) + (state.q ? T(` pour « ${state.q} »`, ` for “${state.q}”`) : '');
    const table = el('div', 'wk-da-rtable');
    const th = el('div', 'wk-da-rrow is-head');
    [T('Recette', 'Recipe'), T('Compétence', 'Skill'), T('Composants', 'Reagents'), T('Obtention', 'How to learn')].forEach((t) => th.append(el('span', null, t)));
    table.append(th);
    res.slice(0, state.shown).forEach((r) => {
      const row = el('div', 'wk-da-rrow');
      const anchor = lang === 'en' ? r[8] : r[7];
      row.append(anchor ? link(`${page}#${anchor}`, 'wk-da-rname', nm(r[0], r[1])) : el('span', 'wk-da-rname', nm(r[0], r[1])));
      row.append(el('span', 'wk-da-rskill', r[2] == null ? ND : String(r[2])));
      const rg = el('span', 'wk-da-rreag');
      r[6].forEach((g, i) => {
        const m = mats[g[0]];
        if (i) rg.append(document.createTextNode(', '));
        const label = `${g[1]}× ${m ? nm(m[0], m[1]) : '#' + g[0]}`;
        if (m && m[3] && d.matPages[m[3]]) rg.append(link(`${pre}${d.matPages[m[3]][lang === 'en' ? 1 : 0]}#mat-${g[0]}`, null, label));
        else rg.append(document.createTextNode(label));
      });
      if (!r[6].length) rg.textContent = ND;
      row.append(rg);
      const src = lang === 'en' ? r[5] : r[4];
      row.append(el('span', 'wk-da-racq', (ACQ[r[3]] || r[3]) + (src ? ' · ' + src : '')));
      table.append(row);
    });
    box.append(head, tools, table);
    if (res.length > state.shown) {
      const more = el('button', 'wk-da-outline wk-da-bmore', T(`Afficher plus (${res.length - state.shown} restantes)`, `Show more (${res.length - state.shown} left)`));
      more.type = 'button';
      more.addEventListener('click', () => { state.shown += 30; render(); });
      box.append(more);
    }
    view.replaceChildren(box);
  };
  const open = async (id, push) => {
    state.id = id; state.shown = 30; state.b = '';
    btns.forEach((b) => { const on = b.dataset.wkDaProf === id; b.setAttribute('aria-pressed', String(on)); b.classList.toggle('is-current', on); });
    if (!id) { view.replaceChildren(...intro.cloneNode(true).childNodes); return; }
    if (push) history.replaceState(null, '', '#' + id);
    if (!cache[id]) {
      view.setAttribute('aria-busy', 'true');
      cache[id] = await getJSON(`${root.dataset.data}da-metier-${id}.json`);
      view.removeAttribute('aria-busy');
      if (!cache[id]) { view.replaceChildren(el('p', 'wk-da-empty-p', T('Données indisponibles.', 'Data unavailable.'))); return; }
    }
    render();
    if (push && window.matchMedia('(max-width: 1099.98px)').matches) view.scrollIntoView({ block: 'start' });
  };
  btns.forEach((b) => b.addEventListener('click', (e) => { e.preventDefault(); open(b.dataset.wkDaProf, true); }));
  state.q = localSearch((q) => { state.q = q; state.shown = 30; if (state.id) render(); });
  const h = location.hash.slice(1);
  if (btns.some((b) => b.dataset.wkDaProf === h)) open(h, false);
}

/* ============================== 09 Routes de farm ============================== */
function tour(pts) {
  // plus proche voisin depuis le point le plus au nord-ouest, puis 2-opt (boucle fermée)
  if (pts.length < 3) return pts.slice();
  const d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  let start = 0;
  pts.forEach((p, i) => { if (p[0] + p[1] < pts[start][0] + pts[start][1]) start = i; });
  const left = pts.map((_, i) => i).filter((i) => i !== start);
  const route = [start];
  while (left.length) {
    const cur = pts[route[route.length - 1]];
    let bi = 0;
    for (let k = 1; k < left.length; k++) if (d(cur, pts[left[k]]) < d(cur, pts[left[bi]])) bi = k;
    route.push(left.splice(bi, 1)[0]);
  }
  const n = route.length;
  for (let pass = 0, improved = true; improved && pass < 40; pass++) {
    improved = false;
    for (let i = 0; i < n - 1; i++) {
      for (let k = i + 2; k < n; k++) {
        const a = pts[route[i]], b = pts[route[i + 1]], c = pts[route[k]], e = pts[route[(k + 1) % n]];
        if (d(a, c) + d(b, e) < d(a, b) + d(c, e) - 1e-9) { route.splice(i + 1, k - i, ...route.slice(i + 1, k + 1).reverse()); improved = true; }
      }
    }
  }
  return route.map((i) => pts[i]);
}
async function farm(root) {
  const pre = root.dataset.pre || '../../';
  const data = await getJSON(root.dataset.data);
  const rSel = root.querySelector('[data-wk-da-rres]');
  const zSel = root.querySelector('[data-wk-da-rzone]');
  const tiles = [...root.querySelectorAll('[data-wk-da-res]')];
  const gen = root.querySelector('[data-wk-da-gen]');
  const itin = root.querySelector('[data-wk-da-itin]');
  const topo = root.querySelector('[data-wk-da-topo]');
  const introItin = itin.innerHTML ? itin.cloneNode(true) : null;
  const introTopo = topo.cloneNode(true);
  if (!data) return;
  const zones = Object.fromEntries(data.zones.map((z) => [z.k, z]));
  const zoneName = (z) => (lang === 'en' ? z.en : z.fr);
  const match = (node, res) => {
    if (!res) return false;
    if (res === 'herb' || res === 'ore') return node[3] === res;
    const name = res.slice(2);
    return nm(node[1], node[2]) === name;
  };
  const pointsOf = (z, res) => z.nodes.filter((nd) => match(nd, res));
  const count = (z, res) => pointsOf(z, res).reduce((s, nd) => s + nd[4].length, 0);
  const labels = [...zSel.options].map((o) => o.textContent);
  const syncZones = () => {
    const res = rSel.value;
    [...zSel.options].forEach((o, i) => {
      if (!o.value) return;
      const c = res ? count(zones[o.value], res) : 0;
      o.textContent = res ? `${labels[i]} (${nf.format(c)})` : labels[i];
      o.disabled = !!res && c === 0;
    });
    if (zSel.value && zSel.selectedOptions[0]?.disabled) zSel.value = '';
  };
  const resLabel = () => (rSel.selectedOptions[0]?.textContent || '').trim();
  const syncTiles = () => {
    const res = rSel.value;
    const kind = res === 'herb' || res === 'ore' ? res : (res ? (data.zones.some((z) => z.nodes.some((nd) => nd[3] === 'herb' && match(nd, res))) ? 'herb' : 'ore') : '');
    tiles.forEach((t) => t.setAttribute('aria-pressed', String(t.dataset.wkDaRes === kind)));
  };
  const suggest = () => {
    const res = rSel.value;
    gen.disabled = !(res && zSel.value);
    if (!res) { if (introItin) itin.replaceChildren(...introItin.cloneNode(true).childNodes); return; }
    if (zSel.value) {
      const z = zones[zSel.value];
      const box = el('div', 'wk-da-itinbox');
      box.append(el('p', 'wk-da-empty-t', resLabel()), el('p', 'wk-da-empty-p', T(`${zoneName(z)} : ${nf.format(count(z, res))} points de récolte relevés.`, `${zoneName(z)}: ${nf.format(count(z, res))} gathering points recorded.`)));
      box.append(el('p', 'wk-da-note', T('Cliquez sur « Générer l’itinéraire » pour relier ces points dans un ordre de passage.', 'Click “Generate the route” to link these points in a visiting order.')));
      itin.replaceChildren(box);
      return;
    }
    const best = data.zones.map((z) => [z, count(z, res)]).filter((x) => x[1] > 0).sort((a, b) => b[1] - a[1]).slice(0, 8);
    const box = el('div', 'wk-da-itinbox');
    box.append(el('p', 'wk-da-empty-t', resLabel()));
    if (!best.length) { box.append(el('p', 'wk-da-empty-p', ND)); itin.replaceChildren(box); return; }
    box.append(el('p', 'wk-da-empty-p', T('Choisissez une zone : voici celles où cette ressource est la plus relevée.', 'Pick a zone: here are those where this resource is recorded most.')));
    const ul = el('ul', 'wk-da-zsugg');
    best.forEach(([z, c]) => {
      const b = el('button', 'wk-da-zbtn'); b.type = 'button';
      b.append(el('span', null, zoneName(z)), el('small', null, nf.format(c)));
      b.addEventListener('click', () => { zSel.value = z.k; suggest(); });
      const li = el('li'); li.append(b); ul.append(li);
    });
    box.append(ul);
    itin.replaceChildren(box);
  };
  const generate = () => {
    const z = zones[zSel.value];
    const res = rSel.value;
    if (!z || !res) return;
    const seen = new Set();
    const pts = [];
    pointsOf(z, res).forEach((nd) => nd[4].forEach(([x, y]) => {
      const key = Math.round(x * 2) + ':' + Math.round(y * 2);
      if (seen.has(key)) return;
      seen.add(key); pts.push([x, y, nm(nd[1], nd[2])]);
    }));
    if (!pts.length) { itin.replaceChildren(el('p', 'wk-da-empty-p', ND)); return; }
    const route = tour(pts);
    // carte réelle de la zone (tuiles du client) + tracé
    const [rows, cols] = z.grid;
    const wrap = el('div', `wk-da-routemap is-c${cols}`);
    const grid = el('div', 'wk-da-routetiles');
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const img = el('img'); img.src = `${pre}assets/carte/${z.ui}/${lang === 'fr' ? 'fr/' : ''}r${r}-c${c}.webp`; img.alt = ''; img.decoding = 'async';
      img.width = 256; img.height = 256; grid.append(img);
    }
    const [W, H] = cols === 1 ? [512, 512] : [1002, 668];  // calque de la carte (manifest du client)
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('class', 'wk-da-routesvg');
    svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', T(`Itinéraire de ${route.length} points sur la carte de ${zoneName(z)}`, `${route.length}-point route on the ${zoneName(z)} map`));
    const P = (p) => `${(p[0] / 100 * W).toFixed(1)},${(p[1] / 100 * H).toFixed(1)}`;
    const line = document.createElementNS(NS, 'polygon');
    line.setAttribute('points', route.map(P).join(' ')); line.setAttribute('class', 'wk-da-routeline');
    svg.append(line);
    route.forEach((p, i) => {
      const c = document.createElementNS(NS, 'circle');
      c.setAttribute('cx', (p[0] / 100 * W).toFixed(1)); c.setAttribute('cy', (p[1] / 100 * H).toFixed(1)); c.setAttribute('r', i === 0 ? '7' : '4.5');
      c.setAttribute('class', i === 0 ? 'wk-da-routept is-start' : 'wk-da-routept');
      const t = document.createElementNS(NS, 'title'); t.textContent = `${i + 1}. ${p[2]} (${n1.format(p[0])} · ${n1.format(p[1])})`; c.append(t);
      svg.append(c);
    });
    wrap.append(grid, svg);
    const cap = el('p', 'wk-da-note wk-da-routecap', T(`Carte du client — ${zoneName(z)}. Point de départ en or ; la boucle revient au départ.`, `Client map — ${zoneName(z)}. Start point in gold; the loop returns to the start.`));
    topo.replaceChildren(wrap, cap);
    // panneau itinéraire
    const box = el('div', 'wk-da-itinbox');
    let len = 0; route.forEach((p, i) => { const q = route[(i + 1) % route.length]; len += Math.hypot(p[0] - q[0], p[1] - q[1]); });
    box.append(el('p', 'wk-da-empty-t', `${resLabel()} · ${zoneName(z)}`));
    box.append(el('p', 'wk-da-empty-p', T(`${nf.format(route.length)} points de récolte, boucle de ${n1.format(len)} unités de carte (distance en mètres : non documentée).`,
      `${nf.format(route.length)} gathering points, ${n1.format(len)} map-unit loop (distance in yards: not documented).`)));
    const ol = el('ol', 'wk-da-steps');
    route.forEach((p) => ol.append(el('li', null, `${n1.format(p[0])} · ${n1.format(p[1])} — ${p[2]}`)));
    box.append(ol);
    box.append(el('p', 'wk-da-note', T('Positions relevées dans le client Forever (forever-db). Un point peut ne pas être actif à tout moment.', 'Positions recorded from the Forever client (forever-db). A node may not be up at all times.')));
    box.append(link(`${pre}${z.h[lang === 'en' ? 1 : 0]}`, 'wk-da-outline', T('Fiche de la zone →', 'Zone page →')));
    itin.replaceChildren(box);
  };
  const reset = () => { topo.replaceChildren(...introTopo.cloneNode(true).childNodes); };
  rSel.addEventListener('change', () => { syncTiles(); syncZones(); reset(); suggest(); });
  zSel.addEventListener('change', () => { reset(); suggest(); });
  tiles.forEach((t) => t.addEventListener('click', () => { rSel.value = t.dataset.wkDaRes; rSel.dispatchEvent(new Event('change')); }));
  gen.addEventListener('click', generate);
  const q0 = localSearch((q) => {
    const f = fold(q);
    if (f.length < 2) return;
    const opt = [...rSel.options].find((o) => o.value && fold(o.textContent).includes(f));
    if (opt) { rSel.value = opt.value; rSel.dispatchEvent(new Event('change')); }
    const zo = [...zSel.options].find((o) => o.value && !o.disabled && fold(o.textContent).includes(f));
    if (zo) { zSel.value = zo.value; zSel.dispatchEvent(new Event('change')); }
  });
  const p = new URLSearchParams(location.search);
  if (p.get('res') && [...rSel.options].some((o) => o.value === p.get('res'))) { rSel.value = p.get('res'); syncTiles(); syncZones(); }
  if (p.get('zone') && zones[p.get('zone')]) zSel.value = p.get('zone');
  suggest();
  if (rSel.value && zSel.value && p.has('go')) generate();
  if (q0 && !rSel.value) { /* rien : la recherche s'applique à la saisie */ }
}

document.querySelectorAll('[data-wk-da-wloot]').forEach(worldLoot);
document.querySelectorAll('[data-wk-da-profs]').forEach(professions);
document.querySelectorAll('[data-wk-da-farm]').forEach(farm);
