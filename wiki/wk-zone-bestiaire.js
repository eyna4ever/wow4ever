// Wowkipedia étape 15 : Bestiaire, loot et World Loot sur la fiche de zone existante (pilote Durotar).
// Jeton 491e30. Aucune donnée inventée. Pas de manette. Positions via CSSOM uniquement (CSP).
const TOKEN = '491e30';
const MANIFEST = `data/zones/bestiaire-manifest.json?v=${TOKEN}`;
const SKIP_SLUGS = /^(liste-des-zones|zones-forever|lieux-nommes-acces|named-places-access|zone-list|forever-zones)?$/;


const T = {
  fr: {
    tabs: { overview: 'Aperçu', map: 'Carte', places: 'Lieux', bestiary: 'Bestiaire', loot: 'Loot', world: 'World Loot' },
    search: 'Rechercher',
    searchPh: 'Nom, identifiant…',
    filterAll: 'Tous',
    colName: 'Nom', colId: 'Identifiant', colLevel: 'Niveau', colClass: 'Famille / classification',
    colLoc: 'Localisation', colFiche: 'Fiche', colItem: 'Objet', colIcon: 'Icône',
    colQuality: 'Qualité', colCat: 'Catégorie', colReq: 'Niveau requis',
    colRate: 'Probabilité / taux', colObs: 'Observations', colKind: 'Provenance du taux',
    colScope: 'Type de butin', colMonsters: 'Monstres', colBand: 'Tranche de niveaux',
    official: 'Probabilité officielle',
    estimate: 'Estimation',
    observed: 'Taux observé (Forever)',
    undoc: 'Non documenté',
    pts: n => n > 1 ? `${n} points` : `${n} point`,
    fiche: 'Voir la fiche',
    ficheInPage: 'Fiche sur cette page',
    noFiche: 'Pas de fiche encyclopédique publiée',
    credit: 'Sources Forever (forever-db GPL-3.0, Drop Tables CC BY-SA 4.0). Détail :',
    sources: 'Sources et licences',
    noteBestiary: 'Noms, niveaux, rangs et coordonnées issus des sources Forever. La famille et le type ne sont affichés que lorsqu’ils figurent dans le référentiel (couverture partielle). Aucun pourcentage n’est inventé.',
    noteLoot: 'Tables de butin par monstre. Les probabilités officielles (tables conçues, objets liés aux quêtes) et les taux observés sur WoW Forever (nombre de drops / nombre de tués) sont distingués. Un taux manquant s’affiche « Non documenté ». Les chances Classic fusionnées ne sont pas transposées.',
    noteWorld: 'Objets identifiés comme butin mondial (table world du client Forever) et attestés sur des monstres de cette zone. Le taux moyen est pondéré par le nombre de tués observés. Aucune source Forever ne distingue un butin « régional » : cette catégorie n’est pas affichée.',
    empty: 'Aucun résultat.',
    close: 'Fermer',
    kills: n => n > 1 ? `${n} tués observés` : `${n} tué observé`,
    drops: n => n > 1 ? `${n} drops` : `${n} drop`,
    locUndoc: 'Coordonnées non documentées',
    typeUndoc: 'Non documenté',
    cats: { monster: 'Monstres', place: 'Lieux', resource: 'Ressources de métiers', quest: 'Quêtes', npc: 'PNJ' },
    catLegend: 'Afficher sur la carte',
    scopeWorld: 'Mondial',
    scopeSpecific: 'Spécifique',
    quality: 'Rareté',
    minLevel: 'Niveau min.',
    minRate: 'Taux min. (%)',
    extraPin: 'Repère bestiaire',
    back: 'Retour à la liste',
  },
  en: {
    tabs: { overview: 'Overview', map: 'Map', places: 'Places', bestiary: 'Bestiary', loot: 'Loot', world: 'World Loot' },
    search: 'Search',
    searchPh: 'Name, id…',
    filterAll: 'All',
    colName: 'Name', colId: 'Id', colLevel: 'Level', colClass: 'Family / classification',
    colLoc: 'Location', colFiche: 'Sheet', colItem: 'Item', colIcon: 'Icon',
    colQuality: 'Quality', colCat: 'Category', colReq: 'Required level',
    colRate: 'Probability / rate', colObs: 'Observations', colKind: 'Rate origin',
    colScope: 'Loot type', colMonsters: 'Monsters', colBand: 'Level band',
    official: 'Official probability',
    estimate: 'Estimate',
    observed: 'Observed rate (Forever)',
    undoc: 'Undocumented',
    pts: n => n > 1 ? `${n} points` : `${n} point`,
    fiche: 'Open sheet',
    ficheInPage: 'Sheet on this page',
    noFiche: 'No published encyclopedia sheet',
    credit: 'Forever sources (forever-db GPL-3.0, Drop Tables CC BY-SA 4.0). Details:',
    sources: 'Sources and licences',
    noteBestiary: 'Names, levels, ranks and coordinates come from Forever sources. Family and type appear only when present in the referential (partial coverage). No percentage is invented.',
    noteLoot: 'Per-monster loot tables. Official designed probabilities (quest-relevant items) and WoW Forever observed rates (drops / kills) are kept distinct. A missing rate is shown as “Undocumented”. Merged Classic chances are not transposed.',
    noteWorld: 'Items flagged as world drops in the Forever client and attested on monsters in this zone. The average rate is weighted by observed kills. No Forever source distinguishes “regional” loot, so that category is not shown.',
    empty: 'No results.',
    close: 'Close',
    kills: n => n > 1 ? `${n} observed kills` : `${n} observed kill`,
    drops: n => n > 1 ? `${n} drops` : `${n} drop`,
    locUndoc: 'Coordinates undocumented',
    typeUndoc: 'Undocumented',
    cats: { monster: 'Monsters', place: 'Places', resource: 'Profession nodes', quest: 'Quests', npc: 'NPCs' },
    catLegend: 'Show on the map',
    scopeWorld: 'World',
    scopeSpecific: 'Specific',
    quality: 'Rarity',
    minLevel: 'Min. level',
    minRate: 'Min. rate (%)',
    extraPin: 'Bestiary marker',
    back: 'Back to the list',
  },
};

