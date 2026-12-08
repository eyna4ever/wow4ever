/**
 * Étape 13 : bandeau compact, menus de catégories, rail rétractable.
 * Réutilise le header existant, les URLs et les données publiées. Aucune donnée inventée.
 */
const VER = '491e37';
const RAIL_KEY = 'wk-rail';
const ROOT = new URL('.', import.meta.url);

function injectCss() {
  if (document.querySelector('link[href*="wk-nav-v13.css"]') || document.querySelector('link[href*="wk-site.css"]')) return;  /* étape 22 */
  const link = document.createElement('link');
  link.rel = 'stylesheet';
  link.href = new URL('wk-nav-v13.css?v=' + VER, import.meta.url).href;
  document.head.append(link);
}

function svg(path, view = '0 0 24 24') {
  const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  s.setAttribute('viewBox', view);
  s.setAttribute('aria-hidden', 'true');
  s.setAttribute('focusable', 'false');
  s.innerHTML = path;
  return s;
}

const ICONS = {
  monde: '<path d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
  personnages: '<path d="M12 3 5 7v4c0 5 3 8 7 10 4-2 7-5 7-10V7z"/><path d="M9 11h6M10 8h4"/>',
  objets: '<path d="M5 19 12 4l7 15-7-3z"/>',
  metiers: '<path d="M8 4h8v3l-2 2v4l4 7H6l4-7V9L8 7z"/>',
  guides: '<path d="M5 4h6a3 3 0 0 1 3 3v13H8a3 3 0 0 0-3 3V4zM13 7h6v13a3 3 0 0 0-3-3h-3"/>',
  outils: '<circle cx="9" cy="12" r="3.2"/><path d="M9 4v2M9 18v2M3.5 7.5l1.6 1.6M13 15l1.6 1.6M3.5 16.5 5 15M13 9l1.6-1.6M19 11h-3.2"/>',
  forum: '<path d="M5 6h10a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H9l-4 3v-3H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2z"/>',
  continent: '<circle cx="12" cy="12" r="8"/><path d="M4 12h16M12 4c2.8 2.8 2.8 13.2 0 16M12 4c-2.8 2.8-2.8 13.2 0 16"/>',
  faction: '<path d="M6 4h8v8l-4 2-4-2V4zM18 7h.01M18 10v7"/>',
  niveau: '<path d="M5 18V10M11 18V6M17 18v-8"/><path d="M4 18h16"/>',
  capitale: '<path d="M12 21s-6-5.2-6-10a6 6 0 1 1 12 0c0 4.8-6 10-6 10z"/><circle cx="12" cy="11" r="2"/>',
  type: '<path d="M4 17 12 6l8 11H4z"/>',
  horde: '<circle cx="12" cy="12" r="8"/><path d="M8 14c1.2 2 6.8 2 8 0M9 10h.01M15 10h.01"/>',
  alliance: '<path d="M12 3 5 6v5c0 5 3.2 8 7 10 3.8-2 7-5 7-10V6z"/>',
};

function langOf(header) {
  return header?.dataset.lang === 'en' ? 'en' : 'fr';
}
function t(lang, fr, en) { return lang === 'en' ? en : fr; }

function pathLangPrefix(pathname) {
  const m = pathname.match(/^\/(fr|en)(\/|$)/);
  return m ? '/' + m[1] : '/fr';
}

