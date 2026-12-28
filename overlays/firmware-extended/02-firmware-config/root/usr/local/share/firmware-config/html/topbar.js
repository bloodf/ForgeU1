// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
// SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12
//
// Pre-body bootstrap for Snapmaker U1 Studio themes in Fluidd and Mainsail,
// plus the "Firmware Config" link in their top bar and the `moonraker_token`
// cookie mirror used by nginx for camera streams (see webcam-auth.conf).
(function () {
  'use strict';

  if (window.__fwcfgTopbar) return;
  window.__fwcfgTopbar = true;

  var root = document.documentElement;
  var currentScript = document.currentScript;
  var injectedApp = currentScript && currentScript.getAttribute('data-u1-app');
  var app = (injectedApp === 'fluidd' || injectedApp === 'mainsail') ? injectedApp : null;

  var reqMode = '';
  try {
    reqMode = getComputedStyle(root).getPropertyValue('--u1-request').trim();
  } catch (e) { reqMode = ''; }
  var mode = (reqMode === 'dark' || reqMode === 'light') ? reqMode : null;

  var theme = Object.freeze({
    app: app,
    mode: mode,
    active: mode !== null,
    dark: mode === 'dark',
    effectiveDark: function (nativeDark) {
      return mode === null ? nativeDark : mode === 'dark';
    },
    effectiveMode: function (nativeMode) {
      return mode || nativeMode;
    }
  });
  window.__u1WebTheme = theme;

  function applyHostClasses() {
    if (!mode) return;
    var themeCls = 'u1-theme-' + mode;
    if (!root.classList.contains(themeCls)) root.classList.add(themeCls);
    if (app) {
      var appCls = 'u1-app-' + app;
      if (!root.classList.contains(appCls)) root.classList.add(appCls);
      if (root.dataset.u1App !== app) root.dataset.u1App = app;
    }
    if (root.dataset.u1Theme !== mode) root.dataset.u1Theme = mode;
    var wantDark = mode === 'dark';
    if (wantDark) {
      if (root.classList.contains('theme--light')) root.classList.remove('theme--light');
      if (!root.classList.contains('theme--dark')) root.classList.add('theme--dark');
    } else {
      if (root.classList.contains('theme--dark')) root.classList.remove('theme--dark');
      if (!root.classList.contains('theme--light')) root.classList.add('theme--light');
    }
  }

  function syncVuetifyTheme() {
    if (!mode) return;
    try {
      var vueApp = document.getElementById('app');
      var vm = vueApp && vueApp.__vue__;
      var vuetify = vm && vm.$vuetify;
      if (!vuetify || !vuetify.theme) return;
      var wantDark = mode === 'dark';
      if (vuetify.theme.dark !== wantDark) {
        vuetify.theme.dark = wantDark;
      }
      var target = vuetify.theme.themes && vuetify.theme.themes[wantDark ? 'dark' : 'light'];
      if (target) {
        if (wantDark) {
          target.appbar = '#14181E';
          target.drawer = '#14181E';
          target['card-heading'] = '#212833';
          target.btncolor = '#212833';
        } else {
          target.appbar = '#F9FAFC';
          target.drawer = '#F9FAFC';
          target['card-heading'] = '#F7F9FC';
          target.btncolor = '#E5EAF2';
        }
      }
    } catch (e) { /* keep running if app internals differ */ }
  }

  applyHostClasses();
  if (mode) {
    new MutationObserver(applyHostClasses).observe(root, {
      attributes: true,
      attributeFilter: ['class']
    });
  }

  var link = null;
  var U1_MARK = '<svg class="u1-mark" width="18" height="18" viewBox="0 0 56 56" aria-hidden="true">' +
    '<rect x="2" y="2" width="52" height="52" rx="13" fill="#141820"/>' +
    '<path d="M10 13H46" fill="none" stroke="#A9B6CA" stroke-width="2" stroke-linecap="round"/>' +
    '<path d="M9 17H16V28L12.5 33L9 28Z" fill="#6486FF"/>' +
    '<path d="M19 17H26V31L22.5 36L19 31Z" fill="#22C5C7"/>' +
    '<path d="M30 17H37V31L33.5 36L30 31Z" fill="#F7B14B"/>' +
    '<path d="M40 17H47V28L43.5 33L40 28Z" fill="#A582FF"/>' +
    '<path d="M12 38V40Q12 44 16 44H40Q44 44 44 40V38" fill="none" stroke="#F0F4FA" stroke-width="2.5" stroke-linecap="round"/>' +
    '</svg>';

  function slot() {
    if (app === 'fluidd') return document.querySelector('header.v-app-bar .toolbar-supplemental');
    if (app === 'mainsail') return document.querySelector('header.topbar .v-toolbar__content');
    return document.querySelector('header.v-app-bar .toolbar-supplemental') ||
      document.querySelector('header.topbar .v-toolbar__content');
  }

  function detectAppFallback() {
    if (app) return;
    if (document.querySelector('header.v-app-bar .toolbar-supplemental')) {
      app = 'fluidd';
      applyHostClasses();
    } else if (document.querySelector('header.topbar .v-toolbar__content')) {
      app = 'mainsail';
      applyHostClasses();
    }
  }

  function isLocalPrinter() {
    try {
      const store = getVueStore();
      const api = store?.state?.config?.apiUrl ||
        JSON.parse(localStorage.getItem('appInstances') || '[]').find(i => i?.active)?.apiUrl;
      if (!api || /^\/(?!\/)/.test(api)) return true;
      const url = new URL(/^(?:\w+:)?\/\//.test(api) ? api : '//' + api, location.href);
      return url.hostname === location.hostname;
    } catch { return false; }
  }
  window.__u1IsLocalPrinter = isLocalPrinter;

  function getJWT() {
    try {
      const read = key => {
        let value = localStorage.getItem(key);
        try { value = JSON.parse(value); } catch { /* plain token */ }
        return typeof value === 'string' && /^[\w-]+\.[\w-]+\.[\w-]+$/.test(value) ? value : null;
      };
      const hostKey = host => 'user-token-' + host.replace(/[^a-zA-Z0-9]/g, '_');
      const direct = read(hostKey(location.host));
      if (direct) return direct;
      const instances = JSON.parse(localStorage.getItem('appInstances') || '[]');
      for (const instance of instances) {
        const api = instance?.apiUrl;
        if (typeof api !== 'string' || !api || /^\/(?!\/)/.test(api)) continue;
        let url;
        try { url = new URL(/^(?:\w+:)?\/\//.test(api) ? api : '//' + api, location.href); } catch { continue; }
        if (url.hostname !== location.hostname) continue;
        const token = read(hostKey(url.host));
        if (token) return token;
        const lookup = 'u1-fluidd-key:' + api;
        const store = getVueStore();
        if (store?.state?.config?.apiUrl === api) {
          // Stock Fluidd hashes the API URL. Share only its key name with standalone pages.
          const keys = store.getters?.['config/getTokenKeys'];
          const key = keys?.userToken || keys?.['user-token'];
          if (/^user-token-[a-f0-9]{32}$/.test(key)) {
            try {
              if (localStorage.getItem(lookup) !== key) localStorage.setItem(lookup, key);
            } catch { /* read-only storage */ }
            const saved = read(key);
            if (saved) return saved;
            continue;
          }
        }
        const known = localStorage.getItem(lookup);
        if (/^user-token-[a-f0-9]{32}$/.test(known)) {
          const saved = read(known);
          if (saved) return saved;
        }
      }
    } catch { /* storage unavailable */ }
    return null;
  }
  window.__u1LocalJWT = getJWT;

  var lastToken;
  function syncAuthCookie() {
    var jwt = isLocalPrinter() ? getJWT() : null;
    var value = jwt ? encodeURIComponent(jwt) : '';
    var cookie = document.cookie.match(/(?:^|;\s*)moonraker_token=([^;]*)/);
    var cleared = lastToken === null;
    lastToken = jwt;
    // All tabs share the cookie. A tab with a token restores it, and a tab without one clears it
    // only once, or a tab on another printer would keep removing it.
    if (jwt ? cookie && cookie[1] === value : cleared) return;
    document.cookie = 'moonraker_token=' + value +
      '; Path=/; SameSite=Strict' + (jwt ? '' : '; Max-Age=0') +
      (location.protocol === 'https:' ? '; Secure' : '');
  }

  function getVueStore() {
    try {
      var vueApp = document.getElementById('app');
      return vueApp && vueApp.__vue__ && vueApp.__vue__.$store;
    } catch (e) {
      return null;
    }
  }

  function clampSentinelSensorMaxTemp() {
    if (app !== 'mainsail') return;
    var store = getVueStore();
    var settings = store && store.state && store.state.printer &&
      store.state.printer.configfile && store.state.printer.configfile.settings;
    if (!settings) return;
    Object.keys(settings).forEach(function (key) {
      if (key.indexOf('temperature_sensor ') !== 0) return;
      var sec = settings[key];
      if (sec && typeof sec.max_temp === 'number' && sec.max_temp < 10000 &&
          (key === 'temperature_sensor cavity' || sec.max_temp >= 900)) {
        sec.max_temp = 10000;
      }
    });
  }

  function pruneVirtualTools() {
    if (app !== 'mainsail') return;
    var store = getVueStore();
    var printer = store && store.state && store.state.printer;
    if (!printer) return;
    var keys = Object.keys(printer);
    var hasMultiColorAddon = keys.some(function (k) {
      return /^(?:AFC|afc|mmu|multiace|ace_)/i.test(k);
    });
    if (hasMultiColorAddon) {
      document.querySelectorAll('[data-u1-hidden-tool="1"]').forEach(function (b) {
        b.style.display = '';
        delete b.dataset.u1HiddenTool;
      });
      document.querySelectorAll('[data-u1-hidden-tool-row="1"]').forEach(function (r) {
        r.style.display = '';
        delete r.dataset.u1HiddenToolRow;
      });
      return;
    }
    var physicalCount = keys.filter(function (k) {
      return /^extruder\d*$/.test(k);
    }).length;
    if (!physicalCount) return;

    var groups = document.querySelectorAll('.v-card.panel ._btn-group');
    groups.forEach(function (group) {
      var btns = Array.prototype.slice.call(group.querySelectorAll('button'));
      if (!btns.length) return;
      var allToolBtns = btns.every(function (b) {
        return /^T\d+$/.test((b.textContent || '').trim());
      });
      if (!allToolBtns) return;
      var hiddenCount = 0;
      btns.forEach(function (b) {
        var idx = parseInt((b.textContent || '').trim().slice(1), 10);
        if (idx >= physicalCount) {
          if (b.style.display !== 'none') b.style.display = 'none';
          b.dataset.u1HiddenTool = '1';
          hiddenCount++;
        } else if (b.dataset.u1HiddenTool === '1') {
          b.style.display = '';
          delete b.dataset.u1HiddenTool;
        }
      });
      var row = group.closest('.row') || group.parentElement;
      if (row) {
        if (hiddenCount === btns.length) {
          if (row.style.display !== 'none') row.style.display = 'none';
          row.dataset.u1HiddenToolRow = '1';
        } else if (row.dataset.u1HiddenToolRow === '1') {
          row.style.display = '';
          delete row.dataset.u1HiddenToolRow;
        }
      }
    });
  }

  function ensureMainsailStoreHook() {
    if (app !== 'mainsail') return;
    var store = getVueStore();
    if (!store || store.__u1Patched || typeof store.subscribe !== 'function') return;
    store.__u1Patched = true;
    var pruneQueued = false;
    store.subscribe(function () {
      clampSentinelSensorMaxTemp();
      if (pruneQueued) return;
      pruneQueued = true;
      requestAnimationFrame(function () {
        pruneQueued = false;
        pruneVirtualTools();
      });
    });
  }

  const t = window.U1I18n?.t || ((key, fallback) => fallback);
  function translateLink() {
    if (!link) return;
    link.title = t("topbar.firmwareConfigTitle", "Firmware Config: this firmware's settings (opens in a new tab)");
    link.setAttribute('aria-label', t("topbar.firmwareConfigAria", "Firmware Config (opens in a new tab)"));
    link.querySelector('.fwcfg-tb-label').textContent = t("topbar.firmwareConfig", "Firmware Config");
  }

  let assistantToken;
  let assistantLoading = false;
  async function checkAssistant() {
    if (assistantLoading || window.U1Assistant || !isLocalPrinter()) return;
    const token = getJWT();
    if (assistantToken === token) return;
    assistantToken = token;
    assistantLoading = true;
    try {
      const response = await fetch('/firmware-config/api/capabilities', {
        credentials: 'same-origin',
        cache: 'no-store',
        headers: token ? { Authorization: 'Bearer ' + token } : {}
      });
      if (!response.ok || (await response.json()).ai_assistant !== true || !isLocalPrinter()) return;
      const script = document.createElement('script');
      script.src = '/ai-assistant/inject.js';
      document.head.appendChild(script);
    } catch {
      // Capability checks are optional for the Firmware Config link.
    } finally {
      assistantLoading = false;
    }
  }

  var fluiddStore;
  var fluiddUnwatch = null;
  function mount() {
    detectAppFallback();
    if (app === 'fluidd' && getVueStore() !== fluiddStore) {
      if (fluiddUnwatch) { fluiddUnwatch(); fluiddUnwatch = null; }
      fluiddStore = getVueStore();
      syncAuthCookie();
      if (fluiddStore && typeof fluiddStore.watch === 'function') {
        fluiddUnwatch = fluiddStore.watch(
          function (s) {
            return (s.config && s.config.apiUrl) + '|' + Boolean(s.auth && (s.auth.currentUser || s.auth.authenticated));
          },
          syncAuthCookie
        );
      }
    }
    syncVuetifyTheme();
    ensureMainsailStoreHook();
    clampSentinelSensorMaxTemp();
    pruneVirtualTools();
    var s = slot();
    if (!s) return;
    if (!isLocalPrinter()) {
      if (link && link.parentNode) link.remove();
      return;
    }
    if (!link) {
      link = document.createElement('a');
      link.className = 'fwcfg-tb';
      link.href = '/firmware-config/';
      link.target = '_blank';
      link.rel = 'noopener';
      link.innerHTML = (mode ? U1_MARK : '<span aria-hidden="true">⚙</span>') +
        '<span class="t"><span class="fwcfg-tb-label"></span> <span aria-hidden="true">↗</span></span>';
      translateLink();
    }
    checkAssistant();
    var before = s.querySelector(':scope > .ask-ai-tb') || s.lastElementChild;
    if (before === link || (link.parentNode === s && link.nextElementSibling === before)) return;
    s.insertBefore(link, before);
  }

  function start() {
    if (!document.querySelector('link[href="/firmware-config/topbar.css"]')) {
      var css = document.createElement('link');
      css.rel = 'stylesheet';
      css.href = '/firmware-config/topbar.css';
      document.head.appendChild(css);
    }
    var queued = false;
    new MutationObserver(function () {
      if (queued) return;
      queued = true;
      requestAnimationFrame(function () { queued = false; mount(); });
    }).observe(document.body, { childList: true, subtree: true });
    mount();
    syncAuthCookie();
    window.addEventListener('storage', () => {
      syncAuthCookie();
      checkAssistant();
    });
    document.addEventListener('u1-localechange', translateLink);
    setInterval(syncAuthCookie, 10000);
  }

  if (document.body) start();
  else document.addEventListener('DOMContentLoaded', start);
})();
