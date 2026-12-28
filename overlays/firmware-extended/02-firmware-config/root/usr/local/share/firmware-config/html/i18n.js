// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
// SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf

(() => {
  'use strict';

  const preferenceKey = 'u1-locale';
  const sourceLocale = 'en-GB';
  const locales = {
    'en-GB': 'English',
    'de-DE': 'Deutsch',
    'es-ES': 'Español',
    'fr-FR': 'Français',
    'he-IL': 'עברית',
    'it-IT': 'Italiano',
    'ja-JP': '日本語',
    'ko-KR': '한국어',
    'pl-PL': 'Polski',
    'pt-BR': 'Português (Brasil)',
    'pt-PT': 'Português (Portugal)',
    'ru-RU': 'Русский',
    'tr-TR': 'Türkçe',
    'zh-CN': '中文 (简体)',
    'zh-TW': '繁體中文'
  };
  const script = document.currentScript;
  const directory = script?.dataset.catalog === 'filament' ? '/filament-ui/i18n/' : '/firmware-config/i18n/';
  const host = script?.dataset.host === 'true';
  const root = document.documentElement;
  const attributes = ['aria-label', 'placeholder', 'title', 'data-help-label', 'label'];
  const selectors = ['[data-i18n]', ...attributes.map(attr => `[data-i18n-${attr}]`)].join(',');
  const english = new WeakMap();
  const downloads = new Map();
  let catalog = Object.create(null);
  let locale = sourceLocale;
  let request = 0;
  let preference = readPreference();

  function readPreference() {
    try {
      const value = localStorage.getItem(preferenceKey);
      if (Object.hasOwn(locales, value)) return value;
    } catch {}
    return 'auto';
  }

  function resolveLanguage(languages) {
    for (const language of languages) {
      try {
        const tag = new Intl.Locale(language);
        if (Object.hasOwn(locales, tag.baseName)) return tag.baseName;
        const region = tag.maximize().region;
        const likely = `${tag.language}-${region}`;
        if (Object.hasOwn(locales, likely)) return likely;
        const match = Object.keys(locales).find(code => code.startsWith(`${tag.language}-`));
        if (match) return match;
      } catch {}
    }
    return sourceLocale;
  }

  function format(text, vars) {
    return String(text ?? '').replace(/\{([a-zA-Z][a-zA-Z0-9_]*)\}/g, (token, name) =>
      vars && Object.hasOwn(vars, name) ? String(vars[name]) : token);
  }

  function t(key, fallback, vars) {
    const value = Object.hasOwn(catalog, key) ? catalog[key] : fallback;
    return format(typeof value === 'string' ? value : fallback, vars);
  }

  function escapeHtml(value) {
    return String(value ?? '').replace(/[&<>"']/g, char => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    })[char]);
  }

  function argsAttribute(vars) {
    return vars ? ` data-i18n-args="${escapeHtml(JSON.stringify(vars))}"` : '';
  }

  // Existing HTML templates carry English text. Localised text is set after
  // insertion using textContent or setAttribute.
  function message(key, fallback, vars) {
    return `<span data-i18n="${escapeHtml(key)}"${argsAttribute(vars)}>${escapeHtml(fallback)}</span>`;
  }

  function richMessage(key, fallback) {
    return `<span data-i18n="${escapeHtml(key)}" data-i18n-rich>${escapeHtml(fallback)}</span>`;
  }

  function messageAttr(key, fallback, attribute, vars) {
    return `data-i18n-${attribute}="${escapeHtml(key)}" ${attribute}="${escapeHtml(fallback)}"${argsAttribute(vars)}`;
  }

  function bind(node) {
    let originals = english.get(node);
    if (!originals) {
      originals = Object.create(null);
      english.set(node, originals);
    }
    const vars = node.dataset.i18nArgs ? JSON.parse(node.dataset.i18nArgs) : null;
    if (node.dataset.i18n) {
      originals.text ??= node.textContent;
      const value = t(node.dataset.i18n, originals.text, vars);
      if (node.hasAttribute('data-i18n-rich')) {
        if (originals.rendered !== value) {
          originals.rendered = value;
          const parts = value.split(/`([^`\n]+)`/g);
          node.replaceChildren(...parts.map((part, i) => {
            if (i % 2 === 0) return part;
            const code = document.createElement('code');
            code.dir = 'ltr';
            code.textContent = part;
            return code;
          }));
        }
      } else if (node.textContent !== value) {
        node.textContent = value;
      }
    }
    for (const attribute of attributes) {
      const key = node.getAttribute(`data-i18n-${attribute}`);
      if (!key) continue;
      originals[attribute] ??= node.getAttribute(attribute);
      const value = t(key, originals[attribute], vars);
      if (node.getAttribute(attribute) !== value) node.setAttribute(attribute, value);
    }
  }

  function apply(container) {
    if (container.matches?.(selectors)) bind(container);
    container.querySelectorAll(selectors).forEach(bind);
  }

  function download(language) {
    if (language === sourceLocale) return Promise.resolve(Object.create(null));
    if (!downloads.has(language)) {
      downloads.set(language, fetch(`${directory}${language}.json`)
        .then(response => {
          if (!response.ok) throw new Error('Locale unavailable');
          return response.json();
        })
        .catch(() => {
          downloads.delete(language);
          return Object.create(null);
        }));
    }
    return downloads.get(language);
  }

  async function update() {
    const token = ++request;
    const requested = preference === 'auto'
      ? resolveLanguage(navigator.languages || [navigator.language]) : preference;
    const data = await download(requested);
    if (token !== request) return;
    catalog = data && typeof data === 'object' ? data : Object.create(null);
    locale = requested;
    if (!host) {
      root.lang = locale;
      root.dir = locale === 'he-IL' ? 'rtl' : 'ltr';
    }
    apply(root);
    document.querySelectorAll('[data-locale-code]').forEach(code => { code.textContent = locale; });
    document.querySelectorAll('[data-locale-select]').forEach(select => {
      select.value = preference;
      if (select.options[0]) select.options[0].textContent = t("locale.auto", "Automatic");
    });
    document.dispatchEvent(new Event('u1-localechange'));
  }

  function mount() {
    document.querySelectorAll('[data-locale-select]').forEach(select => {
      select.add(new Option(t("locale.auto", "Automatic"), 'auto'));
      for (const [tag, label] of Object.entries(locales)) {
        const option = new Option(label, tag);
        option.lang = tag;
        option.dir = 'auto';
        select.add(option);
      }
      select.value = preference;
      select.addEventListener('change', () => {
        preference = select.value;
        try { localStorage.setItem(preferenceKey, preference); } catch {}
        update();
      });
    });
    new MutationObserver(changes => {
      for (const change of changes) {
        for (const node of change.addedNodes) {
          if (node.nodeType === Node.ELEMENT_NODE) apply(node);
        }
      }
    }).observe(root, { childList: true, subtree: true });
  }

  window.addEventListener('storage', event => {
    if (event.key !== preferenceKey && event.key !== null) return;
    preference = readPreference();
    update();
  });
  window.addEventListener('languagechange', () => {
    if (preference === 'auto') update();
  });

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount);
  else mount();
  window.U1I18n = { t, message, richMessage, messageAttr, apply, ready: update(), get locale() { return locale; } };
})();