function currentSection(pathname) {
  const p = pathname.replace(/\/index\.html$/, '/');
  if (/\/(guides\/atlas-mondial|guides\/world-atlas|guides\/simulateur-de-talents|guides\/talent-builder|guides\/generateur-de-leveling|guides\/leveling-builder)\//.test(p)) return 'outils';
  if (/\/(guides|actualites|news)\//.test(p)) return 'guides';
  if (/\/(metiers|professions)\//.test(p)) return 'metiers';
  if (/\/(objets|items)\//.test(p)) return 'objets';
  if (/\/(races|classes|creatures|quetes|quests)\//.test(p)) return 'personnages';
  if (/\/(zones|donjons-raids|dungeons-raids|jcj|pvp|le-jeu|the-game|encyclopedie|encyclopedia)\//.test(p)) return 'monde';
  if (/\/(fr|en)\/?$/.test(p)) return 'accueil';
  return '';
}

function collectExistingLinks(nav, lang) {
  const prefix = pathLangPrefix(location.pathname);
  const byHref = new Map();
  nav.querySelectorAll('a[href]').forEach((a) => {
    const href = a.getAttribute('href');
    if (!href) return;
    const label = (a.querySelector('.wk-label')?.textContent || a.textContent || '').replace(/\s+/g, ' ').trim();
    const count = a.querySelector('.wk-count')?.cloneNode(true);
    try {
      const url = new URL(href, location.href);
      byHref.set(url.pathname.replace(/\/index\.html$/, '/'), { a, href, label, count });
    } catch { /* ignore */ }
  });
  const pick = (fr, en) => {
    const want = lang === 'en' ? (en || fr) : fr;
    const path = want.startsWith('/') ? want : want;
    // try several bases
    for (const key of byHref.keys()) {
      if (key.endsWith(want) || key.includes(want)) return byHref.get(key);
    }
    return { href: (prefix + '/' + want.replace(/^\//, '')).replace(/\/{2,}/g, '/'), label: '', count: null, missing: !want };
  };
  return { byHref, pick, prefix };
}

function linkItem(href, label, count) {
  const li = document.createElement('li');
  const a = document.createElement('a');
  a.href = href;
  const lab = document.createElement('span');
  lab.className = 'wk-label';
  lab.textContent = label;
  a.append(lab);
  if (count) a.append(count);
  try {
    const here = location.pathname.replace(/\/index\.html$/, '/');
    const dest = new URL(href, location.href).pathname.replace(/\/index\.html$/, '/');
    if (here === dest) { a.classList.add('is-current'); a.setAttribute('aria-current', 'page'); }
  } catch { /* ignore */ }
  li.append(a);
  return li;
}

async function loadZones() {
  try {
    const data = await fetch(new URL('atlas-data.json', ROOT).href, { credentials: 'same-origin' }).then((r) => r.ok ? r.json() : null);
    return data && Array.isArray(data.zones) ? data.zones : [];
  } catch {
    return [];
  }
}

function zoneGroupList(zones, continent, lang) {
  const ul = document.createElement('ul');
  ul.className = 'wk-v13-sub';
  ul.hidden = true;
  zones.filter((z) => z.continent === continent).sort((a, b) => {
    const na = (lang === 'en' ? a.name?.en : a.name?.fr) || a.id;
    const nb = (lang === 'en' ? b.name?.en : b.name?.fr) || b.id;
    return na.localeCompare(nb, lang === 'en' ? 'en' : 'fr');
  }).forEach((z) => {
    const href = (lang === 'en' ? z.u?.en : z.u?.fr) || '';
    if (!href) return;
    const name = (lang === 'en' ? z.name?.en : z.name?.fr) || z.id;
    ul.append(linkItem(new URL(href, location.origin + '/').pathname.replace(/^\//, '../') ? new URL(href, location.href.split('/' + lang + '/')[0] + '/') : href, name));
  });
  // Prefer root-relative or page-relative: build from site root
  ul.querySelectorAll('a').forEach((a) => {
    const z = zones.find((it) => ((lang === 'en' ? it.name?.en : it.name?.fr) || it.id) === a.querySelector('.wk-label')?.textContent);
    if (z && z.u) a.href = '/' + (lang === 'en' ? z.u.en : z.u.fr);
  });
  return ul;
}

function fillMondePanel(panel, zones, lang, includeNews) {
  const ul = document.createElement('ul');
  ul.className = 'v2-panel-list';
  const prefix = pathLangPrefix(location.pathname);
  ul.append(linkItem(prefix + '/zones/', t(lang, 'Zones', 'Zones')));
  ul.append(linkItem(prefix + (lang === 'en' ? '/dungeons-raids/' : '/donjons-raids/'), t(lang, 'Donjons et raids', 'Dungeons and raids')));
  ul.append(linkItem(prefix + (lang === 'en' ? '/guides/world-atlas/' : '/guides/atlas-mondial/'), t(lang, 'Atlas mondial', 'World atlas')));
  if (includeNews) ul.append(linkItem(prefix + (lang === 'en' ? '/news/' : '/actualites/'), t(lang, 'Actualités', 'News')));

  const azeroth = document.createElement('li');
  const az = document.createElement('span');
  az.className = 'wk-label';
  az.style.cssText = 'display:block;padding:.45rem 1rem .15rem;opacity:.8;font-weight:700';
  az.textContent = 'Azeroth';
  azeroth.append(az);
  ul.append(azeroth);

  const addContinent = (id, label) => {
    const li = document.createElement('li');
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'wk-subbtn';
    btn.setAttribute('aria-expanded', 'false');
    btn.innerHTML = '<span class="wk-label"></span><span aria-hidden="true">›</span>';
    btn.querySelector('.wk-label').textContent = label;
    const sub = zoneGroupList(zones, id, lang);
    const sid = 'wk-v13-zones-' + id;
    sub.id = sid;
    btn.setAttribute('aria-controls', sid);
    btn.addEventListener('click', (ev) => {
      ev.stopPropagation();
      const open = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', String(open));
      sub.hidden = !open;
    });
    li.append(btn, sub);
    ul.append(li);
  };
  addContinent('kalimdor', t(lang, 'Kalimdor', 'Kalimdor'));
  addContinent('eastern-kingdoms', t(lang, 'Royaumes de l’Est', 'Eastern Kingdoms'));
  const others = zones.filter((z) => !z.continent);
  if (others.length) {
    addContinent(null, t(lang, 'Autres zones', 'Other zones'));
    // zoneGroupList with continent null
    const lastBtn = ul.querySelectorAll('.wk-subbtn');
    const last = lastBtn[lastBtn.length - 1];
    const sub = last.parentElement.querySelector('.wk-v13-sub');
    sub.replaceWith(zoneGroupList(zones.filter((z) => !z.continent).map((z) => Object.assign({}, z, { continent: null })), null, lang));
    const sub2 = last.parentElement.querySelector('.wk-v13-sub');
    sub2.id = 'wk-v13-zones-other';
    last.setAttribute('aria-controls', sub2.id);
  }
  panel.replaceChildren(ul);
}

function bindMenuKeyboard(container, getButtons) {
  container.addEventListener('keydown', (event) => {
    const buttons = getButtons();
    const i = buttons.indexOf(document.activeElement);
    const inPanel = event.target.closest('.wk-panel, .wk-v13-flyout, .wk-v13-sub');
    if (event.key === 'Escape') {
      const open = buttons.find((b) => b.getAttribute('aria-expanded') === 'true');
      if (open) { event.preventDefault(); open.setAttribute('aria-expanded', 'false'); const p = document.getElementById(open.getAttribute('aria-controls')); if (p) p.hidden = true; open.parentElement?.classList.remove('is-open'); open.focus(); }
      return;
    }
    if ((event.key === 'Enter' || event.key === ' ') && event.target.matches('button.wk-top, button.wk-subbtn, button.wk-v13-rail-btn')) {
      if (event.target.matches('button.wk-top, button.wk-v13-rail-btn') && event.key === 'Enter') return; // click follows
      if (event.key === ' ') { event.preventDefault(); event.target.click(); }
      return;
    }
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      if (inPanel && event.target.matches('.wk-subbtn') && event.key === 'ArrowRight') {
        event.preventDefault();
        if (event.target.getAttribute('aria-expanded') !== 'true') event.target.click();
        const sub = document.getElementById(event.target.getAttribute('aria-controls'));
        const first = sub?.querySelector('a, button');
        first?.focus();
        return;
      }
      if (i >= 0) {
        event.preventDefault();
        const next = event.key === 'ArrowRight' ? (i + 1) % buttons.length : (i - 1 + buttons.length) % buttons.length;
        buttons[next].focus();
      }
      return;
    }
    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      const btn = event.target.closest('button.wk-top, button.wk-v13-rail-btn') || (i >= 0 ? buttons[i] : null);
      const panel = btn ? document.getElementById(btn.getAttribute('aria-controls')) : inPanel;
      if (btn && (!panel || panel.hidden) && event.key === 'ArrowDown') {
        event.preventDefault();
        if (btn.getAttribute('aria-expanded') !== 'true') btn.click();
        const p = document.getElementById(btn.getAttribute('aria-controls'));
        const first = p?.querySelector('a, button');
        first?.focus();
        return;
      }
      const scope = panel || inPanel;
      if (!scope) return;
      const items = [...scope.querySelectorAll('a[href], button')].filter((n) => !n.closest('[hidden]'));
      const at = items.indexOf(document.activeElement);
      if (!items.length) return;
      event.preventDefault();
      const next = event.key === 'ArrowDown' ? (at + 1) % items.length : (at <= 0 ? items.length - 1 : at - 1);
      items[next].focus();
    }
  });
}

function buildCategories(header, nav, lang, zones) {
  const prefix = pathLangPrefix(location.pathname);
  const section = currentSection(location.pathname);
  const existing = [...nav.querySelectorAll('.wk-item')];
  const findPanel = (name) => existing.find((li) => li.querySelector('.wk-top span')?.textContent.includes(name));
  const toolsLi = findPanel('Outils') || findPanel('Tools');
  const guidesLi = findPanel('Guides');
  const encyLi = findPanel('Encyclopédie') || findPanel('Encyclopedia');

  const cats = [
    { id: 'monde', label: t(lang, 'Monde', 'World'), icon: ICONS.monde },
    { id: 'personnages', label: t(lang, 'Personnages', 'Characters'), icon: ICONS.personnages },
    { id: 'objets', label: t(lang, 'Objets', 'Items'), icon: ICONS.objets },
    { id: 'metiers', label: t(lang, 'Métiers', 'Professions'), icon: ICONS.metiers },
    { id: 'guides', label: t(lang, 'Guides', 'Guides'), icon: ICONS.guides },
    { id: 'outils', label: t(lang, 'Outils', 'Tools'), icon: ICONS.outils },
  ];

  const menu = document.createElement('ul');
  menu.className = 'wk-menu wk-v13-cats';

  const mk = (cat, panelBuilder) => {
    const li = document.createElement('li');
    li.className = 'wk-item wk-has-panel';
    li.dataset.wkCat = cat.id;
    if (section === cat.id) li.classList.add('is-current', 'is-active');
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'wk-top';
    btn.setAttribute('aria-expanded', 'false');
    const pid = 'wk-panel-' + cat.id;
    btn.setAttribute('aria-controls', pid);
    const lab = document.createElement('span');
    lab.textContent = cat.label;
    const chev = svg('<path d="m3 4.5 3 3 3-3"/>', '0 0 12 12');
    chev.classList.add('wk-chevron');
    btn.append(svg(cat.icon), lab, chev);
    const panel = document.createElement('div');
    panel.className = 'wk-panel';
    panel.id = pid;
    panel.hidden = true;
    panelBuilder(panel);
    li.append(btn, panel);
    menu.append(li);
  };

  mk(cats[0], (panel) => fillMondePanel(panel, zones, lang, true));
  mk(cats[1], (panel) => {
    const ul = document.createElement('ul');
    ul.className = 'v2-panel-list';
    const items = lang === 'en'
      ? [['/en/races/', 'Races'], ['/en/classes/', 'Classes'], ['/en/creatures/', 'Creatures and NPCs'], ['/en/quests/', 'Quests']]
      : [['/fr/races/', 'Races'], ['/fr/classes/', 'Classes'], ['/fr/creatures/', 'Créatures et PNJ'], ['/fr/quetes/', 'Quêtes']];
    items.forEach(([h, l]) => ul.append(linkItem(h, l)));
    panel.append(ul);
  });
  mk(cats[2], (panel) => {
    const ul = document.createElement('ul');
    ul.className = 'v2-panel-list';
    ul.append(linkItem(prefix + (lang === 'en' ? '/items/' : '/objets/'), t(lang, 'Objets', 'Items')));
    panel.append(ul);
  });
  mk(cats[3], (panel) => {
    const ul = document.createElement('ul');
    ul.className = 'v2-panel-list';
    ul.append(linkItem(prefix + (lang === 'en' ? '/professions/' : '/metiers/'), t(lang, 'Métiers', 'Professions')));
    // keep existing profession links from ency panel if any (subpages)
    encyLi?.querySelectorAll('a[href*="/metiers/"]').forEach((a) => {
      const href = a.getAttribute('href');
      if (href && !href.endsWith('/metiers/') && !href.endsWith('/metiers')) {
        const label = (a.querySelector('.wk-label')?.textContent || a.textContent).trim();
        ul.append(linkItem(href, label));
      }
    });
    panel.append(ul);
  });
  mk(cats[4], (panel) => {
    const ul = document.createElement('ul');
    ul.className = 'v2-panel-list';
    ul.append(linkItem(prefix + '/guides/', t(lang, 'Tous les guides', 'All guides')));
    if (guidesLi) {
      guidesLi.querySelectorAll('.wk-panel a[href]').forEach((a) => {
        const href = a.getAttribute('href');
        const label = (a.querySelector('.wk-label')?.textContent || a.textContent).trim();
        if (href && !/\/guides\/?$/.test(new URL(href, location.href).pathname)) ul.append(linkItem(href, label));
      });
    }
    ul.append(linkItem(prefix + (lang === 'en' ? '/news/' : '/actualites/'), t(lang, 'Actualités', 'News')));
    panel.append(ul);
  });
  mk(cats[5], (panel) => {
    const ul = document.createElement('ul');
    ul.className = 'v2-panel-list';
    if (toolsLi) {
      toolsLi.querySelectorAll('.wk-panel a[href]').forEach((a) => {
        const href = a.getAttribute('href');
        const label = (a.querySelector('.wk-label')?.textContent || a.textContent).trim();
        ul.append(linkItem(href, label));
      });
    } else {
      ul.append(linkItem(prefix + (lang === 'en' ? '/guides/world-atlas/' : '/guides/atlas-mondial/'), t(lang, 'Atlas mondial', 'World atlas')));
      ul.append(linkItem(prefix + (lang === 'en' ? '/guides/talent-builder/' : '/guides/simulateur-de-talents/'), t(lang, 'Simulateur de talents', 'Talent builder')));
      ul.append(linkItem(prefix + (lang === 'en' ? '/guides/leveling-builder/' : '/guides/generateur-de-leveling/'), t(lang, 'Générateur de leveling', 'Leveling builder')));
    }
    panel.append(ul);
  });

  const burger = header.querySelector('#wk-menu-toggle');
  nav.innerHTML = '';
  nav.append(menu);
  const toolsBox = header.querySelector('.wk-tools');
  if (burger && toolsBox) toolsBox.append(burger);
  else if (burger) nav.parentElement?.insertBefore(burger, nav);

  const tops = [...menu.querySelectorAll('.wk-has-panel > .wk-top')];
  const setPanel = (button, open) => {
    button.setAttribute('aria-expanded', String(open));
    const p = document.getElementById(button.getAttribute('aria-controls'));
    if (p) p.hidden = !open;
    button.parentElement.classList.toggle('is-open', open);
  };
  const closeAll = (except) => tops.forEach((b) => { if (b !== except) setPanel(b, false); });
  tops.forEach((button) => {
    button.addEventListener('click', () => {
      const open = button.getAttribute('aria-expanded') !== 'true';
      closeAll(button);
      setPanel(button, open);
    });
  });
  document.addEventListener('click', (ev) => {
    if (!nav.contains(ev.target)) closeAll();
  });
  bindMenuKeyboard(nav, () => tops);
  return { cats, menu, closeAll, tops };
}

/* Étape 22 (t564u) : onglets de la maquette 00 — Accueil, Encyclopédie, Atlas, Outils, Guides, Forum.
   Liens et panneaux réels uniquement (repris du menu publié). */
const DA_ICONS = {
  accueil: '<path d="M4 11.5 12 5l8 6.5M6.5 10v9h11v-9"/>',
  ency: '<path d="M4 5.5C6.5 4.5 9.5 4.5 12 6c2.5-1.5 5.5-1.5 8-.5V19c-2.5-1-5.5-1-8 .5-2.5-1.5-5.5-1.5-8-.5z"/><path d="M12 6v13.5"/>',
  atlas: '<path d="M4 6.5 9 4.5l6 2 5-2v13l-5 2-6-2-5 2z"/><path d="M9 4.5v13M15 6.5v13"/>',
  outils: '<path d="m14.5 6.5 3-3 3 3-3 3M17.5 3.5 6 15M4 20l3.5-1 1-3.5-2.5-.5"/><path d="M5 5l14 14M5 5h3v3"/>',
  guides: '<path d="M5 4.5h10.5a3 3 0 0 1 3 3V20H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h10.5M9 8h6M9 11h4"/>',
  forum: ICONS.forum,
};
function daSection(pathname) {
  const p = pathname.replace(/\/index\.html$/, '/');
  if (/^\/community(\/|$)/.test(p) || /^\/account(\/|$)/.test(p)) return 'forum';
  if (/\/guides\/(atlas-mondial|world-atlas)\//.test(p)) return 'atlas';
  if (/\/guides\/(simulateur-de-talents|talent-builder|generateur-de-leveling|leveling-builder|artisanat|crafting)/.test(p)) return 'outils';
  if (/\/(fr\/(outils|butin-mondial|routes-de-farm|favoris|metiers)|en\/(tools|world-loot|farm-routes|favourites|professions))\/$/.test(p)) return 'outils';  /* lot 5 */
  if (/\/(guides|actualites|news)\//.test(p)) return 'guides';
  if (/\/(fr|en)\/?$/.test(p) || p === '/') return 'accueil';
  if (/\/(zones|donjons-raids|dungeons-raids|jcj|pvp|le-jeu|the-game|encyclopedie|encyclopedia|races|classes|creatures|quetes|quests|objets|items|metiers|professions|glossaire|glossary|wiki)\//.test(p)) return 'ency';
  return '';
}
function buildDaTabs(header, nav, lang) {
  const prefix = pathLangPrefix(location.pathname);
  const section = daSection(location.pathname);
  const existing = [...nav.querySelectorAll('.wk-item')];
  const findPanel = (name) => existing.find((li) => li.querySelector('.wk-top span')?.textContent.includes(name));
  const toolsLi = findPanel('Outils') || findPanel('Tools');
  const encyLi = findPanel('Encyclopédie') || findPanel('Encyclopedia');
  const menu = document.createElement('ul');
  menu.className = 'wk-menu wk-v13-cats wk-da-tabs';
  const top = (id, label, icon) => {
    const li = document.createElement('li');
    li.className = 'wk-item';
    li.dataset.wkCat = id;
    if (section === id) li.classList.add('is-current', 'is-active');
    return li;
  };
  const link = (id, label, href) => {
    const li = top(id, label);
    const a = document.createElement('a');
    a.className = 'wk-top';
    a.href = href;
    if (section === id) a.setAttribute('aria-current', 'page');
    if (id === 'forum') a.setAttribute('data-community-link', '');
    const lab = document.createElement('span');
    lab.textContent = label;
    a.append(svg(DA_ICONS[id]), lab);
    li.append(a);
    menu.append(li);
  };
  const panelTab = (id, label, fill) => {
    const li = top(id, label);
    li.classList.add('wk-has-panel');
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'wk-top';
    btn.setAttribute('aria-expanded', 'false');
    const pid = 'wk-panel-da-' + id;
    btn.setAttribute('aria-controls', pid);
    const lab = document.createElement('span');
    lab.textContent = label;
    const chev = svg('<path d="m3 4.5 3 3 3-3"/>', '0 0 12 12');
    chev.classList.add('wk-chevron');
    btn.append(svg(DA_ICONS[id]), lab, chev);
    const panel = document.createElement('div');
    panel.className = 'wk-panel';
    panel.id = pid;
    panel.hidden = true;
    const ul = document.createElement('ul');
    ul.className = 'v2-panel-list';
    fill(ul);
    panel.append(ul);
    li.append(btn, panel);
    menu.append(li);
  };
  const copyLinks = (li, ul) => li?.querySelectorAll('.wk-panel a[href]').forEach((a) => {
    const label = (a.querySelector('.wk-label')?.textContent || a.textContent).trim();
    const count = a.querySelector('.wk-count')?.cloneNode(true);
    ul.append(linkItem(a.getAttribute('href'), label, count));
  });
  link('accueil', t(lang, 'Accueil', 'Home'), prefix + '/');
  panelTab('ency', t(lang, 'Encyclopédie', 'Encyclopedia'), (ul) => {
    if (encyLi) copyLinks(encyLi, ul);
    else ul.append(linkItem(prefix + (lang === 'en' ? '/encyclopedia/' : '/encyclopedie/'), t(lang, 'Toutes les catégories', 'All categories')));
    ul.append(linkItem(prefix + (lang === 'en' ? '/news/' : '/actualites/'), t(lang, 'Actualités', 'News')));
  });
  link('atlas', 'Atlas', prefix + (lang === 'en' ? '/guides/world-atlas/' : '/guides/atlas-mondial/'));
  panelTab('outils', t(lang, 'Outils', 'Tools'), (ul) => {
    /* Étape 22 lot 5 : hub Outils et pages de la maquette 10 en tête, puis les outils publiés (sans doublon) */
    const en = lang === 'en';
    [[en ? '/tools/' : '/outils/', t(lang, 'Tous les outils', 'All tools')],
     [en ? '/world-loot/' : '/butin-mondial/', t(lang, 'Butin mondial (World Loot)', 'World loot')],
     [en ? '/professions/' : '/metiers/', 'Professions'],
     [en ? '/farm-routes/' : '/routes-de-farm/', t(lang, 'Routes de farm', 'Farm routes')],
     [en ? '/creatures/bestiary/' : '/creatures/bestiaire/', t(lang, 'Bestiaire', 'Bestiary')],
     [en ? '/favourites/' : '/favoris/', t(lang, 'Mes favoris', 'My favourites')]].forEach(([h, l]) => ul.append(linkItem(prefix + h, l)));
    const seen = new Set([...ul.querySelectorAll('a[href]')].map((a) => new URL(a.getAttribute('href'), location.href).pathname));
    const before = ul.children.length;
    if (toolsLi) copyLinks(toolsLi, ul);
    [...ul.children].slice(before).forEach((li) => { const a = li.querySelector('a[href]'); if (a && seen.has(new URL(a.getAttribute('href'), location.href).pathname)) li.remove(); });
    if (!toolsLi) {
      ul.append(linkItem(prefix + (lang === 'en' ? '/guides/world-atlas/' : '/guides/atlas-mondial/'), t(lang, 'Atlas mondial', 'World atlas')));
      ul.append(linkItem(prefix + (lang === 'en' ? '/guides/talent-builder/' : '/guides/simulateur-de-talents/'), t(lang, 'Simulateur de talents', 'Talent builder')));
      ul.append(linkItem(prefix + (lang === 'en' ? '/guides/leveling-builder/' : '/guides/generateur-de-leveling/'), t(lang, 'Générateur de leveling', 'Leveling builder')));
    }
  });
  link('guides', 'Guides', prefix + '/guides/');
  link('forum', 'Forum', '/community/');

  const burger = header.querySelector('#wk-menu-toggle');
  const extra = nav.querySelector('.wk-drawer-extra');
  nav.innerHTML = '';
  nav.append(menu);
  if (extra) nav.append(extra);
  const toolsBox = header.querySelector('.wk-tools');
  if (burger && toolsBox) toolsBox.append(burger);
  const tops = [...menu.querySelectorAll('.wk-has-panel > .wk-top')];
  const setPanel = (button, open) => {
    button.setAttribute('aria-expanded', String(open));
    const p = document.getElementById(button.getAttribute('aria-controls'));
    if (p) p.hidden = !open;
    button.parentElement.classList.toggle('is-open', open);
  };
  const closeAll = (except) => tops.forEach((b) => { if (b !== except) setPanel(b, false); });
  tops.forEach((button) => button.addEventListener('click', () => {
    const open = button.getAttribute('aria-expanded') !== 'true';
    closeAll(button);
    setPanel(button, open);
  }));
  document.addEventListener('click', (ev) => { if (!nav.contains(ev.target)) closeAll(); });
  bindMenuKeyboard(nav, () => tops);
  header.classList.add('is-da');
  document.documentElement.classList.add('wk-da');
  return { menu, closeAll, tops };
}

function moveSearchToCenter(header, lang) {
  const bar = header.querySelector('.wk-bar');
  const opener = header.querySelector('[data-wk-search-open]');
  if (!bar || !opener) return;
  const wrap = document.createElement('div');
  wrap.className = 'wk-v13-search';
  const ph = t(lang, 'Rechercher dans l’encyclopédie…', 'Search the encyclopedia…');
  const existingPh = opener.querySelector('.v39-search-ph');
  if (existingPh) existingPh.textContent = ph;
  opener.setAttribute('title', ph);
  wrap.append(opener);
  /* Étape 19 (491e34) : laisser la recherche dans le groupe gauche ÉLITE
     (écusson + loupe), pas au centre du bandeau compact. */
  const left = header.querySelector('.wk-art-left');
  if (left) left.append(wrap);
  else {
    const brand = header.querySelector('.wk-brand');
    if (brand && brand.nextSibling) bar.insertBefore(wrap, brand.nextSibling);
    else bar.append(wrap);
  }
}

function ensureArmoryButton(header, lang) {
  const tools = header.querySelector('.wk-tools') || header.querySelector('.wk-bar');
  if (!tools || header.querySelector('.wk-v13-armory')) return;
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'wk-v13-armory';
  btn.disabled = true;
  btn.setAttribute('aria-disabled', 'true');
  btn.setAttribute('aria-describedby', 'wk-v13-armory-hint');
  btn.append(svg(ICONS.personnages));
  const lab = document.createElement('span');
  lab.className = 'wk-v13-armory-label';
  lab.textContent = t(lang, 'Armurerie (préparation)', 'Armory (preparing)');
  btn.append(lab);
  const hint = document.createElement('span');
  hint.id = 'wk-v13-armory-hint';
  hint.className = 'visually-hidden';
  hint.textContent = t(lang, 'Pré-intégration : drapeau désactivé, aucun personnage n’est chargé.', 'Pre-integration: flag off, no character is loaded.');
  tools.append(btn, hint);
}

function buildRail(header, lang, cats, closeNav) {
  let rail = document.querySelector('.wk-v13-rail');
  if (rail) rail.remove();
  rail = document.createElement('aside');
  rail.className = 'wk-v13-rail';
  rail.setAttribute('aria-label', t(lang, 'Navigation latérale', 'Side navigation'));
  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = 'wk-v13-rail-toggle';
  const setToggleLabel = (full) => {
    toggle.textContent = full ? '«' : '»';
    toggle.setAttribute('aria-expanded', String(full));
    toggle.setAttribute('aria-label', full ? t(lang, 'Réduire le menu latéral', 'Collapse the side menu') : t(lang, 'Déplier le menu latéral', 'Expand the side menu'));
  };
  const readPref = () => {
    try { return localStorage.getItem(RAIL_KEY) || 'icon'; } catch { return 'icon'; }
  };
  const applyPref = (v) => {
    const mobile = window.matchMedia('(max-width: 899px)').matches;
    const full = v === 'full' && !mobile;
    document.documentElement.dataset.wkRail = full ? 'full' : 'icon';
    setToggleLabel(full);
    if (mobile) document.documentElement.classList.toggle('wk-v13-rail-open', v === 'full' || document.documentElement.classList.contains('wk-v13-rail-open'));
  };
  applyPref(readPref());
  toggle.addEventListener('click', () => {
    const mobile = window.matchMedia('(max-width: 899px)').matches;
    if (mobile) {
      const open = !document.documentElement.classList.contains('wk-v13-rail-open');
      document.documentElement.classList.toggle('wk-v13-rail-open', open);
      toggle.setAttribute('aria-expanded', String(open));
      const scrim = document.querySelector('.wk-v13-scrim');
      if (scrim) scrim.hidden = !open;
      return;
    }
    const next = document.documentElement.dataset.wkRail === 'full' ? 'icon' : 'full';
    try { localStorage.setItem(RAIL_KEY, next); } catch { /* ignore */ }
    applyPref(next);
  });
  window.matchMedia('(max-width: 899px)').addEventListener?.('change', () => applyPref(readPref()));

  const nav = document.createElement('nav');
  nav.setAttribute('aria-label', t(lang, 'Catégories', 'Categories'));
  const flyout = document.createElement('div');
  flyout.className = 'wk-v13-flyout';
  flyout.id = 'wk-v13-flyout';
  flyout.hidden = true;
  flyout.setAttribute('role', 'region');
  const section = currentSection(location.pathname);
  const railBtns = [];
  cats.forEach((cat) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'wk-v13-rail-btn';
    b.dataset.wkCat = cat.id;
    b.setAttribute('aria-expanded', 'false');
    b.setAttribute('aria-controls', 'wk-v13-flyout');
    if (section === cat.id) { b.classList.add('is-active'); b.setAttribute('aria-current', 'true'); }
    b.append(svg(cat.icon));
    const lab = document.createElement('span');
    lab.className = 'wk-v13-rail-label';
    lab.textContent = cat.label;
    b.append(lab);
    b.addEventListener('click', () => {
      const open = b.getAttribute('aria-expanded') !== 'true';
      railBtns.forEach((x) => x.setAttribute('aria-expanded', 'false'));
      if (open) {
        const src = document.getElementById('wk-panel-' + cat.id);
        flyout.innerHTML = '';
        const h = document.createElement('h2');
        h.textContent = cat.label;
        flyout.append(h);
        if (src) {
          const clone = src.cloneNode(true);
          clone.querySelectorAll('[id]').forEach((n) => {
            const oldId = n.id;
            n.id = 'wk-fly-' + oldId;
            clone.querySelectorAll('[aria-controls="' + oldId + '"]').forEach((c) => c.setAttribute('aria-controls', n.id));
          });
          clone.removeAttribute('id');
          clone.hidden = false;
          clone.classList.add('wk-v13-fly-panel');
          clone.style.position = 'static';
          clone.style.display = 'block';
          flyout.append(clone);
        }
        flyout.hidden = false;
        b.setAttribute('aria-expanded', 'true');
        flyout.querySelectorAll('.wk-subbtn').forEach((sb) => {
          sb.addEventListener('click', (ev) => {
            ev.stopPropagation();
            const sub = flyout.querySelector('#' + CSS.escape(sb.getAttribute('aria-controls') || ''));
            const on = sb.getAttribute('aria-expanded') !== 'true';
            sb.setAttribute('aria-expanded', String(on));
            if (sub) sub.hidden = !on;
          });
        });
      } else {
        flyout.hidden = true;
      }
    });
    railBtns.push(b);
    nav.append(b);
  });
  document.addEventListener('click', (ev) => {
    if (!rail.contains(ev.target) && !flyout.contains(ev.target)) {
      flyout.hidden = true;
      railBtns.forEach((x) => x.setAttribute('aria-expanded', 'false'));
    }
  });
  bindMenuKeyboard(rail, () => railBtns);
  bindMenuKeyboard(flyout, () => railBtns);

  const foot = document.createElement('div');
  foot.className = 'wk-v13-rail-foot';
  const account = header.querySelector('a.wk-discord[href]');
  if (account) {
    const a = account.cloneNode(true);
    a.classList.add('wk-v13-account');
    foot.append(a);
  }
  const forum = document.createElement('a');
  forum.href = '/community/';
  forum.setAttribute('data-community-link', '');
  forum.append(svg(ICONS.forum), document.createTextNode(t(lang, 'Forum', 'Forum')));
  forum.setAttribute('aria-label', t(lang, 'Forum', 'Forum'));
  foot.append(forum);

  rail.append(toggle, nav, foot);
  document.body.prepend(rail);
  document.body.append(flyout);

  let scrim = document.querySelector('.wk-v13-scrim');
  if (!scrim) {
    scrim = document.createElement('div');
    scrim.className = 'wk-v13-scrim';
    scrim.hidden = true;
    scrim.addEventListener('click', () => {
      document.documentElement.classList.remove('wk-v13-rail-open');
      flyout.hidden = true;
      scrim.hidden = true;
    });
    document.body.append(scrim);
  }

  // Mobile burger also opens category nav; a compact rail toggle stays available
  const burger = header.querySelector('#wk-menu-toggle');
  if (burger) {
    burger.addEventListener('click', () => {
      // existing handler toggles #wk-nav.is-open
    });
  }
  return rail;
}


function compactMapFilters(map, lang) {
  if (!map) return;
  const filters = map.querySelector('fieldset.wk-map-filters, .wk-map-filters');
  if (!filters || filters.closest('details.wk-v13-map-legend')) return;
  const det = document.createElement('details');
  det.className = 'wk-v13-map-legend';
  const sum = document.createElement('summary');
  const legend = filters.querySelector('legend');
  const label = (legend && legend.textContent.trim()) || t(lang, 'Légende et filtres', 'Legend and filters');
  sum.textContent = label;
  if (legend) legend.hidden = true;
  filters.parentElement.insertBefore(det, filters);
  det.append(sum, filters);
}


let ZONES_META = null;
async function loadZonesMeta() {
  if (ZONES_META) return ZONES_META;
  try {
    ZONES_META = await fetch(new URL('data/zones-meta.json?v=' + VER, ROOT).href, { credentials: 'same-origin' }).then((r) => r.ok ? r.json() : null);
  } catch {
    ZONES_META = null;
  }
  return ZONES_META;
}

function zoneSlugFromPath() {
  const m = location.pathname.match(/\/zones\/([^/]+)/);
  if (!m) return null;
  const slug = m[1];
  if (/^(liste-des-zones|zones-forever|lieux-nommes-acces|named-places-access|zone-list|forever-zones)?$/.test(slug)) return null;
  return slug;
}

function applyZoneCrumbs(lang, meta, entry) {
  const crumbs = document.querySelector('.v2-crumbs');
  if (!crumbs || !entry) return;
  const ol = crumbs.querySelector('ol');
  if (!ol) return;
  const home = lang === 'en' ? '/en/' : '/fr/';
  const monde = (meta.monde && meta.monde[lang]) || (lang === 'en'
    ? { label: 'World', href: '/en/guides/world-atlas/' }
    : { label: 'Monde', href: '/fr/guides/atlas-mondial/' });
  const cont = entry.continent;
  const title = entry.name?.[lang] || document.querySelector('#page-title, h1')?.textContent?.trim() || '';
  const li = (inner) => { const el = document.createElement('li'); el.append(inner); return el; };
  const a = (href, text) => { const n = document.createElement('a'); n.href = href; n.textContent = text; return n; };
  const sp = (text, current) => { const n = document.createElement('span'); n.textContent = text; if (current) n.setAttribute('aria-current', 'page'); return n; };
  ol.replaceChildren();
  ol.append(li(a(home, t(lang, 'Accueil', 'Home'))));
  ol.append(li(a(monde.href, monde.label)));
  if (cont) {
    const label = cont[lang] || cont.fr;
    if (cont['href_' + lang]) ol.append(li(a(cont['href_' + lang], label)));
    else ol.append(li(sp(label)));
  }
  ol.append(li(sp(title, true)));
}

function row(label, valueNode, source, icon) {
  const li = document.createElement('li');
  if (icon) {
    const ic = svg(icon);
    ic.classList.add('wk-key-icon');
    li.append(ic);
  }
  const lab = document.createElement('span');
  lab.className = 'wk-key-label';
  lab.textContent = label;
  const val = document.createElement('span');
  val.className = 'wk-key-value';
  if (typeof valueNode === 'string') val.textContent = valueNode;
  else val.append(valueNode);
  if (source) {
    li.title = source;
    li.setAttribute('data-wk-source', source);
  }
  li.append(lab, val);
  return li;
}

function applyZoneFactCard(lang, entry) {
  let card = document.querySelector('.wk-v13-card');
  if (!card) {
    card = document.createElement('aside');
    card.className = 'wk-v13-card';
    const rail = document.querySelector('.v2-rail .v39-sticky, .v2-rail, #wk-rail');
    const band = document.querySelector('.wk-v13-fiche-band');
    const hero = document.querySelector('.wk-v13-fiche-hero, .wk-title-panel');
    if (rail) rail.insertBefore(card, rail.firstChild);
    else if (band) band.append(card);
    else if (hero && hero.parentElement) hero.parentElement.insertBefore(card, hero.nextSibling);
    else return;
  }
  const h = card.querySelector('h2') || document.createElement('h2');
  h.replaceChildren();
  const fname = (entry.faction && (entry.faction.id || '')).toLowerCase();
  if (fname === 'horde' || fname === 'alliance') {
    const mark = svg(ICONS[fname]);
    mark.classList.add('wk-v13-faction-mark');
    mark.setAttribute('aria-hidden', 'true');
    h.append(mark);
  }
  h.append(document.createTextNode(entry.name?.[lang] || document.querySelector('#page-title, h1')?.textContent?.trim() || ''));
  if (!h.parentElement) card.prepend(h);
  let list = card.querySelector('ul.wk-key-rows');
  if (!list) {
    list = document.createElement('ul');
    list.className = 'wk-key-rows';
    h.after(list);
  }
  const keepVisual = card.querySelector('.wk-v13-card-visual');
  list.replaceChildren();
  if (entry.continent) list.append(row(t(lang, 'Continent', 'Continent'), entry.continent[lang] || entry.continent.fr, entry.continent.source, ICONS.continent));
  if (entry.faction) list.append(row(t(lang, 'Faction principale', 'Main faction'), entry.faction[lang] || entry.faction.fr, entry.faction.source, ICONS.faction));
  if (typeof entry.level_min === 'number' && typeof entry.level_max === 'number') {
    list.append(row(t(lang, 'Niveau conseillé', 'Recommended level'), entry.level_min + ' – ' + entry.level_max, entry.level_source || entry.level_method, ICONS.niveau));
  }
  const capOrHub = entry.capital || entry.hub;
  if (capOrHub) {
    const cap = capOrHub;
    const href = cap['href_' + lang] || cap.href_fr || cap.href_en;
    let node;
    if (href) {
      node = document.createElement('a');
      node.href = href;
      node.textContent = cap[lang] || cap.fr;
    } else node = cap[lang] || cap.fr;
    const isHubOnly = !entry.capital && entry.hub;
    const label = isHubOnly ? t(lang, 'Localité principale', 'Main settlement') : t(lang, 'Capitale', 'Capital');
    list.append(row(label, node, cap.source, ICONS.capitale));
  }
  if (entry.type) list.append(row(t(lang, 'Type', 'Type'), entry.type[lang] || entry.type.fr, entry.type.source, ICONS.type));
  if (!card.querySelector('.wk-v13-card-visual')) {
    const heroImg = document.querySelector('.wk-v13-fiche-hero img, .wk-pilot-pano img, .wk-pilot-hero img');
    if (heroImg && keepVisual === null) {
      const vis = document.createElement('div');
      vis.className = 'wk-v13-card-visual';
      const img = document.createElement('img');
      img.src = heroImg.currentSrc || heroImg.src;
      img.alt = heroImg.alt || '';
      img.width = 320;
      img.height = 110;
      vis.append(img);
      card.append(vis);
    }
  }
  if (list.children.length) document.body.classList.add('wk-v13-has-card');
}

function applyZonePlaces(lang, entry) {
  const places = entry.key_places;
  if (!places || !places.length) return;
  let box = document.querySelector('.wk-v13-lieux');
  const band = document.querySelector('.wk-v13-fiche-band');
  const hero = document.querySelector('.wk-v13-fiche-hero, .wk-title-panel');
  if (!box) {
    box = document.createElement('section');
    box.className = 'wk-v13-lieux';
    if (band) band.append(box);
    else if (hero && hero.parentElement) hero.parentElement.insertBefore(box, hero.nextSibling);
    else return;
  }
  box.replaceChildren();
  const h = document.createElement('h2');
  h.textContent = t(lang, 'Lieux principaux', 'Main locations');
  box.append(h);
  const rank = (p) => {
    const k = { ville: 0, hub: 1, village: 2, donjon: 3, 'sous-zone': 4 };
    const keyTown = p.key_town ? 0 : 1;
    return [p.priority || 9, keyTown, k[p.kind] ?? 5, (p.fr || p.en || '')];
  };
  const sorted = [...places].sort((a, b) => {
    const ra = rank(a), rb = rank(b);
    for (let i = 0; i < ra.length; i += 1) {
      if (ra[i] < rb[i]) return -1;
      if (ra[i] > rb[i]) return 1;
    }
    return 0;
  });
  const primary = sorted.slice(0, 6);
  const secondary = sorted.slice(6);
  const ul = document.createElement('ul');
  const appendPlace = (p, into) => {
    const li = document.createElement('li');
    const href = p['href_' + lang] || p.href_fr || p.href_en;
    const name = p[lang] || p.fr || p.en;
    if (href) {
      const a = document.createElement('a');
      a.href = href;
      const strong = document.createElement('strong');
      strong.textContent = name;
      a.append(strong);
      li.append(a);
    } else {
      const strong = document.createElement('strong');
      strong.textContent = name;
      li.append(strong);
    }
    if (p.summary) {
      const sm = document.createElement('p');
      sm.className = 'wk-v13-place-sum';
      sm.textContent = p.summary[lang] || p.summary.fr || p.summary;
      li.append(sm);
    } else if (p.kind && p.kind !== 'sous-zone') {
      const sm = document.createElement('p');
      sm.className = 'wk-v13-place-kind';
      const kinds = { ville: t(lang, 'Ville', 'City'), village: t(lang, 'Village', 'Village'), donjon: t(lang, 'Donjon', 'Dungeon'), hub: t(lang, 'Relais de vol', 'Flight hub') };
      sm.textContent = kinds[p.kind] || '';
      if (sm.textContent) li.append(sm);
    }
    if (p.source) li.title = p.source;
    into.append(li);
  };
  primary.forEach((p) => appendPlace(p, ul));
  if (ul.children.length) box.append(ul);
  if (secondary.length) {
    const det = document.createElement('details');
    det.className = 'wk-v13-lieux-more';
    const sum = document.createElement('summary');
    sum.textContent = t(lang, 'Voir tous les lieux', 'See all locations');
    const ul2 = document.createElement('ul');
    secondary.forEach((p) => appendPlace(p, ul2));
    det.append(sum, ul2);
    box.append(det);
  }
}



function panoOf(hero) {
  return hero?.querySelector('.wk-pilot-pano, .v39-figure.wk-pilot-pano, .v39-figure')
    || document.querySelector('.wk-v13-aside-pano .wk-pilot-pano, .wk-v13-aside-pano .v39-figure');
}

/** Maquette : titre + texte à gauche, panorama au-dessus de l’encart à droite (≥1100 px). */
function arrangeZoneSommaire() {
  const hero = document.querySelector('.wk-v13-fiche-hero');
  if (!hero) return;
  const pano = panoOf(hero);
  const card = document.querySelector('.wk-v13-card');
  const aside = card?.parentElement || document.querySelector('.v2-rail .v39-sticky, .v2-rail, .v39-layout > aside');
  if (!pano) return;
  const wide = window.matchMedia('(min-width: 1100px)').matches;
  let host = document.querySelector('.wk-v13-aside-pano');
  if (wide && aside && card) {
    if (!host) {
      host = document.createElement('div');
      host.className = 'wk-v13-aside-pano';
    }
    if (host.parentElement !== aside) aside.insertBefore(host, card);
    if (pano.parentElement !== host) host.append(pano);
    const heroImg = pano.querySelector('img');
    const src = heroImg && (heroImg.currentSrc || heroImg.getAttribute('src'));
    if (src) {
      host.style.backgroundImage = 'url("' + src.replace(/"/g, '') + '")';
      host.style.backgroundSize = 'cover';
      host.style.backgroundPosition = 'center';
    }
    hero.classList.add('is-copy-only');
    hero.style.backgroundImage = '';
    document.body.classList.add('wk-v13-sommaire-split');
  } else {
    const copy = hero.querySelector('.wk-v13-hero-copy');
    if (copy && pano.parentElement !== hero) hero.insertBefore(pano, copy);
    else if (pano.parentElement !== hero) hero.append(pano);
    if (host) host.remove();
    hero.classList.remove('is-copy-only');
    document.body.classList.remove('wk-v13-sommaire-split');
    const heroImg = pano.querySelector('img');
    const src = heroImg && (heroImg.currentSrc || heroImg.getAttribute('src'));
    if (src) {
      hero.style.backgroundImage = 'url("' + src + '")';
      hero.style.backgroundSize = 'cover';
      hero.style.backgroundPosition = 'center';
    }
  }
}


function enhanceLazyImages() {
  document.querySelectorAll('main img:not([loading])').forEach((img) => {
    if (img.getAttribute('fetchpriority') === 'high') return;
    if (img.closest('.wk-v13-fiche-hero, .wk-v13-aside-pano, .wk-v13-card, .wk-header')) return;
    img.loading = 'lazy';
    if (!img.hasAttribute('decoding')) img.setAttribute('decoding', 'async');
  });
}

function enhanceSheets() {
  document.querySelectorAll('.v2-infocard, .v39-infobox').forEach((el) => {
    if (el.classList.contains('wk-v13-card')) return;
    el.classList.add('wk-v13-sheet');
  });
}

function fitZoneMap() {
  document.querySelectorAll('.wk-v13-fiche-band .wk-map-frame, .wk-v13-fiche-band .wk-map .leaflet-container').forEach((frame) => {
    const scene = frame.querySelector('.wk-map-scene, .wk-map-tiles, .leaflet-pane, .leaflet-container');
    if (scene && frame.classList.contains('leaflet-container') === false) {
      scene.style.inset = '0';
      scene.style.width = '100%';
      scene.style.height = '100%';
    }
    if (window.L && frame._leaflet_id && frame.invalidateSize) {
      try { frame.invalidateSize(); } catch { /* ignore */ }
    }
    const map = frame._leafletMap || frame.leafletMap;
    if (map && typeof map.invalidateSize === 'function') {
      try { map.invalidateSize(); } catch { /* ignore */ }
    }
  });
  document.querySelectorAll('.wk-v13-fiche-band .wk-map').forEach((box) => {
    const inst = box._leaflet || box.leaflet;
    if (inst && typeof inst.invalidateSize === 'function') {
      try { inst.invalidateSize(); } catch { /* ignore */ }
    }
  });
}

async function applyZoneMeta(lang) {
  const slug = zoneSlugFromPath();
  if (!slug) return;
  const meta = await loadZonesMeta();
  if (!meta || !meta.zones) return;
  const id = (meta.slugs && meta.slugs[slug]) || slug;
  const entry = meta.zones[id];
  if (!entry) return;
  applyZoneCrumbs(lang, meta, entry);
  applyZoneFactCard(lang, entry);
  applyZonePlaces(lang, entry);
  arrangeZoneSommaire();
}

function adaptZonePresentation(lang) {
  const layout = document.querySelector('.v39-layout, main');
  if (!layout) return;
  const pano = document.querySelector('.wk-pilot-pano, .v39-figure.wk-pilot-pano');
  const title = document.querySelector('#page-title, h1.v39-h1, h1');
  const map = document.querySelector('.wk-panel-map, #carte-interactive');
  const crumbs = document.querySelector('.v2-crumbs');
  const panel = document.querySelector('.wk-title-panel');
  if (pano && title && !document.querySelector('.wk-v13-fiche-hero')) {
    const hero = document.createElement('div');
    hero.className = 'wk-v13-fiche-hero';
    const copy = document.createElement('div');
    copy.className = 'wk-v13-hero-copy';
    const head = document.querySelector('.v39-pagehead');
    const intro = document.querySelector('#presentation .wk-pilot-lead p, #presentation p');
    const host = panel || pano.parentElement;
    if (host && pano.parentElement === host) {
      host.insertBefore(hero, pano);
    } else {
      pano.parentElement?.insertBefore(hero, pano);
    }
    hero.append(pano);
    const heroImg = pano.querySelector('img');
    if (heroImg) {
      const src = heroImg.currentSrc || heroImg.getAttribute('src');
      if (src) hero.style.backgroundImage = 'url("' + src + '")';
      hero.style.backgroundSize = 'cover';
      hero.style.backgroundPosition = 'center';
    }
    if (head) {
      copy.append(head);
    } else {
      copy.append(title);
    }
    if (intro && intro.textContent.trim().length < 400) {
      const pEl = document.createElement('p');
      pEl.className = 'wk-v13-hero-lead';
      pEl.textContent = intro.textContent.trim();
      copy.append(pEl);
    }
    hero.append(copy);
    if (panel) panel.classList.add('is-v13-hero');
  }
  // Breadcrumb: insert continent label from existing chip when we have no dedicated page
  if (crumbs) {
    const chip = [...document.querySelectorAll('.wk-ds-chip')].map((c) => c.textContent.trim());
    const continent = chip.find((c) => /Kalimdor|Eastern Kingdoms|Royaumes de l’Est|Royaumes de l'Est/i.test(c));
    if (continent && !crumbs.textContent.includes(continent)) {
      const ol = crumbs.querySelector('ol');
      const current = ol?.querySelector('[aria-current="page"]')?.parentElement;
      if (ol && current) {
        const li = document.createElement('li');
        const sp = document.createElement('span');
        sp.textContent = continent;
        li.append(sp);
        ol.insertBefore(li, current);
      }
    }
  }
  if (map && !map.closest('.wk-v13-fiche-band')) {
    const band = document.createElement('div');
    band.className = 'wk-v13-fiche-band';
    const panel = document.querySelector('.wk-title-panel') || document.querySelector('.wk-v13-fiche-hero');
    if (panel && panel.parentElement) panel.parentElement.insertBefore(band, panel.nextSibling);
    else map.parentElement?.insertBefore(band, map);
    band.append(map);
    compactMapFilters(map, lang);

    const assoc = document.querySelector('#liens-associes, [id="liens-associes"]');
    const lieuxLinks = [
      ...(assoc ? assoc.querySelectorAll('a[href*="/zones/"]') : []),
      ...document.querySelectorAll('.v2-rail a[href*="/zones/"], #wk-rail a[href*="/zones/"], [id="related"] a[href*="/zones/"]'),
    ];
    if (lieuxLinks.length) {
      const box = document.createElement('section');
      box.className = 'wk-v13-lieux';
      const h = document.createElement('h2');
      h.textContent = t(lang, 'Lieux principaux', 'Main locations');
      const ul = document.createElement('ul');
      const seen = new Set();
      lieuxLinks.forEach((a) => {
        const href = a.getAttribute('href');
        if (!href || seen.has(href)) return;
        try {
          const path = new URL(href, location.href).pathname.replace(/\/index\.html$/, '/');
          if (/\/zones\/?$/.test(path) || /\/liste-des-zones\//.test(path) || /\/zones-forever\//.test(path)) return;
        } catch { /* keep */ }
        seen.add(href);
        const li = document.createElement('li');
        const copy = document.createElement('a');
        copy.href = href;
        const strong = document.createElement('strong');
        strong.textContent = a.textContent.trim();
        copy.append(strong);
        li.append(copy);
        ul.append(li);
      });
      box.append(h, ul);
      if (ul.children.length) band.append(box);
    }

    const keys = document.querySelector('#donnees-complement, #donnees-cles');
    if (keys) {
      const card = document.createElement('aside');
      card.className = 'wk-v13-card';
      const h = document.createElement('h2');
      h.textContent = (document.querySelector('#page-title, h1')?.textContent || '').trim();
      card.append(h);
      const list = document.createElement('ul');
      list.className = 'wk-key-rows';
      const wanted = /^(Continent|Type|Localisation|Continent|Type|Location)$/i;
      document.querySelectorAll('#donnees-complement .wk-key-rows li, #donnees-cles .wk-key-rows li').forEach((li) => {
        const label = li.querySelector('.wk-key-label')?.textContent.trim() || '';
        if (wanted.test(label) || /Continent|Type|Localisation|Location/i.test(label)) {
          list.append(li.cloneNode(true));
        }
      });
      if (list.children.length) card.append(list);
      const heroImg = document.querySelector('.wk-v13-fiche-hero img');
      if (heroImg) {
        const vis = document.createElement('div');
        vis.className = 'wk-v13-card-visual';
        const img = document.createElement('img');
        img.src = heroImg.currentSrc || heroImg.src;
        img.alt = heroImg.alt || '';
        img.width = 320;
        img.height = 110;
        vis.append(img);
        card.append(vis);
      }
      if (list.children.length) {
        const rail = document.querySelector('.v2-rail .v39-sticky, .v2-rail, #wk-rail');
        if (rail) rail.insertBefore(card, rail.firstChild);
        else band.append(card);
        document.body.classList.add('wk-v13-has-card');
      }
    }
  }
}

function markMobile() {
  document.documentElement.classList.toggle('wk-v13-mobile', window.matchMedia('(max-width: 899px)').matches);
}

function syncChromeHeight() {
  const header = document.querySelector('header.wk-header, [data-wk-header]');
  const h = header ? Math.round(header.getBoundingClientRect().height) : 104;
  document.documentElement.style.setProperty('--wk-v13-chrome', h + 'px');
}


function relocateDensity(lang) {
  const switches = [...document.querySelectorAll('[data-wk-density-switch]')];
  if (!switches.length) return;
  let slot = document.querySelector('.wk-v13-density-slot');
  if (!slot) {
    slot = document.createElement('div');
    slot.className = 'wk-v13-density-slot';
    const details = document.createElement('details');
    details.className = 'wk-v13-density';
    const sum = document.createElement('summary');
    sum.textContent = t(lang, 'Affichage', 'Display');
    details.append(sum);
    slot.append(details);
    const footer = document.querySelector('.v2-footer, footer');
    if (footer) {
      const inner = footer.querySelector('.v2-footer-inner') || footer;
      inner.append(slot);
    } else {
      document.body.append(slot);
    }
  }
  const details = slot.querySelector('details');
  switches.forEach((fs) => { if (!details.contains(fs)) details.append(fs); });
}


function enhanceTables() {
  const root = document.querySelector('main, #main-content, .v39-main, article') || document.body;
  const tables = [...root.querySelectorAll('table')].filter((t) => !t.closest('header, footer, nav, #wk-nav, .wk-v13-flyout'));
  tables.forEach((table) => {
    if (table.dataset.wkV13Table === '1') {
      refreshTableMode(table);
      return;
    }
    table.dataset.wkV13Table = '1';
    let wrap = table.closest('.wk-table-wrap, .wk-ds-table-wrap, .wk-loot, .wk-v13-table-wrap');
    if (!wrap) {
      wrap = document.createElement('div');
      wrap.className = 'wk-table-wrap wk-v13-table-wrap';
      table.parentNode.insertBefore(wrap, table);
      wrap.append(table);
    }
    wrap.classList.add('wk-v13-table-wrap');
    const heads = [...table.querySelectorAll('thead th')].map((th) => (th.innerText || '').replace(/\s+/g, ' ').trim());
    [...table.querySelectorAll('tbody tr, tfoot tr')].forEach((tr) => {
      const cells = [...tr.children];
      cells.forEach((cell, i) => {
        if (!cell.getAttribute('data-wk-label') && heads[i]) cell.setAttribute('data-wk-label', heads[i]);
      });
    });
    if (!wrap.querySelector('.wk-v13-table-hint')) {
      const hint = document.createElement('p');
      hint.className = 'wk-v13-table-hint';
      hint.hidden = true;
      const lang = document.documentElement.lang || (document.querySelector('[data-wk-header]') && langOf(document.querySelector('[data-wk-header]'))) || 'fr';
      const isEn = String(lang).toLowerCase().startsWith('en');
      hint.textContent = isEn ? 'Swipe sideways to see the whole table.' : 'Faites glisser latéralement pour voir tout le tableau.';
      wrap.append(hint);
    }
    refreshTableMode(table);
  });
  enhanceScrollRow(document.querySelectorAll('.v39-tabs, nav.v39-tabs, .wk-tabs'));
}

function refreshTableMode(table) {
  const wrap = table.closest('.wk-v13-table-wrap, .wk-table-wrap, .wk-ds-table-wrap, .wk-loot');
  if (!wrap) return;
  const cols = table.querySelectorAll('thead th').length || table.querySelector('tr')?.children.length || 0;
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

function enhanceScrollRow(nodes) {
  nodes.forEach((el) => {
    if (!el) return;
    el.classList.add('wk-v13-scroll-row');
    const overflow = el.scrollWidth > el.clientWidth + 2;
    el.classList.toggle('wk-v13-is-scroll', overflow);
    if (overflow && !el.querySelector(':scope > .wk-v13-table-hint')) {
      const hint = document.createElement('p');
      hint.className = 'wk-v13-table-hint';
      const lang = document.documentElement.lang || 'fr';
      hint.textContent = String(lang).toLowerCase().startsWith('en')
        ? 'Swipe sideways to see every tab.'
        : 'Faites glisser latéralement pour voir tous les onglets.';
      el.append(hint);
    } else if (!overflow) {
      const h = el.querySelector(':scope > .wk-v13-table-hint');
      if (h) h.remove();
    }
  });
}

function enhanceResponsive() {
  enhanceTables();
}

async function enhance() {
  injectCss();
  const header = document.querySelector('[data-wk-header]');
  if (!header) return;
  if (header.dataset.wkV13 === '1') return;
  header.dataset.wkV13 = '1';
  document.documentElement.classList.add('wk-v13');
  document.body.classList.add('wk-v13');
  enhanceResponsive();
  markMobile();
  syncChromeHeight();
  window.matchMedia('(max-width: 899px)').addEventListener?.('change', () => { markMobile(); syncChromeHeight(); });
  window.addEventListener('resize', syncChromeHeight);

  const lang = langOf(header);
  const nav = header.querySelector('#wk-nav');
  if (!nav) return;
  moveSearchToCenter(header, lang);
  /* Étape 19 (491e34) : ne plus extraire les outils ni aplatir .wk-art-side
     (cela cassait le panorama et décentrait le wordmark). */
  /* Étape 22 : pas de bouton « Armurerie (préparation) » désactivé ni de rail : la maquette n’en a pas. */
  const layout = document.querySelector('.v39-layout');
  if (layout) layout.classList.add('wk-v13-layout');
  buildDaTabs(header, nav, lang);
  relocateDensity(lang);
  adaptZonePresentation(lang);
  await applyZoneMeta(lang);
  arrangeZoneSommaire();
  enhanceSheets();
  enhanceLazyImages();
  enhanceResponsive();
  setTimeout(() => relocateDensity(lang), 0);
  window.addEventListener('resize', () => { enhanceResponsive(); arrangeZoneSommaire(); fitZoneMap(); });
  window.addEventListener('pageshow', () => { enhanceResponsive(); fitZoneMap(); });
}

injectCss();
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', enhance);
else enhance();
