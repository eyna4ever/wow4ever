/* V49.1 elite-10 : pré-intégration Armurerie (cœur pur, sans DOM, sans réseau).
   Aucune adresse d'API, aucun fournisseur intégré, aucun personnage d'exemple.
   Un adaptateur réel devra injecter un provider ; ce module ne contient pas d'URL. */

export const FLAG_DEFAULT = false;
export const MODEL_VERSION = 1;

export const STORAGE_KEYS = Object.freeze({
  consent: 'wk-armory-consent',
  cache: 'wk-armory-cache',
});

export const EQUIPMENT_SLOTS = Object.freeze([
  'head', 'neck', 'shoulder', 'back', 'chest', 'wrist', 'hands', 'waist',
  'legs', 'feet', 'finger1', 'finger2', 'trinket1', 'trinket2', 'mainHand', 'offHand', 'ranged',
]);

export const ERRORS = Object.freeze({
  disabled: {
    fr: 'L’armurerie n’est pas activée.',
    en: 'The armory is not enabled.',
  },
  'no-provider': {
    fr: 'Aucun fournisseur de personnages n’est configuré.',
    en: 'No character provider is configured.',
  },
  'no-consent': {
    fr: 'Un consentement explicite est requis avant toute association.',
    en: 'Explicit consent is required before any character link.',
  },
  'not-found': {
    fr: 'Aucun personnage n’a été renvoyé par le fournisseur.',
    en: 'The provider returned no character.',
  },
  'invalid-character': {
    fr: 'Les données de personnage reçues sont invalides et ont été ignorées.',
    en: 'The character data received is invalid and was discarded.',
  },
  storage: {
    fr: 'Les données locales de l’armurerie n’ont pas pu être lues ou écrites.',
    en: 'Local armory data could not be read or written.',
  },
});

export function errorMessage(code, lang) {
  const entry = ERRORS[code];
  if (!entry) return code;
  return lang === 'en' ? entry.en : entry.fr;
}

export function isArmoryEnabled(config) {
  return config != null && config.enabled === true;
}

export function emptyCharacter() {
  return {
    v: MODEL_VERSION,
    name: null,
    realm: null,
    faction: null,
    race: null,
    class: null,
    level: null,
    lastSyncedAt: null,
  };
}

export function emptyEquipment() {
  const slots = {};
  for (const slot of EQUIPMENT_SLOTS) slots[slot] = null;
  return { v: MODEL_VERSION, slots };
}

function blankToNull(value) {
  if (value == null) return null;
  if (typeof value === 'string') {
    const t = value.trim();
    return t === '' ? null : t;
  }
  return value;
}

export function normalizeCharacter(input) {
  const base = emptyCharacter();
  if (input == null || typeof input !== 'object' || Array.isArray(input)) {
    return { ok: false, code: 'invalid-character', character: base };
  }
  const levelRaw = input.level;
  let level = null;
  if (levelRaw != null && levelRaw !== '') {
    const n = Number(levelRaw);
    if (!Number.isInteger(n) || n < 1 || n > 60) {
      return { ok: false, code: 'invalid-character', character: base };
    }
    level = n;
  }
  return {
    ok: true,
    character: {
      v: MODEL_VERSION,
      name: blankToNull(input.name),
      realm: blankToNull(input.realm),
      faction: blankToNull(input.faction),
      race: blankToNull(input.race),
      class: blankToNull(input.class),
      level,
      lastSyncedAt: blankToNull(input.lastSyncedAt),
    },
  };
}

export function normalizeEquipment(input) {
  const equipment = emptyEquipment();
  if (input == null) return { ok: true, equipment };
  if (typeof input !== 'object' || Array.isArray(input)) {
    return { ok: false, code: 'invalid-character', equipment: emptyEquipment() };
  }
  const source = input.slots && typeof input.slots === 'object' ? input.slots : input;
  for (const slot of EQUIPMENT_SLOTS) {
    const raw = source[slot];
    if (raw == null || raw === '') {
      equipment.slots[slot] = null;
      continue;
    }
    if (typeof raw !== 'object' || Array.isArray(raw)) {
      return { ok: false, code: 'invalid-character', equipment: emptyEquipment() };
    }
    const itemId = raw.itemId == null || raw.itemId === '' ? null : Number(raw.itemId);
    if (itemId != null && (!Number.isInteger(itemId) || itemId < 1)) {
      return { ok: false, code: 'invalid-character', equipment: emptyEquipment() };
    }
    equipment.slots[slot] = {
      itemId,
      name: blankToNull(raw.name),
      quality: blankToNull(raw.quality),
    };
  }
  return { ok: true, equipment };
}

