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
  function getJWT() {
    try {
      const parse = (raw) => {
        if (!raw) return '';
        let v = raw;
        try { v = JSON.parse(raw); } catch (e) { /* plain token */ }
        return (typeof v === 'string' && /^[\w-]+\.[\w-]+\.[\w-]+$/.test(v)) ? v : '';
      };
      const hostKey = 'user-token-' + location.host.replace(/[^a-zA-Z0-9]/g, '_');
      const direct = parse(localStorage.getItem(hostKey));
      if (direct) return direct;
      for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i);
        if (key && key.startsWith('user-token-')) {
          const found = parse(localStorage.getItem(key));
          if (found) return found;
        }
      }
    } catch (e) { /* storage unavailable */ }
    return '';
  }
  function authFetch(url, opts) {
    const base = Object.assign({}, opts);
    const jwt = getJWT();
    if (!jwt) return fetch(url, base);
    const headers = Object.assign({}, base.headers, { Authorization: 'Bearer ' + jwt });
    return fetch(url, Object.assign({}, base, { headers })).then((resp) => {
      if (resp.status === 401) return fetch(url, base);
      return resp;
    });
  }
  authFetch('/server/files/config/extended/extended2.cfg', { cache: 'no-store' })
    .then((r) => (r.ok ? r.text() : ''))
    .then((cfg) => {
      const mode = setting(cfg);
      if (mode === 'zoom' || mode === 'overlay') load('camera-zoom.js');
      if (mode === 'overlay') load('camera-overlay.js');
    })
    .catch(() => { /* Moonraker not reachable: leave Fluidd as it is */ });
})();
