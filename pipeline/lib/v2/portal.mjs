/**
 * V49.1 MM08 — homepage portal fed only from published entries (no manual copy).
 * Dates shown are real source publishedAt, review.at or updatedAt, always labelled.
 */
import {entryPath} from '../articles.mjs';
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