export function createMemoryCache() {
  const map = new Map();
  return {
    get(key) {
      if (!map.has(key)) return null;
      const row = map.get(key);
      if (row.expiresAt != null && row.expiresAt <= Date.now()) {
        map.delete(key);
        return null;
      }
      return row.value;
    },
    set(key, value, ttlMs) {
      const expiresAt = ttlMs == null ? null : Date.now() + ttlMs;
      map.set(key, { value, expiresAt });
    },
    clear() { map.clear(); },
    size() { return map.size; },
  };
}

function fail(code) {
  return { ok: false, code };
}

export function readConsent(storage) {
  if (!storage || typeof storage.getItem !== 'function') return { ok: false, code: 'storage', granted: false };
  try {
    const raw = storage.getItem(STORAGE_KEYS.consent);
    if (!raw) return { ok: true, granted: false, record: null };
    const data = JSON.parse(raw);
    return { ok: true, granted: data && data.granted === true, record: data };
  } catch {
    return { ok: false, code: 'storage', granted: false };
  }
}

export function grantConsent(storage, { enabled } = {}) {
  if (!isArmoryEnabled({ enabled })) return fail('disabled');
  if (!storage || typeof storage.setItem !== 'function') return fail('storage');
  try {
    storage.setItem(STORAGE_KEYS.consent, JSON.stringify({ v: MODEL_VERSION, granted: true, at: new Date().toISOString() }));
    return { ok: true, granted: true };
  } catch {
    return fail('storage');
  }
}

export function revokeConsent(storage) {
  return deleteLocalArmoryData(storage);
}

export function deleteLocalArmoryData(storage) {
  if (!storage || typeof storage.removeItem !== 'function') return fail('storage');
  try {
    storage.removeItem(STORAGE_KEYS.consent);
    storage.removeItem(STORAGE_KEYS.cache);
    return { ok: true };
  } catch {
    return fail('storage');
  }
}

export function createArmoryAdapter({ config, provider, cache, storage } = {}) {
  const enabled = isArmoryEnabled(config);
  const mem = cache || createMemoryCache();

  async function fetchCharacter(query) {
    if (!enabled) return fail('disabled');
    if (!provider || typeof provider.fetchCharacter !== 'function') return fail('no-provider');
    const consent = readConsent(storage);
    if (!consent.ok) return fail(consent.code);
    if (!consent.granted) return fail('no-consent');
    const result = await provider.fetchCharacter(query);
    if (!result || result.ok !== true) {
      return fail(result && result.code ? result.code : 'not-found');
    }
    const character = normalizeCharacter(result.character);
    if (!character.ok) return fail(character.code);
    const equipment = normalizeEquipment(result.equipment);
    if (!equipment.ok) return fail(equipment.code);
    const payload = { character: character.character, equipment: equipment.equipment };
    if (query && query.cacheKey) mem.set(query.cacheKey, payload);
    return { ok: true, ...payload };
  }

  async function scheduleSync(query) {
    if (!enabled) return fail('disabled');
    if (!provider || typeof provider.fetchCharacter !== 'function') return fail('no-provider');
    return fetchCharacter(query);
  }

  return {
    isEnabled: () => enabled,
    fetchCharacter,
    scheduleSync,
    cache: mem,
    readConsent: () => readConsent(storage),
    grantConsent: () => grantConsent(storage, { enabled }),
    revokeConsent: () => revokeConsent(storage),
    deleteLocal: () => deleteLocalArmoryData(storage),
    emptyCharacter,
    emptyEquipment,
  };
}
