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
  var injectedApp = currentScript && currentScript.getAttribute('data-app');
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
    if (wantDark && !root.classList.contains('theme--dark')) {
      root.classList.remove('theme--light');
      root.classList.add('theme--dark');
    } else if (!wantDark && !root.classList.contains('theme--light')) {
      root.classList.remove('theme--dark');
      root.classList.add('theme--light');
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

  function hostOf(address) {
    address = String(address || '').trim();
    if (!address || (address.charAt(0) === '/' && address.slice(0, 2) !== '//')) return '';
    try {
      var url = address.slice(0, 2) === '//'
        ? new URL(location.protocol + address)
        : new URL(/^[a-z][a-z0-9+.-]*:\/\//i.test(address) ? address : 'http://' + address);
      return url.hostname.toLowerCase();
    } catch (e) {
      return '';
    }
  }

  function thisPrinter() {
    var api = null;
    try {
      var appEl = document.getElementById('app');
      api = appEl && appEl.__vue__ && appEl.__vue__.$store.state.config.apiUrl;
    } catch (e) { api = null; }
    if (!api) {
      try {
        var list = JSON.parse(localStorage.getItem('appInstances') || '[]');
        api = (list.find(function (i) { return i && i.active; }) || {}).apiUrl;
      } catch (e) { api = null; }
    }
    return !hostOf(api) || hostOf(api) === location.hostname.toLowerCase();
  }

  var lastToken = null;
  function parseJwt(raw) {
    var v = raw || '';
    try { v = JSON.parse(v); } catch (e) { /* plain string */ }
    return (typeof v === 'string' && /^[\w-]+\.[\w-]+\.[\w-]+$/.test(v)) ? v : '';
  }

  function syncAuthCookie() {
    var jwt = '';
    if (thisPrinter()) {
      try {
        var hostKey = 'user-token-' + location.host.replace(/[^a-zA-Z0-9]/g, '_');
        jwt = parseJwt(localStorage.getItem(hostKey));
        for (var i = 0; i < localStorage.length && !jwt; i++) {
          var key = localStorage.key(i);
          if (key && key.indexOf('user-token-') === 0) {
            jwt = parseJwt(localStorage.getItem(key));
          }
        }
      } catch (e) { return; }
    }
    if (jwt === lastToken) return;
    lastToken = jwt;
    document.cookie = 'moonraker_token=' + (jwt ? encodeURIComponent(jwt) : '') +
      '; Path=/; SameSite=Strict' + (jwt ? '' : '; Max-Age=0') +
      (location.protocol === 'https:' ? '; Secure' : '');
  }

  function mount() {
    detectAppFallback();
    syncVuetifyTheme();
    var s = slot();
    if (!s) return;
    if (!thisPrinter()) {
      if (link && link.parentNode) link.remove();
      return;
    }
    if (!link) {
      link = document.createElement('a');
      link.className = 'fwcfg-tb';
      link.href = '/firmware-config/';
      link.target = '_blank';
      link.rel = 'noopener';
      link.title = 'Firmware Config: this firmware\'s settings (opens in a new tab)';
      link.setAttribute('aria-label', 'Firmware Config (opens in a new tab)');
      link.innerHTML = (mode ? U1_MARK : '<span aria-hidden="true">⚙</span>') +
        '<span class="t">Firmware Config <span aria-hidden="true">↗</span></span>';
    }
    var before = s.querySelector(':scope > .ask-ai-tb') || s.lastElementChild;
    if (link.parentNode === s && link.nextElementSibling === before) return;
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
    window.addEventListener('storage', syncAuthCookie);
    setInterval(syncAuthCookie, 10000);
  }

  if (document.body) start();
  else document.addEventListener('DOMContentLoaded', start);
})();
