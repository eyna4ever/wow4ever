/**
 * V49.1 MM08 — homepage portal fed only from published entries (no manual copy).
 * Dates shown are real source publishedAt, review.at or updatedAt, always labelled.
 */
import {entryPath, categoryPath} from '../articles.mjs';
import {entryPicture, formatDate} from '../pages.mjs';
import {CATEGORY_LABELS, inListing} from './structure.mjs';

const esc = value => String(value ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const T = (lang, fr, en) => lang === 'en' ? en : fr;
const label = (cat, lang) => CATEGORY_LABELS[cat]?.[lang] ?? cat;
const time = (iso, lang) => `<time datetime="${esc(String(iso).slice(0, 10))}">${formatDate(iso, lang)}</time>`;

export const PORTAL_LIMITS = Object.freeze({articles: 6, news: 6, patches: 6, encyclo: 6, updated: 8, guides: 6});

const PATCH_ID = /hotfix|tuning|launch-notes|racials-final|correctifs/;

export function isPatchOrChange(entry) {
  if (entry?.category !== 'news') return false;
  if (entry.subcategory === 'notes-de-developpement') return true;
  return PATCH_ID.test(String(entry.id || ''));
}

/** Official source publication date when one is recorded; otherwise empty (never invented). */
export function sourcePublishedAt(entry) {
  const dates = (entry?.sources ?? []).map(source => source.publishedAt).filter(Boolean).sort();
  return dates.length ? dates[dates.length - 1] : '';
}

export function reviewedAt(entry) {
  return entry?.review?.at || '';
}

/**
 * Date to display on a card for a given section kind.
 * kind: 'published' prefers source publishedAt, then review.at, then updatedAt.
 * kind: 'updated' always uses updatedAt.
 */
export function cardDate(entry, lang, kind = 'published') {
  if (kind === 'updated') {
    if (!entry.updatedAt) return '';
    return {iso: entry.updatedAt, label: T(lang, 'Mis à jour le', 'Updated'), html: time(entry.updatedAt, lang)};
  }
  const pub = sourcePublishedAt(entry);
  if (pub) return {iso: pub, label: T(lang, 'Publié le', 'Published'), html: time(pub, lang)};
  const reviewed = reviewedAt(entry);
  if (reviewed) return {iso: reviewed, label: T(lang, 'Validé le', 'Reviewed'), html: time(reviewed, lang)};
  if (entry.updatedAt) return {iso: entry.updatedAt, label: T(lang, 'Mis à jour le', 'Updated'), html: time(entry.updatedAt, lang)};
  return null;
}

const byIso = (pick, lang) => (a, b) => {
  const da = pick(a)?.iso || '';
  const db = pick(b)?.iso || '';
  return db.localeCompare(da) || a.title[lang].localeCompare(b.title[lang], lang);
};

const ENCYCLO = new Set(['zones', 'classes', 'races', 'creatures', 'quests', 'items', 'professions', 'instances', 'pvp', 'glossary']);

export function portalSections(entries, lang = 'fr') {
  const published = entries.filter(entry => entry.status === 'published');
  const pickPub = entry => cardDate(entry, lang, 'published');
  const pickUpd = entry => cardDate(entry, lang, 'updated');
  const newsAll = inListing(published, 'news');
  const patches = newsAll.filter(isPatchOrChange).sort(byIso(pickPub, lang)).slice(0, PORTAL_LIMITS.patches);
  const news = newsAll.filter(entry => !isPatchOrChange(entry)).sort(byIso(pickPub, lang)).slice(0, PORTAL_LIMITS.news);
  const articles = published.filter(entry => entry.article).sort(byIso(pickPub, lang)).slice(0, PORTAL_LIMITS.articles);
  const encyclo = published.filter(entry => ENCYCLO.has(entry.category)).sort(byIso(pickPub, lang)).slice(0, PORTAL_LIMITS.encyclo);
  const updated = published.filter(entry => entry.category !== 'news').sort(byIso(pickUpd, lang)).slice(0, PORTAL_LIMITS.updated);
  const guides = inListing(published, 'guides').sort(byIso(pickPub, lang)).slice(0, PORTAL_LIMITS.guides);
  return {articles, news, patches, encyclo, updated, guides};
}

function card(entry, lang, prefix, kind) {
  const when = cardDate(entry, lang, kind);
  const summary = String(entry.description?.[lang] || '').trim();
  const cat = label(entry.category, lang);
  return `<a class="wk-portal-card" href="${prefix}${entryPath(entry, lang)}">`
    + `<span class="wk-portal-thumb">${entryPicture(entry, prefix, lang, {sizes: '160px', cls: 'wk-portal-img'})}</span>`
    + `<span class="wk-portal-body"><span class="wk-portal-cat">${esc(cat)}</span>`
    + `<strong class="wk-portal-title">${esc(entry.title[lang])}</strong>`
    + (summary ? `<span class="wk-portal-summary">${esc(summary)}</span>` : '')
    + (when ? `<span class="wk-portal-date">${esc(when.label)} ${when.html}</span>` : '')
    + `</span></a>`;
}

function section(id, title, items, lang, prefix, kind, more) {
  if (!items.length) return '';
  const moreLink = more ? `<p class="v2-more"><a href="${esc(more.href)}">${esc(more.label)} <span aria-hidden="true">→</span></a></p>` : '';
  return `<section class="wk-portal-section" aria-labelledby="${id}-title" data-portal="${id}">`
    + `<h2 id="${id}-title" class="v2-h2">${esc(title)}</h2>`
    + `<div class="wk-portal-grid">${items.map(entry => card(entry, lang, prefix, kind)).join('')}</div>`
    + moreLink
    + `</section>`;
}

export function renderPortal(entries, lang, prefix, hrefs = {}) {
  const data = portalSections(entries, lang);
  return `<div class="wk-portal">`
    + section('portal-articles', T(lang, 'Derniers articles', 'Latest articles'), data.articles, lang, prefix, 'published', hrefs.articles)
    + section('portal-news', T(lang, 'Actualités WoW Forever', 'WoW Forever news'), data.news, lang, prefix, 'published', hrefs.news)
    + section('portal-patches', T(lang, 'Notes de patch et changements importants', 'Patch notes and important changes'), data.patches, lang, prefix, 'published', hrefs.news)
    + section('portal-encyclo', T(lang, 'Nouveau contenu encyclopédique', 'New encyclopedic content'), data.encyclo, lang, prefix, 'published', hrefs.wiki)
    + section('portal-updated', T(lang, 'Fiches récemment mises à jour', 'Recently updated sheets'), data.updated, lang, prefix, 'updated', hrefs.wiki)
    + section('portal-guides', T(lang, 'Guides récemment publiés', 'Recently published guides'), data.guides, lang, prefix, 'published', hrefs.guides)
    + `</div>`;
}

export function homeSearchMount(lang, prefix, wikiIndexPath) {
  const ph = T(lang, 'Rechercher une zone, un objet, un PNJ, une quête…', 'Search a zone, an item, an NPC, a quest…');
  const labelText = T(lang, 'Rechercher dans le wiki', 'Search the wiki');
  return `<div class="wk-home-search" id="wk-home-search" data-wk-search-mount>`
    + `<a class="v39-hero-search" href="${prefix}${wikiIndexPath}" data-v39-search>`
    + `<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg>`
    + `<span>${esc(ph)}</span></a>`
    + `<p class="wk-home-search-fallback"><a href="${prefix}${wikiIndexPath}">${esc(labelText)}</a></p>`
    + `</div>`;
}


/** Encyclopedia groups shown on the entry page and in the nav dropdown. Only real published categories. */
export const ENCY_GROUPS = Object.freeze([
  {id: 'races', fr: 'Races', en: 'Races'},
  {id: 'classes', fr: 'Classes', en: 'Classes'},
  {id: 'professions', fr: 'Métiers', en: 'Professions'},
  {id: 'items', fr: 'Objets', en: 'Items'},
  {id: 'quests', fr: 'Quêtes', en: 'Quests'},
  {id: 'zones', fr: 'Zones', en: 'Zones'},
  {id: 'creatures', fr: 'Créatures et PNJ', en: 'Creatures and NPCs'},
  {id: 'instances', fr: 'Donjons et raids', en: 'Dungeons and raids'},
  {id: 'pvp', fr: 'JcJ', en: 'PvP'},
  {id: 'glossary', fr: 'Mécaniques', en: 'Game mechanics'}
]);

export function encyPath(lang) {
  return lang === 'en' ? 'en/encyclopedia/' : 'fr/encyclopedie/';
}

/** Interactive tools that already have a published page (no empty section). */
export const TOOL_PAGES = Object.freeze([
  {fr: 'fr/guides/atlas-mondial/', en: 'en/guides/world-atlas/', frLabel: 'Atlas mondial', enLabel: 'World Atlas'},
  {fr: 'fr/guides/simulateur-de-talents/', en: 'en/guides/talent-builder/', frLabel: 'Simulateur de talents', enLabel: 'Talent builder'},
  {fr: 'fr/guides/generateur-de-leveling/', en: 'en/guides/leveling-builder/', frLabel: 'Générateur de leveling', enLabel: 'Leveling builder'}
]);

export function renderEncyclopedia(entries, lang, prefix) {
  const published = entries.filter(entry => entry.status === 'published');
  const byIso = (a, b) => a.title[lang].localeCompare(b.title[lang], lang);
  const groups = ENCY_GROUPS.map(group => {
    const items = inListing(published, group.id).slice().sort(byIso);
    return items.length ? {group, items} : null;
  }).filter(Boolean);
  const filterPh = T(lang, 'Filtrer les catégories et les fiches…', 'Filter categories and sheets…');
  const sections = groups.map(({group, items}) => {
    const title = lang === 'en' ? group.en : group.fr;
    const href = `${prefix}${categoryPath(group.id, lang)}`;
    const list = items.map(entry => `<li data-ency-item="${esc((entry.title.fr + ' ' + entry.title.en + ' ' + title).toLowerCase())}"><a href="${prefix}${entryPath(entry, lang)}">${esc(entry.title[lang])}</a></li>`).join('');
    return `<section class="wk-ency-group" data-ency-group="${esc(group.id)}" aria-labelledby="ency-${group.id}-title">`
      + `<h2 id="ency-${group.id}-title" class="v2-h2"><a href="${href}">${esc(title)}</a> <span class="wk-count">${items.length}</span></h2>`
      + `<ul class="wk-ency-list">${list}</ul>`
      + `</section>`;
  }).join('');
  const crumbs = `<nav class="v2-crumbs" aria-label="${T(lang, 'Fil d’Ariane', 'Breadcrumb')}"><ol>`
    + `<li><a href="${prefix}${lang}/">${T(lang, 'Accueil', 'Home')}</a></li>`
    + `<li><span aria-current="page">${T(lang, 'Encyclopédie', 'Encyclopedia')}</span></li>`
    + `</ol></nav>`;
  return `${crumbs}<header class="v39-pagehead"><h1 id="page-title" class="v39-h1">${T(lang, 'Encyclopédie', 'Encyclopedia')}</h1>`
    + `<p class="v39-lede">${T(lang, 'Parcourez les fiches publiées par catégorie. Filtrez par nom, ou ouvrez une rubrique pour tout afficher.', 'Browse published sheets by category. Filter by name, or open a section to see them all.')}</p></header>`
    + `<form class="wk-ency-filter" role="search" id="wk-ency-filter-form" data-wk-ency-filter>`
    + `<label class="visually-hidden" for="wk-ency-filter">${T(lang, 'Filtrer l’encyclopédie', 'Filter the encyclopedia')}</label>`
    + `<input id="wk-ency-filter" type="search" maxlength="80" autocomplete="off" placeholder="${esc(filterPh)}">`
    + `</form>`
    + `<p class="wk-ency-filter-status" role="status" aria-live="polite"></p>`
    + `<div class="wk-ency-home">${sections}</div>`;
}
