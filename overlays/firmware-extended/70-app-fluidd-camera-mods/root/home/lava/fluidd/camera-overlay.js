// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
// SPDX-FileCopyrightText: Copyright (c) 2026 @intensivecarebear80

// Camera status overlay for Fluidd: state, file, progress, time left and ETA, temperatures, tools,
// light toggle, FPS and stop button; detects the printer's objects from Moonraker
(function () {
  'use strict';
  // Fluidd camera status overlay - auto-detects printer objects from Moonraker
  const POLL_MS = 2000;
  const STATES = { standby: 'Standby', printing: 'Printing', paused: 'Paused', complete: 'Complete', cancelled: 'Cancelled', error: 'Error' };
  let cfg = null;      // detected object names
  let st = {};         // latest status

  const css = `
.u1ov{position:absolute;inset:0;pointer-events:none;z-index:5;font-family:inherit;color:#fff}
.u1ov>*{pointer-events:auto}
.u1ov-status{position:absolute;left:16px;bottom:16px;display:flex;gap:16px;align-items:stretch;background:rgba(18,22,30,.82);border:1px solid rgba(255,255,255,.12);border-radius:12px;padding:12px 16px;backdrop-filter:blur(6px)}
.u1ov-left{min-width:150px;max-width:260px}
.u1ov-state{font-size:13px;opacity:.85;display:flex;align-items:center;gap:6px}
.u1ov-dot{width:7px;height:7px;border-radius:50%;background:#9aa}
.u1ov-dot.printing{background:#3ddc84}.u1ov-dot.paused{background:#f5b041}.u1ov-dot.error{background:#e74c3c}
.u1ov-file{font-size:18px;font-weight:500;margin-top:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.u1ov-bar{height:4px;background:rgba(255,255,255,.15);border-radius:2px;margin-top:8px;display:none}
.u1ov-bar>div{height:100%;background:#3ddc84;border-radius:2px;width:0}
.u1ov-time{font-size:12px;opacity:.85;margin-top:6px;white-space:nowrap;display:none}
.u1ov-col{border-left:1px solid rgba(255,255,255,.15);padding-left:14px;display:flex;flex-direction:column;justify-content:center;gap:6px}
.u1ov-col:empty{display:none}
.u1ov-col small{display:block;font-size:10px;opacity:.7}
.u1ov-col b{font-size:15px;font-weight:500}
.u1ov-tool{display:flex;align-items:center;gap:8px;font-size:12px;opacity:.75}
.u1ov-tool.active{opacity:1;font-weight:600}
.u1ov-sw{width:12px;height:12px;border-radius:3px;border:1px solid rgba(255,255,255,.5)}
.u1ov-light{position:absolute;top:16px;right:72px;display:none;align-items:center;gap:10px;background:rgba(18,22,30,.82);border:1px solid rgba(255,255,255,.12);border-radius:999px;padding:8px 14px;font-size:14px;cursor:pointer;user-select:none}
.u1ov-light input{display:none}
.u1ov-light span{width:36px;height:20px;border-radius:10px;background:#555;position:relative;transition:background .2s}
.u1ov-light span:after{content:'';position:absolute;top:2px;left:2px;width:16px;height:16px;border-radius:50%;background:#fff;transition:left .2s}
.u1ov-light input:checked+span{background:#1abc9c}
.u1ov-light input:checked+span:after{left:18px}
.u1ov-fps{position:absolute;right:16px;bottom:68px;font-size:12px;opacity:.8;pointer-events:none}
.u1ov-stop{position:absolute;right:16px;bottom:16px;background:rgba(18,22,30,.85);color:#fff;border:1px solid rgba(255,255,255,.2);border-radius:10px;padding:9px 18px;font-size:14px;cursor:pointer;display:none}
.u1ov-stop:hover{background:#c0392b}
.camera-container.u1ov-on .camera-name{display:none}
`;
  const style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);

  const nameOf = (obj) => obj.split(' ').slice(1).join(' ');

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

  function withTimeout(parentSignal, ms) {
    if (!ms) return { signal: parentSignal, clear: () => {} };
    if (typeof AbortSignal !== 'undefined' && typeof AbortSignal.any === 'function' && typeof AbortSignal.timeout === 'function') {
      return { signal: AbortSignal.any([parentSignal, AbortSignal.timeout(ms)]), clear: () => {} };
    }
    const ctrl = new AbortController();
    const onAbort = () => ctrl.abort(parentSignal.reason);
    if (parentSignal.aborted) {
      ctrl.abort(parentSignal.reason);
    } else {
      parentSignal.addEventListener('abort', onAbort, { once: true });
    }
    const tid = setTimeout(() => ctrl.abort(new DOMException('Timeout', 'TimeoutError')), ms);
    return {
      signal: ctrl.signal,
      clear: () => {
        clearTimeout(tid);
        parentSignal.removeEventListener('abort', onAbort);
      }
    };
  }

  async function authFetch(url, opts) {
    if (!isLocalPrinter() || !session) throw new Error('Printer changed');
    const { timeoutMs, ...fetchOpts } = opts || {};
    const { signal, clear } = withTimeout(session.signal, timeoutMs);
    const base = { ...fetchOpts, signal };
    const jwt = getJWT();
    try {
      if (!jwt) return await fetch(url, base);
      const headers = Object.assign({}, base.headers, { Authorization: 'Bearer ' + jwt });
      const resp = await fetch(url, Object.assign({}, base, { headers }));
      if (resp.status === 401 && !base.method && !base.signal.aborted && isLocalPrinter()) {
        return await fetch(url, base);
      }
      return resp;
    } finally {
      clear();
    }
  }

  // ---- object detection ----
  async function detect() {
    const r = await authFetch('/printer/objects/list', { cache: 'no-store', timeoutMs: 10000 });
    const data = await r.json();
    if (!r.ok || !Array.isArray(data.result?.objects)) throw new Error('Could not list printer objects');
    const objs = data.result.objects;
    const has = (o) => objs.includes(o);

    const extruders = objs.filter((o) => /^extruder\d*$/.test(o))
      .sort((a, b) => (parseInt(a.slice(8)) || 0) - (parseInt(b.slice(8)) || 0));

    const chamber = objs.find((o) => /^(temperature_sensor|heater_generic|temperature_fan) /.test(o) && /chamber|cavity|enclosure|case/i.test(o)) || null;

    // Light priority: anything named like a case/chamber light, then generic LEDs
    const LEDT = /^(led|neopixel|dotstar|pca9533|pca9632) /;
    const strong = /light|lamp|case|chamber|cavity|enclosure/i;
    const light =
      objs.find((o) => (LEDT.test(o) || /^output_pin /.test(o)) && strong.test(nameOf(o))) ||
      objs.find((o) => /^output_pin /.test(o) && /led/i.test(nameOf(o))) ||
      objs.find((o) => LEDT.test(o) && !/sb_|toolhead|nozzle|logo|status/i.test(nameOf(o))) || null;

    // Filament colours: AFC lanes (one per extruder, in order) if present
    const lanes = objs.filter((o) => /^AFC_lane /.test(o)).sort();

    return {
      extruders,
      bed: has('heater_bed') ? 'heater_bed' : null,
      chamber,
      light,
      lanes,
      query: ['print_stats', 'virtual_sdcard', 'toolhead']
        .concat(extruders, lanes, [has('heater_bed') ? 'heater_bed' : null, chamber, light].filter(Boolean))
    };
  }

  async function sendCommand(ov, control, url, pending) {
    if (!ov.isConnected || !isLocalPrinter()) return false;
    const message = ov.querySelector('[data-k="message"]');
    if (control) control.disabled = true;
    message.textContent = pending;
    try {
      const resp = await authFetch(url, { method: 'POST' });
      if (!resp.ok) throw new Error('HTTP ' + resp.status);
      const data = await resp.json();
      if (data.error) throw new Error(data.error.message || data.error);
      message.textContent = '';
      return true;
    } catch (err) {
      message.textContent = 'Command failed: ' + err.message;
      return false;
    } finally {
      if (control) control.disabled = false;
    }
  }

  async function setLight(ov, input) {
    if (!cfg?.light || !isLocalPrinter()) return;
    const v = input.checked ? 1 : 0;
    const script = /^output_pin /.test(cfg.light)
      ? 'SET_PIN PIN=' + nameOf(cfg.light) + ' VALUE=' + v
      : 'SET_LED LED=' + nameOf(cfg.light) + ' RED=' + v + ' GREEN=' + v + ' BLUE=' + v + ' WHITE=' + v;
    const ok = await sendCommand(ov, input, '/printer/gcode/script?script=' + encodeURIComponent(script), 'Changing light…');
    if (!ok) input.checked = !v;
  }

  function lightIsOn() {
    const o = cfg && cfg.light && st[cfg.light];
    if (!o) return false;
    if (typeof o.value === 'number') return o.value > 0;
    return !!(o.color_data && o.color_data.some((px) => px.some((v) => v > 0)));
  }

  function t(o) {
    if (!o || typeof o.temperature !== 'number') return '--';
    const cur = Math.round(o.temperature);
    return (o.target > 0 ? cur + ' / ' + Math.round(o.target) : cur) + '°C';
  }

  function color(lane) {
    if (!lane) return null;
    let c = lane.color || lane.colour || '';
    if (!c) return null;
    c = String(c).trim();
    if (/^[0-9a-f]{6}([0-9a-f]{2})?$/i.test(c)) c = '#' + c;
    return /^#[0-9a-fA-F]{3,8}$/.test(c) ? c : null;
  }

  // ---- time remaining ----
  // Slicer estimate from Moonraker file metadata (fetched once per file)
  let meta = { file: null, est: 0 };
  async function loadMeta(fn) {
    meta = { file: fn, est: 0 };
    try {
      const r = await authFetch('/server/files/metadata?filename=' + encodeURIComponent(fn), { cache: 'no-store', timeoutMs: 10000 });
      const j = await r.json();
      if (meta.file === fn) meta.est = (j.result && j.result.estimated_time) || 0;
    } catch (e) { /* no metadata */ }
  }

  // Seconds left: slicer estimate early on, blending into file-progress estimate as the print goes
  function remaining(ps, prog) {
    const d = ps.print_duration || 0;
    const slicer = meta.est > 0 ? Math.max(meta.est - d, 0) : null;
    const file = prog > 0.01 && d > 0 ? d / prog - d : null;
    if (slicer !== null && file !== null) return prog < 0.05 ? slicer : slicer * (1 - prog) + file * prog;
    return slicer !== null ? slicer : file;
  }

  function fmtDur(s) {
    s = Math.round(s);
    if (s < 60) return '<1m';
    const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60);
    return h ? h + 'h ' + m + 'm' : m + 'm';
  }

  function fmtEta(s) {
    const d = new Date(Date.now() + s * 1000);
    const hm = d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    return d.toDateString() === new Date().toDateString() ? hm : 'tomorrow ' + hm;
  }

  // ---- overlay ----
  function ensure(container) {
    if (!cfg || !isLocalPrinter() || container.querySelector(':scope > .u1ov')) return;
    if (getComputedStyle(container).position === 'static') container.style.position = 'relative';
    const ov = document.createElement('div');
    ov.className = 'u1ov';
    ov.innerHTML =
      '<div class="u1ov-status">' +
        '<div class="u1ov-left"><div class="u1ov-state"><span class="u1ov-dot" data-k="dot"></span><span data-k="state">--</span></div>' +
        '<div role="status" data-k="message"></div>' +
        '<div class="u1ov-file" data-k="file">--</div><div class="u1ov-bar" data-k="barwrap"><div data-k="bar"></div></div>' +
        '<div class="u1ov-time" data-k="time"></div></div>' +
        '<div class="u1ov-col" data-k="temps"></div>' +
        '<div class="u1ov-col" data-k="tools"></div>' +
      '</div>' +
      '<label class="u1ov-light" data-k="lightwrap">Light <input type="checkbox" data-k="light"><span></span></label>' +
      '<div class="u1ov-fps" data-k="fps"></div>' +
      '<button class="u1ov-stop" data-k="stop">&#9632; Stop</button>';

    ['click', 'mousedown', 'dblclick', 'wheel'].forEach((ev) =>
      ov.addEventListener(ev, (e) => { if (e.target !== ov) e.stopPropagation(); }));

    const light = ov.querySelector('[data-k="light"]');
    light.addEventListener('change', () => setLight(ov, light));

    const stopBtn = ov.querySelector('[data-k="stop"]');
    stopBtn.addEventListener('click', () => {
      if (ov.isConnected && isLocalPrinter() && confirm('Cancel the current print?')) {
        sendCommand(ov, stopBtn, '/printer/print/cancel', 'Cancelling print…');
      }
    });

    const vid = container.querySelector('video');
    const fpsEl = ov.querySelector('[data-k="fps"]');
    if (vid && vid.requestVideoFrameCallback) {
      let frames = 0, last = performance.now();
      const tick = () => {
        frames++;
        const now = performance.now();
        if (now - last >= 1000) {
          fpsEl.textContent = (frames * 1000 / (now - last)).toFixed(1) + ' FPS';
          frames = 0; last = now;
        }
        if (ov.isConnected && vid.isConnected) vid.requestVideoFrameCallback(tick);
      };
      vid.requestVideoFrameCallback(tick);
    }

    container.appendChild(ov);
  }

  function render() {
    if (!cfg || !isLocalPrinter()) return;
    document.querySelectorAll('.camera-container').forEach(ensure);
    document.querySelectorAll('.u1ov').forEach((ov) => {
      const container = ov.parentElement;
      const show = container.clientWidth >= 420 && container.clientHeight >= 220;
      ov.style.display = show ? '' : 'none';
      container.classList.toggle('u1ov-on', show);
      if (!show) return;

      const q = (k) => ov.querySelector('[data-k="' + k + '"]');
      const ps = st.print_stats || {};
      const state = ps.state || 'standby';
      const active = state === 'printing' || state === 'paused';

      q('dot').className = 'u1ov-dot ' + state;
      const prog = (st.virtual_sdcard && st.virtual_sdcard.progress) || 0;
      q('state').textContent = (STATES[state] || state) + (active ? ' · ' + Math.round(prog * 100) + '%' : '');
      q('file').textContent = active && ps.filename ? ps.filename.replace(/\.gcode$/i, '') : 'No print running';
      q('barwrap').style.display = active ? 'block' : 'none';
      q('bar').style.width = (prog * 100).toFixed(1) + '%';

      const rem = active ? remaining(ps, prog) : null;
      const timeEl = q('time');
      if (rem !== null) {
        timeEl.textContent = fmtDur(rem) + ' left · ETA ' + fmtEta(rem);
        timeEl.style.display = 'block';
      } else {
        timeEl.style.display = 'none';
      }

      let temps = '';
      if (cfg.bed) temps += '<div><small>Bed</small><b>' + t(st[cfg.bed]) + '</b></div>';
      if (cfg.chamber) temps += '<div><small>Chamber</small><b>' + t(st[cfg.chamber]) + '</b></div>';
      if (cfg.extruders.length === 1) temps += '<div><small>Nozzle</small><b>' + t(st[cfg.extruders[0]]) + '</b></div>';
      q('temps').innerHTML = temps;

      const cur = st.toolhead && st.toolhead.extruder;
      q('tools').innerHTML = cfg.extruders.length < 2 ? '' : cfg.extruders.map((e, i) => {
        const c = color(st[cfg.lanes[i]]);
        return '<div class="u1ov-tool' + (cur === e ? ' active' : '') + '">T' + i +
          (c && /^#[0-9a-fA-F]{3,8}$/.test(c) ? '<span class="u1ov-sw" style="background:' + c + '"></span>' : '') + t(st[e]) + '</div>';
      }).join('');

      q('lightwrap').style.display = cfg.light ? 'flex' : 'none';
      const lightEl = q('light');
      if (cfg.light && !lightEl.disabled && document.activeElement !== lightEl) lightEl.checked = lightIsOn();

      q('stop').style.display = active ? 'block' : 'none';
    });
  }

  let session = null;
  let timer = null;
  let polling = false;
  async function poll() {
    if (polling || !session || !isLocalPrinter()) return;
    polling = true;
    const { signal } = session;
    try {
      const objects = cfg || await detect();
      if (signal.aborted || !isLocalPrinter()) return;
      const r = await authFetch('/printer/objects/query?' + objects.query.map(encodeURIComponent).join('&'), { cache: 'no-store', timeoutMs: 10000 });
      const data = await r.json();
      if (signal.aborted || !isLocalPrinter() || !r.ok || data.error) return;
      cfg = objects;
      st = data.result?.status || {};
      const fn = st.print_stats && st.print_stats.filename;
      if (fn && fn !== meta.file) loadMeta(fn);
      render();
    } catch { /* Retry on the next poll. */ }
    finally { polling = false; }
  }

  let watchedStore;
  let unsubscribe;
  function syncPrinter() {
    const store = document.getElementById('app')?.__vue__?.$store;
    if (store !== watchedStore) {
      unsubscribe?.();
      watchedStore = store;
      unsubscribe = store?.subscribe?.(syncPrinter);
    }
    if (isLocalPrinter()) {
      if (session) return;
      session = new AbortController();
      timer = setInterval(poll, POLL_MS);
      poll();
    } else if (session) {
      clearInterval(timer);
      timer = null;
      session.abort();
      session = cfg = null;
      st = {};
      meta = { file: null, est: 0 };
      document.querySelectorAll('.u1ov').forEach(ov => {
        ov.parentElement.classList.remove('u1ov-on');
        ov.remove();
      });
    }
  }

  syncPrinter();
  window.addEventListener('storage', syncPrinter);
  // Also catch instance changes before Fluidd mounts its store.
  setInterval(syncPrinter, 500);
  let pending = false;
  new MutationObserver(() => {
    syncPrinter();
    if (pending || !cfg) return;
    pending = true;
    requestAnimationFrame(() => {
      pending = false;
      const containers = document.querySelectorAll('.camera-container');
      if ([...containers].some(el => !el.querySelector(':scope > .u1ov'))) render();
    });
  }).observe(document.body, { childList: true, subtree: true });
  window.addEventListener('resize', render);
})();
