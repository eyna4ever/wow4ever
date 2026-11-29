// Public loot tables: lazy shards, specific vs world pools, mobile cards, no invented 0 %.
const T = {
  fr: { butin: 'Butin', specific: 'Butin spécifique', world: 'Butin mondial', obtention: 'Obtention',
        item: 'Objet', source: 'Source', rate: 'Taux', rarity: 'Rareté', qty: 'Qté',
        filter: 'Type', all: 'Tous',
        q: {0:'Médiocre',1:'Commun',2:'Inhabituel',3:'Rare',4:'Épique',5:'Légendaire'} },
  en: { butin: 'Loot', specific: 'Special loot', world: 'World drops', obtention: 'Sources',
        item: 'Item', source: 'Source', rate: 'Rate', rarity: 'Rarity', qty: 'Qty',
        filter: 'Type', all: 'All',
        q: {0:'Poor',1:'Common',2:'Uncommon',3:'Rare',4:'Epic',5:'Legendary'} },
};

const PREFIX = new URL('./', import.meta.url).href;
const cache = new Map();

function langOf(el) {
  return (el.closest('[lang]')?.getAttribute('lang') || document.documentElement.lang || 'fr').startsWith('en') ? 'en' : 'fr';
}
function loadJson(rel) {
  if (!rel) return Promise.resolve(null);
  const url = new URL(rel, PREFIX).href;
  if (!cache.has(url)) {
    cache.set(url, fetch(url, { credentials: 'same-origin' }).then(r => r.ok ? r.json() : null).catch(() => null));
  }
  return cache.get(url);
}
function rateValue(row) {
  const v = row?.rate?.value;
  return Number.isFinite(v) ? v : -1;
}
function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
}
function isWorld(row) {
  return row.pool === 'world' || row.viaRef === true;
}
function rowHtml(row, mode, t, lang, prefix) {
  const isItem = mode === 'item';
  const nameObj = isItem ? (row.sourceName || row.name) : row.name;
  const name = (nameObj && (nameObj[lang] || nameObj.en || nameObj.fr)) || (isItem ? (row.sourceNameEn || row.sourceId) : String(row.itemId));
  const href = isItem
    ? (lang === 'en' ? (row.sourceHrefEn || row.sourceHref) : (row.sourceHrefFr || row.sourceHref))
    : (lang === 'en' ? (row.itemHrefEn || row.itemHref) : (row.itemHrefFr || row.itemHref));
  const zoneHref = lang === 'en' ? (row.zoneHrefEn || row.zoneHref) : (row.zoneHrefFr || row.zoneHref);
  const q = row.rarity != null && row.rarity !== '' ? Number(row.rarity) : '';
  const qLabel = (q !== '' && t.q[q]) ? t.q[q] : '';
  const qty = (row.qtyMin != null || row.qtyMax != null)
    ? (row.qtyMin === row.qtyMax || row.qtyMax == null ? String(row.qtyMin ?? row.qtyMax) : `${row.qtyMin}–${row.qtyMax}`)
    : '';
  const rate = row.rate?.display || '';
  const tip = row.rate?.tooltip ? ` title="${esc(row.rate.tooltip)}"` : '';
  const origin = row.rate?.originLabel ? `<span class="wk-loot-origin">${esc(row.rate.originLabel)}</span>` : '';
  const rarity = qLabel ? `<span class="wk-loot-rarity" data-q="${q}"><i aria-hidden="true"></i>${esc(qLabel)}</span>` : '';
  const ico = `<span class="wk-loot-ico" data-q="${q === '' ? 'x' : q}" aria-hidden="true"></span>`;
  const label = href ? `<a class="wk-loot-name" data-q="${q === '' ? 'x' : q}" href="${esc(prefix + href)}">${esc(name)}</a>` : `<span class="wk-loot-name" data-q="${q === '' ? 'x' : q}">${esc(name)}</span>`;
  const zone = zoneHref && row.zoneName ? ` <a class="wk-loot-zone" href="${esc(prefix + zoneHref)}">${esc(row.zoneName[lang] || row.zoneName.en || '')}</a>` : '';
  const typ = (row.methods && row.methods[0]) || row.sourceType || '';
  return `<tr data-type="${esc(typ)}" data-rate="${rateValue(row)}" data-q="${q === '' ? -1 : q}" data-name="${esc(name).toLowerCase()}" data-pool="${isWorld(row) ? 'world' : 'specific'}">
    <td class="wk-loot-item">${ico}${label}${zone}</td><td>${rarity}</td><td class="wk-loot-rate"${tip}>${esc(rate)}${origin}</td><td>${esc(qty)}</td></tr>`;
}
function tableHtml(rows, mode, t, lang, prefix, head) {
  const sorted = rows.slice().sort((a, b) => rateValue(b) - rateValue(a));
  return `<table class="wk-loot-table"><thead><tr>
      <th data-sort="name">${head}</th>
      <th data-sort="rarity">${t.rarity}</th>
      <th data-sort="rate" aria-sort="descending">${t.rate}</th>
      <th data-sort="qty">${t.qty}</th>
    </tr></thead><tbody>${sorted.map(r => rowHtml(r, mode, t, lang, prefix)).join('')}</tbody></table>`;
}
function bindTable(box, table) {
  const tbody = table.querySelector('tbody');
  const ths = [...table.querySelectorAll('th[data-sort]')];
  ths.forEach(th => th.addEventListener('click', () => {
    const key = th.dataset.sort;
    const cur = th.getAttribute('aria-sort') === 'descending' ? 'ascending' : 'descending';
    ths.forEach(o => o.removeAttribute('aria-sort'));
    th.setAttribute('aria-sort', cur);
    const dir = cur === 'ascending' ? 1 : -1;
    const trs = [...tbody.rows];
    trs.sort((a, b) => {
      if (key === 'name') return dir * (a.dataset.name || '').localeCompare(b.dataset.name || '');
      if (key === 'rarity') return dir * ((Number(a.dataset.q) || -1) - (Number(b.dataset.q) || -1));
      if (key === 'rate') return dir * ((Number(a.dataset.rate) || -1) - (Number(b.dataset.rate) || -1));
      return 0;
    });
    trs.forEach(tr => tbody.appendChild(tr));
  }));
}

