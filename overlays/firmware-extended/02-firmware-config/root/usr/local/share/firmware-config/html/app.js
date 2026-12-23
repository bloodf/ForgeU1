// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
// SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12
//
// Snapmaker U1 Studio — Firmware Config client controller.
// Pure vanilla JS, zero external dependencies, preserves all existing API contracts.

(function () {
  'use strict';

  const $ = id => document.getElementById(id);

  const VALID_TABS = new Set(['overview', 'settings', 'actions', 'upgrade', 'docs']);
  const DANGER_GROUPS = new Set(['recovery', 'system']);
  const THEME_KEY = 'fwcfg-theme';
  const THEME_MODES = ['auto', 'dark', 'light'];
  const MAX_RENDERED_LOG_BYTES = 256 * 1024;
  const MAX_RETAINED_LOG_BYTES = 4 * 1024 * 1024;

  const HOLDERS = [
    { id: 'top_left', label: 'Upper left' },
    { id: 'bottom_left', label: 'Lower left' },
    { id: 'top_right', label: 'Upper right' },
    { id: 'bottom_right', label: 'Lower right' }
  ];
  const DISPLAY_ORDER = [0, 2, 1, 3];

  const ACTION_VERBS = {
    'show-status': 'Show versions',
    'collect-logs': 'Collect logs',
    'export-extended-config': 'Export backup',
    'restart-klipper': 'Restart Klipper',
    'restart-moonraker': 'Restart Moonraker',
    'spoollink-retry-migration': 'Retry migration',
    'reset-extended-to-defaults': 'Reset settings',
    'reset-to-backup-firmware': 'Reset and switch',
    'switch-to-backup-firmware': 'Switch firmware',
    'reboot-system': 'Reboot printer'
  };

  const SETTING_CONSEQUENCES = {
    rfid_holder_mapping: 'Restarts Klipper',
    'firmware-config': 'May disable this page',
    rfid: 'Restarts RFID & Klipper',
    rfid_external_channel_mode: 'Restarts Klipper',
    spoolman: 'Restarts Moonraker'
  };

  const LINK_ICONS = {
    '/': 'i-web',
    '/screen/': 'i-screen',
    '/webcam/': 'i-camera',
    '/webcam2/': 'i-video',
    '/filament/': 'i-spool',
    '/notifications/': 'i-bell'
  };

  const RAM_RE = /^(\d+)\s*MB\s+available\s+of\s+(\d+)\s*MB$/i;
  const SWAP_RE = /^(\d+)\s*MB\s+used\s+of\s+(\d+)\s*MB$/i;

  const showHidden = new URLSearchParams(window.location.search).has('hidden') ||
    /(?:^#|&)hidden(?:=|&|$)/.test(window.location.hash);

  const state = {
    view: 'overview',
    docSlug: null,
    docAnchor: null,
    theme: 'auto',
    status: {},
    settings: {},
    actions: {},
    quickActions: {},
    links: [],
    allActions: [],
    copyValues: new Map(),
    errors: new Map(),
    activeRefresh: null,
    lastRefreshAt: null,
    selectedCategory: 'all',
    modifiedOnly: false,
    collapsedGroups: new Set(),
    searchScope: 'all',
    searchResults: [],
    searchSelected: 0,
    searchDebounce: null,
    selectedFile: null,
    selectedRestoreFile: null,
    currentAction: '',
    confirmOnCancel: null,
    confirmSubmit: null,
    confirmHelpUrl: null,
    operationRunning: false,
    operationTimer: null,
    operationStartedAt: 0,
    followLog: true,
    logChunks: [],
    logTotalBytes: 0,
    logTruncated: false,
    logRaf: 0,
    pendingLogText: '',
    activeHelpTrigger: null
  };

  // ── Security & Formatting Helpers ──────────────────────────────────

  function esc(value) {
    return String(value ?? '').replace(/[&<>"']/g, ch => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#39;'
    }[ch]));
  }

  function formatRichText(value) {
    return esc(value).replace(/`([^`\n]+)`/g, '<code>$1</code>');
  }

  function safeUrl(url) {
    const raw = String(url ?? '').trim();
    if (!raw || raw.startsWith('//')) return '';
    if (raw.startsWith('/')) return raw;
    try {
      const parsed = new URL(raw);
      if (parsed.protocol === 'http:' || parsed.protocol === 'https:') return raw;
    } catch {
      return '';
    }
    return '';
  }

  function formatSize(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1048576) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / 1048576).toFixed(2)} MB`;
  }

  function svgIcon(id, cls = 'icon-sm') {
    return `<svg class="${cls}" aria-hidden="true"><use href="#${esc(id)}"></use></svg>`;
  }

  function announce(msg) {
    const el = $('announcer');
    if (!el) return;
    el.textContent = '';
    requestAnimationFrame(() => { el.textContent = msg; });
  }

  function isSettingModified(setting) {
    if (setting.id === 'rfid_holder_mapping') return false;
    if (setting.default === null || setting.default === undefined) return false;
    return String(setting.current) !== String(setting.default);
  }

  function settingIsBlocked(setting) {
    if (setting.block_while_printing) return true;
    return Object.values(setting.options || {}).some(opt => opt && opt.block_while_printing);
  }

  function visibleSettingsOf(group) {
    return (group.items || []).filter(s => !s.hidden || showHidden);
  }

  function visibleActionsOf(group) {
    return (group.items || []).filter(a => !a.hidden || showHidden);
  }

  function findSetting(id) {
    for (const group of Object.values(state.settings)) {
      const item = (group.items || []).find(s => s.id === id);
      if (item) return item;
    }
    return null;
  }

  function findAction(id) {
    return state.allActions.find(a => a.id === id) || null;
  }

  function getOptionLabel(setting, key) {
    const opt = setting.options?.[key];
    return opt ? opt.label : String(key ?? '');
  }

  // ── Theme & Popovers ───────────────────────────────────────────────

  function getStoredTheme() {
    try {
      const saved = localStorage.getItem(THEME_KEY);
      return THEME_MODES.includes(saved) ? saved : 'auto';
    } catch {
      return state.theme || 'auto';
    }
  }

  function applyTheme(mode) {
    state.theme = THEME_MODES.includes(mode) ? mode : 'auto';
    try { localStorage.setItem(THEME_KEY, state.theme); } catch { /* ignore */ }
    const prefersLight = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches;
    const effective = state.theme === 'auto' ? (prefersLight ? 'light' : 'dark') : state.theme;
    document.documentElement.dataset.theme = effective;
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = effective === 'light' ? '#F2F5F9' : '#101318';

    const label = state.theme === 'auto' ? `Auto · ${effective === 'light' ? 'Light' : 'Dark'}` : (state.theme === 'light' ? 'U1 Light' : 'U1 Dark');
    const iconId = state.theme === 'auto' ? 'i-auto' : (state.theme === 'light' ? 'i-sun' : 'i-moon');
    const btn = $('theme-btn');
    if (btn) {
      btn.setAttribute('aria-label', `Theme: ${label}`);
      btn.title = `Theme: ${label}`;
      const textEl = btn.querySelector('.theme-label');
      if (textEl) textEl.textContent = state.theme === 'auto' ? 'Auto' : (state.theme === 'light' ? 'Light' : 'Dark');
      const useEl = $('theme-icon')?.querySelector('use');
      if (useEl) useEl.setAttribute('href', `#${iconId}`);
    }
    document.querySelectorAll('[data-theme-choice]').forEach(el => {
      if (el.getAttribute('role') === 'menuitemradio') {
        el.setAttribute('aria-checked', String(el.dataset.themeChoice === state.theme));
      }
    });
  }

  function closePopovers() {
    $('theme-menu').hidden = true;
    $('theme-btn')?.setAttribute('aria-expanded', 'false');
    $('header-more').hidden = true;
    $('more-btn')?.setAttribute('aria-expanded', 'false');
  }

  // ── Auth & API Transport ───────────────────────────────────────────

  function getJWT() {
    try {
      const instanceKey = `user-token-${window.location.host.replace(/[^a-zA-Z0-9]/g, '_')}`;
      let token = localStorage.getItem(instanceKey);
      if (token) return token;
      for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i);
        if (key && key.startsWith('user-token-')) {
          token = localStorage.getItem(key);
          if (token) return token;
        }
      }
    } catch {
      return null;
    }
    return null;
  }

  function getAuthHeaders() {
    const jwt = getJWT();
    return jwt ? { Authorization: `Bearer ${jwt}` } : {};
  }

  function updateNotices() {
    const has401 = [...state.errors.values()].some(e => e.code === 401);
    const has502 = [...state.errors.values()].some(e => e.code === 502);
    const other5xx = [...state.errors.values()].find(e => e.code >= 500 && e.code !== 502);
    $('auth-notice').hidden = !has401;
    $('service-notice').hidden = !has502;
    $('service-error').hidden = !other5xx;
    if (other5xx) {
      $('service-error-text').textContent = `Service returned HTTP ${other5xx.code}. Use Refresh to retry.`;
    }
    $('hidden-notice').hidden = !showHidden;
    renderHealthSummary();
  }

  async function apiFetch(url, options = {}, errorKey = null) {
    options.headers = { ...getAuthHeaders(), ...options.headers };
    const resp = await fetch(url, options);
    if (errorKey) state.errors.delete(errorKey);

    if (resp.status === 401) {
      if (errorKey) state.errors.set(errorKey, { code: 401, message: 'Authentication required' });
      updateNotices();
      throw new Error('Authentication required');
    }
    if (!resp.ok && resp.headers.get('content-type')?.startsWith('text/plain')) {
      const msg = (await resp.text()).trim().replace(/^ERROR:\s*/, '');
      if (errorKey && resp.status >= 500) state.errors.set(errorKey, { code: resp.status, message: msg });
      updateNotices();
      throw new Error(msg || `HTTP ${resp.status}`);
    }
    if (resp.status === 502) {
      if (errorKey) state.errors.set(errorKey, { code: 502, message: 'Service unavailable' });
      updateNotices();
      throw new Error('Service unavailable');
    }
    if (resp.status >= 500) {
      if (errorKey) state.errors.set(errorKey, { code: resp.status, message: `HTTP ${resp.status}` });
      updateNotices();
      throw new Error(`Service unavailable (HTTP ${resp.status})`);
    }
    if (!resp.ok) {
      throw new Error(`HTTP ${resp.status}: ${resp.statusText}`);
    }
    updateNotices();
    return resp;
  }

  // ── Hash Routing ───────────────────────────────────────────────────

  function parseRoute() {
    const raw = window.location.hash.replace(/^#/, '');
    const params = new URLSearchParams(raw);
    let tab = params.get('tab') || 'overview';
    if (tab === 'help') tab = 'docs';
    if (!VALID_TABS.has(tab)) tab = 'overview';
    return {
      tab,
      item: params.get('item') || null,
      doc: params.get('doc') || null,
      section: params.get('section') || null
    };
  }

  function writeHash(tab, extra = {}, push = false) {
    const params = new URLSearchParams();
    params.set('tab', tab);
    for (const [k, v] of Object.entries(extra)) {
      if (v) params.set(k, v);
    }
    if (showHidden && window.location.hash.includes('hidden')) params.set('hidden', '');
    const next = `#${params.toString().replace(/hidden=$/, 'hidden')}`;
    if (window.location.hash !== next) {
      const target = `${window.location.pathname}${window.location.search}${next}`;
      if (push) history.pushState(null, '', target);
      else history.replaceState(null, '', target);
    }
  }

  function navigate(tab, opts = {}) {
    if (tab === 'help') tab = 'docs';
    if (!VALID_TABS.has(tab)) tab = 'overview';
    state.view = tab;
    if (tab === 'docs') {
      state.docSlug = opts.doc || null;
      state.docAnchor = opts.section || null;
    }

    if (opts.updateHash !== false) {
      const extra = tab === 'docs' ? { doc: state.docSlug, section: state.docAnchor } : { item: opts.item || null };
      writeHash(tab, extra, Boolean(opts.push));
    }

    VALID_TABS.forEach(t => {
      const panel = $(`panel-${t}`);
      if (panel) panel.hidden = t !== tab;
    });

    document.querySelectorAll('#primary-nav .nav-item').forEach(a => {
      if (a.dataset.tab === tab) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });

    const titles = {
      overview: 'Overview',
      settings: 'Settings',
      actions: 'Actions',
      upgrade: 'Updates & backup',
      docs: 'Help & Docs'
    };
    document.title = `${titles[tab]} · Firmware Config`;

    if (tab === 'docs' && window.U1Docs) {
      window.U1Docs.renderDocsView(state.docSlug, state.docAnchor, opts.missingAnchor || null);
    }

    if (opts.item) {
      requestAnimationFrame(() => revealItem(tab, opts.item));
    } else if (opts.focusHeading) {
      $(`panel-${tab}`)?.querySelector('h1')?.focus();
    }
  }

  function revealItem(tab, itemId) {
    if (tab === 'settings') {
      const s = findSetting(itemId);
      if (s && (state.selectedCategory !== 'all' || state.modifiedOnly)) {
        state.selectedCategory = 'all';
        state.modifiedOnly = false;
        renderSettings();
      }
      for (const [gk, g] of Object.entries(state.settings)) {
        if ((g.items || []).some(i => i.id === itemId)) {
          state.collapsedGroups.delete(gk);
          renderSettings();
          break;
        }
      }
    }
    const row = document.querySelector(`[data-setting-row="${CSS.escape(itemId)}"], [data-action-row="${CSS.escape(itemId)}"]`);
    if (row) {
      row.scrollIntoView({ behavior: 'smooth', block: 'center' });
      row.classList.add('row-highlight');
      row.focus?.({ preventScroll: true });
      setTimeout(() => row.classList.remove('row-highlight'), 1500);
    }
  }

  // ── Dialog Helpers ─────────────────────────────────────────────────

  function openDialog(dialog) {
    if (!dialog) return;
    if (typeof dialog.showModal === 'function') {
      if (!dialog.open) dialog.showModal();
    } else {
      dialog.setAttribute('open', '');
    }
    document.body.classList.add('modal-open');
  }

  function closeDialog(dialog) {
    if (!dialog) return;
    if (typeof dialog.close === 'function' && dialog.open) dialog.close();
    else dialog.removeAttribute('open');
    if (!document.querySelector('dialog[open]')) {
      document.body.classList.remove('modal-open');
    }
  }

  // ── Health Summary & Overview ──────────────────────────────────────

  function findStatusValue(sectionKey, labelRe) {
    const items = state.status[sectionKey]?.items || [];
    return items.find(i => labelRe.test(i.label))?.value || '';
  }

  function renderHealthSummary() {
    const host = $('health-summary');
    if (!host) return;
    const pills = [];
    if (state.errors.size > 0 && !Object.keys(state.status).length) {
      pills.push('<span class="health-pill err">Unavailable</span>');
    } else if (state.errors.size > 0) {
      pills.push('<span class="health-pill warn">Partial data</span>');
    } else if (state.lastRefreshAt) {
      const t = state.lastRefreshAt.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
      pills.push(`<span class="health-pill ok">Updated ${esc(t)}</span>`);
    }
    const protect = findSetting('protect_active_print');
    if (protect) {
      pills.push(protect.current === 'false'
        ? '<span class="health-pill warn">Print protection off</span>'
        : '<span class="health-pill">Print protection on</span>');
    }
    const preEol = findStatusValue('mmc', /pre-eol/i).split('\n')[0].trim();
    if (/urgent/i.test(preEol)) pills.push('<span class="health-pill err">eMMC urgent</span>');
    else if (/warning/i.test(preEol)) pills.push('<span class="health-pill warn">eMMC warning</span>');
    host.innerHTML = pills.join('');
  }

  function storeCopy(key, val) {
    state.copyValues.set(key, String(val ?? ''));
    return key;
  }

  function renderMetric(label, rawVal, keyPrefix, idx, extraHtml = '') {
    const hasVal = rawVal !== null && rawVal !== undefined && String(rawVal).trim() !== '';
    const copyKey = hasVal ? storeCopy(`${keyPrefix}:${idx}`, rawVal) : null;
    const copyBtn = copyKey
      ? `<button type="button" class="copy-btn" data-copy-key="${esc(copyKey)}" aria-label="Copy ${esc(label)}" title="Copy value">${svgIcon('i-copy', 'icon-sm')}</button>`
      : '<span></span>';
    return `<div class="metric">
      <dt>${esc(label)}</dt>
      <dd class="metric-value${hasVal ? '' : ' muted'}">${extraHtml || (hasVal ? esc(rawVal) : 'N/A')}</dd>
      <dd>${copyBtn}</dd>
    </div>`;
  }

  function renderWearMeter(val) {
    const m = String(val).match(/(\d{1,3})\s*%/);
    if (!m) return esc(val);
    const pct = Math.max(0, Math.min(100, Number(m[1])));
    const cls = pct >= 80 ? 'err' : (pct >= 60 ? 'warn' : '');
    return `<div class="metric-meter-wrap"><span>${esc(val)}</span><meter class="metric-meter ${cls}" min="0" max="100" value="${pct}" aria-label="${esc(val)}">${pct}%</meter></div>`;
  }

  function renderMemoryValue(label, val) {
    const ramM = String(val).match(RAM_RE);
    if (ramM) {
      const avail = Number(ramM[1]);
      const total = Number(ramM[2]);
      if (total > 0 && avail >= 0 && avail <= total) {
        const used = total - avail;
        const pct = Math.round((used / total) * 100);
        const cls = pct >= 88 ? 'err' : (pct >= 75 ? 'warn' : '');
        return `<div class="metric-meter-wrap"><span>${used} / ${total} MB used (${avail} MB free)</span><meter class="metric-meter ${cls}" min="0" max="${total}" value="${used}" aria-label="${esc(label)}: ${pct}% used">${pct}%</meter></div>`;
      }
    }
    const swapM = String(val).match(SWAP_RE);
    if (swapM) {
      const used = Number(swapM[1]);
      const total = Number(swapM[2]);
      if (total > 0 && used >= 0 && used <= total) {
        const pct = Math.round((used / total) * 100);
        return `<div class="metric-meter-wrap"><span>${used} / ${total} MB (${pct}%)</span><meter class="metric-meter" min="0" max="${total}" value="${used}" aria-label="${esc(label)}: ${pct}% used">${pct}%</meter></div>`;
      }
    }
    return esc(val);
  }

  function renderOverviewIdentity() {
    const dev = findStatusValue('version', /device name/i) || 'Snapmaker U1';
    const ver = findStatusValue('version', /^version$/i) || 'Unknown';
    const layer = findStatusValue('version', /active layer/i) || 'base';
    const base = findStatusValue('version', /^base$/i) || 'Unknown';
    const profile = findStatusValue('version', /^profile$/i) || 'extended';
    const slot = findStatusValue('version', /active firmware/i) || '';

    $('printer-meta').textContent = dev;
    $('machine-name').textContent = dev;
    $('rail-build-text').textContent = `${profile} · ${ver}`;

    const badges = [`<span class="badge badge-accent">${esc(profile)}</span>`];
    if (slot) badges.push(`<span class="badge badge-count">Slot ${esc(slot)}</span>`);
    $('machine-profile').innerHTML = badges.join('');

    const layerDisplay = layer === 'base' ? 'Base image' : layer;
    $('firmware-strip').innerHTML = `
      <div><dt>Firmware</dt><dd>${esc(ver)}</dd></div>
      <div><dt>Extended layer</dt><dd>${esc(layerDisplay)}</dd></div>
      <div><dt>Base firmware</dt><dd>${esc(base)}</dd></div>
    `;

    $('installed-versions').innerHTML = `
      <dl class="version-strip">
        <div><dt>Installed firmware</dt><dd>${esc(ver)}</dd></div>
        <div><dt>Active layer</dt><dd>${esc(layerDisplay)}</dd></div>
        <div><dt>Base firmware</dt><dd>${esc(base)}</dd></div>
      </dl>`;
  }

  function renderTelemetry() {
    const container = $('status-container');
    const entries = Object.entries(state.status).filter(([, sec]) => !sec.hidden || showHidden);
    if (!entries.length) {
      container.innerHTML = '<div class="empty-state span-full"><h3>No status data</h3><p>Status collectors did not return any values.</p></div>';
      return;
    }

    const handled = new Set();
    const cards = [];

    // System card (version metadata + mmc uptime/load/cpu)
    const sysItems = [];
    if (state.status.version) {
      handled.add('version');
      for (const item of state.status.version.items || []) {
        if (/^(device name|version|active layer|base|profile|active firmware)$/i.test(item.label)) continue;
        sysItems.push(item);
      }
    }
    const mmcStorageItems = [];
    if (state.status.mmc) {
      handled.add('mmc');
      for (const item of state.status.mmc.items || []) {
        if (/pre-eol|life time|emmc|storage|wear/i.test(item.label)) mmcStorageItems.push(item);
        else sysItems.push(item);
      }
    }
    if (sysItems.length) {
      cards.push(`<article class="card telemetry-card" data-status-group="system">
        <header class="card-heading"><div class="card-heading-left">${svgIcon('i-chip', 'icon-sm')}<h2>System</h2></div></header>
        <dl class="metric-list">${sysItems.map((it, i) => renderMetric(it.label, it.value, 'sys', i)).join('')}</dl>
      </article>`);
    }

    // Network card (hostname, wlan, eth)
    const netParts = [];
    for (const key of ['hostname', 'wlan', 'eth']) {
      if (!state.status[key] || (state.status[key].hidden && !showHidden)) continue;
      handled.add(key);
      const items = state.status[key].items || [];
      if (!items.length) continue;
      const subTitle = state.status[key].title || key;
      const showSub = !(items.length === 1 && subTitle.toLowerCase() === String(items[0].label || '').toLowerCase());
      netParts.push((showSub ? `<div class="metric-subhead">${esc(subTitle)}</div>` : '') +
        `<dl class="metric-list">${items.map((it, i) => renderMetric(it.label, it.value, key, i)).join('')}</dl>`);
    }
    if (netParts.length) {
      cards.push(`<article class="card telemetry-card" data-status-group="network">
        <header class="card-heading"><div class="card-heading-left">${svgIcon('i-network', 'icon-sm')}<h2>Network</h2></div></header>
        ${netParts.join('')}
      </article>`);
    }

    // Storage card (eMMC)
    if (mmcStorageItems.length) {
      cards.push(`<article class="card telemetry-card" data-status-group="storage">
        <header class="card-heading"><div class="card-heading-left">${svgIcon('i-storage', 'icon-sm')}<h2>Storage</h2></div></header>
        <dl class="metric-list">${mmcStorageItems.map((it, i) => {
          const val = String(it.value ?? '');
          let html = '';
          if (/pre-eol/i.test(it.label)) {
            const first = val.split('\n')[0].trim();
            if (/^normal/i.test(first)) html = `<span class="badge badge-success">${esc(first)}</span>`;
            else if (/warning/i.test(first)) html = `<span class="badge badge-idle">${esc(first)}</span>`;
            else if (/urgent/i.test(first)) html = `<span class="badge badge-danger">${esc(first)}</span>`;
          } else if (/life time/i.test(it.label) && val.includes('%')) {
            html = renderWearMeter(val);
          }
          return renderMetric(it.label, it.value, 'mmc', i, html);
        }).join('')}</dl>
      </article>`);
    }

    // Memory card
    if (state.status.memory && (!state.status.memory.hidden || showHidden)) {
      handled.add('memory');
      const mainItems = [];
      const extItems = [];
      for (const it of state.status.memory.items || []) {
        if (/^ext\//i.test(it.label)) extItems.push(it);
        else mainItems.push(it);
      }
      const extHtml = extItems.length
        ? `<details class="metric-details"><summary>Service memory details (${extItems.length})</summary><dl class="metric-list">${extItems.map((it, i) => renderMetric(it.label, it.value, 'mem-ext', i)).join('')}</dl></details>`
        : '';
      cards.push(`<article class="card telemetry-card" data-status-group="memory">
        <header class="card-heading"><div class="card-heading-left">${svgIcon('i-memory', 'icon-sm')}<h2>Memory</h2></div></header>
        <dl class="metric-list">${mainItems.map((it, i) => renderMetric(it.label, it.value, 'mem', i, renderMemoryValue(it.label, it.value || ''))).join('')}</dl>
        ${extHtml}
      </article>`);
    }

    // Any additional overlay-provided status groups
    for (const [key, section] of entries) {
      if (handled.has(key)) continue;
      cards.push(`<article class="card telemetry-card" data-status-group="${esc(key)}">
        <header class="card-heading"><div class="card-heading-left">${svgIcon('i-info', 'icon-sm')}<h2>${esc(section.title || key)}</h2></div></header>
        <dl class="metric-list">${(section.items || []).map((it, i) => renderMetric(it.label, it.value, key, i)).join('')}</dl>
      </article>`);
    }

    container.innerHTML = cards.join('');
  }

  function renderQuickLinks() {
    const container = $('links-container');
    if (!state.links.length) {
      container.innerHTML = '<div class="empty-state"><p>No quick links available for the current configuration.</p></div>';
      return;
    }
    container.innerHTML = state.links.map(link => {
      const href = safeUrl(link.url);
      if (!href) return '';
      const mappedIcon = LINK_ICONS[href];
      const iconHtml = mappedIcon ? svgIcon(mappedIcon, 'icon-sm') : esc(link.icon || '↗');
      return `<a class="launcher" href="${esc(href)}" target="_blank" rel="noopener">
        <span class="launcher-icon" aria-hidden="true">${iconHtml}</span>
        <span class="launcher-label">${esc(link.label)}</span>
        ${svgIcon('i-external', 'launcher-arrow')}
        <span class="sr-only">Opens in a new tab</span>
      </a>`;
    }).join('');
  }

  // ── Actions & Quick Actions Rendering ──────────────────────────────

  function actionVerb(action) {
    if (ACTION_VERBS[action.id]) return ACTION_VERBS[action.id];
    if (/restart/i.test(action.id)) return 'Restart';
    if (/reboot/i.test(action.id)) return 'Reboot';
    if (/collect|export/i.test(action.id)) return 'Export';
    if (/check/i.test(action.id)) return 'Check';
    if (/install|upgrade/i.test(action.id)) return 'Install';
    if (/rollback/i.test(action.id)) return 'Rollback';
    return 'Run';
  }

  function renderActionRow(action, groupKey) {
    const isDanger = DANGER_GROUPS.has(groupKey) && action.id !== 'export-extended-config';
    const isExport = action.id === 'export-extended-config';
    const btnClass = isDanger ? 'btn-danger-tonal' : (isExport ? 'btn-secondary' : 'btn-tonal');
    const helpBtn = action.help_url
      ? `<button type="button" class="help-trigger" data-help-url="${esc(action.help_url)}" aria-label="Help for ${esc(action.label)}" aria-haspopup="dialog">?</button>`
      : '';
    const badges = [];
    if (action.block_while_printing) badges.push('<span class="badge badge-idle">Idle only</span>');
    const meta = badges.length ? `<div class="row-meta">${badges.join('')}</div>` : '';

    return `<article class="action-row" data-action-row="${esc(action.id)}" tabindex="-1">
      <div class="row-main">
        <div class="row-heading">
          <h3>${esc(action.label)}</h3>
          ${helpBtn}
        </div>
        ${action.description ? `<p class="row-description">${formatRichText(action.description)}</p>` : ''}
        ${meta}
      </div>
      <div class="row-control">
        <button type="button" class="btn ${btnClass}" data-run-action="${esc(action.id)}">${esc(actionVerb(action))}</button>
      </div>
    </article>`;
  }

  function renderQuickActions() {
    const entries = Object.entries(state.quickActions).filter(([, g]) => visibleActionsOf(g).length > 0);
    const overviewCard = $('quick-actions-card');
    const overviewHost = $('quick-actions-container');
    const upgradeCard = $('upgrade-quick-actions-card');
    const upgradeHost = $('upgrade-quick-actions-container');
    const allItems = entries.flatMap(([gk, g]) => visibleActionsOf(g).map(a => ({ a, gk })));

    const installableCount = allItems.filter(({ a }) => /(install|upgrade)$/i.test(a.id) && !/check/i.test(a.id)).length;
    const updBadge = $('count-updates');
    updBadge.hidden = installableCount === 0;
    updBadge.textContent = String(installableCount);

    if (!allItems.length) {
      overviewCard.hidden = true;
      upgradeCard.hidden = true;
      return;
    }

    const overviewItems = allItems.slice(0, 3);
    overviewCard.hidden = false;
    overviewHost.innerHTML = overviewItems.map(({ a, gk }) => renderActionRow(a, gk)).join('');
    $('quick-actions-more').hidden = allItems.length <= 3;

    upgradeCard.hidden = false;
    upgradeHost.innerHTML = allItems.map(({ a, gk }) => renderActionRow(a, gk)).join('');
  }

  function renderActions() {
    const container = $('actions-container');
    const entries = Object.entries(state.actions).filter(([, g]) => visibleActionsOf(g).length > 0);
    if (!entries.length) {
      container.innerHTML = '<div class="empty-state"><h3>No actions available</h3><p>No actions matched the current configuration.</p></div>';
      return;
    }

    const routine = entries.filter(([gk]) => !DANGER_GROUPS.has(gk));
    const risky = entries.filter(([gk]) => DANGER_GROUPS.has(gk));

    function groupHtml([groupKey, group]) {
      const items = visibleActionsOf(group);
      const cls = groupKey === 'recovery' ? ' group-warning' : (groupKey === 'system' ? ' group-danger' : '');
      return `<section class="group-card${cls}" data-action-group="${esc(groupKey)}">
        <div class="group-header-static">
          <div class="group-header-left">
            <h2 class="group-title">${esc(group.label || groupKey)}</h2>
            <span class="badge badge-count">${items.length}</span>
          </div>
        </div>
        <div class="group-body">${items.map(a => renderActionRow(a, groupKey)).join('')}</div>
      </section>`;
    }

    let html = routine.map(groupHtml).join('');
    if (risky.length) {
      html += `<div class="actions-region-sep" role="note">${svgIcon('i-warning', 'icon-sm')}<span><strong>Recovery and system actions</strong> can restart the printer, interrupt prints, or reset configuration. Review descriptions before running.</span></div>`;
      html += risky.map(groupHtml).join('');
    }
    container.innerHTML = html;
  }

  // ── Settings & RFID Holder Map ─────────────────────────────────────

  function renderHolderMap(setting) {
    const current = String(setting.current || '');
    if (!/^[0-3](,[0-3]){3}$/.test(current) || new Set(current.split(',')).size !== 4) {
      return '<div class="holder-map"><div class="error-state">Could not read the RFID holder mapping. Refresh to try again.</div></div>';
    }
    const heads = current.split(',').map(Number);
    const helpBtn = `<button type="button" class="help-trigger" data-help-url="${esc(setting.help_url || 'https://snapmakeru1-extended-firmware.pages.dev/design/rfid.html#rfid-holder-mapping')}" aria-label="Help for RFID holder mapping" aria-haspopup="dialog">?</button>`;
    return `<section class="holder-map" data-holder-map data-setting-row="rfid_holder_mapping" tabindex="-1" aria-labelledby="holder-map-title">
      <header class="row-heading">
        <h3 id="holder-map-title">RFID holder mapping</h3>
        <span class="badge badge-idle">Idle only</span>
        <span class="badge badge-restart">Restarts Klipper</span>
        ${helpBtn}
      </header>
      <p class="holder-map-desc" id="holder-instructions">Front view, facing the touchscreen. Select two spool holders to swap their assigned toolheads.</p>
      <div class="holder-axes" aria-hidden="true"><span>Left side</span><span>Right side</span></div>
      <div class="holder-grid" role="group" aria-describedby="holder-instructions">
        ${DISPLAY_ORDER.map(idx => `<button class="holder-tile" type="button" data-holder="${idx}" data-toolhead="${heads[idx]}" aria-pressed="false">
          <span class="holder-position">Holder ${idx + 1} · ${esc(HOLDERS[idx].label)}</span>
          <span class="holder-body">
            <span class="holder-channel">T${heads[idx]}</span>
            <strong class="holder-head">Toolhead ${heads[idx] + 1}</strong>
          </span>
        </button>`).join('')}
      </div>
      <div class="holder-footer">
        <output class="holder-preview" aria-live="polite"></output>
        <button type="button" class="btn btn-secondary btn-sm" data-clear-swap disabled>Clear</button>
        <button type="button" class="btn btn-primary btn-sm" data-apply-swap disabled>Apply swap</button>
      </div>
    </section>`;
  }

  function setupHolderMaps(root) {
    const setting = findSetting('rfid_holder_mapping');
    if (!setting) return;
    root.querySelectorAll('[data-holder-map]').forEach(panel => {
      const heads = String(setting.current).split(',').map(Number);
      const tiles = [...panel.querySelectorAll('[data-holder]')];
      const preview = panel.querySelector('.holder-preview');
      const clear = panel.querySelector('[data-clear-swap]');
      const apply = panel.querySelector('[data-apply-swap]');
      let selected = [];

      function update() {
        tiles.forEach(t => t.setAttribute('aria-pressed', String(selected.includes(Number(t.dataset.holder)))));
        const ready = selected.length === 2;
        clear.disabled = selected.length === 0;
        apply.disabled = !ready;
        if (ready) {
          const [a, b] = selected;
          preview.textContent = `Holder ${a + 1} → T${heads[b]} (Toolhead ${heads[b] + 1}) · Holder ${b + 1} → T${heads[a]} (Toolhead ${heads[a] + 1})`;
        } else {
          preview.textContent = selected.length ? 'Select one more holder to preview swap.' : '';
        }
      }

      tiles.forEach(tile => {
        tile.addEventListener('click', () => {
          const idx = Number(tile.dataset.holder);
          if (selected.includes(idx)) selected = selected.filter(h => h !== idx);
          else if (selected.length === 2) selected = [idx];
          else selected.push(idx);
          update();
        });
      });

      clear.addEventListener('click', () => { selected = []; update(); });

      apply.addEventListener('click', () => {
        const option = [...selected].sort((a, b) => a - b).map(i => HOLDERS[i].id).join('_');
        if (!Object.hasOwn(setting.options || {}, option)) return;
        showConfirmModal({
          title: 'Apply holder swap',
          message: `${preview.textContent}\n\nKlipper restarts when you apply this swap. Apply only when the printer is idle.`,
          diffFrom: currentMappingLabel(heads),
          diffTo: option.replace(/_/g, ' ↔ '),
          confirmLabel: 'Apply swap',
          helpUrl: setting.help_url || 'https://snapmakeru1-extended-firmware.pages.dev/design/rfid.html#rfid-holder-mapping',
          onConfirm: () => {
            for (const b of [...tiles, clear, apply]) b.disabled = true;
            doUpdateSetting(setting.id, option);
          }
        });
      });
    });
  }

  function currentMappingLabel(heads) {
    return heads.map((h, i) => `H${i + 1}:T${h}`).join(' ');
  }

  function renderSettingRow(setting) {
    if (setting.id === 'rfid_holder_mapping') return renderHolderMap(setting);

    const visibleOpts = Object.entries(setting.options || {})
      .filter(([optKey, optVal]) => !optVal.hidden || optKey === setting.current || showHidden);

    const isMod = isSettingModified(setting);
    const allBlocked = Boolean(setting.block_while_printing);
    const someBlocked = !allBlocked && settingIsBlocked(setting);
    const consequence = SETTING_CONSEQUENCES[setting.id] || null;
    const hasCurrentInputs = Boolean(setting.options?.[setting.current]?.inputs?.length);

    const helpBtn = setting.help_url
      ? `<button type="button" class="help-trigger" data-help-url="${esc(setting.help_url)}" aria-label="Help for ${esc(setting.label)}" aria-haspopup="dialog">?</button>`
      : `<button type="button" class="help-trigger" data-help-doc="firmware_config" data-help-section="settings" aria-label="Help for ${esc(setting.label)}" aria-haspopup="dialog">?</button>`;

    const meta = [];
    if (isMod) {
      meta.push('<span class="badge badge-modified">Modified</span>');
      meta.push(`<span class="default-hint">Default: ${esc(getOptionLabel(setting, setting.default))}</span>`);
    }
    if (allBlocked) meta.push('<span class="badge badge-idle">Idle only</span>');
    else if (someBlocked) meta.push('<span class="badge badge-idle">Some changes require idle</span>');
    if (consequence) meta.push(`<span class="badge badge-restart">${esc(consequence)}</span>`);

    const useSegmented = visibleOpts.length === 2 && visibleOpts.every(([, o]) => String(o.label).length <= 18);
    let controlHtml;
    if (useSegmented) {
      controlHtml = `<fieldset class="seg-control" data-setting-group="${esc(setting.id)}">
        <legend class="sr-only">${esc(setting.label)}</legend>
        ${visibleOpts.map(([optKey, optVal]) => `<label class="seg-option">
          <input type="radio" name="setting-${esc(setting.id)}" data-setting-id="${esc(setting.id)}" data-prev-value="${esc(setting.current)}" value="${esc(optKey)}"${optKey === setting.current ? ' checked' : ''}>
          <span>${esc(optVal.label)}</span>
        </label>`).join('')}
      </fieldset>`;
    } else {
      const known = visibleOpts.some(([k]) => k === setting.current);
      const unknownOpt = !known && setting.current !== undefined && setting.current !== ''
        ? `<option value="${esc(setting.current)}" selected disabled>${esc(setting.current)} (unknown)</option>`
        : '';
      const optsHtml = unknownOpt + visibleOpts.map(([optKey, optVal]) =>
        `<option value="${esc(optKey)}"${optKey === setting.current ? ' selected' : ''}>${esc(optVal.label)}</option>`
      ).join('');
      controlHtml = `<div class="select-wrap">
        <select class="select" aria-label="${esc(setting.label)}" data-setting-id="${esc(setting.id)}" data-prev-value="${esc(setting.current)}">${optsHtml}</select>
        ${svgIcon('i-chevron', 'select-arrow')}
      </div>`;
    }

    if (hasCurrentInputs) {
      controlHtml += `<button type="button" class="btn btn-secondary btn-sm" data-edit-setting="${esc(setting.id)}">Edit</button>`;
    }

    return `<article class="setting-row" id="setting-${esc(setting.id)}" data-setting-row="${esc(setting.id)}" data-modified="${isMod}" tabindex="-1">
      <div class="row-main">
        <div class="row-heading">
          <h3>${esc(setting.label)}</h3>
          ${helpBtn}
        </div>
        ${setting.description ? `<p class="row-description">${formatRichText(setting.description)}</p>` : ''}
        ${meta.length ? `<div class="row-meta">${meta.join('')}</div>` : ''}
      </div>
      <div class="row-control">${controlHtml}</div>
    </article>`;
  }

  function renderSettingsFilterBar() {
    const entries = Object.entries(state.settings).filter(([, g]) => visibleSettingsOf(g).length > 0);
    let total = 0;
    let totalMod = 0;
    const chips = entries.map(([gk, g]) => {
      const items = visibleSettingsOf(g);
      total += items.length;
      const modCount = items.filter(isSettingModified).length;
      totalMod += modCount;
      return `<button type="button" class="pill" data-category="${esc(gk)}" aria-pressed="${state.selectedCategory === gk}">
        ${modCount ? '<span class="pill-dot" aria-hidden="true"></span>' : ''}
        <span>${esc(g.label || gk)}</span>
        <span class="pill-count">${items.length}</span>
      </button>`;
    });

    $('settings-categories').innerHTML = `<button type="button" class="pill" data-category="all" aria-pressed="${state.selectedCategory === 'all'}">
      <span>All</span><span class="pill-count">${total}</span>
    </button>` + chips.join('');

    $('category-select').innerHTML = `<option value="all">All categories (${total})</option>` +
      entries.map(([gk, g]) => `<option value="${esc(gk)}"${state.selectedCategory === gk ? ' selected' : ''}>${esc(g.label || gk)} (${visibleSettingsOf(g).length})</option>`).join('');

    $('modified-count').textContent = String(totalMod);
    $('modified-toggle').setAttribute('aria-pressed', String(state.modifiedOnly));
    $('settings-summary').textContent = total ? `${total} settings · ${totalMod} modified` : '';
    $('settings-filter-bar').hidden = entries.length === 0;
  }

  function renderSettings() {
    renderSettingsFilterBar();
    const container = $('settings-container');
    const entries = Object.entries(state.settings).filter(([gk, g]) => {
      if (state.selectedCategory !== 'all' && state.selectedCategory !== gk) return false;
      return visibleSettingsOf(g).some(s => !state.modifiedOnly || isSettingModified(s));
    });

    if (!entries.length) {
      container.innerHTML = state.modifiedOnly
        ? '<div class="empty-state"><h3>No modified settings</h3><p>Every visible setting in this view matches its default value.</p><button type="button" class="btn btn-secondary" data-reset-filters>Clear filters</button></div>'
        : '<div class="empty-state"><h3>No settings available</h3><p>No settings were returned by the server.</p></div>';
      return;
    }

    const collapsible = state.selectedCategory === 'all' && !state.modifiedOnly;
    container.innerHTML = entries.map(([gk, g]) => {
      const items = visibleSettingsOf(g).filter(s => !state.modifiedOnly || isSettingModified(s));
      const modCount = items.filter(isSettingModified).length;
      const isCollapsed = collapsible && state.collapsedGroups.has(gk);
      const header = collapsible
        ? `<button type="button" class="group-header" data-toggle-group="${esc(gk)}" aria-expanded="${!isCollapsed}" aria-controls="group-${esc(gk)}">
            <span class="group-header-left">
              <span class="group-title">${esc(g.label || gk)}</span>
              <span class="badge badge-count">${items.length}</span>
              ${modCount ? `<span class="badge badge-modified">${modCount} modified</span>` : ''}
            </span>
            ${svgIcon('i-chevron', 'group-chevron')}
          </button>`
        : `<div class="group-header-static">
            <span class="group-header-left">
              <span class="group-title">${esc(g.label || gk)}</span>
              <span class="badge badge-count">${items.length}</span>
              ${modCount ? `<span class="badge badge-modified">${modCount} modified</span>` : ''}
            </span>
          </div>`;
      return `<section class="group-card${isCollapsed ? ' collapsed' : ''}" data-group-card="${esc(gk)}">
        <h2>${header}</h2>
        <div id="group-${esc(gk)}" class="group-body">${items.map(renderSettingRow).join('')}</div>
      </section>`;
    }).join('');

    setupHolderMaps(container);
  }

  function updateNavCounts() {
    let sCount = 0;
    for (const g of Object.values(state.settings)) sCount += visibleSettingsOf(g).length;
    let aCount = 0;
    for (const g of Object.values(state.actions)) aCount += visibleActionsOf(g).length;
    $('count-settings').hidden = sCount === 0;
    $('count-settings').textContent = String(sCount);
    $('count-actions').hidden = aCount === 0;
    $('count-actions').textContent = String(aCount);
  }

  // ── Data Loading ───────────────────────────────────────────────────

  function rebuildAllActions() {
    const map = new Map();
    for (const src of [state.quickActions, state.actions]) {
      for (const g of Object.values(src)) {
        for (const a of g.items || []) {
          if (!map.has(a.id)) map.set(a.id, a);
        }
      }
    }
    state.allActions = [...map.values()];
  }

  async function refreshAll() {
    state.activeRefresh?.abort();
    const ctrl = new AbortController();
    state.activeRefresh = ctrl;
    const { signal } = ctrl;
    const timeout = setTimeout(() => ctrl.abort(), 30000);

    const refreshBtn = $('refresh-btn');
    refreshBtn.disabled = true;
    const icon = refreshBtn.querySelector('.refresh-icon');
    icon.innerHTML = '<span class="spinner"></span>';

    const settingsTask = apiFetch('api/settings', { signal, cache: 'no-store' }, 'settings')
      .then(r => r.json())
      .then(data => {
        if (signal !== state.activeRefresh?.signal) return false;
        state.settings = data;
        if (state.selectedCategory !== 'all' && !Object.hasOwn(data, state.selectedCategory)) {
          state.selectedCategory = 'all';
        }
        const restoreSetting = data.web?.items?.find(s => s.id === 'config_restore');
        $('config-backup-card').hidden = restoreSetting?.current !== 'true';
        renderSettings();
        updateNavCounts();
        renderHealthSummary();
        return true;
      })
      .catch(e => {
        if (signal === state.activeRefresh?.signal) {
          $('settings-filter-bar').hidden = true;
          $('settings-container').innerHTML = `<div class="error-state">Failed to load settings: ${esc(e.message)}</div>`;
        }
        return false;
      });

    const statusTask = apiFetch('api/status', { signal }, 'status')
      .then(r => r.json())
      .then(data => {
        if (signal !== state.activeRefresh?.signal) return;
        state.status = data;
        state.lastRefreshAt = new Date();
        $('last-refresh').textContent = `Updated ${state.lastRefreshAt.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`;
        renderOverviewIdentity();
        renderTelemetry();
        renderHealthSummary();
      })
      .catch(e => {
        if (signal === state.activeRefresh?.signal) {
          $('status-container').innerHTML = `<div class="error-state span-full">Failed to load status: ${esc(e.message)}</div>`;
        }
      });

    const linksTask = apiFetch('api/links', { signal }, 'links')
      .then(r => r.json())
      .then(data => {
        if (signal !== state.activeRefresh?.signal) return;
        state.links = data;
        renderQuickLinks();
      })
      .catch(e => {
        if (signal === state.activeRefresh?.signal) {
          $('links-container').innerHTML = `<div class="error-state">Failed to load quick links: ${esc(e.message)}</div>`;
        }
      });

    const quickTask = apiFetch('api/quick-actions', { signal }, 'quick-actions')
      .then(r => r.json())
      .then(data => {
        if (signal !== state.activeRefresh?.signal) return;
        state.quickActions = data;
        rebuildAllActions();
        renderQuickActions();
      })
      .catch(e => {
        if (signal === state.activeRefresh?.signal) {
          $('quick-actions-card').hidden = false;
          $('quick-actions-container').innerHTML = `<div class="error-state">Failed to load quick actions: ${esc(e.message)}</div>`;
        }
      });

    const actionsTask = apiFetch('api/actions', { signal }, 'actions')
      .then(r => r.json())
      .then(data => {
        if (signal !== state.activeRefresh?.signal) return;
        state.actions = data;
        rebuildAllActions();
        renderActions();
        updateNavCounts();
      })
      .catch(e => {
        if (signal === state.activeRefresh?.signal) {
          $('actions-container').innerHTML = `<div class="error-state">Failed to load actions: ${esc(e.message)}</div>`;
        }
      });

    await Promise.allSettled([settingsTask, statusTask, linksTask, quickTask, actionsTask]);
    clearTimeout(timeout);
    if (ctrl === state.activeRefresh) {
      refreshBtn.disabled = false;
      icon.innerHTML = svgIcon('i-refresh', 'icon-sm');
    }
    return settingsTask;
  }

  // ── Command Palette Search ─────────────────────────────────────────

  function openSearch(scope = 'all') {
    state.searchScope = scope;
    document.querySelectorAll('[data-search-scope]').forEach(b => {
      b.setAttribute('aria-pressed', String(b.dataset.searchScope === scope));
    });
    openDialog($('search-panel'));
    const input = $('search-input');
    input.focus();
    input.select();
    runSearch();
  }

  function closeSearch() {
    closeDialog($('search-panel'));
  }

  function highlightEl(text, query) {
    const span = document.createElement('span');
    if (!query) { span.textContent = text; return span; }
    const low = text.toLowerCase();
    const ql = query.toLowerCase();
    const pos = low.indexOf(ql);
    if (pos === -1) { span.textContent = text; return span; }
    if (pos > 0) span.appendChild(document.createTextNode(text.slice(0, pos)));
    const mark = document.createElement('mark');
    mark.className = 'palette-mark';
    mark.textContent = text.slice(pos, pos + ql.length);
    span.appendChild(mark);
    if (pos + ql.length < text.length) span.appendChild(document.createTextNode(text.slice(pos + ql.length)));
    return span;
  }

  async function runSearch() {
    const raw = $('search-input').value;
    const q = raw.trim().toLowerCase();
    $('search-clear').hidden = !raw;
    const scope = state.searchScope;
    const results = [];

    if (!q) {
      const views = [
        ['overview', 'Overview', 'Identity, health, links, and telemetry'],
        ['settings', 'Settings', 'Firmware options and Klipper tweaks'],
        ['actions', 'Actions', 'Diagnostics, services, and recovery'],
        ['upgrade', 'Updates & backup', 'Modular layer, images, and restore'],
        ['docs', 'Help & Docs', 'Offline firmware documentation']
      ];
      if (scope === 'all') {
        views.forEach(([id, title, sub]) => results.push({ kind: 'view', id, title, group: 'Navigate', sub, meta: '' }));
      }
      if (scope === 'all' || scope === 'setting') {
        for (const [gk, g] of Object.entries(state.settings)) {
          for (const s of visibleSettingsOf(g)) {
            if (isSettingModified(s)) {
              results.push({ kind: 'setting', id: s.id, title: s.label, group: `Modified · ${g.label || gk}`, sub: s.description || '', meta: getOptionLabel(s, s.current) });
            }
          }
        }
      }
      renderSearchList(results.slice(0, 30), '');
      return;
    }

    if (scope === 'all' || scope === 'setting') {
      for (const [gk, g] of Object.entries(state.settings)) {
        const gLabel = g.label || gk;
        for (const s of visibleSettingsOf(g)) {
          const hay = `${s.label} ${s.id} ${s.description || ''} ${gLabel} ${Object.values(s.options || {}).map(o => o.label).join(' ')}`.toLowerCase();
          if (hay.includes(q)) {
            const score = s.label.toLowerCase() === q ? 100 : (s.label.toLowerCase().startsWith(q) ? 80 : (s.label.toLowerCase().includes(q) ? 60 : 25));
            results.push({ kind: 'setting', id: s.id, title: s.label, group: `Settings / ${gLabel}`, sub: s.description || '', meta: getOptionLabel(s, s.current), score });
          }
        }
      }
    }

    if (scope === 'all' || scope === 'action') {
      const seen = new Set();
      for (const src of [state.quickActions, state.actions]) {
        for (const [gk, g] of Object.entries(src)) {
          const gLabel = g.label || gk;
          for (const a of visibleActionsOf(g)) {
            if (seen.has(a.id)) continue;
            seen.add(a.id);
            const hay = `${a.label} ${a.id} ${a.description || ''} ${gLabel}`.toLowerCase();
            if (hay.includes(q)) {
              const score = a.label.toLowerCase().includes(q) ? 65 : 25;
              results.push({ kind: 'action', id: a.id, title: a.label, group: `Actions / ${gLabel}`, sub: a.description || '', meta: actionVerb(a), score, isQuick: src === state.quickActions });
            }
          }
        }
      }
    }

    results.sort((a, b) => (b.score || 0) - (a.score || 0));
    state.searchSelected = 0;
    renderSearchList(results.slice(0, 40), raw.trim());

    if ((scope === 'all' || scope === 'doc') && window.U1Docs) {
      try {
        const docHits = await window.U1Docs.searchDocs(q, scope === 'doc' ? 12 : 5);
        if ($('search-input').value.trim().toLowerCase() !== q) return;
        const merged = [...results, ...docHits.map(d => ({
          kind: 'doc',
          id: d.id,
          section: d.section,
          title: d.title,
          group: `Docs · ${d.group}`,
          sub: d.snippet || '',
          meta: 'Article',
          score: d.score
        }))];
        merged.sort((a, b) => (b.score || 0) - (a.score || 0));
        renderSearchList(merged.slice(0, 40), raw.trim());
      } catch { /* docs unavailable; keep settings/actions results */ }
    }
  }

  function renderSearchList(list, query) {
    state.searchResults = list;
    if (state.searchSelected >= list.length) state.searchSelected = 0;
    $('search-count').textContent = list.length ? `${list.length} result${list.length === 1 ? '' : 's'}` : (query ? `No matches for "${query}"` : '');
    const host = $('search-results');
    host.replaceChildren();
    list.forEach((item, idx) => {
      const opt = document.createElement('div');
      opt.className = 'palette-option';
      opt.setAttribute('role', 'option');
      opt.id = `sr-${idx}`;
      opt.setAttribute('aria-selected', String(idx === state.searchSelected));
      const main = document.createElement('div');
      main.className = 'palette-option-main';
      const title = document.createElement('div');
      title.className = 'palette-option-title';
      title.appendChild(highlightEl(item.title, query));
      const sub = document.createElement('div');
      sub.className = 'palette-option-sub';
      sub.textContent = item.sub ? `${item.group} — ${item.sub}` : item.group;
      main.appendChild(title);
      main.appendChild(sub);
      const meta = document.createElement('span');
      meta.className = 'palette-option-meta';
      meta.textContent = item.meta || '';
      opt.appendChild(main);
      opt.appendChild(meta);
      opt.addEventListener('click', () => activateSearchResult(idx));
      host.appendChild(opt);
    });
  }

  function activateSearchResult(idx) {
    const item = state.searchResults[idx];
    if (!item) return;
    closeSearch();
    if (item.kind === 'view') {
      navigate(item.id, { push: true, focusHeading: true });
    } else if (item.kind === 'setting') {
      navigate('settings', { item: item.id, push: true });
    } else if (item.kind === 'action') {
      navigate(item.isQuick ? 'upgrade' : 'actions', { item: item.id, push: true });
    } else if (item.kind === 'doc' && window.U1Docs) {
      window.U1Docs.openDrawer(item.id, item.section || null, $('search-launch'));
    }
  }

  // ── Confirm Modal ──────────────────────────────────────────────────

  function renderConfirmInputs(inputs) {
    const wrap = $('confirm-input-wrap');
    if (!inputs || !inputs.length) {
      wrap.hidden = true;
      wrap.innerHTML = '';
      return;
    }
    wrap.innerHTML = inputs.map(inp => `<div>
      <label class="field-label" for="cfi-${esc(inp.name)}">${esc(inp.label || inp.name)}</label>
      <input type="text" class="input" id="cfi-${esc(inp.name)}" name="${esc(inp.name)}"
        placeholder="${esc(inp.placeholder || '')}"
        data-regex="${esc(inp.regex || '')}"
        data-optional="${inp.optional ? 'true' : 'false'}">
      <div class="field-error" id="cfe-${esc(inp.name)}"></div>
    </div>`).join('');
    wrap.querySelectorAll('input').forEach(el => el.addEventListener('input', validateConfirmInputs));
    wrap.hidden = false;
  }

  function validateConfirmInputs() {
    const wrap = $('confirm-input-wrap');
    if (wrap.hidden) { $('confirm-btn').disabled = false; return true; }
    let valid = true;
    wrap.querySelectorAll('input[name]').forEach(field => {
      const errEl = $('cfe-' + field.name);
      const val = field.value.trim();
      const rx = field.dataset.regex;
      if (!val) {
        if (field.dataset.optional !== 'true') { valid = false; field.setAttribute('aria-invalid', 'true'); }
        else field.removeAttribute('aria-invalid');
        if (errEl) errEl.textContent = '';
      } else if (rx) {
        try {
          if (!new RegExp(`^(?:${rx})$`).test(val)) {
            valid = false;
            field.setAttribute('aria-invalid', 'true');
            if (errEl) errEl.textContent = 'Invalid format';
          } else {
            field.removeAttribute('aria-invalid');
            if (errEl) errEl.textContent = '';
          }
        } catch {
          valid = false;
          if (errEl) errEl.textContent = 'Invalid validation pattern';
        }
      } else {
        field.removeAttribute('aria-invalid');
        if (errEl) errEl.textContent = '';
      }
    });
    $('confirm-btn').disabled = !valid;
    return valid;
  }

  function showConfirmModal(opts) {
    $('confirm-title').textContent = opts.title || 'Confirm change';
    $('confirm-message').innerHTML = formatRichText(opts.message || '');
    const diff = $('confirm-diff');
    if (opts.diffFrom !== undefined && opts.diffTo !== undefined) {
      diff.hidden = false;
      diff.innerHTML = `<div class="diff-side"><span class="diff-label">Current</span><span class="diff-val">${esc(opts.diffFrom)}</span></div><span aria-hidden="true">→</span><div class="diff-side"><span class="diff-label">New</span><span class="diff-val">${esc(opts.diffTo)}</span></div>`;
    } else {
      diff.hidden = true;
    }
    const warnEl = $('confirm-warning');
    if (opts.warning) {
      warnEl.hidden = false;
      warnEl.innerHTML = `${svgIcon('i-warning', 'notice-icon')}<span>${esc(opts.warning)}</span>`;
    } else {
      warnEl.hidden = true;
    }
    const helpBtn = $('confirm-help-link');
    state.confirmHelpUrl = opts.helpUrl || null;
    helpBtn.hidden = !state.confirmHelpUrl;

    renderConfirmInputs(opts.inputs || null);
    validateConfirmInputs();

    const btn = $('confirm-btn');
    btn.textContent = opts.confirmLabel || 'Confirm';
    btn.className = `btn ${opts.danger ? 'btn-danger' : 'btn-primary'}`;

    state.confirmOnCancel = opts.onCancel || null;
    state.confirmSubmit = () => {
      if (!validateConfirmInputs()) return;
      const values = {};
      const wrap = $('confirm-input-wrap');
      if (!wrap.hidden) {
        wrap.querySelectorAll('input[name]').forEach(f => { values[f.name] = f.value.trim(); });
      }
      state.confirmOnCancel = null;
      state.confirmSubmit = null;
      closeDialog($('confirm-modal'));
      opts.onConfirm(values);
    };

    openDialog($('confirm-modal'));
    const firstInput = $('confirm-input-wrap').querySelector('input');
    if (firstInput) firstInput.focus();
    else if (opts.danger) $('confirm-cancel-btn').focus();
    else btn.focus();
  }

  function hideConfirmModal() {
    closeDialog($('confirm-modal'));
    const cb = state.confirmOnCancel;
    state.confirmOnCancel = null;
    state.confirmSubmit = null;
    if (cb) cb();
  }

  // ── Execution Drawer & Streaming ───────────────────────────────────

  function setStages(stages, activeIdx) {
    const ol = $('action-timeline');
    if (!stages || !stages.length) { ol.innerHTML = ''; return; }
    ol.innerHTML = stages.map((label, i) => {
      const cls = i < activeIdx ? 'done' : (i === activeIdx ? 'active' : '');
      return `<li class="${cls}">${esc(label)}</li>`;
    }).join('');
  }

  function updateElapsed() {
    const secs = Math.floor((performance.now() - state.operationStartedAt) / 1000);
    const mm = String(Math.floor(secs / 60)).padStart(2, '0');
    const ss = String(secs % 60).padStart(2, '0');
    $('action-elapsed').textContent = `${mm}:${ss}`;
  }

  function showActionModal(title, message, badgeText = 'Running', helpUrl = null) {
    state.operationRunning = true;
    state.operationStartedAt = performance.now();
    state.logChunks = [];
    state.logTotalBytes = 0;
    state.logTruncated = false;
    state.pendingLogText = '';
    state.followLog = true;

    $('action-title').textContent = title;
    $('action-message').textContent = message;
    $('action-status-badge').textContent = badgeText;
    $('action-status-badge').className = 'modal-status-pill';
    $('action-elapsed').textContent = '00:00';
    $('action-error-banner').hidden = true;
    $('action-error-banner').textContent = '';
    $('action-progress').hidden = true;
    $('action-progress-fill').value = 0;
    $('action-log').textContent = '';
    $('action-log-truncated').hidden = true;
    $('action-log-wrap').hidden = false;
    $('action-download-btn').hidden = true;
    $('action-close-btn').disabled = true;
    $('action-follow-btn').setAttribute('aria-pressed', 'true');
    $('action-copy-log-btn').textContent = 'Copy log';
    $('action-help-btn').hidden = !helpUrl;
    $('action-help-btn').dataset.helpUrl = helpUrl || '';

    clearInterval(state.operationTimer);
    state.operationTimer = setInterval(updateElapsed, 1000);
    openDialog($('action-modal'));
  }

  function finishActionModal(message, tone, badgeText) {
    state.operationRunning = false;
    clearInterval(state.operationTimer);
    state.operationTimer = null;
    updateElapsed();
    $('action-message').textContent = message;
    const badge = $('action-status-badge');
    badge.textContent = badgeText;
    badge.className = `modal-status-pill${tone ? ` ${tone}` : ''}`;
    $('action-close-btn').disabled = false;
    announce(`${badgeText}: ${message}`);
  }

  function flushLog() {
    state.logRaf = 0;
    if (!state.pendingLogText) return;
    state.pendingLogText = '';
    const el = $('action-log');
    // Render bounded tail of at most MAX_RENDERED_LOG_BYTES.
    let combined = state.logChunks.join('');
    if (combined.length > MAX_RENDERED_LOG_BYTES) {
      combined = combined.slice(combined.length - MAX_RENDERED_LOG_BYTES);
    }
    el.textContent = combined;
    if (state.followLog) el.scrollTop = el.scrollHeight;
  }

  function appendLog(text) {
    if (!text) return;
    state.logChunks.push(text);
    state.logTotalBytes += text.length;
    while (state.logTotalBytes > MAX_RETAINED_LOG_BYTES && state.logChunks.length > 1) {
      const removed = state.logChunks.shift();
      state.logTotalBytes -= removed.length;
      state.logTruncated = true;
    }
    if (state.logTruncated) {
      const note = $('action-log-truncated');
      note.hidden = false;
      note.textContent = 'Showing the most recent 4 MB of output. Earlier lines were dropped.';
    }
    state.pendingLogText += text;
    if (!state.logRaf) state.logRaf = requestAnimationFrame(flushLog);
  }

  async function streamResponse(resp, actionId = null, onSuccess = null) {
    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let tail = '';
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      const text = decoder.decode(value, { stream: true });
      tail = (tail + text).slice(-2048);
      appendLog(text);
    }
    const rem = decoder.decode();
    if (rem) {
      tail = (tail + rem).slice(-2048);
      appendLog(rem);
    }
    flushLog();

    const lines = tail.trim().split('\n').map(l => l.trim()).filter(Boolean);
    const lastLine = lines[lines.length - 1] || '';
    const isSuccess = lastLine.startsWith('SUCCESS:');
    const isFailed = lastLine.startsWith('ERROR:');

    if (isSuccess && onSuccess) {
      await onSuccess();
    } else if (isSuccess) {
      setStages(['Running', 'Complete'], 2);
      finishActionModal('Completed successfully.', 'success', 'Completed');
    } else if (isFailed) {
      finishActionModal(lastLine.replace(/^ERROR:\s*/, '') || 'Operation failed. Review the output log.', 'error', 'Failed');
    } else {
      finishActionModal('Connection closed before completion could be confirmed. Refresh to check state.', 'warning', 'Unconfirmed');
    }

    if (actionId && isSuccess) {
      const cfg = findAction(actionId);
      if (cfg?.download_file) $('action-download-btn').hidden = false;
    }
    return isSuccess;
  }

  // ── Setting & Action Mutations ─────────────────────────────────────

  function requestSettingChange(settingId, value, revertFn, forceEdit = false) {
    const setting = findSetting(settingId);
    if (!setting) return;
    const opt = setting.options?.[value];
    if (!opt) return;
    const curLabel = getOptionLabel(setting, setting.current);
    const propLabel = opt.label;
    const msg = opt.confirm || `Change ${setting.label} to "${propLabel}"?`;
    const isDanger = settingId === 'firmware-config' && value === 'false';

    showConfirmModal({
      title: forceEdit ? `Edit ${setting.label}` : `Update ${setting.label}`,
      message: msg,
      diffFrom: curLabel,
      diffTo: propLabel,
      warning: SETTING_CONSEQUENCES[settingId]
        ? `${SETTING_CONSEQUENCES[settingId]}. Avoid changing settings while a print is running.`
        : 'Changing settings may restart related services.',
      inputs: opt.inputs || null,
      confirmLabel: isDanger ? 'Disable Firmware Config' : 'Apply change',
      danger: isDanger,
      helpUrl: setting.help_url || null,
      onConfirm: inputValues => doUpdateSetting(settingId, value, inputValues, setting.help_url),
      onCancel: () => { if (revertFn) revertFn(); }
    });
  }

  async function doUpdateSetting(key, value, inputValues, helpUrl = null) {
    showActionModal('Updating setting', 'Applying changes…', 'Running', helpUrl);
    setStages(['Apply', 'Reload'], 0);
    try {
      const opts = { method: 'POST' };
      if (inputValues && Object.keys(inputValues).length > 0) {
        opts.headers = { 'Content-Type': 'application/json' };
        opts.body = JSON.stringify(inputValues);
      }
      const resp = await apiFetch(`api/settings/${key}/${value}`, opts);
      const ok = await streamResponse(resp, null, async () => {
        setStages(['Apply', 'Reload'], 1);
        const reloaded = await refreshAll();
        if (reloaded) {
          setStages(['Apply', 'Reload'], 2);
          finishActionModal('Setting saved and reloaded.', 'success', 'Completed');
        } else {
          finishActionModal('Saved. Refresh to confirm the current value.', 'warning', 'Saved');
        }
      });
      if (!ok) refreshAll();
    } catch (e) {
      appendLog(`\nERROR: ${e.message}\n`);
      finishActionModal(e.message, 'error', 'Failed');
      refreshAll();
    }
  }

  function runAction(id) {
    const cfg = findAction(id);
    if (!cfg) return;
    state.currentAction = id;
    const title = cfg.label || id;
    const isDanger = /reset|switch|reboot|rollback/i.test(id);
    if (cfg.confirm) {
      showConfirmModal({
        title,
        message: typeof cfg.confirm === 'string' ? cfg.confirm : `Run "${title}"?`,
        confirmLabel: actionVerb(cfg),
        danger: isDanger,
        helpUrl: cfg.help_url || null,
        onConfirm: () => execAction(id, title, cfg.help_url)
      });
    } else {
      execAction(id, title, cfg.help_url);
    }
  }

  async function execAction(id, title, helpUrl = null) {
    showActionModal(title, 'Executing command…', 'Running', helpUrl);
    setStages(['Running', 'Complete'], 0);
    try {
      const resp = await apiFetch(`api/action/${id}`, { method: 'POST' });
      await streamResponse(resp, id);
      refreshAll();
    } catch (e) {
      appendLog(`\nERROR: ${e.message}\n`);
      finishActionModal(e.message, 'error', 'Failed');
    }
  }

  async function downloadActionArtifact() {
    if (!state.currentAction) return;
    const errEl = $('action-error-banner');
    errEl.hidden = true;
    try {
      const resp = await apiFetch(`api/action/${state.currentAction}/download`, { method: 'POST' });
      const blob = await resp.blob();
      const cd = resp.headers.get('content-disposition') || '';
      const match = cd.match(/filename="?([^"]+)"?/);
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = match ? match[1] : 'download.bin';
      a.click();
      URL.revokeObjectURL(a.href);
    } catch (e) {
      errEl.textContent = `Download failed: ${e.message}`;
      errEl.hidden = false;
    }
  }

  // ── Firmware Upgrade & Backup Restore ──────────────────────────────

  function setUpgradeFile(file) {
    state.selectedFile = file || null;
    $('file-display').textContent = state.selectedFile ? state.selectedFile.name : 'Drop a firmware .bin file here or click to browse';
    $('file-hint').textContent = state.selectedFile ? formatSize(state.selectedFile.size) : 'USB upgrade image (.bin, minimum 50 MB) or release .zip';
    $('file-clear').hidden = !state.selectedFile;
    $('upload-btn').disabled = !state.selectedFile;
    if (!state.selectedFile) $('file-input').value = '';
  }

  function setRestoreFile(file) {
    state.selectedRestoreFile = file || null;
    $('restore-display').textContent = state.selectedRestoreFile ? state.selectedRestoreFile.name : 'Drop a backup .tar.gz file here or click to browse';
    $('restore-hint').textContent = state.selectedRestoreFile ? formatSize(state.selectedRestoreFile.size) : 'Created by Export (up to 10 MB)';
    $('restore-clear').hidden = !state.selectedRestoreFile;
    $('restore-btn').disabled = !state.selectedRestoreFile;
    if (!state.selectedRestoreFile) $('restore-input').value = '';
  }

  function validateUrl() {
    const val = $('url-input').value.trim();
    try {
      const ok = Boolean(val) && ['http:', 'https:'].includes(new URL(val).protocol);
      $('download-btn').disabled = !ok;
    } catch {
      $('download-btn').disabled = true;
    }
  }

  function bindDropzone(zoneId, inputId, onFile) {
    const zone = $(zoneId);
    const input = $(inputId);
    zone.addEventListener('click', e => {
      if (e.target.closest('button')) return;
      input.click();
    });
    zone.addEventListener('keydown', e => {
      if ((e.key === 'Enter' || e.key === ' ') && e.target === zone) {
        e.preventDefault();
        input.click();
      }
    });
    zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('dragover'); });
    zone.addEventListener('dragleave', () => zone.classList.remove('dragover'));
    zone.addEventListener('drop', e => {
      e.preventDefault();
      zone.classList.remove('dragover');
      if (e.dataTransfer.files[0]) onFile(e.dataTransfer.files[0]);
    });
    input.addEventListener('change', () => onFile(input.files[0] || null));
  }

  function uploadUpgrade() {
    if (!state.selectedFile) return;
    const f = state.selectedFile;
    showConfirmModal({
      title: 'Upload and install firmware',
      message: `Install "${f.name}" (${formatSize(f.size)})?\n\nDo not power off the printer while flashing. The printer may reboot when finished.`,
      confirmLabel: 'Upload & upgrade',
      danger: true,
      helpUrl: 'https://github.com/bloodf/SnapmakerU1-Extended-Firmware/blob/develop/docs/firmware_upgrade.md',
      onConfirm: doUploadUpgrade
    });
  }

  function doUploadUpgrade() {
    const file = state.selectedFile;
    if (!file) return;
    const btn = $('upload-btn');
    btn.disabled = true;
    showActionModal('Firmware upgrade', 'Uploading firmware image…', 'Uploading');
    setStages(['Upload', 'Install', 'Complete'], 0);
    $('action-progress').hidden = false;

    const formData = new FormData();
    formData.append('file', file);
    const xhr = new XMLHttpRequest();
    let lastIdx = 0;
    const startTime = performance.now();

    xhr.open('POST', 'api/upgrade/upload');
    const jwt = getJWT();
    if (jwt) xhr.setRequestHeader('Authorization', `Bearer ${jwt}`);

    xhr.upload.onprogress = e => {
      if (e.lengthComputable) {
        const pct = (e.loaded / e.total) * 100;
        $('action-progress-fill').value = pct;
        $('action-progress-text').textContent = `${pct.toFixed(1)}% (${formatSize(e.loaded)} / ${formatSize(e.total)})`;
      }
      const elapsed = (performance.now() - startTime) / 1000;
      if (elapsed > 0) $('action-speed').textContent = `${((e.loaded * 8 / 1e6) / elapsed).toFixed(2)} Mbit/s`;
    };

    xhr.upload.onload = () => {
      $('action-progress').hidden = true;
      $('action-message').textContent = 'Installing firmware…';
      $('action-status-badge').textContent = 'Installing';
      setStages(['Upload', 'Install', 'Complete'], 1);
    };

    xhr.onprogress = () => {
      const delta = xhr.responseText.substring(lastIdx);
      if (delta) { appendLog(delta); lastIdx = xhr.responseText.length; }
    };

    xhr.onload = () => {
      const delta = xhr.responseText.substring(lastIdx);
      if (delta) appendLog(delta);
      flushLog();
      const lastLine = xhr.responseText.trim().split('\n').pop() || '';
      if (lastLine.startsWith('SUCCESS:')) {
        setStages(['Upload', 'Install', 'Complete'], 3);
        finishActionModal('Upgrade completed. The system will reboot.', 'success', 'Completed');
      } else if (lastLine.startsWith('ERROR:')) {
        finishActionModal(lastLine.replace(/^ERROR:\s*/, '') || 'Upgrade failed.', 'error', 'Failed');
      } else {
        finishActionModal('Connection closed before completion could be confirmed.', 'warning', 'Unconfirmed');
      }
      btn.disabled = !state.selectedFile;
    };

    xhr.onerror = () => {
      appendLog('\nERROR: Upload failed\n');
      finishActionModal('Upload failed.', 'error', 'Failed');
      btn.disabled = !state.selectedFile;
    };
    xhr.send(formData);
  }

  function downloadUpgrade() {
    const url = $('url-input').value.trim();
    if (!url) return;
    showConfirmModal({
      title: 'Download and install firmware',
      message: `Download and install firmware from:\n${url}\n\nKeep power connected during installation.`,
      confirmLabel: 'Download & upgrade',
      danger: true,
      helpUrl: 'https://github.com/bloodf/SnapmakerU1-Extended-Firmware/blob/develop/docs/firmware_upgrade.md',
      onConfirm: () => doDownloadUpgrade(url)
    });
  }

  async function doDownloadUpgrade(url) {
    showActionModal('Firmware upgrade', 'Downloading and installing firmware…', 'Running');
    setStages(['Download', 'Install', 'Complete'], 0);
    try {
      const resp = await apiFetch('api/upgrade/url', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url })
      });
      await streamResponse(resp);
    } catch (e) {
      appendLog(`\nERROR: ${e.message}\n`);
      finishActionModal(e.message, 'error', 'Failed');
    }
  }

  function restoreConfig() {
    if (!state.selectedRestoreFile) return;
    const f = state.selectedRestoreFile;
    showConfirmModal({
      title: 'Restore extended config',
      message: `Replace the extended configuration directory with "${f.name}"?\n\nThe current folder is kept as extended.backup.N. Reboot the printer afterwards to apply.`,
      confirmLabel: 'Restore backup',
      danger: true,
      helpUrl: 'https://github.com/bloodf/SnapmakerU1-Extended-Firmware/blob/develop/docs/firmware_config.md#backup-and-restore',
      onConfirm: () => doRestoreConfig(f)
    });
  }

  async function doRestoreConfig(file) {
    showActionModal('Restore extended config', 'Uploading and restoring backup…', 'Running');
    setStages(['Restore', 'Complete'], 0);
    const formData = new FormData();
    formData.append('file', file);
    try {
      const resp = await apiFetch('api/config/restore', { method: 'POST', body: formData });
      await streamResponse(resp);
      refreshAll();
    } catch (e) {
      appendLog(`\nERROR: ${e.message}\n`);
      finishActionModal(e.message, 'error', 'Failed');
    }
  }

  async function copyText(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      let ok = false;
      try { ok = document.execCommand('copy'); } catch { ok = false; }
      ta.remove();
      return ok;
    }
  }

  // ── Init & Event Binding ───────────────────────────────────────────

  function init() {
    applyTheme(getStoredTheme());
    if (window.matchMedia) {
      window.matchMedia('(prefers-color-scheme: light)').addEventListener('change', () => {
        if (state.theme === 'auto') applyTheme('auto');
      });
    }
    if (showHidden) $('hidden-notice').hidden = false;

    if (window.U1Docs) {
      window.U1Docs.setFullDocsNavigator((slug, anchor, push, missingAnchor) => {
        navigate('docs', { doc: slug, section: anchor, push, missingAnchor });
      });
    }

    const initial = parseRoute();
    navigate(initial.tab, { doc: initial.doc, section: initial.section, item: initial.item, updateHash: false });

    window.addEventListener('hashchange', () => {
      const r = parseRoute();
      navigate(r.tab, { doc: r.doc, section: r.section, item: r.item, updateHash: false });
    });

    $('refresh-btn').addEventListener('click', refreshAll);
    $('search-launch').addEventListener('click', () => openSearch('all'));
    $('search-close').addEventListener('click', closeSearch);
    $('search-clear').addEventListener('click', () => {
      $('search-input').value = '';
      runSearch();
      $('search-input').focus();
    });
    $('search-input').addEventListener('input', () => {
      clearTimeout(state.searchDebounce);
      state.searchDebounce = setTimeout(runSearch, 60);
    });
    $('search-panel').addEventListener('click', e => {
      if (e.target === $('search-panel')) closeSearch();
    });

    $('help-btn').addEventListener('click', () => {
      const docMapByView = {
        overview: ['firmware_config', null],
        settings: ['firmware_config', 'settings'],
        actions: ['firmware_config', 'troubleshooting'],
        upgrade: ['firmware_upgrade', null],
        docs: [null, null]
      };
      const [slug, section] = docMapByView[state.view] || [null, null];
      window.U1Docs?.openDrawer(slug, section, $('help-btn'));
    });

    $('mobile-help-btn').addEventListener('click', () => {
      closePopovers();
      window.U1Docs?.openDrawer(state.view === 'upgrade' ? 'firmware_upgrade' : 'firmware_config', null, $('more-btn'));
    });

    $('theme-btn').addEventListener('click', e => {
      e.stopPropagation();
      const menu = $('theme-menu');
      const open = menu.hidden;
      closePopovers();
      menu.hidden = !open;
      $('theme-btn').setAttribute('aria-expanded', String(open));
    });

    $('more-btn').addEventListener('click', e => {
      e.stopPropagation();
      const menu = $('header-more');
      const open = menu.hidden;
      closePopovers();
      menu.hidden = !open;
      $('more-btn').setAttribute('aria-expanded', String(open));
    });

    document.querySelectorAll('[data-theme-choice]').forEach(btn => {
      btn.addEventListener('click', () => {
        applyTheme(btn.dataset.themeChoice);
        closePopovers();
      });
    });

    $('modified-toggle').addEventListener('click', () => {
      state.modifiedOnly = !state.modifiedOnly;
      renderSettings();
    });
    $('expand-all').addEventListener('click', () => {
      state.collapsedGroups.clear();
      renderSettings();
    });
    $('collapse-all').addEventListener('click', () => {
      Object.keys(state.settings).forEach(k => state.collapsedGroups.add(k));
      renderSettings();
    });
    $('category-select').addEventListener('change', e => {
      state.selectedCategory = e.target.value;
      renderSettings();
    });

    document.querySelectorAll('input[name="upgrade-source"]').forEach(radio => {
      radio.addEventListener('change', () => {
        $('source-file').hidden = radio.value !== 'file' || !radio.checked;
        $('source-url').hidden = radio.value !== 'url' || !radio.checked;
      });
    });

    $('url-input').addEventListener('input', validateUrl);
    $('download-btn').addEventListener('click', downloadUpgrade);
    $('upload-btn').addEventListener('click', uploadUpgrade);
    $('file-clear').addEventListener('click', () => setUpgradeFile(null));
    $('restore-btn').addEventListener('click', restoreConfig);
    $('restore-clear').addEventListener('click', () => setRestoreFile(null));
    bindDropzone('file-drop', 'file-input', setUpgradeFile);
    bindDropzone('restore-drop', 'restore-input', setRestoreFile);

    $('confirm-form').addEventListener('submit', e => {
      e.preventDefault();
      if (state.confirmSubmit) state.confirmSubmit();
    });
    $('confirm-cancel-btn').addEventListener('click', hideConfirmModal);
    $('confirm-modal').addEventListener('cancel', e => {
      e.preventDefault();
      hideConfirmModal();
    });
    $('confirm-help-link').addEventListener('click', () => {
      if (state.confirmHelpUrl) window.U1Docs?.openHelpUrl(state.confirmHelpUrl, $('confirm-help-link'));
    });

    $('action-modal').addEventListener('cancel', e => {
      if (state.operationRunning) { e.preventDefault(); return; }
      closeDialog($('action-modal'));
    });
    $('action-close-btn').addEventListener('click', () => closeDialog($('action-modal')));
    $('action-download-btn').addEventListener('click', downloadActionArtifact);
    $('action-help-btn').addEventListener('click', () => {
      const url = $('action-help-btn').dataset.helpUrl;
      if (url) window.U1Docs?.openHelpUrl(url, $('action-help-btn'));
    });
    $('action-follow-btn').addEventListener('click', () => {
      state.followLog = !state.followLog;
      $('action-follow-btn').setAttribute('aria-pressed', String(state.followLog));
      if (state.followLog) {
        const el = $('action-log');
        el.scrollTop = el.scrollHeight;
      }
    });
    $('action-log').addEventListener('scroll', () => {
      const el = $('action-log');
      const nearBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 40;
      if (!nearBottom && state.followLog) {
        state.followLog = false;
        $('action-follow-btn').setAttribute('aria-pressed', 'false');
      }
    });
    $('action-copy-log-btn').addEventListener('click', async () => {
      const ok = await copyText(state.logChunks.join(''));
      $('action-copy-log-btn').textContent = ok ? (state.logTruncated ? 'Copied (partial)' : 'Copied') : 'Copy failed';
      setTimeout(() => { $('action-copy-log-btn').textContent = 'Copy log'; }, 1500);
    });

    // Global delegated clicks
    document.addEventListener('click', async e => {
      if (!e.target.closest('.theme-control') && !e.target.closest('.mobile-more')) {
        closePopovers();
      }

      const navLink = e.target.closest('#primary-nav .nav-item, .brand[data-nav]');
      if (navLink) {
        e.preventDefault();
        navigate(navLink.dataset.tab || navLink.dataset.nav, { push: true, focusHeading: true });
        return;
      }

      const catPill = e.target.closest('[data-category]');
      if (catPill) {
        state.selectedCategory = catPill.dataset.category;
        renderSettings();
        return;
      }

      const scopeBtn = e.target.closest('[data-search-scope]');
      if (scopeBtn) {
        state.searchScope = scopeBtn.dataset.searchScope;
        document.querySelectorAll('[data-search-scope]').forEach(b => {
          b.setAttribute('aria-pressed', String(b === scopeBtn));
        });
        runSearch();
        return;
      }

      const openSearchBtn = e.target.closest('[data-open-search]');
      if (openSearchBtn) {
        openSearch(openSearchBtn.dataset.openSearch);
        return;
      }

      const copyBtn = e.target.closest('[data-copy-key]');
      if (copyBtn) {
        const val = state.copyValues.get(copyBtn.dataset.copyKey);
        if (val !== undefined && await copyText(val)) {
          copyBtn.classList.add('copied');
          copyBtn.innerHTML = svgIcon('i-check', 'icon-sm');
          announce('Copied to clipboard');
          setTimeout(() => {
            copyBtn.classList.remove('copied');
            copyBtn.innerHTML = svgIcon('i-copy', 'icon-sm');
          }, 1400);
        }
        return;
      }

      const helpUrlBtn = e.target.closest('[data-help-url]');
      if (helpUrlBtn) {
        window.U1Docs?.openHelpUrl(helpUrlBtn.dataset.helpUrl, helpUrlBtn);
        return;
      }

      const helpDocBtn = e.target.closest('[data-help-doc]');
      if (helpDocBtn) {
        window.U1Docs?.openDrawer(helpDocBtn.dataset.helpDoc, helpDocBtn.dataset.helpSection || null, helpDocBtn);
        return;
      }

      const openDocBtn = e.target.closest('[data-open-doc]');
      if (openDocBtn) {
        e.preventDefault();
        window.U1Docs?.openDrawer(openDocBtn.dataset.openDoc, openDocBtn.dataset.openSection || null, openDocBtn);
        return;
      }

      const actionBtn = e.target.closest('[data-run-action]');
      if (actionBtn) {
        runAction(actionBtn.dataset.runAction);
        return;
      }

      const editBtn = e.target.closest('[data-edit-setting]');
      if (editBtn) {
        const s = findSetting(editBtn.dataset.editSetting);
        if (s) requestSettingChange(s.id, s.current, null, true);
        return;
      }

      const toggleGroup = e.target.closest('[data-toggle-group]');
      if (toggleGroup) {
        const gk = toggleGroup.dataset.toggleGroup;
        if (state.collapsedGroups.has(gk)) state.collapsedGroups.delete(gk);
        else state.collapsedGroups.add(gk);
        const card = toggleGroup.closest('[data-group-card]');
        const collapsed = state.collapsedGroups.has(gk);
        card.classList.toggle('collapsed', collapsed);
        toggleGroup.setAttribute('aria-expanded', String(!collapsed));
        return;
      }

      if (e.target.closest('[data-reset-filters]')) {
        state.modifiedOnly = false;
        state.selectedCategory = 'all';
        renderSettings();
      }
    });

    // Setting changes via radio segmented controls and selects
    document.addEventListener('change', e => {
      const radio = e.target.closest('input[type="radio"][data-setting-id]');
      if (radio) {
        const id = radio.dataset.settingId;
        const prev = radio.dataset.prevValue;
        const next = radio.value;
        if (next === prev) return;
        requestSettingChange(id, next, () => {
          const prevEl = document.querySelector(`input[type="radio"][data-setting-id="${CSS.escape(id)}"][value="${CSS.escape(prev)}"]`);
          if (prevEl) prevEl.checked = true;
        });
        return;
      }
      const sel = e.target.closest('select[data-setting-id]');
      if (sel) {
        const id = sel.dataset.settingId;
        const prev = sel.dataset.prevValue;
        const next = sel.value;
        requestSettingChange(id, next, () => { sel.value = prev; });
      }
    });

    // Keyboard shortcuts
    document.addEventListener('keydown', e => {
      if (e.isComposing) return;
      const inSearch = $('search-panel').open;
      if (inSearch) {
        if (e.key === 'ArrowDown') {
          e.preventDefault();
          if (state.searchResults.length) {
            state.searchSelected = (state.searchSelected + 1) % state.searchResults.length;
            updateSearchHighlight();
          }
        } else if (e.key === 'ArrowUp') {
          e.preventDefault();
          if (state.searchResults.length) {
            state.searchSelected = (state.searchSelected - 1 + state.searchResults.length) % state.searchResults.length;
            updateSearchHighlight();
          }
        } else if (e.key === 'Home') {
          if (state.searchResults.length) { state.searchSelected = 0; updateSearchHighlight(); }
        } else if (e.key === 'End') {
          if (state.searchResults.length) { state.searchSelected = state.searchResults.length - 1; updateSearchHighlight(); }
        } else if (e.key === 'Enter') {
          e.preventDefault();
          activateSearchResult(state.searchSelected);
        }
        return;
      }

      const tag = document.activeElement?.tagName;
      const isEditable = tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || document.activeElement?.isContentEditable;
      if ((e.key === 'k' || e.key === 'K') && (e.metaKey || e.ctrlKey)) {
        e.preventDefault();
        openSearch('all');
        return;
      }
      if (!isEditable && e.key === '/' && !$('confirm-modal').open && !$('action-modal').open && !$('help-drawer').open) {
        e.preventDefault();
        openSearch('all');
        return;
      }
      if (!isEditable && e.key === '?' && !$('confirm-modal').open && !$('action-modal').open && !$('help-drawer').open) {
        e.preventDefault();
        $('help-btn').click();
        return;
      }
      if (e.key === 'Escape') {
        closePopovers();
      }
    });

    function updateSearchHighlight() {
      $('search-results').querySelectorAll('[role="option"]').forEach((opt, i) => {
        const sel = i === state.searchSelected;
        opt.setAttribute('aria-selected', String(sel));
        if (sel) opt.scrollIntoView({ block: 'nearest' });
      });
    }

    // Refresh when returning to tab after >60s idle
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible' && !state.operationRunning && state.lastRefreshAt) {
        if (Date.now() - state.lastRefreshAt.getTime() > 60000) refreshAll();
      }
    });

    refreshAll();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
