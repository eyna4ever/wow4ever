// The same published forever-db coordinates power the zone and entity views.
const withinMap = value => Number.isFinite(value) && value >= 0 && value <= 100;
export function locationsInMap(locations, mapId) {
  return (locations || []).filter(loc => loc.map === mapId && withinMap(loc.x) && withinMap(loc.y));
}

export function recordsForMap(chunk, mapId) {
  if (chunk?.schema !== 'wk-atlas-positions-zone/1' || chunk.map !== mapId ||
      chunk.source !== 'forever-db' || chunk.licence !== 'GPL-3.0' ||
      !chunk.entities || typeof chunk.entities !== 'object' || Array.isArray(chunk.entities)) {
    throw new Error('Invalid published atlas positions');
  }
  return Object.values(chunk.entities).flatMap(rec => {
    const locations = locationsInMap(rec.locations, mapId);
    return locations.length ? [{ ...rec, locations, status: rec.confidence || rec.source || chunk.source }] : [];
  });
}