async function render(box) {
  const lang = langOf(box);
  const t = T[lang];
  const itemId = box.dataset.lootItem;
  const sourceId = box.dataset.lootSource;
  const file = box.dataset.lootFile;
  if (!itemId && !sourceId) { box.hidden = true; return; }
  const data = await loadJson(file);
  const key = itemId ? String(itemId) : String(sourceId);
  const rows = (data && (data[key] || data.rows)) || [];
  if (!rows.length) { box.hidden = true; box.innerHTML = ''; return; }
  const mode = itemId ? 'item' : 'source';
  const prefix = box.dataset.prefix || '';
  const types = [...new Set(rows.flatMap(r => r.methods || [r.sourceType]).filter(Boolean))];
  const filterOpts = types.map(x => `<option value="${esc(x)}">${esc(x)}</option>`).join('');
  const tools = `<div class="wk-loot-tools"><label>${t.filter} <select data-filter><option value="">${t.all}</option>${filterOpts}</select></label></div>`;
  box.hidden = false;
  if (mode === 'item') {
    box.innerHTML = `${tools}${tableHtml(rows, mode, t, lang, prefix, t.source)}`;
    bindTable(box, box.querySelector('table'));
  } else {
    const specific = rows.filter(r => !isWorld(r));
    const world = rows.filter(isWorld);
    let html = '';
    if (specific.length) {
      html += `<section class="wk-loot-specific"><h2>${t.specific}</h2>${tools}${tableHtml(specific, mode, t, lang, prefix, t.item)}</section>`;
    } else {
      html += `${tools}`;
    }
    if (world.length) {
      const open = specific.length ? '' : ' open';
      html += `<details class="wk-loot-world"${open}><summary>${t.world} (${world.length})</summary>${tableHtml(world, mode, t, lang, prefix, t.item)}</details>`;
    }
    box.innerHTML = html;
    box.querySelectorAll('table').forEach(table => bindTable(box, table));
  }
  box.querySelectorAll('[data-filter]').forEach(sel => {
    sel.addEventListener('change', ev => {
      const v = ev.target.value;
      box.querySelectorAll('tbody tr').forEach(tr => { tr.hidden = !!(v && tr.dataset.type !== v); });
    });
  });
}

function setup() {
  const boxes = [...document.querySelectorAll('.wk-loot[data-loot-item], .wk-loot[data-loot-source]')];
  if (!boxes.length) return;
  const go = () => boxes.forEach(render);
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      if (entries.some(e => e.isIntersecting)) { io.disconnect(); go(); }
    });
    boxes.forEach(b => io.observe(b));
  } else go();
}
setup();
