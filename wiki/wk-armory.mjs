/* V49.1 elite-10 : interface de pré-intégration. Aucun appel externe, aucun personnage inventé. */
import {
  createArmoryAdapter,
  errorMessage,
  isArmoryEnabled,
} from './wk-armory-core.mjs?v=491e20';

const root = document.querySelector('[data-wk-armory-root]');
if (root) {
  const lang = (document.documentElement.lang || 'fr').toLowerCase() === 'en' ? 'en' : 'fr';
  const status = root.querySelector('[data-wk-armory-status]');
  const flagUrl = new URL('wk-armory-flag.json?v=491e20', import.meta.url).href;

  fetch(flagUrl, { credentials: 'same-origin' })
    .then((r) => (r.ok ? r.json() : { v: 1, enabled: false }))
    .catch(() => ({ v: 1, enabled: false }))
    .then((config) => {
      const adapter = createArmoryAdapter({ config, storage: window.localStorage });
      const enabled = adapter.isEnabled() && isArmoryEnabled(config);
      root.dataset.wkArmoryEnabled = enabled ? 'true' : 'false';
      if (!status) return;
      if (!enabled) {
        status.textContent = errorMessage('disabled', lang);
        return;
      }
      status.textContent = errorMessage('no-provider', lang);
    });
}
