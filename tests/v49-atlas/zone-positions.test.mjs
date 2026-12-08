import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { recordsForMap } from '../../wiki/wk-atlas-zone-data.mjs';

const read = p => JSON.parse(readFileSync(new URL('../../wiki/' + p, import.meta.url)));
const chunk = id => read('assets/atlas/positions-forever-491e16/' + id + '.json');

test('zone mode reads the same verified coordinates as entity focus', () => {
  const d = recordsForMap(chunk(1411), 1411);
  assert.equal(d.length, 497);
  assert.equal(d.filter(r => r.category === 'npc').length, 264);
  assert.equal(d.filter(r => r.category === 'treasure').length, 232);
  assert.equal(d.filter(r => r.category === 'quest').length, 1);
  const elwynn = recordsForMap(chunk(1429), 1429);
  assert.equal(elwynn.length, 583);
  const hogger = elwynn.find(r => r.id === 'npc:448');
  assert.equal(hogger.status, 'forever-db');
  assert.equal(hogger.locations.length, 7);
  assert.deepEqual(recordsForMap(chunk(2665), 2665), []);
});

test('public coverage and coordinates are complete for each map without inventing pins', () => {
  const zones = read('atlas-data.json').zones;
  assert.equal(zones.length, 50);
  let placements = 0;
  let nonEmpty = 0;
  for (const z of zones) {
    const data = chunk(z.map);
    const rows = recordsForMap(data, z.map);
    if (rows.length) nonEmpty++;
    assert.equal(rows.length, Object.keys(data.entities).length, z.id);
    for (const r of rows) placements += r.locations.length;
  }
  assert.equal(nonEmpty, 49);
  assert.equal(placements, 122339);
});

test('invalid data is not an empty zone and foreign or bad coordinates cannot create pins', () => {
  const input = {
    schema: 'wk-atlas-positions-zone/1', source: 'forever-db', licence: 'GPL-3.0', map: 1,
    entities: { a: { id: 'a', locations: [
      { map: 1, x: 0, y: 100 }, { map: 2, x: 0, y: 100 },
      { map: 1, x: null, y: 0 }, { map: 1, x: 0, y: 101 }, { map: 1, x: '5', y: 4 },
    ] } },
  };
  assert.deepEqual(recordsForMap(input, 1)[0].locations, [{ map: 1, x: 0, y: 100 }]);
  assert.throws(() => recordsForMap(input, 2));
  assert.throws(() => recordsForMap(null, 1));
});
