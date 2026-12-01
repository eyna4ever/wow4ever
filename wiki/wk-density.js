/* V49.1 elite-refonte étape 02 — préférence d'affichage (ultra/compact/confort/TV).
   Ne s'applique qu'aux racines .wk-ds-shell. localStorage 'wk-density' uniquement.
   Aucun cookie, aucun appel réseau. Sans effet sur les pages sans .wk-ds-shell. */
(function () {
  var KEY = 'wk-density';
  var ALLOWED = { ultra: 1, compact: 1, confort: 1, tv: 1 };
  var DEFAULT = 'confort';

  function read() {
    try {
      var v = localStorage.getItem(KEY);
      if (v && ALLOWED[v]) return v;
    } catch (e) { /* stockage indisponible */ }
    return DEFAULT;
  }

  function write(v) {
    try { localStorage.setItem(KEY, v); } catch (e) { /* ignoré */ }
  }

  function apply(v) {
    if (!ALLOWED[v]) v = DEFAULT;
    var shells = document.querySelectorAll('.wk-ds-shell');
    for (var i = 0; i < shells.length; i++) shells[i].setAttribute('data-wk-density', v);
    var switches = document.querySelectorAll('[data-wk-density-switch]');
    for (var s = 0; s < switches.length; s++) {
      var inputs = switches[s].querySelectorAll('[data-wk-density-value]');
      for (var j = 0; j < inputs.length; j++) {
        var on = inputs[j].getAttribute('data-wk-density-value') === v;
        inputs[j].checked = on;
        var label = inputs[j].closest('label');
        if (label) label.classList.toggle('is-current', on);
      }
    }
    return v;
  }

  function onChange(ev) {
    var t = ev.target && ev.target.closest && ev.target.closest('[data-wk-density-value]');
    if (!t) return;
    var v = t.getAttribute('data-wk-density-value');
    if (!ALLOWED[v]) return;
    write(v);
    apply(v);
  }

  function init() {
    apply(read());
    document.addEventListener('change', onChange, false);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, false);
  else init();
})();