function el(tag, attrs = {}, text) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === 'class') e.className = v;
    else e.setAttribute(k, v === true ? '' : String(v));
  }
  if (text != null) e.textContent = text;
  return e;
}
function loadCss() {
  const href = new URL(`wk-zone-bestiaire.css?v=${TOKEN}`, import.meta.url).href;
  if (!document.querySelector(`link[href="${href}"]`) && !document.querySelector('link[href*="wk-zone-bestiaire.css"]')) {
    const l = document.createElement('link');
    l.rel = 'stylesheet';
    l.href = href;
    document.head.append(l);
  }
}
function langOf() {
  return document.documentElement.lang === 'en' ? 'en' : 'fr';
}
function nameOf(obj, lang) {
  if (!obj) return '';
  return obj[lang] || obj.fr || obj.en || '';
}
function fmtLevel(min, max) {
  if (min == null && max == null) return null;
  if (min == null) return String(max);
  if (max == null || max === min) return String(min);
  return `${min}–${max}`;
}
function assetUrl(file) {
  return new URL(`assets/${file}`, import.meta.url).href;
}
function sourcesHref(lang) {
  return lang === 'en'
    ? new URL('en/sources-and-licences/', import.meta.url).href
    : new URL('fr/sources-et-licences/', import.meta.url).href;
}
function itemName(items, id, lang) {
  const it = items[String(id)];
  return it ? (nameOf(it.name, lang) || `#${id}`) : `#${id}`;
}
function qualityLabel(data, lang, q) {
  const map = (data.labels && data.labels.quality && data.labels.quality[lang]) || {};
  return q == null ? null : (map[String(q)] || map[q] || null);
}
function classLabel(data, lang, id) {
  const map = (data.labels && data.labels.itemClass && data.labels.itemClass[lang]) || {};
  return id == null ? null : (map[String(id)] || map[id] || null);
}
function undoc(t) {
  return el('span', { class: 'wk-zb-undoc' }, t.undoc);
}
function classifyNpc(n) {
  const roles = new Set(n.roles || []);
  const isVendor = roles.has('vendor') || roles.has('trainer');
  const isQuest = ['giver', 'ender', 'target', 'dropper', 'holder'].some(r => roles.has(r));
  const isMob = !!(n.lootObserved && n.lootObserved.length) || !!(n.lootOfficial && n.lootOfficial.length)
    || (n.type && ['Beast', 'Demon', 'Dragonkin', 'Elemental', 'Undead', 'Mechanical'].includes(n.type.en))
    || (n.rank != null && n.rank !== 0) || roles.has('target') || roles.has('dropper');
  const cats = [];
  if (isMob && !isVendor) cats.push('monster');
  if (isVendor || (!isMob && !isQuest)) cats.push('npc');
  if (isQuest) cats.push('quest');
  if (!cats.length) cats.push('npc');
  return cats;
}

function wrapTable(table, lang) {
  let wrap = table.closest('.wk-v13-table-wrap, .wk-table-wrap');
  if (!wrap) {
    wrap = el('div', { class: 'wk-table-wrap wk-v13-table-wrap' });
    table.parentNode.insertBefore(wrap, table);
    wrap.append(table);
  }
  wrap.classList.add('wk-v13-table-wrap');
  const heads = [...table.querySelectorAll('thead th')].map(th => (th.innerText || '').replace(/\s+/g, ' ').trim());
  table.querySelectorAll('tbody tr, tfoot tr').forEach(tr => {
    [...tr.children].forEach((cell, i) => {
      if (!cell.getAttribute('data-wk-label') && heads[i]) cell.setAttribute('data-wk-label', heads[i]);
    });
  });
  if (!wrap.querySelector('.wk-v13-table-hint')) {
    const hint = el('p', { class: 'wk-v13-table-hint' }, lang === 'en'
      ? 'Swipe sideways to see the whole table.'
      : 'Faites glisser latéralement pour voir tout le tableau.');
    hint.hidden = true;
    wrap.append(hint);
  }
  refreshTable(table);
  return wrap;
}
function refreshTable(table) {
  const wrap = table.closest('.wk-v13-table-wrap, .wk-table-wrap');
  if (!wrap) return;
  const cols = table.querySelectorAll('thead th').length;
  const vw = window.innerWidth || document.documentElement.clientWidth;
  const useCards = vw <= 699 && cols >= 3;
  wrap.classList.toggle('wk-v13-is-cards', useCards);
  table.classList.toggle('wk-v13-is-cards', useCards);
  const hint = wrap.querySelector('.wk-v13-table-hint');
  if (hint) {
    const overflow = !useCards && wrap.scrollWidth > wrap.clientWidth + 2;
    hint.hidden = !overflow;
    wrap.classList.toggle('wk-v13-is-scroll', overflow);
  }
}

function bindSort(table) {
  const tbody = table.tBodies[0];
  if (!tbody) return;
  table.querySelectorAll('thead th[data-sort]').forEach(th => {
    th.tabIndex = 0;
    const apply = () => {
      const key = th.getAttribute('data-sort');
      const cur = th.getAttribute('aria-sort') === 'ascending' ? 'descending' : 'ascending';
      table.querySelectorAll('thead th[data-sort]').forEach(o => o.removeAttribute('aria-sort'));
      th.setAttribute('aria-sort', cur);
      const dir = cur === 'ascending' ? 1 : -1;
      const rows = [...tbody.rows];
      rows.sort((a, b) => {
        const av = a.dataset[key] ?? '';
        const bv = b.dataset[key] ?? '';
        const an = Number(av), bn = Number(bv);
        if (av !== '' && bv !== '' && !Number.isNaN(an) && !Number.isNaN(bn)) return dir * (an - bn);
        return dir * String(av).localeCompare(String(bv), undefined, { numeric: true, sensitivity: 'base' });
      });
      rows.forEach(r => tbody.append(r));
    };
    th.addEventListener('click', apply);
    th.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); apply(); } });
  });
}

