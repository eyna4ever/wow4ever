/* V49.1 elite-09 : coquille design system (densité + .wk-ds-shell) sur toutes les pages (outils, fiches, index, communauté).
   localStorage 'wk-density' uniquement, déjà géré par wk-density.js. Aucun cookie, aucun réseau. */
(function () {
  var main = document.getElementById('main-content') || document.getElementById('main');
  if (!main) return;
  main.classList.add('wk-ds-shell', 'wk-has-density');
  if (!main.getAttribute('data-wk-density')) main.setAttribute('data-wk-density', 'confort');

  if (!document.querySelector('link[href*="wk-theme-global.css"]') && !document.querySelector('link[href*="wk-site.css"]')) {  /* étape 22 */
    var l = document.createElement('link');
    l.rel = 'stylesheet';
    l.href = new URL('wk-theme-global.css?v=491e19', document.currentScript && document.currentScript.src
      ? document.currentScript.src : location.href).href;
    document.head.appendChild(l);
  }
  if (document.querySelector('[data-wk-density-switch]')) return;

  var lang = (document.documentElement.lang || 'fr').toLowerCase();
  var en = lang === 'en';
  var fs = document.createElement('fieldset');
  fs.className = 'wk-ds-density';
  fs.setAttribute('data-wk-density-switch', '');
  var legend = document.createElement('legend');
  legend.textContent = en
    ? 'Display mode (saved on this device)'
    : 'Mode d’affichage (mémorisé sur cet appareil)';
  fs.appendChild(legend);
  var modes = en
    ? [['ultra', 'Ultra-compact'], ['compact', 'Compact'], ['confort', 'Comfort'], ['tv', 'TV']]
    : [['ultra', 'Ultra-compact'], ['compact', 'Compact'], ['confort', 'Confort'], ['tv', 'TV']];
  for (var i = 0; i < modes.length; i++) {
    var label = document.createElement('label');
    if (modes[i][0] === 'confort') label.className = 'is-current';
    var input = document.createElement('input');
    input.type = 'radio';
    input.name = 'wk-density';
    input.value = modes[i][0];
    input.setAttribute('data-wk-density-value', modes[i][0]);
    if (modes[i][0] === 'confort') input.checked = true;
    label.appendChild(input);
    label.appendChild(document.createTextNode(' ' + modes[i][1]));
    fs.appendChild(label);
  }
  main.insertBefore(fs, main.firstChild);

  if (!document.querySelector('script[src*="wk-density.js"]')) {
    var s = document.createElement('script');
    s.src = new URL('wk-density.js?v=491e10', document.currentScript && document.currentScript.src
      ? document.currentScript.src : location.href).href;
    document.body.appendChild(s);
  }
})();
