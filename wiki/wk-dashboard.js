/* Elite-04 widget registry. Preferences stay in localStorage (this device only). */
(function () {
  "use strict";
  var KEY = "wk-dashboard-widgets";
  var DEFAULT_ORDER = [
    "categories", "community", "news", "tools", "updates", "account", "guides", "customize", "quicklinks"
  ];

  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      if (!raw) return { hidden: [], order: DEFAULT_ORDER.slice() };
      var data = JSON.parse(raw);
      var order = Array.isArray(data.order) ? data.order.slice() : DEFAULT_ORDER.slice();
      DEFAULT_ORDER.forEach(function (id) {
        if (order.indexOf(id) === -1) order.push(id);
      });
      return { hidden: Array.isArray(data.hidden) ? data.hidden : [], order: order };
    } catch (e) {
      return { hidden: [], order: DEFAULT_ORDER.slice() };
    }
  }

  function save(state) {
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
  }

  function widgets() {
    return Array.prototype.slice.call(document.querySelectorAll("[data-wk-widget]"));
  }

  function apply(state) {
    var map = {};
    widgets().forEach(function (el) { map[el.getAttribute("data-wk-widget")] = el; });
    state.order.forEach(function (id) {
      var el = map[id];
      if (!el) return;
      var parent = el.parentElement;
      if (parent) parent.appendChild(el);
    });
    widgets().forEach(function (el) {
      var id = el.getAttribute("data-wk-widget");
      var hide = state.hidden.indexOf(id) !== -1 && id !== "customize";
      el.classList.toggle("wk-ds-widget-hidden", hide);
    });
  }

  function renderRegistry(state) {
    var host = document.querySelector("[data-wk-widget-registry]");
    if (!host) return;
    host.className = "wk-dash-registry";
    host.innerHTML = "";
    var labels = {
      categories: { fr: "Explorer l'encyclopedie", en: "Explore the encyclopedia" },
      community: { fr: "Communaute", en: "Community" },
      news: { fr: "Actualites", en: "News" },
      tools: { fr: "Outils du joueur", en: "Player tools" },
      updates: { fr: "Mises a jour encyclopedie", en: "Encyclopedia updates" },
      account: { fr: "Mon espace", en: "My space" },
      guides: { fr: "Guides", en: "Guides" },
      quicklinks: { fr: "Acces rapides", en: "Quick links" }
    };
    var lang = (document.documentElement.lang || "fr").slice(0, 2) === "en" ? "en" : "fr";
    state.order.forEach(function (id, index) {
      if (id === "customize") return;
      var el = document.querySelector('[data-wk-widget="' + id + '"]');
      if (!el) return;
      var row = document.createElement("div");
      row.style.display = "flex";
      row.style.alignItems = "center";
      row.style.gap = "0.4rem";
      var lab = document.createElement("label");
      var cb = document.createElement("input");
      cb.type = "checkbox";
      cb.checked = state.hidden.indexOf(id) === -1;
      cb.setAttribute("data-wk-widget-toggle", id);
      var span = document.createElement("span");
      span.textContent = (labels[id] && labels[id][lang]) || id;
      lab.appendChild(cb);
      lab.appendChild(span);
      var moves = document.createElement("div");
      moves.className = "wk-dash-move";
      var up = document.createElement("button");
      up.type = "button";
      up.textContent = "\u2191";
      up.setAttribute("data-wk-widget-move", id);
      up.setAttribute("data-dir", "-1");
      up.setAttribute("aria-label", lang === "en" ? "Move up" : "Monter");
      var down = document.createElement("button");
      down.type = "button";
      down.textContent = "\u2193";
      down.setAttribute("data-wk-widget-move", id);
      down.setAttribute("data-dir", "1");
      down.setAttribute("aria-label", lang === "en" ? "Move down" : "Descendre");
      if (index === 0) up.disabled = true;
      if (index === state.order.filter(function (x) { return x !== "customize"; }).length - 1) down.disabled = true;
      moves.appendChild(up);
      moves.appendChild(down);
      row.appendChild(lab);
      row.appendChild(moves);
      host.appendChild(row);
    });
  }

  function init() {
    var dash = document.querySelector("[data-wk-dashboard]");
    if (!dash) return;
    var state = load();
    apply(state);
    renderRegistry(state);
    document.addEventListener("change", function (ev) {
      var t = ev.target;
      if (!t || !t.getAttribute) return;
      var id = t.getAttribute("data-wk-widget-toggle");
      if (!id) return;
      var i = state.hidden.indexOf(id);
      if (t.checked && i !== -1) state.hidden.splice(i, 1);
      if (!t.checked && i === -1) state.hidden.push(id);
      save(state);
      apply(state);
    });
    document.addEventListener("click", function (ev) {
      var btn = ev.target.closest && ev.target.closest("[data-wk-widget-move]");
      if (!btn) return;
      var id = btn.getAttribute("data-wk-widget-move");
      var dir = parseInt(btn.getAttribute("data-dir"), 10);
      var order = state.order.filter(function (x) { return x !== "customize"; });
      var i = order.indexOf(id);
      var j = i + dir;
      if (i < 0 || j < 0 || j >= order.length) return;
      var tmp = order[i];
      order[i] = order[j];
      order[j] = tmp;
      if (state.order.indexOf("customize") !== -1) order.push("customize");
      state.order = order;
      save(state);
      apply(state);
      renderRegistry(state);
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();

  /* Mobile ergonomics (accueil): collapsible sections + back-to-top.
     Inactive at desktop widths so the étape 04 layout stays unchanged. */
  function mobileMq() {
    return window.matchMedia("(max-width: 800px)");
  }

  var FOLD_OPEN = { categories: true, news: true, tools: true, quicklinks: true, account: true, "outils-rapides": true, statistiques: true };  /* étape 22 */
  var foldBound = false;

  function wrapFold(sec) {
    if (sec.querySelector("[data-wk-fold-panel]")) return;
    var title = sec.querySelector(".wk-ds-box-title, h2, summary");
    if (!title || title.tagName === "SUMMARY") return;
    var panel = document.createElement("div");
    panel.setAttribute("data-wk-fold-panel", "");
    var node = title.nextSibling;
    while (node) {
      var next = node.nextSibling;
      panel.appendChild(node);
      node = next;
    }
    sec.appendChild(panel);
    var id = sec.getAttribute("data-wk-widget") || "";
    var panelId = "wk-fold-" + id;
    panel.id = panelId;
    title.classList.add("wk-dash-fold-btn");
    title.setAttribute("role", "button");
    title.setAttribute("tabindex", "0");
    title.setAttribute("aria-controls", panelId);
    var open = FOLD_OPEN[id] !== false && FOLD_OPEN[id] !== undefined ? !!FOLD_OPEN[id] : false;
    if (id === "customize") return;
    setFold(title, panel, open);
  }

  function unwrapFold(sec) {
    var panel = sec.querySelector("[data-wk-fold-panel]");
    var title = sec.querySelector(".wk-dash-fold-btn, .wk-ds-box-title, h2");
    if (title) {
      title.classList.remove("wk-dash-fold-btn");
      title.removeAttribute("role");
      title.removeAttribute("tabindex");
      title.removeAttribute("aria-expanded");
      title.removeAttribute("aria-controls");
    }
    if (!panel) return;
    while (panel.firstChild) sec.insertBefore(panel.firstChild, panel);
    panel.remove();
  }

  function setFold(title, panel, open) {
    title.setAttribute("aria-expanded", open ? "true" : "false");
    panel.hidden = !open;
  }

  function onFoldActivate(ev) {
    if (!mobileMq().matches) return;
    var title = ev.target.closest && ev.target.closest(".wk-dash-fold-btn");
    if (!title || ev.target.closest("a")) return;
    if (ev.type === "keydown" && ev.key !== "Enter" && ev.key !== " ") return;
    ev.preventDefault();
    var sec = title.closest("[data-wk-widget]");
    var panel = sec && sec.querySelector("[data-wk-fold-panel]");
    if (!panel) return;
    setFold(title, panel, title.getAttribute("aria-expanded") !== "true");
  }

  function applyFolds() {
    var mobile = mobileMq().matches;
    document.querySelectorAll(".wk-home-dash [data-wk-widget]").forEach(function (sec) {
      var id = sec.getAttribute("data-wk-widget");
      if (id === "customize") return;
      if (mobile) wrapFold(sec);
      else unwrapFold(sec);
    });
    var density = document.querySelector(".wk-home-dash .wk-ds-density");
    if (density) {
      if (mobile && !density.querySelector("[data-wk-fold-panel]")) {
        /* leave density at the end (CSS order); collapse its labels behind the legend */
        var legend = density.querySelector("legend");
        if (legend && !density.hasAttribute("data-wk-density-fold")) {
          density.setAttribute("data-wk-density-fold", "1");
          var labels = document.createElement("div");
          labels.setAttribute("data-wk-fold-panel", "");
          Array.prototype.slice.call(density.querySelectorAll("label")).forEach(function (lab) {
            labels.appendChild(lab);
          });
          density.appendChild(labels);
          legend.classList.add("wk-dash-fold-btn");
          legend.setAttribute("role", "button");
          legend.setAttribute("tabindex", "0");
          setFold(legend, labels, false);
        }
      }
      if (!mobile && density.hasAttribute("data-wk-density-fold")) {
        var panel = density.querySelector("[data-wk-fold-panel]");
        var legend = density.querySelector("legend");
        if (legend) {
          legend.classList.remove("wk-dash-fold-btn");
          legend.removeAttribute("role");
          legend.removeAttribute("tabindex");
          legend.removeAttribute("aria-expanded");
        }
        if (panel) {
          while (panel.firstChild) density.appendChild(panel.firstChild);
          panel.remove();
        }
        density.removeAttribute("data-wk-density-fold");
      }
    }
  }

  function ensureTopLink() {
    if (document.getElementById("wk-dash-top")) return;
    var a = document.createElement("a");
    a.id = "wk-dash-top";
    a.className = "wk-dash-top";
    a.href = "#wk-home-search";
    a.hidden = true;
    var lang = (document.documentElement.lang || "fr").slice(0, 2) === "en";
    a.textContent = lang ? "Top of page" : "Haut de page";
    document.body.appendChild(a);
    function sync() {
      var show = mobileMq().matches && window.scrollY > 280;
      a.hidden = !show;
    }
    window.addEventListener("scroll", sync, { passive: true });
    mobileMq().addEventListener("change", sync);
    a.addEventListener("click", function (ev) {
      ev.preventDefault();
      var target = document.getElementById("wk-home-search") || document.getElementById("main-content");
      if (target) {
        target.focus({ preventScroll: true });
        target.scrollIntoView({ behavior: "smooth", block: "start" });
      } else {
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
    });
    sync();
  }

  function initMobile() {
    if (!document.querySelector("[data-wk-dashboard]")) return;
    applyFolds();
    ensureTopLink();
    if (!foldBound) {
      document.addEventListener("click", onFoldActivate);
      document.addEventListener("keydown", onFoldActivate);
      foldBound = true;
    }
    mobileMq().addEventListener("change", applyFolds);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initMobile);
  else initMobile();
})();