function itemCell(data, id, lang, t) {
  const it = data.items[String(id)] || {};
  const wrap = el('span', { class: 'wk-zb-item' });
  if (it.icon) {
    const img = el('img', { class: 'wk-zb-ico', alt: '', width: '22', height: '22', loading: 'lazy', decoding: 'async' });
    img.src = assetUrl(it.icon);
    wrap.append(img);
  }
  const href = it.href && it.href[lang];
  const label = itemName(data.items, id, lang);
  const q = it.quality;
  const name = href ? el('a', { href, class: `wk-zb-q-${q ?? 'x'}` }, label) : el('span', { class: `wk-zb-q-${q ?? 'x'}` }, label);
  wrap.append(name);
  return wrap;
}

function rateCell(row, t) {
  if (row.kind === 'official' && row.chance != null) {
    const s = el('span');
    s.append(document.createTextNode(`${row.chance} %`));
    // DATA-20 : une estimation DATA20 est toujours signalée « Estimation » / « Estimate ».
    const isEstimate = row.estimate === true;
    s.append(el('span', { class: isEstimate ? 'wk-zb-kind wk-zb-estimate' : 'wk-zb-kind' }, isEstimate ? t.estimate : t.official));
    return s;
  }
  if (row.kind === 'observed' && row.rate != null) {
    const s = el('span');
    s.append(document.createTextNode(`≈ ${row.rate} %`));
    s.append(el('span', { class: 'wk-zb-kind' }, t.observed));
    return s;
  }
  return undoc(t);
}
function obsCell(row, t) {
  if (row.kind === 'observed' && row.kills != null) {
    const parts = [t.kills(row.kills)];
    if (row.drops != null) parts.unshift(t.drops(row.drops));
    return document.createTextNode(parts.join(' · '));
  }
  return undoc(t);
}

function npcHref(n, lang) {
  return n.href && n.href[lang];
}

function buildBestiary(container, data, lang, t, openNpc) {
  const note = el('p', { class: 'wk-zb-note' }, t.noteBestiary);
  const tools = el('div', { class: 'wk-zb-toolbar' });
  const search = el('input', { type: 'search', 'aria-label': t.search, placeholder: t.searchPh, autocomplete: 'off' });
  tools.append(search);
  const table = el('table');
  table.append(el('caption', {}, t.tabs.bestiary));
  const thead = el('thead');
  const hr = el('tr');
  const cols = [
    ['name', t.colName], ['id', t.colId], ['level', t.colLevel],
    ['klass', t.colClass], ['loc', t.colLoc], [null, t.colFiche],
  ];
  cols.forEach(([k, label]) => {
    const th = el('th', k ? { 'data-sort': k, scope: 'col' } : { scope: 'col' }, label);
    hr.append(th);
  });
  thead.append(hr);
  table.append(thead);
  const tbody = el('tbody');
  const npcs = [...data.npcs].sort((a, b) => nameOf(a.name, lang).localeCompare(nameOf(b.name, lang), lang));
  npcs.forEach(n => {
    const tr = el('tr', { id: `npc-${n.id}` });
    const nm = nameOf(n.name, lang) || `#${n.id}`;
    tr.dataset.name = nm;
    tr.dataset.id = String(n.id);
    tr.dataset.level = n.levelMin != null ? String(n.levelMin) : '';
    const klass = [n.type && nameOf(n.type, lang), n.family && nameOf(n.family, lang), n.rankLabel && nameOf(n.rankLabel, lang)].filter(Boolean).join(' · ');
    tr.dataset.klass = klass;
    const nLoc = n.locationCount || (n.locations && n.locations.length) || 0;
    tr.dataset.loc = nLoc ? String(nLoc) : '';
    tr.dataset.search = [nm, n.name && n.name.en, n.name && n.name.fr, n.id, klass].filter(Boolean).join(' ').toLowerCase();
    const nameTd = el('th', { scope: 'row' });
    const open = el('a', { href: `#npc-${n.id}` }, nm);
    open.addEventListener('click', ev => { ev.preventDefault(); openNpc(n.id); });
    nameTd.append(open);
    tr.append(nameTd);
    tr.append(el('td', {}, String(n.id)));
    const lv = fmtLevel(n.levelMin, n.levelMax);
    tr.append(lv ? el('td', {}, lv) : (() => { const td = el('td'); td.append(undoc(t)); return td; })());
    const cl = el('td');
    if (klass) cl.textContent = klass;
    else cl.append(undoc(t));
    tr.append(cl);
    const locTd = el('td');
    if (nLoc) {
      const first = (n.locations && n.locations[0]) || null;
      locTd.textContent = first ? `${first.x}, ${first.y} (${t.pts(nLoc)})` : t.pts(nLoc);
    } else locTd.append(undoc(t));
    tr.append(locTd);
    const ficheTd = el('td');
    const href = npcHref(n, lang);
    if (href) ficheTd.append(el('a', { href }, t.fiche));
    else {
      const local = el('a', { href: `#npc-${n.id}` }, t.ficheInPage);
      local.addEventListener('click', ev => { ev.preventDefault(); openNpc(n.id); });
      ficheTd.append(local);
    }
    tr.append(ficheTd);
    tbody.append(tr);
  });
  table.append(tbody);
  const empty = el('p', { class: 'wk-zb-empty' }, t.empty);
  empty.hidden = true;
  search.addEventListener('input', () => {
    const q = search.value.trim().toLowerCase();
    let vis = 0;
    tbody.querySelectorAll('tr').forEach(tr => {
      const ok = !q || (tr.dataset.search || '').includes(q);
      tr.hidden = !ok;
      if (ok) vis += 1;
    });
    empty.hidden = vis !== 0;
  });
  container.append(note, tools, table, empty);
  wrapTable(table, lang);
  bindSort(table);
}

