"""WCAG 2.2 AA contrast audit: computed styles over a representative page sample."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _sync_playwright():
    try:
        from playwright.sync_api import sync_playwright
        return sync_playwright
    except ImportError:
        import sys
        sys.path.insert(0, "/workspace/venv-v10/lib/python3.13/site-packages")
        from playwright.sync_api import sync_playwright
        return sync_playwright

CHROME = "/home/box/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
WIKI = Path(__file__).resolve().parents[2] / "wiki"

PAGES = [
    "/fr/",
    "/en/",
    "/fr/actualites/",
    "/en/news/",
    "/fr/encyclopedie/",
    "/en/encyclopedia/",
    "/fr/creatures/",
    "/fr/objets/",
    "/fr/guides/",
    "/en/guides/",
    "/fr/wiki/",
    "/en/wiki/",
    "/fr/creatures/onyxia/",
    "/en/creatures/onyxia/",
    "/fr/objets/anneau-d-heritage-de-ladimore/",
    "/fr/zones/durotar/",
    "/en/zones/durotar/",
    "/fr/zones/foret-d-elwynn/",
    "/fr/creatures/taragaman-the-hungerer-11520/",
    "/en/creatures/taragaman-the-hungerer-11520/",
    "/fr/objets/cursed-felblade-14145/",
    "/en/items/cursed-felblade-14145/",
    "/fr/creatures/hogger-448/",
    "/fr/classes/",
    "/fr/races/",
    "/fr/quetes/",
    "/fr/metiers/",
]

VIEWPORTS = (
    ("desktop", {"width": 1440, "height": 1100}),
    ("mobile", {"width": 390, "height": 844}),
)

AUDIT_JS = r"""
() => {
  const parse = (c) => {
    if (!c || c === 'transparent') return null;
    const m = c.match(/rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?\)/);
    if (!m) return null;
    const a = m[4] === undefined ? 1 : Number(m[4]);
    if (a <= 0) return null;
    return [Number(m[1]), Number(m[2]), Number(m[3]), a];
  };
  const blend = (fg, bg) => {
    const a = fg[3];
    if (a >= 0.99) return [fg[0], fg[1], fg[2], 1];
    if (!bg) return fg;
    const ia = 1 - a;
    return [fg[0]*a + bg[0]*ia, fg[1]*a + bg[1]*ia, fg[2]*a + bg[2]*ia, 1];
  };
  const lum = (r,g,b) => {
    const f = (c) => {
      c = c/255;
      return c <= 0.04045 ? c/12.92 : Math.pow((c+0.055)/1.055, 2.4);
    };
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b);
  };
  const ratio = (a,b) => {
    const L1 = lum(a[0],a[1],a[2]), L2 = lum(b[0],b[1],b[2]);
    const hi = Math.max(L1,L2), lo = Math.min(L1,L2);
    return (hi+0.05)/(lo+0.05);
  };
  const hex = (c) => '#' + [c[0],c[1],c[2]].map(v => Math.round(Math.max(0,Math.min(255,v))).toString(16).padStart(2,'0')).join('');
  const gradientColors = (img) => {
    const out = [];
    if (!img || img === 'none') return out;
    const re = /#([0-9a-fA-F]{3,8})|rgba?\([^)]+\)/g;
    let m;
    while ((m = re.exec(img))) {
      let col;
      if (m[0][0] === '#') {
        let h = m[1];
        if (h.length === 3) h = h[0]+h[0]+h[1]+h[1]+h[2]+h[2];
        if (h.length >= 6) col = [parseInt(h.slice(0,2),16), parseInt(h.slice(2,4),16), parseInt(h.slice(4,6),16), 1];
      } else col = parse(m[0]);
      if (col && col[3] > 0) out.push(col);
    }
    return out;
  };
  const bgOf = (el) => {
    let bg = [13, 17, 23, 1]; // --wk-bg fallback
    const stack = [];
    let n = el;
    const nodes = [];
    while (n && n.nodeType === 1) {
      const st = getComputedStyle(n);
      stack.push(st);
      nodes.push(n);
      n = n.parentElement;
    }
    // composite from root down
    let acc = [13,17,23,1];
    for (let i = stack.length-1; i >= 0; i--) {
      const st = stack[i];
      const node = nodes[i];
      const c = parse(st.backgroundColor);
      const img = st.backgroundImage || 'none';
      // Split background layers. Skip decorative underlines / diamonds
      // (a layer whose computed size is <= 8px in one dimension). Keep
      // real card fills even if a stop is transparent (v41-card case).
      const splitLayers = (s) => {
        const out = []; let depth = 0, buf = '';
        for (const ch of String(s || '')) {
          if (ch === '(') depth++;
          if (ch === ')') depth--;
          if (ch === ',' && depth === 0) { out.push(buf.trim()); buf = ''; }
          else buf += ch;
        }
        if (buf.trim()) out.push(buf.trim());
        return out;
      };
      const rbox = node && node.getBoundingClientRect ? node.getBoundingClientRect() : {width:0,height:0};
      const toPx = (v, axis) => {
        if (!v || v === 'auto') return axis === 'w' ? rbox.width : rbox.height;
        const ref = axis === 'w' ? rbox.width : rbox.height;
        if (v.endsWith('%')) return (parseFloat(v) / 100) * ref;
        const simple = parseFloat(v);
        if (/^[\d.]+(px|em|rem)?$/.test(v.trim()) && Number.isFinite(simple)) return simple;
        // min()/max()/calc(): prefer an explicit px length (e.g. 1px, 220px)
        const px = [...v.matchAll(/([\d.]+)px/g)].map(m => Number(m[1]));
        if (px.length) return Math.min(...px);
        const pct = [...v.matchAll(/([\d.]+)%/g)].map(m => Number(m[1]) / 100 * ref);
        if (pct.length) return Math.min(...pct);
        return Number.isFinite(simple) ? simple : ref;
      };
      const imgs = splitLayers(img);
      const sizes = splitLayers(st.backgroundSize || 'auto');
      const fillCols = [];
      imgs.forEach((layer, i) => {
        if (!layer || layer === 'none') return;
        const raw = (sizes[i] || sizes[sizes.length - 1] || 'auto').trim();
        const parts = [];
        let d2 = 0, b2 = '';
        for (const ch of raw) {
          if (ch === '(') d2++;
          if (ch === ')') d2--;
          if (/\s/.test(ch) && d2 === 0) { if (b2.trim()) parts.push(b2.trim()); b2 = ''; }
          else b2 += ch;
        }
        if (b2.trim()) parts.push(b2.trim());
        let lw, lh;
        if (parts[0] === 'cover' || parts[0] === 'contain') { lw = rbox.width; lh = rbox.height; }
        else { lw = toPx(parts[0], 'w'); lh = toPx(parts[1] || parts[0], 'h'); }
        if (Math.min(lw || 0, lh || 0) <= 16) return; // underline / 9px diamond
        fillCols.push(...gradientColors(layer).filter(col => (col[3] ?? 1) > 0.05));
      });
      if (fillCols.length) {
        acc = blend([fillCols[0][0], fillCols[0][1], fillCols[0][2], fillCols[0][3] ?? 1], acc);
        if (fillCols.length > 1) acc = blend([fillCols[fillCols.length-1][0], fillCols[fillCols.length-1][1], fillCols[fillCols.length-1][2], fillCols[fillCols.length-1][3] ?? 1], acc);
      }
      if (c) acc = blend(c, acc);
    }
    return acc;
  };
  const visible = (el) => {
    const st = getComputedStyle(el);
    if (st.visibility === 'hidden' || st.display === 'none' || Number(st.opacity) < 0.05) return false;
    if (el.closest('[hidden], .visually-hidden, [aria-hidden="true"]')) {
      // allow if the hidden is only on a sibling ancestor we opened
      const hide = el.closest('[hidden], .visually-hidden');
      if (hide) return false;
    }
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) return false;
    return true;
  };
  const isLarge = (st) => {
    const px = parseFloat(st.fontSize) || 16;
    const w = st.fontWeight;
    const bold = (parseInt(w,10) || 400) >= 700 || w === 'bold';
    return px >= 24 || (px >= 18.66 && bold);
  };
  const fails = [];
  const seen = new Set();
  const add = (el, fg, bg, r, needed, why) => {
    const key = `${why}|${hex(fg)}|${hex(bg)}|${el.className}|${(el.innerText||'').slice(0,40)}`;
    if (seen.has(key)) return;
    seen.add(key);
    const txt = (el.innerText || el.getAttribute('aria-label') || el.getAttribute('placeholder') || '').replace(/\s+/g,' ').trim().slice(0,80);
    const sel = (el.id ? '#'+el.id+' ' : '') + (el.tagName.toLowerCase()) + (el.className && typeof el.className==='string' ? '.'+el.className.trim().split(/\s+/).slice(0,4).join('.') : '');
    fails.push({selector: sel.slice(0,180), text: txt, fg: hex(fg), bg: hex(bg), ratio: Math.round(r*100)/100, needed, why});
  };

  const nodes = document.body.querySelectorAll('body, body *');
  for (const el of nodes) {
    if (!visible(el)) continue;
    if (el.disabled || el.getAttribute('aria-disabled') === 'true') continue;
    const st = getComputedStyle(el);
    if ((parseFloat(st.fontSize) || 0) < 1) continue;
    // Étape 22 finalisation : ne juger un élément que sur ses propres nœuds texte.
    // innerText inclut les descendants (ex. le libellé .visually-hidden du formulaire de
    // recherche du bandeau), ce qui attribuait au <form> la couleur héritée #eeeae2 alors
    // que les glyphes réels sont ceux de l'input et du bouton, jugés séparément.
    const ownText = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join('');
    const hasGlyph = ownText.length > 0
      || (el.matches('input,textarea') && (el.value || el.getAttribute('placeholder')));
    const text = !!hasGlyph;
    if (text) {
      const fg = parse(st.color);
      if (fg) {
        const solid = blend(fg, bgOf(el));
        const bg = bgOf(el);
        const r = ratio(solid, bg);
        const large = isLarge(st);
        const needed = large ? 3 : 4.5;
        if (r < needed - 0.02) add(el, solid, bg, r, needed, large ? 'large' : 'text');
      }
      const ph = st.color; // placeholder handled below
    }
    if (el.matches('input,textarea') && el.getAttribute('placeholder')) {
      // try placeholder color
      const pcol = parse(st.getPropertyValue('color')); // approx
    }
  }
  // placeholder specifically
  for (const el of document.querySelectorAll('input[placeholder], textarea[placeholder]')) {
    if (!visible(el)) continue;
    const st = getComputedStyle(el, '::placeholder');
    let fg = parse(st.color);
    if (!fg) {
      try { fg = parse(getComputedStyle(el).color); } catch(e) {}
    }
    if (!fg) continue;
    const bg = bgOf(el);
    const r = ratio(blend(fg,bg), bg);
    if (r < 4.48) add(el, blend(fg,bg), bg, r, 4.5, 'placeholder');
  }
  return fails;
}
"""

INTERACT_JS_OPEN = r"""
async (mode) => {
  const click = (sel) => { const el = document.querySelector(sel); if (el) { el.click(); return true; } return false; };
  if (mode === 'mobile') {
    click('.wk-menu-open, [data-wk-menu], .v39-nav-toggle, button.wk-nav-open, .wk-burger, #wk-menu-toggle');
    const burger = [...document.querySelectorAll('button, a')].find(e => /menu|ouvrir|open nav/i.test((e.getAttribute('aria-label')||'')+(e.innerText||'')) && e.offsetParent);
    if (burger) burger.click();
  }
  const encyBtn = document.querySelector('[aria-controls="wk-panel-ency"]');
  if (encyBtn) encyBtn.click();
  const toolsBtn = document.querySelector('[aria-controls="wk-panel-tools"], [aria-controls*="outil"], .wk-item.wk-has-panel:last-child .wk-top');
  const search = document.querySelector('[data-wk-search-open], .wk-search-open');
  if (search) search.click();
  const side = document.querySelector('.v39-side-toggle');
  if (side && mode === 'mobile') side.click();
  const sel = document.querySelector('.wk-loot select, select[data-filter], select');
  if (sel) { sel.style.fontSize = getComputedStyle(sel).fontSize; sel.focus(); sel.size = Math.min(sel.options.length, 4); }
  const rail = document.querySelector('.wk-rail-toggle, [aria-controls="wk-rail"]');
  if (rail && mode === 'mobile') rail.click();
  return true;
}
"""


def port() -> str:
    p = Path("/tmp/wk-e02-http.port")
    if p.exists() and p.read_text().strip():
        return p.read_text().strip()
    raise RuntimeError("http server port missing")


def interact(page, mode: str) -> None:
    page.evaluate(
        """(mode) => {
      const click = (el) => { if (el) { try { el.click(); } catch (e) {} } };
      if (mode === 'mobile') {
        const burger = document.querySelector('button.wk-menu-open, [data-wk-menu-open], .wk-nav-toggle, .v39-menu-toggle, button[aria-controls="wk-nav"]');
        click(burger);
        if (!burger) {
          const b = [...document.querySelectorAll('button')].find(e => {
            const t = ((e.getAttribute('aria-label')||'') + e.textContent).toLowerCase();
            return /menu|navigation/.test(t) && e.getClientRects().length;
          });
          click(b);
        }
        const side = document.querySelector('.v39-side-toggle');
        click(side);
        const rail = document.querySelector('.wk-rail-toggle, [aria-controls="wk-rail"]');
        click(rail);
      }
      const ency = document.querySelector('[aria-controls="wk-panel-ency"]');
      click(ency);
      const search = document.querySelector('[data-wk-search-open], .wk-search-open');
      click(search);
      const sel = document.querySelector('.wk-loot select, select[data-filter]');
      if (sel) {
        sel.focus();
        try { sel.size = Math.min(Math.max(sel.options.length, 2), 6); } catch (e) {}
      }
      const firstLink = document.querySelector('.v2-toc a, .wk-menu a, main a');
      if (firstLink) firstLink.focus();
    }""",
        mode,
    )
    page.wait_for_timeout(200)


def measure(page) -> list:
    return page.evaluate(AUDIT_JS)


def run(base: str | None = None, shot_failing: Path | None = None) -> dict:
    base = base or f"http://127.0.0.1:{port()}"
    results = []
    with _sync_playwright()() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for vp_name, vp in VIEWPORTS:
            for path in PAGES:
                context = browser.new_context(viewport=vp, device_scale_factor=1)
                page = context.new_page()
                url = base + path
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=30000)
                except Exception as e:
                    results.append({"page": path, "viewport": vp_name, "error": str(e), "fails": []})
                    context.close()
                    continue
                if "loot" in page.content() or "wk-loot" in page.content():
                    try:
                        loc = page.locator(".wk-loot")
                        if loc.count():
                            loc.first.scroll_into_view_if_needed(timeout=3000)
                            page.wait_for_timeout(400)
                    except Exception:
                        pass
                # closed state
                fails = measure(page)
                # open interactive states
                interact(page, vp_name)
                fails += measure(page)
                # hover a few controls
                for sel in (".wk-nav .wk-top", ".wk-ency-item a", ".v39-box-title", "thead th", ".wk-loot-name"):
                    try:
                        loc = page.locator(sel)
                        if loc.count():
                            loc.first.hover(timeout=1000)
                            fails += measure(page)
                    except Exception:
                        pass
                # unique by fg/bg/selector/text
                uniq = {}
                for f in fails:
                    k = (f.get("fg"), f.get("bg"), f.get("selector"), f.get("text"), f.get("why"))
                    uniq[k] = f
                fails = list(uniq.values())
                results.append({"page": path, "viewport": vp_name, "fails": fails})
                context.close()
        browser.close()
    all_fails = [f | {"page": r["page"], "viewport": r["viewport"]} for r in results for f in r.get("fails") or []]
    return {"results": results, "failures": all_fails, "count": len(all_fails)}


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/contrast-elite-02-before.json")
    data = run()
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"failures {data['count']} pages {len(data['results'])} report {out}")
    # summarize worst
    fails = sorted(data["failures"], key=lambda f: f["ratio"])
    shown = {}
    for f in fails[:30]:
        k = (f["fg"], f["bg"], f["text"][:40], f["why"])
        if k in shown:
            continue
        shown[k] = True
        print(f"  {f['ratio']:4.2f}:{f['needed']} {f['fg']} on {f['bg']} [{f['viewport']} {f['page']}] {f['why']} “{f['text'][:50]}” ({f['selector'][:80]})")
    # pages with most fails
    from collections import Counter
    c = Counter((r["page"], r["viewport"]) for r in data["results"] for _ in r.get("fails") or [])
    print("top pages:")
    for k, n in c.most_common(12):
        print(f"  {n:3d} {k}")


if __name__ == "__main__":
    main()
