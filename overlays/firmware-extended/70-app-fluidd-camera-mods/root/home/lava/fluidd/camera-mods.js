// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
// SPDX-FileCopyrightText: Copyright (c) 2026 @intensivecarebear80

// Loads the Fluidd camera mods chosen in Firmware Config ([web] camera_mods in extended/extended2.cfg):
// off (default), zoom, or overlay (zoom + status overlay). Nothing is loaded unless one is chosen.
(function () {
  'use strict';
  function load(name) {
    const s = document.createElement('script');
    s.src = name; s.defer = true;
    document.head.appendChild(s);
  }
  function setting(cfg) {
    let section = '';
    for (const raw of cfg.split(/\r?\n/)) {
      const line = raw.replace(/[#;].*$/, '').trim();
      const sec = line.match(/^\[\s*([^\]]+?)\s*\]$/);
      if (sec) { section = sec[1]; continue; }
      const kv = line.match(/^camera_mods\s*[:=]\s*(\S+)/);
      if (kv && section === 'web') return kv[1].toLowerCase();
    }
    return 'off';
  }
  function isLocalPrinter() {
    if (window.__u1IsLocalPrinter) return window.__u1IsLocalPrinter();
    try {
      const store = document.getElementById('app')?.__vue__?.$store;
      const api = store?.state?.config?.apiUrl ||
        JSON.parse(localStorage.getItem('appInstances') || '[]').find(i => i?.active)?.apiUrl;
      if (!api || /^\/(?!\/)/.test(api)) return true;
      const url = new URL(/^(?:\w+:)?\/\//.test(api) ? api : '//' + api, location.href);
      return url.hostname === location.hostname;
    } catch { return false; }
  }

  function getJWT() {
    if (window.__u1LocalJWT) return window.__u1LocalJWT();
    try {
      const hostKey = host => 'user-token-' + host.replace(/[^a-zA-Z0-9]/g, '_');
      const read = key => {
        let value = localStorage.getItem(key);
        try { value = JSON.parse(value); } catch { /* plain token */ }
        return typeof value === 'string' && /^[\w-]+\.[\w-]+\.[\w-]+$/.test(value) ? value : null;
      };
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
        // The top bar records the stock Fluidd key for this exact API URL.
        const key = localStorage.getItem('u1-fluidd-key:' + api);
        const saved = /^user-token-[a-f0-9]{32}$/.test(key) ? read(key) : null;
        if (saved) return saved;
      }
    } catch { /* storage unavailable */ }
    return null;
  }
  function authFetch(url, opts) {
    const base = Object.assign({}, opts);
    const jwt = getJWT();
    if (!jwt) return fetch(url, base);
    const headers = Object.assign({}, base.headers, { Authorization: 'Bearer ' + jwt });
    return fetch(url, Object.assign({}, base, { headers })).then((resp) => {
      if (resp.status === 401 && isLocalPrinter()) return fetch(url, base);
      return resp;
    });
  }
  let loaded = false;
  let inFlight = false;
  function loadMods() {
    if (loaded || inFlight || !isLocalPrinter()) return;
    inFlight = true;
    clearInterval(checkPrinter);
    authFetch('/server/files/config/extended/extended2.cfg', { cache: 'no-store' })
      .then((r) => {
        // 404: there is no config file, so nothing is chosen. Other errors can pass.
        if (!r.ok && r.status !== 404) return null;
        return r.ok ? r.text() : '';
      })
      .then((cfg) => {
        if (cfg === null || !isLocalPrinter()) return;
        loaded = true;
        const mode = setting(cfg);
        if (mode === 'zoom' || mode === 'overlay') load('camera-zoom.js');
        if (mode === 'overlay') load('camera-overlay.js');
      })
      .catch(() => { /* Moonraker not reachable: leave Fluidd as it is until the next try */ })
      .finally(() => {
        inFlight = false;
        if (!loaded) checkPrinter = setInterval(loadMods, 2000);
      });
  }
  let checkPrinter = setInterval(loadMods, 1000);
  loadMods();
})();