function lootRowsFor(n) {
  const rows = [];
  (n.lootOfficial || []).forEach(r => rows.push({ ...r, kind: 'official' }));
  (n.lootObserved || []).forEach(r => rows.push({ ...r, kind: 'observed' }));
  return rows;
}

function fillLootTable(table, rows, data, lang, t, includeMonster) {
  const tbody = table.tBodies[0] || table.appendChild(el('tbody'));
  tbody.replaceChildren();
  rows.forEach(r => {
    const it = data.items[String(r.itemId)] || {};
    const tr = el('tr');
    const nm = itemName(data.items, r.itemId, lang);
    tr.dataset.name = nm;
    tr.dataset.id = String(r.itemId);
    tr.dataset.quality = it.quality != null ? String(it.quality) : '';
    tr.dataset.cat = classLabel(data, lang, it.classId) || '';
    tr.dataset.req = it.reqLevel != null ? String(it.reqLevel) : '';
    tr.dataset.rate = r.rate != null ? String(r.rate) : (r.chance != null ? String(r.chance) : '');
    tr.dataset.obs = r.kills != null ? String(r.kills) : '';
    tr.dataset.kind = r.kind || '';
    tr.dataset.scope = it.scope || '';
    const nameTd = el('td');
    nameTd.append(itemCell(data, r.itemId, lang, t));
    tr.append(nameTd);
    tr.append(el('td', {}, String(r.itemId)));
    const qLab = qualityLabel(data, lang, it.quality);
    tr.append(qLab ? el('td', { class: `wk-zb-q-${it.quality}` }, qLab) : (() => { const td = el('td'); td.append(undoc(t)); return td; })());
    const cLab = classLabel(data, lang, it.classId);
    tr.append(cLab ? el('td', {}, cLab) : (() => { const td = el('td'); td.append(undoc(t)); return td; })());
    tr.append(it.reqLevel != null ? el('td', {}, String(it.reqLevel)) : (() => { const td = el('td'); td.append(undoc(t)); return td; })());
    const rateTd = el('td');
    rateTd.append(rateCell(r, t));
    tr.append(rateTd);
    const obsTd = el('td');
    obsTd.append(obsCell(r, t));
    tr.append(obsTd);
    if (includeMonster && r.npcId) {
      const npc = (data.npcs || []).find(n => n.id === r.npcId);
      const td = el('td');
      if (npc) {
        const a = el('a', { href: `#npc-${npc.id}` }, nameOf(npc.name, lang) || `#${npc.id}`);
        td.append(a);
      } else td.textContent = `#${r.npcId}`;
      tr.append(td);
    }
    tbody.append(tr);
  });
}

function makeLootTable(includeMonster, t) {
  const table = el('table');
  const thead = el('thead');
  const tr = el('tr');
  const cols = [
    ['name', t.colItem], ['id', t.colId], ['quality', t.colQuality], ['cat', t.colCat],
    ['req', t.colReq], ['rate', t.colRate], ['obs', t.colObs],
  ];
  if (includeMonster) cols.push(['monster', t.colMonsters]);
  cols.forEach(([k, label]) => tr.append(el('th', { 'data-sort': k, scope: 'col' }, label)));
  thead.append(tr);
  table.append(thead, el('tbody'));
  return table;
}

function buildLoot(container, data, lang, t, openNpc) {
  container.append(el('p', { class: 'wk-zb-note' }, t.noteLoot));
  const tools = el('div', { class: 'wk-zb-toolbar' });
  const search = el('input', { type: 'search', 'aria-label': t.search, placeholder: t.searchPh, autocomplete: 'off' });
  const sel = el('select', { 'aria-label': t.tabs.bestiary });
  sel.append(el('option', { value: '' }, t.filterAll));
  const withLoot = data.npcs.filter(n => lootRowsFor(n).length).sort((a, b) => nameOf(a.name, lang).localeCompare(nameOf(b.name, lang), lang));
  withLoot.forEach(n => sel.append(el('option', { value: String(n.id) }, `${nameOf(n.name, lang)} (${n.id})`)));
  tools.append(search, sel);
  const table = makeLootTable(true, t);
  const empty = el('p', { class: 'wk-zb-empty' }, t.empty);
  const allRows = [];
  withLoot.forEach(n => lootRowsFor(n).forEach(r => allRows.push({ ...r, npcId: n.id, monster: nameOf(n.name, lang) })));
  const apply = () => {
    const q = search.value.trim().toLowerCase();
    const npc = sel.value;
    const rows = allRows.filter(r => {
      if (npc && String(r.npcId) !== npc) return false;
      if (!q) return true;
      const it = data.items[String(r.itemId)] || {};
      const blob = [itemName(data.items, r.itemId, lang), it.name && it.name.en, it.name && it.name.fr, r.itemId, r.monster, r.npcId].filter(Boolean).join(' ').toLowerCase();
      return blob.includes(q);
    });
    fillLootTable(table, rows, data, lang, t, true);
    wrapTable(table, lang);
    bindSort(table);
    table.querySelectorAll('tbody a[href^="#npc-"]').forEach(a => {
      a.addEventListener('click', ev => {
        const id = Number((a.getAttribute('href') || '').replace('#npc-', ''));
        if (id) { ev.preventDefault(); openNpc(id); }
      });
    });
    empty.hidden = rows.length !== 0;
  };
  search.addEventListener('input', apply);
  sel.addEventListener('change', apply);
  container.append(tools, table, empty);
  apply();
}

