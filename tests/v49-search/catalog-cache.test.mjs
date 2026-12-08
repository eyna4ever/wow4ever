import test from 'node:test';
import assert from 'node:assert/strict';

const hashes = { old: 'aa99112233445566', next: 'bb99112233445566', stable: 'cc99112233445566' };
const path = name => 'assets/search/' + name;
const fragment = (name, id = 'npc:448') => ({ e: [[id, 'npc', name, 'Hogger', 'Elwynn', 'Elwynn', 'foret-d-elwynn', 'fr/creatures/hogger-448/']] });
const makeManifest = h => ({
  prefix: path('v49/'),
  types: {npc: {fr:'PNJ', en:'NPC'}},
  chunks: {la:{h}, ho:{h:hashes.stable}},
});
const readURL = value => new URL(value).pathname.split('/assets/search/')[1];

test('an updated manifest replaces a stale catalog and reuses unchanged fragments', async t => {
  const pools = new Map();
  let requests = [], manifest = makeManifest(hashes.old), offline = false;
  const previous = { fetch: globalThis.fetch, caches: globalThis.caches };
  t.after(() => {
    globalThis.fetch = previous.fetch;
    if (previous.caches === undefined) delete globalThis.caches;
    else globalThis.caches = previous.caches;
  });
  globalThis.caches = {open: async name => {
    if (!pools.has(name)) pools.set(name, new Map());
    const pool = pools.get(name);
    return {
      match: async href => pool.get(href)?.clone(),
      put: async (href, response) => { pool.set(href, response.clone()); },
    };
  }};
  globalThis.fetch = async (value, options) => {
    const href = new URL(value), name = readURL(value);
    requests.push([name, href.searchParams.get('v'), options.cache]);
    if (offline) throw new TypeError('Network unavailable');
    if (name === 'catalog-v49.json') return Response.json(manifest);
    if (name === 'v49/ho.json') return Response.json(fragment('Hogger'));
    if (name === 'v49/la.json') return Response.json(fragment(href.searchParams.get('v') === hashes.next ? 'Lardeur' : 'Ancien nom'));
    return new Response(null, {status:404});
  };

  const a = await import('../../wiki/wk-search-catalog.mjs?cache-test=before');
  assert.equal((await a.searchCatalog('Lardeur')).total, 0);
  assert.equal((await a.searchCatalog('Hogger', {lang:'en'})).results[0].id, 'npc:448');
  assert.deepEqual(requests.map(([name]) => name), ['catalog-v49.json','v49/la.json','v49/ho.json']);

  const manifestURL = requests[0][1];
  assert.ok(manifestURL);
  manifest = makeManifest(hashes.next);
  requests = [];
  const b = await import('../../wiki/wk-search-catalog.mjs?cache-test=after');
  const french = (await b.searchCatalog('Lardeur')).results[0];
  const english = (await b.searchCatalog('Hogger', {lang:'en'})).results[0];
  assert.equal(french.name, 'Lardeur');
  assert.equal(french.id, english.id);
  assert.equal(french.sheetHref, 'fr/creatures/hogger-448/');
  assert.match(french.href, /m=npc%3A448/);
  assert.deepEqual(requests, [
    ['catalog-v49.json', manifestURL, 'no-cache'],
    ['v49/la.json', hashes.next, undefined],
  ]);

  offline = true;
  const c = await import('../../wiki/wk-search-catalog.mjs?cache-test=offline');
  assert.equal((await c.searchCatalog('Lardeur')).results[0].id, 'npc:448');
});
