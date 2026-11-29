/**
 * V49.1 MM05 — reusable encyclopedic relation helpers (Durotar pilot first, for MM07).
 * Never invents destinations: a href is emitted only when the target exists in the
 * provided context (published sheet, in-page anchor, bestiary anchor, atlas marker, search).
 */
const esc = value => String(value ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const T = (lang, fr, en) => lang === 'en' ? en : fr;

export function wikiSearchHref(prefix, lang, query) {
  if (!query) return '';
  return `${prefix}${lang}/wiki/?q=${encodeURIComponent(query)}`;
}

export function atlasHref(prefix, lang, zoneId, query = '') {
  if (!zoneId) return '';
  const page = lang === 'fr' ? 'fr/guides/atlas-mondial/' : 'en/guides/world-atlas/';
  const q = query ? `&q=${encodeURIComponent(query)}` : '';
  return `${prefix}${page}?z=${encodeURIComponent(zoneId)}${q}`;
}

export const BESTIARY_PAGES = {
  kalimdor: {fr: 'fr/creatures/bestiaire-kalimdor/', en: 'en/creatures/bestiary-kalimdor/'},
  'eastern-kingdoms': {fr: 'fr/creatures/bestiaire-royaumes-de-lest/', en: 'en/creatures/bestiary-eastern-kingdoms/'},
  'zephras-isle': {fr: 'fr/creatures/bestiaire-ile-de-zephras/', en: 'en/creatures/bestiary-zephras-isle/'},
  shendralas: {fr: 'fr/creatures/bestiaire-shen-dralas/', en: 'en/creatures/bestiary-shen-dralas/'}
};

export function bestiaryHref(prefix, lang, anchor = '', continent = '') {
  const pages = BESTIARY_PAGES[continent];
  if (!pages) return '';
  return `${prefix}${pages[lang]}${anchor ? `#${anchor}` : ''}`;
}

/**
 * Build a primary href plus optional alternate destinations.
 * Priority: published sheet, in-page anchor, bestiary anchor, atlas (+query if a marker exists), search.
 */
export function entityDestinations({
  name, sheetHref, inPageId, bestiaryId, hasAtlasMarker, prefix, lang, zoneId, continent = ''
}) {
  const dests = [];
  const add = (kind, href, label) => {
    if (!href || dests.some(d => d.href === href)) return;
    dests.push({kind, href, label});
  };
  if (sheetHref) add('sheet', sheetHref, T(lang, 'Fiche', 'Sheet'));
  if (inPageId) add('page', `#${inPageId}`, T(lang, 'Sur cette page', 'On this page'));
  if (bestiaryId) add('bestiary', bestiaryHref(prefix, lang, bestiaryId, continent), T(lang, 'Bestiaire', 'Bestiary'));
  if (hasAtlasMarker && zoneId) add('atlas', atlasHref(prefix, lang, zoneId, name), T(lang, 'Atlas', 'Atlas'));
  add('search', wikiSearchHref(prefix, lang, name), T(lang, 'Recherche', 'Search'));
  return dests;
}

export function entityLinkHtml(name, dests, {thirdParty = false, lang = 'fr'} = {}) {
  if (!dests.length) return esc(name);
  const [primary, ...rest] = dests;
  const alts = rest.length
    ? `<span class="wk-rel-alts">${rest.map(d => `<a href="${esc(d.href)}">${esc(d.label)}</a>`).join('<span aria-hidden="true"> · </span>')}</span>`
    : '';
  const mark = thirdParty ? ` <span class="status-pill is-draft">${T(lang, 'à confirmer', 'to be confirmed')}</span>` : '';
  return `<a class="wk-rel-primary" href="${esc(primary.href)}">${esc(name)}</a>${alts}${mark}`;
}

/** Associated fiches for the right rail / Liens associés: only documented, existing pages. */
export const PILOT_ASSOCIATED = {
  'forever-zone-durotar': [
    // Published entry relations are added by the caller. Extras below have a documented
    // Durotar mention or a sourced relationship in our own pages / leveling data.
    {id: 'forever-bestiary-kalimdor', hash: 'durotar', why: 'section Durotar du bestiaire Kalimdor'},
    {id: 'forever-zone-orgrimmar', hash: '', why: 'capitale orc bâtie à Durotar (annexe histoire Horde) ; capital:true dans leveling-data'},
    {id: 'guide-debutant-histoire-horde', hash: '', why: 'mention documentée de Durotar et d’Orgrimmar'}
  ]
};

export function rewriteMissingHashes(html, validIds) {
  if (!validIds || !validIds.size) return html;
  return html.replace(/href="([^"]+#([^"]+))"/g, (all, href, hash) => {
    if (hash.startsWith('mat-') && !validIds.has(hash)) {
      const bare = href.replace(/#.*$/, '');
      return `href="${bare}"`;
    }
    return all;
  });
}