function buildWorld(container, data, lang, t, openNpc) {
  container.append(el('p', { class: 'wk-zb-note' }, t.noteWorld));
  const tools = el('div', { class: 'wk-zb-toolbar' });
  const search = el('input', { type: 'search', 'aria-label': t.search, placeholder: t.searchPh, autocomplete: 'off' });
  const qSel = el('select', { 'aria-label': t.quality });
  qSel.append(el('option', { value: '' }, t.filterAll));
  const cats = new Set();
  const qualities = new Set();
  data.worldLoot.forEach(w => {
    const it = data.items[String(w.itemId)] || {};
    if (it.quality != null) qualities.add(it.quality);
    const c = classLabel(data, lang, it.classId);
    if (c) cats.add(c);
  });
  [...qualities].sort((a, b) => a - b).forEach(q => qSel.append(el('option', { value: String(q) }, qualityLabel(data, lang, q) || String(q))));
  const cSel = el('select', { 'aria-label': t.colCat });
  cSel.append(el('option', { value: '' }, t.filterAll));
  [...cats].sort().forEach(c => cSel.append(el('option', { value: c }, c)));
  const minLv = el('input', { type: 'search', inputmode: 'numeric', 'aria-label': t.minLevel, placeholder: t.minLevel });
  const minRate = el('input', { type: 'search', inputmode: 'decimal', 'aria-label': t.minRate, placeholder: t.minRate });
  tools.append(search, qSel, cSel, minLv, minRate);

  const table = el('table');
  const thead = el('thead');
  const hr = el('tr');
  [['name', t.colItem], ['id', t.colId], ['quality', t.colQuality], ['cat', t.colCat],
    ['req', t.colReq], ['rate', t.colRate], ['obs', t.colObs], ['band', t.colBand],
    ['scope', t.colScope], ['monsters', t.colMonsters]].forEach(([k, l]) => hr.append(el('th', { 'data-sort': k, scope: 'col' }, l)));
  thead.append(hr);
  table.append(thead, el('tbody'));
  const empty = el('p', { class: 'wk-zb-empty' }, t.empty);

  const apply = () => {
    const q = search.value.trim().toLowerCase();
    const qv = qSel.value;
    const cv = cSel.value;
    const lv = Number(minLv.value);
    const rt = Number(minRate.value);
    const tbody = table.tBodies[0];
    tbody.replaceChildren();
    let vis = 0;
    data.worldLoot.forEach(w => {
      const it = data.items[String(w.itemId)] || {};
      const nm = itemName(data.items, w.itemId, lang);
      const cLab = classLabel(data, lang, it.classId) || '';
      if (qv !== '' && String(it.quality) !== qv) return;
      if (cv && cLab !== cv) return;
      if (minLv.value !== '' && !Number.isNaN(lv)) {
        const bandMax = w.levelMax != null ? w.levelMax : w.levelMin;
        if (bandMax != null && bandMax < lv) return;
        if (it.reqLevel != null && it.reqLevel < lv && bandMax == null) return;
      }
      if (minRate.value !== '' && !Number.isNaN(rt)) {
        if (w.weightedObservedRate == null || w.weightedObservedRate < rt) return;
      }
      if (q) {
        const blob = [nm, it.name && it.name.en, it.name && it.name.fr, w.itemId, cLab].filter(Boolean).join(' ').toLowerCase();
        if (!blob.includes(q)) return;
      }
      vis += 1;
      const tr = el('tr');
      tr.dataset.name = nm;
      tr.dataset.id = String(w.itemId);
      tr.dataset.quality = it.quality != null ? String(it.quality) : '';
      tr.dataset.cat = cLab;
      tr.dataset.req = it.reqLevel != null ? String(it.reqLevel) : '';
      tr.dataset.rate = w.weightedObservedRate != null ? String(w.weightedObservedRate) : '';
      tr.dataset.obs = w.kills != null ? String(w.kills) : '';
      tr.dataset.band = w.levelMin != null ? String(w.levelMin) : '';
      tr.dataset.scope = 'world';
      const nameTd = el('td');
      nameTd.append(itemCell(data, w.itemId, lang, t));
      tr.append(nameTd);
      tr.append(el('td', {}, String(w.itemId)));
      const qLab = qualityLabel(data, lang, it.quality);
      tr.append(qLab ? el('td', { class: `wk-zb-q-${it.quality}` }, qLab) : (() => { const td = el('td'); td.append(undoc(t)); return td; })());
      tr.append(cLab ? el('td', {}, cLab) : (() => { const td = el('td'); td.append(undoc(t)); return td; })());
      tr.append(it.reqLevel != null ? el('td', {}, String(it.reqLevel)) : (() => { const td = el('td'); td.append(undoc(t)); return td; })());
      const rateTd = el('td');
      if (w.weightedObservedRate != null) {
        rateTd.append(document.createTextNode(`≈ ${w.weightedObservedRate} %`));
        rateTd.append(el('span', { class: 'wk-zb-kind' }, t.observed));
      } else rateTd.append(undoc(t));
      tr.append(rateTd);
      const obsTd = el('td');
      if (w.kills != null) {
        const parts = [t.kills(w.kills)];
        if (w.drops != null) parts.unshift(t.drops(w.drops));
        obsTd.textContent = parts.join(' · ');
      } else obsTd.append(undoc(t));
      tr.append(obsTd);
      const band = fmtLevel(w.levelMin, w.levelMax);
      tr.append(band ? el('td', {}, band) : (() => { const td = el('td'); td.append(undoc(t)); return td; })());
      tr.append(el('td', {}, t.scopeWorld));
      const monTd = el('td');
      const seenN = new Set();
      (w.monsters || []).forEach(m => {
        if (seenN.has(m.npcId)) return;
        seenN.add(m.npcId);
        const npc = data.npcs.find(n => n.id === m.npcId);
        const a = el('a', { href: `#npc-${m.npcId}` }, npc ? nameOf(npc.name, lang) : `#${m.npcId}`);
        a.addEventListener('click', ev => { ev.preventDefault(); openNpc(m.npcId); });
        if (monTd.childNodes.length) monTd.append(document.createTextNode(', '));
        monTd.append(a);
      });
      tr.append(monTd);
      tbody.append(tr);
    });
    empty.hidden = vis !== 0;
    wrapTable(table, lang);
    bindSort(table);
  };
  [search, qSel, cSel, minLv, minRate].forEach(x => {
    x.addEventListener('input', apply);
    x.addEventListener('change', apply);
  });
  container.append(tools, table, empty);
  apply();
}

