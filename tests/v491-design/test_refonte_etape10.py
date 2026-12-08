"""Étape 10 : pré-intégration Armurerie, drapeau désactivé, aucun endpoint inventé."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
CORE = (WIKI / "wk-armory-core.mjs").read_text(encoding="utf-8")
PAGE_JS = (WIKI / "wk-armory.mjs").read_text(encoding="utf-8")
CSS = (WIKI / "wk-armory.css").read_text(encoding="utf-8")
FLAG = json.loads((WIKI / "wk-armory-flag.json").read_text(encoding="utf-8"))
SITEMAP = (WIKI / "sitemap.xml").read_text(encoding="utf-8")
ROBOTS = (WIKI / "robots.txt").read_text(encoding="utf-8")
FR = WIKI / "fr/guides/armurerie/index.html"
EN = WIKI / "en/guides/armory/index.html"
HOME_FR = WIKI / "fr/index.html"
HOME_EN = WIKI / "en/index.html"
GUIDES_FR = (WIKI / "fr/guides/index.html").read_text(encoding="utf-8")
GUIDES_EN = (WIKI / "en/guides/index.html").read_text(encoding="utf-8")

FORBIDDEN_NET = re.compile(
    r"https?://[^\s\"']*(blizzard\.com|battle\.net|api\.blizzard|worldofwarcraft\.com/character)",
    re.I,
)
FAKE_SAMPLES = ("Thralltest", "Exempleperso", "JohnDoe", "FakeCharacter", "Nomduhéros")


class Elite10Armory(unittest.TestCase):
    def test_flag_is_off_by_default(self):
        self.assertEqual(FLAG, {"v": 1, "enabled": False})
        self.assertNotIn("endpoint", FLAG)
        self.assertNotIn("url", FLAG)
        self.assertIn("export const FLAG_DEFAULT = false", CORE)

    def test_no_invented_endpoints_or_passwords_or_fake_characters(self):
        for label, text in (("core", CORE), ("page", PAGE_JS), ("css", CSS), ("flag", json.dumps(FLAG))):
            self.assertIsNone(FORBIDDEN_NET.search(text), label)
            self.assertNotIn("password", text.lower().replace("mot de passe", "mdp"))
            # "password" may appear in comments about NOT collecting Blizzard passwords
        # Comments may mention Blizzard password to forbid collection — allowed.
        self.assertIn("ne contient pas d'URL", CORE)
        for p in (FR, EN):
            t = p.read_text(encoding="utf-8")
            self.assertIsNone(FORBIDDEN_NET.search(t), p)
            for fake in FAKE_SAMPLES:
                self.assertNotIn(fake, t)

    def test_pages_are_noindex_and_absent_from_sitemap_and_indexes(self):
        for p in (FR, EN):
            t = p.read_text(encoding="utf-8")
            self.assertIn('name="robots" content="noindex,nofollow"', t)
            self.assertIn("wk-ds-shell", t)
            self.assertIn('data-wk-density="confort"', t)
            self.assertIn('data-wk-density-value="ultra"', t)
            self.assertIn('data-wk-density-value="tv"', t)
            self.assertIn("wk-site.css?v=491e37", t)  # étape 22 : feuille unique (section 18 = armurerie)
            self.assertIn("wk-armory.mjs?v=491e20", t)
            self.assertIn("wk-header.js?v=491e37", t)
            self.assertIn("wk-site.css?v=491e37", t)
            self.assertIn("disabled", t)
            self.assertIn("data-wk-armory-root", t)
            self.assertIn('data-wk-armory-enabled="false"', t)
        self.assertNotIn("/fr/guides/armurerie/", SITEMAP)
        self.assertNotIn("/en/guides/armory/", SITEMAP)
        self.assertNotIn("armurerie", GUIDES_FR.lower())
        self.assertNotIn("/guides/armory/", GUIDES_EN.lower())
        # robots.txt and existing sitemap pointer left unchanged (no new Disallow / no addition)
        self.assertIn("Sitemap: https://wowkipedia.com/sitemap.xml", ROBOTS)
        self.assertNotIn("armurerie", ROBOTS)
        self.assertNotIn("armory", ROBOTS.lower())

    def test_dashboard_keeps_disabled_button_and_has_no_armory_link(self):
        fr = HOME_FR.read_text(encoding="utf-8")
        en = HOME_EN.read_text(encoding="utf-8")
        self.assertIn("Armurerie (non disponible)", fr)
        self.assertIn("Armory (not available)", en)
        self.assertRegex(fr, r'<button class="wk-ds-action" type="button" disabled aria-disabled="true">Armurerie \(non disponible\)</button>')
        self.assertRegex(en, r'<button class="wk-ds-action" type="button" disabled aria-disabled="true">Armory \(not available\)</button>')
        self.assertNotIn("/guides/armurerie", fr)
        self.assertNotIn("/guides/armory", en)
        dash = (WIKI / "wk-dashboard.js").read_text(encoding="utf-8")
        self.assertNotIn("wk-armory", dash)
        self.assertIsNone(FORBIDDEN_NET.search(dash))

    def test_css_is_mobile_first_and_tokenized(self):
        self.assertIn("--wk-elite-", CSS)
        self.assertIn("min-height: var(--wk-elite-min-tap, 44px)", CSS.replace(" ", "").replace("min-height:var(--wk-elite-min-tap,44px)", "min-height: var(--wk-elite-min-tap, 44px)") or CSS)
        self.assertIn("min-height", CSS)
        self.assertIn("44px", CSS)
        self.assertIn("@media (min-width: 48rem)", CSS)
        first_media = CSS.find("@media")
        self.assertGreater(first_media, 0)
        self.assertIn(".wk-armory", CSS[:first_media])
        self.assertIn("outline: 3px solid", CSS)

    def test_hreflang_canonical_and_no_schema_migration(self):
        fr = FR.read_text(encoding="utf-8")
        en = EN.read_text(encoding="utf-8")
        self.assertIn('rel="canonical" href="https://wowkipedia.com/fr/guides/armurerie/"', fr)
        self.assertIn('rel="canonical" href="https://wowkipedia.com/en/guides/armory/"', en)
        self.assertIn("https://wowkipedia.com/en/guides/armory/", fr)
        self.assertIn("https://wowkipedia.com/fr/guides/armurerie/", en)
        schema = (ROOT / "community" / "schema.sql").read_text(encoding="utf-8")
        self.assertNotIn("armory", schema.lower())
        self.assertNotIn("armurerie", schema.lower())
        app = (ROOT / "community" / "app.py").read_text(encoding="utf-8")
        self.assertNotIn("armory", app.lower())

    def test_core_adapter_with_node(self):
        script = r'''
        import {
          FLAG_DEFAULT, isArmoryEnabled, emptyCharacter, emptyEquipment,
          normalizeCharacter, normalizeEquipment, createArmoryAdapter,
          grantConsent, deleteLocalArmoryData, STORAGE_KEYS, EQUIPMENT_SLOTS
        } from './wiki/wk-armory-core.mjs';
        const store = {
          d: {},
          getItem(k){ return Object.prototype.hasOwnProperty.call(this.d,k) ? this.d[k] : null; },
          setItem(k,v){ this.d[k]=String(v); },
          removeItem(k){ delete this.d[k]; },
        };
        const out = { FLAG_DEFAULT, enabled: isArmoryEnabled({enabled:false}), slots: EQUIPMENT_SLOTS.length };
        const off = createArmoryAdapter({ config: { enabled: false }, storage: store });
        out.offEnabled = off.isEnabled();
        out.offFetch = await off.fetchCharacter({ name: 'x' });
        out.offGrant = off.grantConsent();
        out.offSync = await off.scheduleSync({});
        const onNoProv = createArmoryAdapter({ config: { enabled: true, endpoint: 'https://example.invalid/api' }, storage: store });
        out.onNoProv = await onNoProv.fetchCharacter({});
        out.grantedWhileOn = onNoProv.grantConsent();
        const noConsentFetch = await onNoProv.fetchCharacter({});
        out.noConsent = noConsentFetch;
        // still no provider even with consent
        const withProvider = createArmoryAdapter({
          config: { enabled: true },
          storage: store,
          provider: { fetchCharacter: async () => ({ ok: true, character: { name: 'A', level: 10 }, equipment: {} }) },
        });
        out.withProvider = await withProvider.fetchCharacter({ cacheKey: 'a' });
        out.cached = withProvider.cache.get('a');
        out.invalid = normalizeCharacter({ level: 99 });
        out.emptyName = emptyCharacter().name;
        out.emptySlot = emptyEquipment().slots.head;
        out.deleted = deleteLocalArmoryData(store);
        out.storeAfter = { ...store.d };
        // disabled grant must not write
        const s2 = { d:{}, getItem(k){return this.d[k]??null;}, setItem(k,v){this.d[k]=v;}, removeItem(k){delete this.d[k];} };
        grantConsent(s2, { enabled: false });
        out.disabledStore = { ...s2.d };
        console.log(JSON.stringify(out));
        '''
        import subprocess
        r = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertIs(data["FLAG_DEFAULT"], False)
        self.assertIs(data["enabled"], False)
        self.assertEqual(data["slots"], 17)
        self.assertIs(data["offEnabled"], False)
        self.assertEqual(data["offFetch"]["code"], "disabled")
        self.assertEqual(data["offGrant"]["code"], "disabled")
        self.assertEqual(data["offSync"]["code"], "disabled")
        self.assertEqual(data["onNoProv"]["code"], "no-provider")
        self.assertTrue(data["grantedWhileOn"]["ok"])
        self.assertEqual(data["noConsent"]["code"], "no-provider")
        self.assertTrue(data["withProvider"]["ok"])
        self.assertEqual(data["withProvider"]["character"]["name"], "A")
        self.assertEqual(data["cached"]["character"]["name"], "A")
        self.assertEqual(data["invalid"]["code"], "invalid-character")
        self.assertIsNone(data["emptyName"])
        self.assertIsNone(data["emptySlot"])
        self.assertTrue(data["deleted"]["ok"])
        self.assertEqual(data["storeAfter"], {})
        self.assertEqual(data["disabledStore"], {})


if __name__ == "__main__":
    unittest.main()
