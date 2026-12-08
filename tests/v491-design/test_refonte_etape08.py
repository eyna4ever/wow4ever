"""Étape 08 — style élite du forum existant (pas de fonction inventée, pas de vues fictives)."""
from __future__ import annotations

import re
import secrets
import sqlite3
import tempfile
import time
import unittest
from pathlib import Path

from community.app import create_app, digest

ROOT = Path(__file__).resolve().parents[2]
BASE = 'http://localhost:8000'


class ForumEliteStyle(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.database = str(Path(self.tmp.name) / 'db.sqlite3')
        self.app = create_app({
            'TESTING': True,
            'DATABASE': self.database,
            'SECRET_KEY': 'test-secret-with-at-least-thirty-two-characters',
            'PUBLIC_URL': BASE,
            'DISCORD_CLIENT_ID': '12345',
            'DISCORD_CLIENT_SECRET': 'test-client-secret',
        })
        result = self.app.test_cli_runner().invoke(args=['init-db'])
        self.assertEqual(result.exit_code, 0, result.output)
        self.conn = sqlite3.connect(self.database)
        self.conn.row_factory = sqlite3.Row
        stamp = int(time.time())
        self.conn.execute(
            'INSERT INTO users(id,discord_id,name,handle,role,created,last_login) VALUES(?,?,?,?,?,?,?)',
            (1, '10001', 'Membre 1', 'u-10001', 'member', stamp, stamp),
        )
        self.conn.commit()
        self.client = self.app.test_client()
        token, self.csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        self.conn.execute('INSERT INTO sessions VALUES(?,?,?,?,?,?)',
                          (digest(token), 1, self.csrf, stamp, stamp, stamp))
        self.conn.commit()
        self.client.set_cookie('forever-local', token)

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    def get(self, path, **kwargs):
        return self.client.get(path, base_url=BASE, buffered=True, **kwargs)

    def post(self, path, data=None, **kwargs):
        return self.client.post(path, base_url=BASE, data={'csrf': self.csrf, **(data or {})}, **kwargs)

    def test_index_has_table_sidebar_filters_and_density(self):
        html = self.get('/community/').get_data(as_text=True)
        self.assertIn('wk-site.css?v=491e37', html)  # étape 22 : feuille unique (section 7 = habillage forum)  # étape 23 : gabarits forum non republiés (491e37)
        self.assertIn('wk-site.css?v=491e37', html)
        self.assertIn('wk-density.js?v=491e10', html)
        self.assertIn('class="v2-wrap community-main wk-ds-shell"', html)
        self.assertIn('data-wk-density="confort"', html)
        for mode in ('ultra', 'compact', 'confort', 'tv'):
            self.assertIn(f'data-wk-density-value="{mode}"', html)
        self.assertIn('wk-forum-table', html)
        self.assertIn('>Sujet</th>', html)
        self.assertIn('>Messages</th>', html)
        self.assertIn('>Dernier message</th>', html)
        self.assertNotIn('>Vues</th>', html)
        self.assertNotIn('>Réponses</th>', html)
        self.assertIn('Les salons', html)
        self.assertIn('L’auberge', html)
        self.assertIn('Classes et progression', html)
        self.assertIn('id="forum-q"', html)
        self.assertIn('id="forum-category"', html)
        self.assertIn('Toutes les discussions', html)
        self.assertIn('Charte du jeu de rôle', html)
        self.assertIn('class="v2 community"', html)

    def test_no_invented_views_or_mockup_content(self):
        html = self.get('/community/').get_data(as_text=True)
        self.assertNotIn('18 430', html)
        self.assertNotIn('18430', html)
        self.assertNotIn('Discussions populaires', html)
        self.assertNotIn('Créer un guide', html)
        self.assertNotIn('Vu récemment', html)
        self.assertIsNone(re.search(r'>\s*Vues\s*<', html))
        self.assertNotIn('Bien débuter sur WoW Forever (2026)', html)
        self.assertIn('Aucune discussion pour le moment', html)

    def test_real_category_counts_and_last_message(self):
        response = self.post('/community/new', {
            'title': 'Question sur Forever',
            'body': 'Comment explorer ce nouveau monde ?',
            'category': '1',
        })
        self.assertEqual(response.status_code, 302, response.data)
        tid = int(response.location.rsplit('/', 1)[1])
        self.assertEqual(self.post(f'/community/topics/{tid}/reply', {'body': 'Une réponse réelle de test.'}).status_code, 302)
        html = self.get('/community/').get_data(as_text=True)
        self.assertIn('Question sur Forever', html)
        self.assertIn('wk-forum-cat-count', html)
        self.assertIn('data-label="Dernier message"', html)
        self.assertIn('data-label="Messages"', html)
        row = re.search(r'Question sur Forever.*?</tr>', html, re.S)
        self.assertIsNotNone(row)
        compact = re.sub(r'\s+', '', row.group(0))
        self.assertIn('>2</td>', compact)

    def test_css_is_mobile_first_and_tokenized(self):
        css = (ROOT / 'community/static/wk-forum.css').read_text(encoding='utf-8')
        self.assertIn('flex-direction:column', css)
        self.assertIn('@media (min-width:48rem)', css)
        self.assertIn('@media (min-width:64rem)', css)
        self.assertIn('--wk-elite-min-tap', css)
        self.assertIn('attr(data-label)', css)
        base = (ROOT / 'community/templates/base.html').read_text(encoding='utf-8')
        self.assertIn('wk-site.css?v=491e37', base)
        self.assertIn('wk-density.js?v=491e10', base)

    def test_static_asset_served(self):
        self.assertEqual(self.get('/community/static/wk-forum.css').status_code, 200)
        self.assertEqual(self.get('/wk-density.js?v=491e10').status_code, 200)
        self.assertEqual(self.get('/wk-site.css?v=491e38').status_code, 200)


if __name__ == '__main__':
    unittest.main()