function buildSheet(n, data, lang, t, openNpc, closeSheet) {
  const box = el('article', { class: 'wk-zb-sheet', id: `wk-zb-sheet-${n.id}`, tabindex: '-1' });
  const h = el('h3', {}, nameOf(n.name, lang) || `#${n.id}`);
  box.append(h);
  const dl = el('dl');
  const row = (dt, ddNode) => { dl.append(el('dt', {}, dt), ddNode); };
  row(t.colId, el('dd', {}, String(n.id)));
  const lv = fmtLevel(n.levelMin, n.levelMax);
  const lvDd = el('dd');
  if (lv) lvDd.textContent = lv; else lvDd.append(undoc(t));
  row(t.colLevel, lvDd);
  const clDd = el('dd');
  const bits = [n.type && nameOf(n.type, lang), n.family && nameOf(n.family, lang), n.rankLabel && nameOf(n.rankLabel, lang)].filter(Boolean);
  if (bits.length) clDd.textContent = bits.join(' · '); else clDd.append(undoc(t));
  row(t.colClass, clDd);
  const locDd = el('dd');
  const nLocSheet = n.locationCount || (n.locations && n.locations.length) || 0;
  if (nLocSheet && n.locations && n.locations.length) {
    locDd.textContent = n.locations.slice(0, 8).map(p => `${p.x}, ${p.y}`).join(' · ');
    if (nLocSheet > 8) locDd.append(document.createTextNode(' · ' + t.pts(nLocSheet)));
  } else if (nLocSheet) locDd.textContent = t.pts(nLocSheet);
  else locDd.append(undoc(t));
  row(t.colLoc, locDd);
  const ficheDd = el('dd');
  const href = npcHref(n, lang);
  if (href) ficheDd.append(el('a', { href }, t.fiche));
  else ficheDd.append(el('span', { class: 'wk-zb-undoc' }, t.noFiche));
  row(t.colFiche, ficheDd);
  box.append(dl);
  const rows = lootRowsFor(n);
  if (rows.length) {
    const table = makeLootTable(false, t);
    fillLootTable(table, rows, data, lang, t, false);
    box.append(table);
    wrapTable(table, lang);
    bindSort(table);
  } else {
    const p = el('p', { class: 'wk-zb-note' });
    p.append(document.createTextNode(t.colItem + ' : '));
    p.append(undoc(t));
    box.append(p);
  }
  const back = el('p');
  const a = el('a', { href: '#bestiaire' }, t.back);
  a.addEventListener('click', ev => { ev.preventDefault(); closeSheet(); });
  back.append(a);
  box.append(back);
  return box;
}

function tagExistingPins(box, data) {
  const byId = new Map(data.npcs.map(n => [String(n.id), n]));
  const objBy = new Map(data.objects.map(o => [String(o.id), o]));
  box.querySelectorAll('.wk-pin').forEach(b => {
    const id = b.getAttribute('data-id');
    const kind = b.getAttribute('data-kind');
    let cats = (b.getAttribute('data-cat') || '').split(/\s+/).filter(Boolean);
    if (kind === 'object' || objBy.has(id)) {
      const o = objBy.get(id);
      cats.push(o && o.profession ? 'resource' : 'place');
      if (b.getAttribute('data-role')) cats.push('quest');
    } else {
      const n = byId.get(id);
      if (n) classifyNpc(n).forEach(c => cats.push(c));
      else cats.push('quest');
    }
    b.setAttribute('data-cat', [...new Set(cats)].join(' '));
  });
}

function addExtraPins(box, data, lang, t, openNpc) {
  const layer = box.querySelector('.wk-map-pins');
  if (!layer) return;
  const existingIds = new Set();
  const existingXy = new Set();
  box.querySelectorAll('.wk-pin[data-id]').forEach(b => {
    existingIds.add(`${b.getAttribute('data-kind') || 'npc'}:${b.getAttribute('data-id')}`);
    const x = Math.round(parseFloat(b.style.left));
    const y = Math.round(parseFloat(b.style.top));
    if (Number.isFinite(x) && Number.isFinite(y)) existingXy.add(`${b.getAttribute('data-kind') || 'npc'}:${b.getAttribute('data-id')}:${x}:${y}`);
  });
  const add = (kind, id, loc, cats, label) => {
    const key = `${kind}:${id}`;
    const xy = `${key}:${Math.round(loc.x)}:${Math.round(loc.y)}`;
    if (existingIds.has(key) || existingXy.has(xy)) return;
    existingXy.add(xy);
    const b = el('button', {
      type: 'button',
      class: 'wk-pin wk-zb-extra',
      'data-kind': kind,
      'data-id': String(id),
      'data-cat': cats.join(' '),
      'aria-label': `${label} (${t.extraPin}), ${loc.x}, ${loc.y}`,
    });
    b.style.left = loc.x + '%';
    b.style.top = loc.y + '%';
    if (kind === 'npc') b.addEventListener('click', () => openNpc(id));
    layer.append(b);
  };
  data.npcs.forEach(n => {
    const cats = classifyNpc(n);
    const nm = nameOf(n.name, lang) || `#${n.id}`;
    (n.locations || []).slice(0, 12).forEach(loc => add('npc', n.id, loc, cats, nm));
  });
  data.objects.forEach(o => {
    const cats = [o.profession ? 'resource' : 'place'];
    const nm = nameOf(o.name, lang) || `#${o.id}`;
    (o.locations || []).slice(0, 8).forEach(loc => add('object', o.id, loc, cats, nm));
  });
}

function applyPinFilter(box) {
  const roleInputs = [...box.querySelectorAll('.wk-map-filters input[data-role]')];
  const catInputs = [...box.querySelectorAll('.wk-map-filters input[data-cat]')];
  const roleOn = new Set(roleInputs.filter(i => i.checked).map(i => i.getAttribute('data-role')));
  const catOn = new Set(catInputs.filter(i => i.checked).map(i => i.getAttribute('data-cat')));
  box.querySelectorAll('.wk-pin').forEach(b => {
    const role = b.getAttribute('data-role');
    const cats = (b.getAttribute('data-cat') || '').split(/\s+/).filter(Boolean);
    const roleOk = !roleInputs.length || !role || roleOn.has(role) || (b.classList.contains('wk-zb-extra') && !role);
    const catOk = !catInputs.length || cats.some(c => catOn.has(c));
    b.hidden = !(roleOk && catOk);
  });
}

function enhanceMap(data, lang, t, openNpc) {
  const box = document.querySelector('.wk-map[data-map]');
  if (!box) return;
  const go = async () => {
    if (!box.querySelector('.wk-pin') && !box.dataset.wkZbMap) {
      try {
        const src = document.querySelector('script[src*="wk-map.js"]');
        const href = src ? src.src : new URL(`wk-map.js?v=${TOKEN}`, import.meta.url).href;
        const mod = await import(href);
        if (mod && typeof mod.setup === 'function') await mod.setup(box);
      } catch (err) { /* map module already running */ }
    }
    if (!box.dataset.wkMapReady) return;
    if (box.dataset.wkZbMap === '1') {
      applyPinFilter(box);
      return;
    }
    box.dataset.wkZbMap = '1';
    tagExistingPins(box, data);
    addExtraPins(box, data, lang, t, openNpc);
    if (!box.querySelector('.wk-zb-cats')) {
      const fs = el('fieldset', { class: 'wk-map-filters wk-zb-cats' });
      fs.append(el('legend', {}, t.catLegend));
      ['monster', 'place', 'resource', 'quest', 'npc'].forEach(cat => {
        const lab = el('label');
        const inp = el('input', { type: 'checkbox', 'data-cat': cat, checked: true });
        lab.append(inp, document.createTextNode(' ' + t.cats[cat]));
        fs.append(lab);
      });
      const host = box.querySelector('.wk-map-filters') || box;
      host.after(fs);
      fs.addEventListener('change', () => applyPinFilter(box));
    }
    box.querySelectorAll('.wk-map-filters').forEach(fs => {
      fs.addEventListener('change', () => applyPinFilter(box));
    });
    applyPinFilter(box);
  };
  if (box.dataset.wkMapReady) go();
  else {
    const io = new MutationObserver(() => { if (box.dataset.wkMapReady) { io.disconnect(); go(); } });
    io.observe(box, { attributes: true, attributeFilter: ['data-wk-map-ready'] });
    // dataset is dataset.wkMapReady → attribute data-wk-map-ready. Also poll briefly.
    let n = 0;
    const tmr = setInterval(() => {
      n += 1;
      if (box.dataset.wkMapReady || n > 40) { clearInterval(tmr); go(); }
    }, 200);
  }
}

function credit(t, lang) {
  const p = el('p', { class: 'wk-zb-credit' });
  p.append(document.createTextNode(t.credit + ' '));
  p.append(el('a', { href: sourcesHref(lang) }, t.sources));
  return p;
}

function assignExisting(tabOf) {
  const set = (node, tab) => { if (node) node.setAttribute('data-wk-zb', tab); };
  set(document.querySelector('.wk-title-panel'), 'overview');
  set(document.querySelector('.wk-v13-fiche-hero'), 'overview');
  set(document.querySelector('#donnees-cles'), 'overview');
  set(document.querySelector('#presentation'), 'overview');
  set(document.querySelector('#donnees-complement'), 'overview');
  set(document.querySelector('#carte-interactive'), 'map');
  ['#pnj-importants', '#quetes-de-depart', '#objets', '#pnj-ou-les-trouver', '#quetes-liste',
    '#lieux-principaux', '#sous-zones', '#points-cles'].forEach(sel => set(document.querySelector(sel), 'places'));
  ['#liens-associes', '#historique-des-corrections', '#confirme'].forEach(sel => set(document.querySelector(sel), 'overview'));
  document.querySelectorAll('.wk-v13-lieux, .wk-pilot-lieux').forEach(n => set(n, 'places'));
  set(document.querySelector('#sources'), 'overview');
}

const TAB_IDS = { overview: 'apercu', map: 'carte-interactive', places: 'lieux', bestiary: 'bestiaire', loot: 'loot', world: 'world-loot' };
const HASH_TAB = {
  apercu: 'overview', aperçu: 'overview', overview: 'overview',
  'carte-interactive': 'map', carte: 'map', map: 'map',
  lieux: 'places', places: 'places',
  bestiaire: 'bestiary', bestiary: 'bestiary',
  loot: 'loot',
  'world-loot': 'world', worldloot: 'world', world: 'world',
};

async function start() {
  if (window.__wkZbStarted) return;
  const pathSlug = (location.pathname.match(/\/zones\/([^/]+)/) || [])[1];
  if (!pathSlug || SKIP_SLUGS.test(pathSlug)) return;
  let manifest;
  try {
    const res = await fetch(new URL(MANIFEST, import.meta.url), { credentials: 'same-origin' });
    if (!res.ok) return;
    manifest = await res.json();
  } catch (err) { return; }
  const zoneId = (manifest.bySlug && manifest.bySlug[pathSlug]) || null;
  const info = zoneId && manifest.zones ? manifest.zones[zoneId] : null;
  if (!info || !info.hasData || !info.file) return; // no empty tabs
  window.__wkZbStarted = true;
  const host = document.querySelector('[data-pilot^="forever-zone-"], .wk-pilot-panels, #main-content');
  if (!host) { window.__wkZbStarted = false; return; }
  loadCss();
  const lang = langOf();
  const t = T[lang];
  let data;
  try {
    const res = await fetch(new URL(`data/zones/${info.file}?v=${TOKEN}`, import.meta.url), { credentials: 'same-origin' });
    if (!res.ok) { window.__wkZbStarted = false; return; }
    data = await res.json();
  } catch (err) {
    window.__wkZbStarted = false;
    return;
  }
  if (!data || data.hasData === false) { window.__wkZbStarted = false; return; }
  const main = document.querySelector('.v39-main') || document.querySelector('#main-content') || document.body;
  assignExisting();

  const bestiaryPanel = el('section', { class: 'wk-pilot-card wk-zb-panel', id: 'bestiaire', 'data-wk-zb': 'bestiary', 'aria-labelledby': 'bestiaire-title' });
  bestiaryPanel.append(el('h2', { id: 'bestiaire-title' }, t.tabs.bestiary));
  const lootPanel = el('section', { class: 'wk-pilot-card wk-zb-panel', id: 'loot', 'data-wk-zb': 'loot', 'aria-labelledby': 'loot-title' });
  lootPanel.append(el('h2', { id: 'loot-title' }, t.tabs.loot));
  const worldPanel = el('section', { class: 'wk-pilot-card wk-zb-panel', id: 'world-loot', 'data-wk-zb': 'world', 'aria-labelledby': 'world-loot-title' });
  worldPanel.append(el('h2', { id: 'world-loot-title' }, t.tabs.world));
  const placesAnchor = el('div', { id: 'lieux', hidden: '' });
  host.append(placesAnchor, bestiaryPanel, lootPanel, worldPanel);

  const sheetHost = el('div', { id: 'wk-zb-sheet-host' });
  bestiaryPanel.append(sheetHost);

  const openNpc = (id) => {
    const n = data.npcs.find(x => x.id === id);
    if (!n) return;
    showTab('bestiary', { hash: `#npc-${id}`, skipSheet: true });
    sheetHost.replaceChildren(buildSheet(n, data, lang, t, openNpc, () => {
      sheetHost.replaceChildren();
      showTab('bestiary', { hash: '#bestiaire' });
    }));
    const sheet = sheetHost.firstElementChild;
    if (sheet && sheet.focus) sheet.focus();
    const row = document.getElementById(`npc-${id}`);
    if (row) row.scrollIntoView({ block: 'nearest' });
    const mapBox = document.querySelector('.wk-map');
    if (mapBox) {
      mapBox.querySelectorAll('.wk-pin[data-id]').forEach(b => {
        const on = b.getAttribute('data-kind') !== 'object' && b.getAttribute('data-id') === String(id);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    }
  };

  buildBestiary(bestiaryPanel, data, lang, t, openNpc);
  bestiaryPanel.append(credit(t, lang));
  buildLoot(lootPanel, data, lang, t, openNpc);
  lootPanel.append(credit(t, lang));
  buildWorld(worldPanel, data, lang, t, openNpc);
  worldPanel.append(credit(t, lang));

  const nav = el('nav', { class: 'v39-tabs wk-zb-tabs', 'aria-label': lang === 'en' ? 'Zone sections' : 'Rubriques de la zone' });
  const ul = el('ul');
  const links = {};
  Object.entries(t.tabs).forEach(([key, label]) => {
    const li = el('li');
    const a = el('a', { href: `#${TAB_IDS[key]}`, 'data-wk-zb-tab': key }, label);
    li.append(a);
    ul.append(li);
    links[key] = a;
  });
  nav.append(ul);
  const crumbs = main.querySelector('.v2-crumbs');
  if (crumbs && crumbs.parentNode === main) crumbs.after(nav);
  else main.insertBefore(nav, main.firstChild);

  function showTab(key, opts = {}) {
    const k = key || 'overview';
    Object.entries(links).forEach(([id, a]) => {
      a.classList.toggle('is-active', id === k);
      if (id === k) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });
    document.querySelectorAll('[data-wk-zb]').forEach(node => {
      const on = node.getAttribute('data-wk-zb') === k;
      node.hidden = !on;
      node.classList.toggle('wk-zb-panel-active', on);
    });
    // lieux injected late
    document.querySelectorAll('.wk-v13-lieux').forEach(n => {
      n.setAttribute('data-wk-zb', 'places');
      n.hidden = k !== 'places';
    });
    if (!opts.skipSheet && k !== 'bestiary') sheetHost.replaceChildren();
    if (!opts.hash && history.replaceState) {
      const hash = `#${TAB_IDS[k]}`;
      if (location.hash !== hash) history.replaceState(null, '', hash);
    }
  }

  function tabFromHash() {
    const raw = (location.hash || '').replace(/^#/, '');
    const npc = raw.match(/^npc-(\d+)$/);
    if (npc) return { tab: 'bestiary', npc: Number(npc[1]) };
    const base = raw.split('?')[0].toLowerCase();
    return { tab: HASH_TAB[base] || (raw ? HASH_TAB[raw] : 'overview') || 'overview' };
  }

  nav.addEventListener('click', ev => {
    const a = ev.target.closest('a[data-wk-zb-tab]');
    if (!a) return;
    ev.preventDefault();
    const key = a.getAttribute('data-wk-zb-tab');
    history.pushState(null, '', `#${TAB_IDS[key]}`);
    showTab(key);
  });
  window.addEventListener('hashchange', () => {
    const st = tabFromHash();
    showTab(st.tab, { hash: true, skipSheet: !!st.npc });
    if (st.npc) openNpc(st.npc);
  });

  const first = tabFromHash();
  showTab(first.tab || 'overview', { hash: true, skipSheet: !!first.npc });
  if (first.npc) openNpc(first.npc);

  enhanceMap(data, lang, t, openNpc);
  const onResize = () => document.querySelectorAll('.wk-zb-panel table, #wk-zb-sheet-host table').forEach(refreshTable);
  window.addEventListener('resize', onResize);

  // Late lieux injection from wk-nav-v13
  const mo = new MutationObserver(() => {
    document.querySelectorAll('.wk-v13-lieux:not([data-wk-zb])').forEach(n => {
      n.setAttribute('data-wk-zb', 'places');
      const st = tabFromHash();
      n.hidden = (st.tab || 'overview') !== 'places';
    });
  });
  mo.observe(document.body, { childList: true, subtree: true });
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
else start();

export { start, TOKEN };
