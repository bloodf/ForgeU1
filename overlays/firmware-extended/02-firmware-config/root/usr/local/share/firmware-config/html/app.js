/* SPDX-License-Identifier: GPL-3.0-or-later */
/* SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware */
/* SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12 */

'use strict';

const $ = id => document.getElementById(id);

const VALID_TABS = new Set(['overview', 'settings', 'actions', 'upgrade']);
const DANGER_GROUPS = new Set(['recovery', 'system']);
const THEME_KEY = 'fwcfg-theme';
const THEME_CYCLE = ['auto', 'dark', 'light'];

const HOLDERS = [
    { id: 'top_left', label: 'Holder 1 · Upper left' },
    { id: 'bottom_left', label: 'Holder 2 · Lower left' },
    { id: 'top_right', label: 'Holder 3 · Upper right' },
    { id: 'bottom_right', label: 'Holder 4 · Lower right' }
];

const SVG_COPY = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>';
const SVG_CHECK = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>';
const SVG_EXT = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7"/><path d="M7 7h10v10"/></svg>';
const SVG_CHEVRON = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>';
const SVG_UPLOAD = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>';

// ========================================
// Security & Formatting Helpers
// ========================================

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
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / 1048576).toFixed(1) + ' MB';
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

// ========================================
// Auth & API Helpers
// ========================================

function getJWT() {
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
    return null;
}

function getAuthHeaders() {
    const jwt = getJWT();
    return jwt ? { 'Authorization': `Bearer ${jwt}` } : {};
}

function showServiceNotice() { $('service-notice').classList.add('visible'); }
function showServiceError() { $('service-error').classList.add('visible'); }
function showAuthNotice() { $('auth-notice').classList.add('visible'); }

function hideNotices() {
    $('service-notice').classList.remove('visible');
    $('service-error').classList.remove('visible');
    $('auth-notice').classList.remove('visible');
}

async function apiFetch(url, options = {}) {
    options.headers = { ...getAuthHeaders(), ...options.headers };
    const resp = await fetch(url, options);
    hideNotices();
    if (resp.status === 401) {
        showAuthNotice();
        throw new Error('Authentication required');
    }
    if (!resp.ok && resp.headers.get('content-type')?.startsWith('text/plain')) {
        throw new Error((await resp.text()).trim().replace(/^ERROR: /, ''));
    }
    if (resp.status === 502) {
        showServiceNotice();
        throw new Error('Service unavailable');
    } else if (resp.status >= 500 && resp.status < 600) {
        showServiceError();
        throw new Error(`Service unavailable (HTTP ${resp.status})`);
    } else if (!resp.ok) {
        throw new Error(`HTTP ${resp.status}: ${resp.statusText}`);
    }
    return resp;
}

// ========================================
// Application State
// ========================================

const showHidden = new URLSearchParams(window.location.search).has('hidden') || window.location.hash.includes('hidden');

let selectedFile = null;
let selectedRestoreFile = null;
let statusData = null;
let settingsGroups = {};
let quickActionsGroups = {};
let actionsGroups = {};
let actionsData = [];
let activeRefresh = null;
let currentAction = '';
let confirmOnCancel = null;
let activeTab = 'overview';
let selectedCategory = 'all';
let modifiedOnly = false;
let searchQuery = '';
const collapsedGroups = new Set();

function parseInitialTab() {
    const m = window.location.hash.match(/(?:^#|&)tab=([a-z]+)/);
    return (m && VALID_TABS.has(m[1])) ? m[1] : 'overview';
}

function writeHashTab(tab) {
    const hasHiddenHash = window.location.hash.includes('hidden');
    const parts = [`tab=${tab}`];
    if (hasHiddenHash) parts.push('hidden');
    const next = `#${parts.join('&')}`;
    if (window.location.hash !== next) {
        history.replaceState(null, '', `${window.location.pathname}${window.location.search}${next}`);
    }
}

// ========================================
// Theme Switcher
// ========================================

function getStoredTheme() {
    try {
        const saved = localStorage.getItem(THEME_KEY);
        return THEME_CYCLE.includes(saved) ? saved : 'auto';
    } catch {
        return 'auto';
    }
}

function applyTheme(mode) {
    const prefersLight = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches;
    const effective = mode === 'auto' ? (prefersLight ? 'light' : 'dark') : mode;
    document.documentElement.dataset.theme = effective;
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = effective === 'light' ? '#f4f6f9' : '#111317';
    const btn = $('theme-btn');
    if (btn) {
        const label = mode === 'auto' ? 'Auto' : (mode === 'light' ? 'Light' : 'Dark');
        btn.title = `Theme: ${label} (click to switch)`;
        btn.setAttribute('aria-label', `Theme: ${label}`);
        const textEl = btn.querySelector('.theme-label');
        if (textEl) textEl.textContent = label;
    }
}

function cycleTheme() {
    const current = getStoredTheme();
    const next = THEME_CYCLE[(THEME_CYCLE.indexOf(current) + 1) % THEME_CYCLE.length];
    try { localStorage.setItem(THEME_KEY, next); } catch { /* ignore */ }
    applyTheme(next);
}

// ========================================
// Tabs & Search Navigation
// ========================================

function setActiveTab(tab, updateHash = true) {
    if (!VALID_TABS.has(tab)) tab = 'overview';
    activeTab = tab;
    if (updateHash) writeHashTab(tab);

    document.querySelectorAll('.tab-btn').forEach(btn => {
        const isCurrent = btn.dataset.tab === tab && !searchQuery;
        btn.setAttribute('aria-selected', String(isCurrent));
    });
    updateVisiblePanel();
}

function updateVisiblePanel() {
    const searching = Boolean(searchQuery);
    $('search-panel').classList.toggle('active', searching);
    VALID_TABS.forEach(t => {
        const panel = $(`panel-${t}`);
        if (panel) panel.classList.toggle('active', !searching && t === activeTab);
    });
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.setAttribute('aria-selected', String(!searching && btn.dataset.tab === activeTab));
    });
    if (searching) renderSearchResults();
}

function setSearch(value) {
    searchQuery = value.trim().toLowerCase();
    $('search-wrap').classList.toggle('has-value', Boolean(value));
    updateVisiblePanel();
}

function clearSearch() {
    const input = $('search-input');
    input.value = '';
    setSearch('');
}

// ========================================
// Lookup Helpers
// ========================================

function findSetting(id) {
    for (const group of Object.values(settingsGroups)) {
        const item = (group.items || []).find(s => s.id === id);
        if (item) return item;
    }
    return null;
}

function visibleSettingsOf(group) {
    return (group.items || []).filter(s => !s.hidden || showHidden);
}

function visibleActionsOf(group) {
    return (group.items || []).filter(a => !a.hidden || showHidden);
}

function updateTabCounts() {
    let settingsTotal = 0;
    for (const group of Object.values(settingsGroups)) {
        settingsTotal += visibleSettingsOf(group).length;
    }
    let actionsTotal = 0;
    for (const group of Object.values(actionsGroups)) {
        actionsTotal += visibleActionsOf(group).length;
    }
    $('count-settings').textContent = settingsTotal ? String(settingsTotal) : '';
    $('count-actions').textContent = actionsTotal ? String(actionsTotal) : '';
}

// ========================================
// Data Loading
// ========================================

async function loadStatus(signal) {
    const container = $('status-container');
    try {
        const status = await (await apiFetch('api/status', { signal })).json();
        if (signal !== activeRefresh.signal) return;
        statusData = status;

        // Populate printer identity line in sticky header.
        const sysItems = status.version?.items || [];
        const dev = sysItems.find(i => /device name/i.test(i.label))?.value;
        const ver = sysItems.find(i => /^version$/i.test(i.label))?.value;
        const meta = [dev, ver].filter(Boolean).join(' · ');
        $('printer-meta').textContent = meta;

        const entries = Object.entries(status).filter(([_, sec]) => !sec.hidden || showHidden);
        if (!entries.length) {
            container.innerHTML = '<div class="empty-state"><h3>No status data</h3><p>Status collectors did not return any values.</p></div>';
            return;
        }

        container.innerHTML = entries.map(([_, section]) => {
            const itemsHtml = (section.items || []).map(item => {
                const rawVal = item.value;
                const display = rawVal ? esc(rawVal) : 'N/A';
                const copyAttr = rawVal ? ` data-copy="${esc(rawVal)}"` : '';
                const copyBtn = rawVal
                    ? `<button type="button" class="copy-btn"${copyAttr} title="Copy value" aria-label="Copy ${esc(item.label)}">${SVG_COPY}</button>`
                    : '';
                return `<div class="status-row">
                    <span class="status-key">${esc(item.label)}</span>
                    <span class="status-val-wrap">
                        <span class="status-val${rawVal ? '' : ' muted'}">${display}</span>
                        ${copyBtn}
                    </span>
                </div>`;
            }).join('');
            return `<section class="status-card">
                <h3 class="status-card-title">${esc(section.title)}</h3>
                <div class="status-list">${itemsHtml}</div>
            </section>`;
        }).join('');
    } catch (e) {
        if (signal !== activeRefresh.signal) return;
        container.innerHTML = `<div class="error-state">Failed to load status: ${esc(e.message)}</div>`;
    }
}

async function loadLinks(signal) {
    const container = $('links-container');
    try {
        const links = await (await apiFetch('api/links', { signal })).json();
        if (signal !== activeRefresh.signal) return;

        if (!links.length) {
            container.innerHTML = '<div class="empty-state"><p>No quick links available for the current configuration.</p></div>';
            return;
        }

        container.innerHTML = links.map(link => {
            const href = safeUrl(link.url);
            if (!href) return '';
            return `<a class="link-item" href="${esc(href)}" target="_blank" rel="noopener">
                <span class="link-icon-badge" aria-hidden="true">${esc(link.icon)}</span>
                <span class="link-label">${esc(link.label)}</span>
                <span class="link-arrow">${SVG_EXT}</span>
            </a>`;
        }).join('');
    } catch (e) {
        if (signal !== activeRefresh.signal) return;
        container.innerHTML = `<div class="error-state">Failed to load quick links: ${esc(e.message)}</div>`;
    }
}

function renderActionRow(action, groupKey) {
    const isDanger = DANGER_GROUPS.has(groupKey);
    const btnClass = isDanger ? 'btn-danger-tonal' : 'btn-tonal';
    let btnLabel = 'Run';
    if (/restart/i.test(action.id) || /restart/i.test(action.label)) btnLabel = 'Restart';
    else if (/reboot/i.test(action.id)) btnLabel = 'Reboot';
    else if (/collect|export/i.test(action.id)) btnLabel = 'Collect';
    else if (/download/i.test(action.id)) btnLabel = 'Download';
    else if (/check/i.test(action.id)) btnLabel = 'Check';
    else if (/install|upgrade/i.test(action.id)) btnLabel = 'Install';

    const helpHref = safeUrl(action.help_url);
    const docsBtn = helpHref
        ? `<a class="btn-docs" href="${esc(helpHref)}" target="_blank" rel="noopener">Docs ↗</a>`
        : '';
    const idleBadge = action.block_while_printing
        ? '<span class="badge badge-idle">Idle only</span>'
        : '';

    return `<div class="row">
        <div class="row-main">
            <div class="row-head">
                <span class="row-label">${esc(action.label)}</span>
                ${idleBadge}
                ${docsBtn}
            </div>
            ${action.description ? `<span class="row-desc">${formatRichText(action.description)}</span>` : ''}
        </div>
        <div class="row-control">
            <button type="button" class="btn ${btnClass}" data-run-action="${esc(action.id)}">${esc(btnLabel)}</button>
        </div>
    </div>`;
}

function renderActionGroups(grouped, container) {
    const entries = Object.entries(grouped).filter(([_, g]) => visibleActionsOf(g).length > 0);
    if (!entries.length) {
        container.innerHTML = '<div class="empty-state"><h3>No actions available</h3><p>No actions matched the current configuration.</p></div>';
        return;
    }

    container.innerHTML = entries.map(([groupKey, group]) => {
        const items = visibleActionsOf(group);
        const dangerClass = groupKey === 'recovery' ? ' group-warning' : (groupKey === 'system' ? ' group-danger' : '');
        return `<section class="group-card${dangerClass}">
            <div class="group-header-static">
                <div class="group-header-left">
                    <span class="group-title">${esc(group.label || groupKey)}</span>
                    <span class="badge badge-count">${items.length}</span>
                </div>
            </div>
            <div class="group-body">
                ${items.map(action => renderActionRow(action, groupKey)).join('')}
            </div>
        </section>`;
    }).join('');
}

async function loadQuickActions(signal) {
    const banner = $('quick-actions-card');
    const bannerContainer = $('quick-actions-container');
    const upgradeCard = $('upgrade-quick-actions-card');
    const upgradeContainer = $('upgrade-quick-actions-container');
    try {
        const grouped = await (await apiFetch('api/quick-actions', { signal })).json();
        if (signal !== activeRefresh.signal) return;
        quickActionsGroups = grouped;
        const groupActions = Object.values(grouped).flatMap(g => g.items || []);
        actionsData.push(...groupActions);

        const entries = Object.entries(grouped).filter(([_, g]) => visibleActionsOf(g).length > 0);
        if (!entries.length) {
            banner.style.display = 'none';
            upgradeCard.style.display = 'none';
            return;
        }
        const rowsHtml = entries.map(([gk, g]) =>
            visibleActionsOf(g).map(a => renderActionRow(a, gk)).join('')
        ).join('');
        banner.style.display = 'block';
        bannerContainer.innerHTML = rowsHtml;
        upgradeCard.style.display = 'block';
        upgradeContainer.innerHTML = rowsHtml;
    } catch (e) {
        if (signal !== activeRefresh.signal) return;
        banner.style.display = 'block';
        bannerContainer.innerHTML = `<div class="error-state">Failed to load quick actions: ${esc(e.message)}</div>`;
    }
}

async function loadActions(signal) {
    const container = $('actions-container');
    try {
        const grouped = await (await apiFetch('api/actions', { signal })).json();
        if (signal !== activeRefresh.signal) return;
        actionsGroups = grouped;
        const groupActions = Object.values(grouped).flatMap(g => g.items || []);
        actionsData.push(...groupActions);
        renderActionGroups(grouped, container);
        updateTabCounts();
        if (searchQuery) renderSearchResults();
    } catch (e) {
        if (signal !== activeRefresh.signal) return;
        container.innerHTML = `<div class="error-state">Failed to load actions: ${esc(e.message)}</div>`;
    }
}

// ========================================
// RFID Holder Map
// ========================================

function renderHolderMap(current) {
    if (!/^[0-3](,[0-3]){3}$/.test(current) || new Set(current.split(',')).size !== 4) {
        return '<div class="holder-map"><div class="error-state">Could not read the RFID holder mapping. Refresh to try again.</div></div>';
    }
    const heads = current.split(',').map(Number);
    return `<section class="holder-map" data-holder-map aria-labelledby="holder-map-title">
        <div class="holder-map-head">
            <h3 id="holder-map-title">RFID holder mapping</h3>
            <span class="badge badge-idle">Restarts Klipper</span>
        </div>
        <p class="row-desc">Spool holder positions are shown from the front (touchscreen side). Select two holders to swap their assigned toolheads.</p>
        <div class="holder-axes" aria-hidden="true"><span>Left side</span><span>Right side</span></div>
        <div class="holder-grid">
            ${[0, 2, 1, 3].map(index => `<button class="holder-tile" type="button" data-holder="${index}" aria-pressed="false">
                <span>
                    <span class="holder-pos">${esc(HOLDERS[index].label)}</span>
                    <strong class="holder-head">Toolhead ${heads[index] + 1}</strong>
                </span>
                <span class="holder-slot-num">T${heads[index]}</span>
            </button>`).join('')}
        </div>
        <div class="holder-footer">
            <span class="holder-preview" aria-live="polite"></span>
            <button class="btn btn-secondary btn-sm" type="button" data-clear-swap disabled>Clear</button>
            <button class="btn btn-primary btn-sm" type="button" data-apply-swap disabled>Apply swap</button>
        </div>
    </section>`;
}

function setupHolderMaps(root) {
    const setting = findSetting('rfid_holder_mapping');
    if (!setting) return;
    root.querySelectorAll('[data-holder-map]').forEach(panel => {
        const heads = setting.current.split(',').map(Number);
        const tiles = [...panel.querySelectorAll('[data-holder]')];
        const preview = panel.querySelector('.holder-preview');
        const clear = panel.querySelector('[data-clear-swap]');
        const apply = panel.querySelector('[data-apply-swap]');
        let selected = [];

        function updateSelection() {
            for (const tile of tiles) {
                tile.setAttribute('aria-pressed', String(selected.includes(Number(tile.dataset.holder))));
            }
            const [first, second] = selected;
            const ready = selected.length === 2;
            clear.disabled = selected.length === 0;
            apply.disabled = !ready;
            preview.textContent = ready
                ? `Holder ${first + 1} → Toolhead ${heads[second] + 1} · Holder ${second + 1} → Toolhead ${heads[first] + 1}`
                : selected.length ? 'Select one more holder to preview swap.' : '';
        }

        tiles.forEach(tile => {
            tile.addEventListener('click', () => {
                const index = Number(tile.dataset.holder);
                if (selected.includes(index)) {
                    selected = selected.filter(h => h !== index);
                } else if (selected.length === 2) {
                    selected = [index];
                } else {
                    selected.push(index);
                }
                updateSelection();
            });
        });

        clear.addEventListener('click', () => {
            selected = [];
            updateSelection();
        });

        apply.addEventListener('click', () => {
            const option = [...selected].sort((a, b) => a - b).map(i => HOLDERS[i].id).join('_');
            if (!Object.hasOwn(setting.options, option)) return;
            showConfirmModal(
                'Apply holder swap',
                `${preview.textContent}\n\nKlipper restarts when you apply the swap. Apply only when the printer is idle.`,
                () => {
                    if (apply.disabled) return;
                    for (const btn of [...tiles, clear, apply]) btn.disabled = true;
                    preview.textContent = 'Refreshing settings after swap…';
                    doUpdateSetting(setting.id, option);
                },
                null,
                null,
                setting.help_url
            );
        });
    });
}

// ========================================
// Settings Rendering & Filtering
// ========================================

function renderSettingRow(setting, groupLabel = null) {
    if (setting.id === 'rfid_holder_mapping') return renderHolderMap(setting.current);

    const visibleOpts = Object.entries(setting.options || {})
        .filter(([optKey, optVal]) => !optVal.hidden || optKey === setting.current || showHidden);

    const isModified = isSettingModified(setting);
    const isBlocked = settingIsBlocked(setting);
    const helpHref = safeUrl(setting.help_url);
    const docsBtn = helpHref
        ? `<a class="btn-docs" href="${esc(helpHref)}" target="_blank" rel="noopener">Docs ↗</a>`
        : '';

    const useSegmented = visibleOpts.length === 2 && visibleOpts.every(([, o]) => String(o.label).length <= 18);
    let controlHtml;
    if (useSegmented) {
        controlHtml = `<div class="seg-control" role="radiogroup" aria-label="${esc(setting.label)}" data-setting-group="${esc(setting.id)}">
            ${visibleOpts.map(([optKey, optVal]) => `<button type="button" class="seg-btn" role="radio" aria-checked="${optKey === setting.current ? 'true' : 'false'}" data-setting-id="${esc(setting.id)}" data-opt-value="${esc(optKey)}">${esc(optVal.label)}</button>`).join('')}
        </div>`;
    } else {
        const optsHtml = visibleOpts.map(([optKey, optVal]) =>
            `<option value="${esc(optKey)}"${optKey === setting.current ? ' selected' : ''}>${esc(optVal.label)}</option>`
        ).join('');
        controlHtml = `<select class="select" aria-label="${esc(setting.label)}" data-setting-id="${esc(setting.id)}" data-prev-value="${esc(setting.current)}">${optsHtml}</select>`;
    }

    return `<div class="row" data-setting-row="${esc(setting.id)}">
        <div class="row-main">
            <div class="row-head">
                <span class="row-label">${esc(setting.label)}</span>
                ${groupLabel ? `<span class="badge badge-count">${esc(groupLabel)}</span>` : ''}
                ${isModified ? '<span class="badge badge-modified">Modified</span>' : ''}
                ${isBlocked ? '<span class="badge badge-idle">Idle only</span>' : ''}
                ${docsBtn}
            </div>
            ${setting.description ? `<span class="row-desc">${formatRichText(setting.description)}</span>` : ''}
        </div>
        <div class="row-control">${controlHtml}</div>
    </div>`;
}

function renderSettingsFilterBar() {
    const entries = Object.entries(settingsGroups).filter(([_, g]) => visibleSettingsOf(g).length > 0);
    let totalCount = 0;
    let totalModified = 0;

    const pills = entries.map(([groupKey, group]) => {
        const items = visibleSettingsOf(group);
        totalCount += items.length;
        const modCount = items.filter(isSettingModified).length;
        totalModified += modCount;
        const pressed = selectedCategory === groupKey;
        return `<button type="button" class="pill" data-category="${esc(groupKey)}" aria-pressed="${pressed}">
            ${modCount ? '<span class="pill-dot" aria-label="Has modified settings"></span>' : ''}
            <span>${esc(group.label || groupKey)}</span>
            <span class="pill-count">${items.length}</span>
        </button>`;
    });

    $('settings-categories').innerHTML =
        `<button type="button" class="pill" data-category="all" aria-pressed="${selectedCategory === 'all'}">
            <span>All</span>
            <span class="pill-count">${totalCount}</span>
        </button>` + pills.join('');

    $('modified-count').textContent = String(totalModified);
    $('modified-toggle').setAttribute('aria-pressed', String(modifiedOnly));
    $('settings-filter-bar').style.display = entries.length ? 'flex' : 'none';
}

function renderSettings() {
    renderSettingsFilterBar();
    const container = $('settings-container');
    const entries = Object.entries(settingsGroups).filter(([groupKey, group]) => {
        if (selectedCategory !== 'all' && selectedCategory !== groupKey) return false;
        const items = visibleSettingsOf(group).filter(s => !modifiedOnly || isSettingModified(s));
        return items.length > 0;
    });

    if (!entries.length) {
        if (modifiedOnly) {
            container.innerHTML = `<div class="empty-state">
                <h3>No modified settings</h3>
                <p>Every visible setting in this view matches its default value.</p>
                <button type="button" class="btn btn-secondary" data-reset-filters>Show all settings</button>
            </div>`;
        } else {
            container.innerHTML = '<div class="empty-state"><h3>No settings available</h3><p>No settings were returned by the server.</p></div>';
        }
        return;
    }

    const collapsible = selectedCategory === 'all' && !modifiedOnly;
    container.innerHTML = entries.map(([groupKey, group]) => {
        const items = visibleSettingsOf(group).filter(s => !modifiedOnly || isSettingModified(s));
        const modCount = items.filter(isSettingModified).length;
        const isCollapsed = collapsible && collapsedGroups.has(groupKey);
        const modBadge = modCount ? `<span class="badge badge-modified">${modCount} modified</span>` : '';

        const header = collapsible
            ? `<button type="button" class="group-header" data-toggle-group="${esc(groupKey)}" aria-expanded="${!isCollapsed}">
                    <span class="group-header-left">
                        <span class="group-title">${esc(group.label || groupKey)}</span>
                        <span class="badge badge-count">${items.length}</span>
                        ${modBadge}
                    </span>
                    <span class="group-chevron">${SVG_CHEVRON}</span>
               </button>`
            : `<div class="group-header-static">
                    <span class="group-header-left">
                        <span class="group-title">${esc(group.label || groupKey)}</span>
                        <span class="badge badge-count">${items.length}</span>
                        ${modBadge}
                    </span>
               </div>`;

        return `<section class="group-card${isCollapsed ? ' collapsed' : ''}" data-group-card="${esc(groupKey)}">
            ${header}
            <div class="group-body">
                ${items.map(s => renderSettingRow(s)).join('')}
            </div>
        </section>`;
    }).join('');

    setupHolderMaps(container);
}

async function loadSettings() {
    const { signal } = activeRefresh;
    const container = $('settings-container');
    try {
        const grouped = await (await apiFetch('api/settings', { signal, cache: 'no-store' })).json();
        if (signal !== activeRefresh.signal) return false;
        settingsGroups = grouped;

        if (selectedCategory !== 'all' && !Object.hasOwn(grouped, selectedCategory)) {
            selectedCategory = 'all';
        }

        const restoreSetting = grouped.web?.items?.find(s => s.id === 'config_restore');
        $('config-backup-card').style.display = restoreSetting?.current === 'true' ? 'block' : 'none';

        renderSettings();
        updateTabCounts();
        if (searchQuery) renderSearchResults();
        return true;
    } catch (e) {
        if (signal === activeRefresh.signal) {
            $('settings-filter-bar').style.display = 'none';
            container.innerHTML = `<div class="error-state">Failed to load settings: ${esc(e.message)}</div>`;
        }
        return false;
    }
}

// ========================================
// Global Search Results
// ========================================

function matchesQuery(text) {
    return String(text || '').toLowerCase().includes(searchQuery);
}

function renderSearchResults() {
    const container = $('search-results');
    const q = searchQuery;

    const matchedSettings = [];
    for (const [_, group] of Object.entries(settingsGroups)) {
        const gLabel = group.label || '';
        for (const s of visibleSettingsOf(group)) {
            const optText = Object.values(s.options || {}).map(o => o.label).join(' ');
            if (matchesQuery(s.label) || matchesQuery(s.description) || matchesQuery(s.id) || matchesQuery(gLabel) || matchesQuery(optText)) {
                matchedSettings.push({ setting: s, groupLabel: gLabel });
            }
        }
    }

    const matchedActions = [];
    const seenActions = new Set();
    for (const source of [quickActionsGroups, actionsGroups]) {
        for (const [gk, group] of Object.entries(source)) {
            const gLabel = group.label || gk;
            for (const a of visibleActionsOf(group)) {
                if (seenActions.has(a.id)) continue;
                if (matchesQuery(a.label) || matchesQuery(a.description) || matchesQuery(a.id) || matchesQuery(gLabel)) {
                    seenActions.add(a.id);
                    matchedActions.push({ action: a, groupKey: gk });
                }
            }
        }
    }

    if (!matchedSettings.length && !matchedActions.length) {
        container.innerHTML = `<div class="empty-state">
            <h3>No matches for "${esc(q)}"</h3>
            <p>Try a shorter term such as camera, spool, ssh, hostname, or backup.</p>
            <button type="button" class="btn btn-secondary" data-clear-search>Clear search</button>
        </div>`;
        return;
    }

    let html = '';
    if (matchedSettings.length) {
        html += `<section class="group-card">
            <div class="group-header-static">
                <span class="group-header-left">
                    <span class="group-title">Matching settings</span>
                    <span class="badge badge-count">${matchedSettings.length}</span>
                </span>
            </div>
            <div class="group-body">
                ${matchedSettings.map(({ setting, groupLabel }) => renderSettingRow(setting, groupLabel)).join('')}
            </div>
        </section>`;
    }
    if (matchedActions.length) {
        html += `<section class="group-card">
            <div class="group-header-static">
                <span class="group-header-left">
                    <span class="group-title">Matching actions</span>
                    <span class="badge badge-count">${matchedActions.length}</span>
                </span>
            </div>
            <div class="group-body">
                ${matchedActions.map(({ action, groupKey }) => renderActionRow(action, groupKey)).join('')}
            </div>
        </section>`;
    }

    container.innerHTML = html;
    setupHolderMaps(container);
}

// ========================================
// Setting Updates & Actions
// ========================================

function requestSettingChange(settingId, value, revertFn) {
    const setting = findSetting(settingId);
    if (!setting) return;
    const opt = setting.options?.[value];
    if (!opt) return;

    const message = opt.confirm || `Change ${setting.label} to "${opt.label}"?`;
    const warning = 'Warning: Changing settings restarts related services and may interrupt printing.';

    showConfirmModal(
        `Update ${setting.label}`,
        `${message}\n\n${warning}`,
        inputValues => {
            doUpdateSetting(settingId, value, inputValues);
        },
        () => {
            if (revertFn) revertFn();
        },
        opt.inputs || null,
        safeUrl(setting.help_url)
    );
}

async function doUpdateSetting(key, value, inputValues) {
    showActionModal('Updating setting', 'Applying changes…', 'Running');
    $('action-log-wrap').classList.add('visible');

    try {
        const opts = { method: 'POST' };
        if (inputValues && Object.keys(inputValues).length > 0) {
            opts.headers = { 'Content-Type': 'application/json' };
            opts.body = JSON.stringify(inputValues);
        }
        const resp = await apiFetch(`api/settings/${key}/${value}`, opts);
        const saved = await streamResponse(resp, null, refreshSavedSettings);
        if (!saved) refreshAll();
    } catch (e) {
        appendLog(`\nERROR: ${e.message}`);
        setActionStatus('Could not confirm the save', 'error', 'Failed');
        enableCloseButton();
        refreshAll();
    }
}

async function refreshSavedSettings() {
    setActionStatus('Refreshing settings…', '', 'Saving');
    if (await refreshAll()) {
        setActionStatus('Setting saved and reloaded.', 'success', 'Completed');
    } else {
        setActionStatus('Saved, but could not refresh settings. Close this dialog and click Refresh.', 'warning', 'Saved');
    }
}

function runAction(id) {
    const actionConfig = actionsData.find(a => a.id === id);
    if (!actionConfig) return;
    currentAction = id;
    const title = actionConfig.label || id;

    if (actionConfig.confirm) {
        const message = typeof actionConfig.confirm === 'string'
            ? actionConfig.confirm
            : `Run "${title}"?`;
        const isDanger = /reset|switch|reboot/i.test(id);
        showConfirmModal(title, message, () => doRunAction(id, title), null, null, safeUrl(actionConfig.help_url), isDanger);
    } else {
        doRunAction(id, title);
    }
}

function doRunAction(id, title) {
    showActionModal(title, 'Executing command…', 'Running');
    $('action-log-wrap').classList.add('visible');
    execAction(id);
}

async function execAction(id) {
    try {
        const resp = await apiFetch(`api/action/${id}`, { method: 'POST' });
        await streamResponse(resp, id);
        refreshAll();
    } catch (e) {
        appendLog(`\nERROR: ${e.message}`);
        setActionStatus('Command failed.', 'error', 'Failed');
        enableCloseButton();
    }
}

async function streamResponse(resp, actionId = null, onSuccess = null) {
    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let fullLog = '';

    while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        const text = decoder.decode(value, { stream: true });
        fullLog += text;
        appendLog(text);
    }

    const lastLine = fullLog.trim().split('\n').pop() || '';
    const isSuccess = lastLine.startsWith('SUCCESS:');
    const isFailed = lastLine.startsWith('ERROR:');

    if (isSuccess && onSuccess) {
        await onSuccess();
    } else if (isSuccess) {
        setActionStatus('Completed successfully.', 'success', 'Completed');
    } else if (isFailed) {
        setActionStatus('Operation failed. Check the output below.', 'error', 'Failed');
    } else if (onSuccess) {
        setActionStatus('Could not confirm the save.', 'error', 'Failed');
    } else {
        setActionStatus('Completed.', '', 'Done');
    }

    enableCloseButton();

    if (actionId) {
        const actionConfig = actionsData.find(a => a.id === actionId);
        if (actionConfig?.download_file && isSuccess) {
            $('action-download-btn').style.display = 'inline-flex';
        }
    }
    return isSuccess;
}

// ========================================
// Modals
// ========================================

function renderConfirmInputs(inputs) {
    const wrap = $('confirm-input-wrap');
    if (!inputs || !inputs.length) {
        wrap.classList.remove('visible');
        wrap.innerHTML = '';
        return;
    }
    wrap.innerHTML = inputs.map(inp =>
        `<div>
            <label class="field-label" for="cfi-${esc(inp.name)}">${esc(inp.label || inp.name)}</label>
            <input type="text" class="input" style="width:100%" id="cfi-${esc(inp.name)}" name="${esc(inp.name)}"
                placeholder="${esc(inp.placeholder || '')}"
                data-regex="${esc(inp.regex || '')}"
                data-optional="${inp.optional ? 'true' : 'false'}">
            <div class="field-error" id="cfe-${esc(inp.name)}"></div>
        </div>`
    ).join('');
    wrap.querySelectorAll('input').forEach(el => el.addEventListener('input', validateConfirmInputs));
    wrap.classList.add('visible');
}

function validateConfirmInputs() {
    const wrap = $('confirm-input-wrap');
    if (!wrap.classList.contains('visible')) {
        $('confirm-btn').disabled = false;
        return;
    }
    let valid = true;
    wrap.querySelectorAll('input[name]').forEach(field => {
        const errEl = $('cfe-' + field.name);
        const val = field.value.trim();
        const rx = field.dataset.regex;
        if (!val) {
            if (field.dataset.optional !== 'true') valid = false;
            if (errEl) errEl.textContent = '';
        } else if (rx && !new RegExp(`^(?:${rx})$`).test(val)) {
            valid = false;
            if (errEl) errEl.textContent = 'Invalid format';
        } else {
            if (errEl) errEl.textContent = '';
        }
    });
    $('confirm-btn').disabled = !valid;
}

function getConfirmInputValues() {
    const wrap = $('confirm-input-wrap');
    const values = {};
    if (wrap.classList.contains('visible')) {
        wrap.querySelectorAll('input[name]').forEach(f => { values[f.name] = f.value.trim(); });
    }
    return values;
}

function showConfirmModal(title, message, onConfirm, onCancel, inputs, helpUrl, isDanger = false) {
    $('confirm-title').textContent = title;
    $('confirm-message').textContent = message;
    const helpLinkEl = $('confirm-help-link');
    const safeHelp = safeUrl(helpUrl);
    if (safeHelp) {
        helpLinkEl.innerHTML = `<a href="${esc(safeHelp)}" target="_blank" rel="noopener">View documentation ↗</a>`;
        helpLinkEl.classList.add('visible');
    } else {
        helpLinkEl.classList.remove('visible');
        helpLinkEl.innerHTML = '';
    }
    renderConfirmInputs(inputs);
    validateConfirmInputs();

    const confirmBtn = $('confirm-btn');
    confirmBtn.className = `btn ${isDanger ? 'btn-danger' : 'btn-primary'}`;
    confirmBtn.onclick = () => {
        const inputValues = getConfirmInputValues();
        const cb = confirmOnCancel;
        confirmOnCancel = null;
        $('confirm-modal').classList.remove('visible');
        document.body.classList.remove('modal-open');
        void cb;
        onConfirm(inputValues);
    };
    confirmOnCancel = onCancel || null;
    $('confirm-modal').classList.add('visible');
    document.body.classList.add('modal-open');
    const firstInput = $('confirm-input-wrap').querySelector('input');
    if (firstInput) firstInput.focus();
    else confirmBtn.focus();
}

function hideConfirmModal() {
    $('confirm-modal').classList.remove('visible');
    document.body.classList.remove('modal-open');
    if (confirmOnCancel) {
        const cb = confirmOnCancel;
        confirmOnCancel = null;
        cb();
    }
}

function showActionModal(title, message, badgeText = 'Running') {
    $('action-title').textContent = title;
    $('action-message').textContent = message;
    $('action-status-badge').textContent = badgeText;
    $('action-status-badge').className = 'modal-status-pill';
    $('action-error-banner').textContent = '';
    $('action-error-banner').classList.remove('visible');
    $('action-log').textContent = '';
    $('action-log-wrap').classList.remove('visible');
    $('action-progress').classList.remove('visible');
    $('action-progress-fill').style.width = '0%';
    $('action-progress-fill').classList.remove('indeterminate');
    $('action-download-btn').style.display = 'none';
    $('action-close-btn').disabled = true;
    $('action-copy-log-btn').textContent = 'Copy log';
    $('action-modal').classList.add('visible');
    document.body.classList.add('modal-open');
}

function hideActionModal() {
    $('action-modal').classList.remove('visible');
    document.body.classList.remove('modal-open');
}

function setActionStatus(message, tone, badgeText) {
    $('action-message').textContent = message;
    const badge = $('action-status-badge');
    if (badgeText) badge.textContent = badgeText;
    badge.className = 'modal-status-pill' + (tone ? ` ${tone}` : '');
}

function enableCloseButton() {
    $('action-close-btn').disabled = false;
}

function appendLog(text) {
    const el = $('action-log');
    el.textContent += text;
    el.scrollTop = el.scrollHeight;
}

// ========================================
// Copy & Download Helpers
// ========================================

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

async function downloadFile() {
    if (!currentAction) return;
    const errEl = $('action-error-banner');
    errEl.classList.remove('visible');
    try {
        const resp = await apiFetch(`api/action/${currentAction}/download`, { method: 'POST' });
        const blob = await resp.blob();
        const cd = resp.headers.get('content-disposition');
        let filename = 'download.bin';
        if (cd) {
            const match = cd.match(/filename="?([^"]+)"?/);
            if (match) filename = match[1];
        }
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = filename;
        a.click();
        URL.revokeObjectURL(a.href);
    } catch (e) {
        errEl.textContent = `Download failed: ${e.message}`;
        errEl.classList.add('visible');
    }
}

// ========================================
// Upgrade & Restore
// ========================================

function validateURL() {
    const url = $('url-input').value.trim();
    try {
        const isValid = Boolean(url) && ['http:', 'https:'].includes(new URL(url).protocol);
        $('download-btn').disabled = !isValid;
    } catch {
        $('download-btn').disabled = true;
    }
}

function setUpgradeFile(file) {
    selectedFile = file || null;
    $('file-display').textContent = selectedFile ? selectedFile.name : 'Drop a firmware .bin file here or click to browse';
    $('file-hint').textContent = selectedFile ? formatSize(selectedFile.size) : 'USB upgrade image (.bin)';
    $('file-clear').style.display = selectedFile ? 'inline-flex' : 'none';
    $('upload-btn').disabled = !selectedFile;
    if (!selectedFile) $('file-input').value = '';
}

function setRestoreFile(file) {
    selectedRestoreFile = file || null;
    $('restore-display').textContent = selectedRestoreFile ? selectedRestoreFile.name : 'Drop a backup .tar.gz file here or click to browse';
    $('restore-hint').textContent = selectedRestoreFile ? formatSize(selectedRestoreFile.size) : 'Up to 10 MB, created by Export';
    $('restore-clear').style.display = selectedRestoreFile ? 'inline-flex' : 'none';
    $('restore-btn').disabled = !selectedRestoreFile;
    if (!selectedRestoreFile) $('restore-input').value = '';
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
    zone.addEventListener('dragover', e => {
        e.preventDefault();
        zone.classList.add('dragover');
    });
    zone.addEventListener('dragleave', () => zone.classList.remove('dragover'));
    zone.addEventListener('drop', e => {
        e.preventDefault();
        zone.classList.remove('dragover');
        if (e.dataTransfer.files[0]) onFile(e.dataTransfer.files[0]);
    });
    input.addEventListener('change', () => {
        onFile(input.files[0] || null);
    });
}

function downloadUpgrade() {
    const url = $('url-input').value.trim();
    if (!url) return;
    showConfirmModal(
        'Download and upgrade',
        `Download and install firmware from:\n${url}\n\nThe printer may reboot when installation finishes.`,
        () => doDownloadUpgrade(url),
        null,
        null,
        '',
        true
    );
}

async function doDownloadUpgrade(url) {
    const btn = $('download-btn');
    btn.disabled = true;
    btn.textContent = 'Processing…';
    showActionModal('Firmware upgrade', 'Downloading and installing firmware…', 'Running');
    $('action-log-wrap').classList.add('visible');

    try {
        const resp = await apiFetch('api/upgrade/url', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url })
        });
        await streamResponse(resp);
    } catch (e) {
        appendLog(`\nERROR: ${e.message}`);
        setActionStatus('Upgrade failed.', 'error', 'Failed');
    } finally {
        enableCloseButton();
        btn.textContent = 'Download & upgrade';
        validateURL();
    }
}

function uploadUpgrade() {
    if (!selectedFile) return;
    showConfirmModal(
        'Upload and upgrade',
        `Upload and install "${selectedFile.name}" (${formatSize(selectedFile.size)})?\n\nThe printer may reboot when installation finishes.`,
        doUploadUpgrade,
        null,
        null,
        '',
        true
    );
}

function doUploadUpgrade() {
    if (!selectedFile) return;
    const btn = $('upload-btn');
    btn.disabled = true;
    btn.textContent = 'Uploading…';

    showActionModal('Firmware upgrade', 'Uploading firmware image…', 'Uploading');
    $('action-log-wrap').classList.add('visible');
    $('action-progress').classList.add('visible');

    const formData = new FormData();
    formData.append('file', selectedFile);

    const xhr = new XMLHttpRequest();
    let lastIdx = 0;
    const startTime = performance.now();

    xhr.open('POST', 'api/upgrade/upload');
    const jwt = getJWT();
    if (jwt) xhr.setRequestHeader('Authorization', `Bearer ${jwt}`);

    xhr.upload.onprogress = e => {
        if (e.lengthComputable) {
            const pct = (e.loaded / e.total) * 100;
            $('action-progress-fill').classList.remove('indeterminate');
            $('action-progress-fill').style.width = pct.toFixed(1) + '%';
            $('action-progress-text').textContent = `${pct.toFixed(1)}% (${formatSize(e.loaded)} / ${formatSize(e.total)})`;
        } else {
            $('action-progress-fill').classList.add('indeterminate');
            $('action-progress-text').textContent = 'Uploading…';
        }
        const elapsed = (performance.now() - startTime) / 1000;
        if (elapsed > 0) {
            $('action-speed').textContent = ((e.loaded * 8 / 1e6) / elapsed).toFixed(2) + ' Mbit/s';
        }
    };

    xhr.upload.onload = () => {
        setActionStatus('Installing firmware…', '', 'Installing');
        btn.textContent = 'Upgrading…';
        $('action-progress').classList.remove('visible');
    };

    xhr.onprogress = () => {
        const newText = xhr.responseText.substring(lastIdx);
        if (newText) {
            appendLog(newText);
            lastIdx = xhr.responseText.length;
        }
    };

    xhr.onload = () => {
        const newText = xhr.responseText.substring(lastIdx);
        if (newText) appendLog(newText);
        const lastLine = (xhr.responseText.trim().split('\n').pop() || '');
        if (lastLine.startsWith('SUCCESS:')) {
            setActionStatus('Upgrade completed. The system will reboot.', 'success', 'Completed');
        } else if (lastLine.startsWith('ERROR:')) {
            setActionStatus('Upgrade failed. Check the output below.', 'error', 'Failed');
        } else {
            setActionStatus('Completed.', '', 'Done');
        }
        enableCloseButton();
        btn.disabled = !selectedFile;
        btn.textContent = 'Upload & upgrade';
    };

    xhr.onerror = () => {
        appendLog('\nERROR: Upload failed\n');
        setActionStatus('Upload failed.', 'error', 'Failed');
        enableCloseButton();
        btn.disabled = !selectedFile;
        btn.textContent = 'Upload & upgrade';
    };

    xhr.send(formData);
}

function restoreConfig() {
    if (!selectedRestoreFile) return;
    showConfirmModal(
        'Restore extended config',
        `Replace the extended configuration with "${selectedRestoreFile.name}"?\n\nThe current folder is kept as extended.backup.N. Reboot the printer afterwards to apply it.`,
        () => doRestoreConfig(selectedRestoreFile),
        null,
        null,
        '',
        true
    );
}

async function doRestoreConfig(file) {
    showActionModal('Restore extended config', 'Uploading and restoring backup…', 'Running');
    $('action-log-wrap').classList.add('visible');

    const formData = new FormData();
    formData.append('file', file);
    try {
        const resp = await apiFetch('api/config/restore', { method: 'POST', body: formData });
        await streamResponse(resp);
        refreshAll();
    } catch (e) {
        appendLog(`\nERROR: ${e.message}`);
        setActionStatus('Restore failed.', 'error', 'Failed');
        enableCloseButton();
    }
}

// ========================================
// Refresh All
// ========================================

function refreshAll() {
    activeRefresh?.abort();
    const refresh = new AbortController();
    activeRefresh = refresh;
    const { signal } = refresh;
    const timeout = setTimeout(() => refresh.abort(), 30000);
    const btn = $('refresh-btn');
    btn.disabled = true;
    btn.querySelector('.refresh-icon').classList.add('spinner');
    btn.querySelector('.refresh-icon').innerHTML = '';

    actionsData = [];
    const settingsPromise = loadSettings();
    Promise.allSettled([
        settingsPromise,
        loadStatus(signal),
        loadLinks(signal),
        loadQuickActions(signal),
        loadActions(signal)
    ]).then(() => {
        clearTimeout(timeout);
        if (refresh !== activeRefresh) return;
        btn.disabled = false;
        const icon = btn.querySelector('.refresh-icon');
        icon.classList.remove('spinner');
        icon.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a9 9 0 1 1-2.64-6.36"/><polyline points="21 3 21 9 15 9"/></svg>';
    });
    return settingsPromise;
}

// ========================================
// Event Delegation & Init
// ========================================

function init() {
    applyTheme(getStoredTheme());
    if (window.matchMedia) {
        window.matchMedia('(prefers-color-scheme: light)').addEventListener('change', () => {
            if (getStoredTheme() === 'auto') applyTheme('auto');
        });
    }
    if (showHidden) $('hidden-notice').classList.add('visible');

    activeTab = parseInitialTab();
    setActiveTab(activeTab, false);

    $('theme-btn').addEventListener('click', cycleTheme);
    $('refresh-btn').addEventListener('click', refreshAll);

    $('search-input').addEventListener('input', e => setSearch(e.target.value));
    $('search-clear').addEventListener('click', () => {
        clearSearch();
        $('search-input').focus();
    });

    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            if (searchQuery) clearSearch();
            setActiveTab(btn.dataset.tab);
        });
    });

    $('modified-toggle').addEventListener('click', () => {
        modifiedOnly = !modifiedOnly;
        renderSettings();
    });

    $('settings-categories').addEventListener('click', e => {
        const pill = e.target.closest('[data-category]');
        if (!pill) return;
        selectedCategory = pill.dataset.category;
        renderSettings();
    });

    $('url-input').addEventListener('input', validateURL);
    $('download-btn').addEventListener('click', downloadUpgrade);
    $('upload-btn').addEventListener('click', uploadUpgrade);
    $('file-clear').addEventListener('click', () => setUpgradeFile(null));
    $('restore-btn').addEventListener('click', restoreConfig);
    $('restore-clear').addEventListener('click', () => setRestoreFile(null));

    bindDropzone('file-drop', 'file-input', setUpgradeFile);
    bindDropzone('restore-drop', 'restore-input', setRestoreFile);

    $('confirm-cancel-btn').addEventListener('click', hideConfirmModal);
    $('confirm-modal').addEventListener('click', e => {
        if (e.target === $('confirm-modal')) hideConfirmModal();
    });

    $('action-close-btn').addEventListener('click', hideActionModal);
    $('action-download-btn').addEventListener('click', downloadFile);
    $('action-copy-log-btn').addEventListener('click', async () => {
        const ok = await copyText($('action-log').textContent || '');
        const btn = $('action-copy-log-btn');
        btn.textContent = ok ? 'Copied' : 'Copy failed';
        setTimeout(() => { btn.textContent = 'Copy log'; }, 1600);
    });

    // Global delegated clicks for dynamic rows/controls.
    document.addEventListener('click', async e => {
        const copyBtn = e.target.closest('[data-copy]');
        if (copyBtn) {
            const ok = await copyText(copyBtn.dataset.copy);
            if (ok) {
                copyBtn.classList.add('copied');
                copyBtn.innerHTML = SVG_CHECK;
                setTimeout(() => {
                    copyBtn.classList.remove('copied');
                    copyBtn.innerHTML = SVG_COPY;
                }, 1400);
            }
            return;
        }

        const actionBtn = e.target.closest('[data-run-action]');
        if (actionBtn) {
            runAction(actionBtn.dataset.runAction);
            return;
        }

        const groupBtn = e.target.closest('[data-toggle-group]');
        if (groupBtn) {
            const key = groupBtn.dataset.toggleGroup;
            if (collapsedGroups.has(key)) collapsedGroups.delete(key);
            else collapsedGroups.add(key);
            const card = groupBtn.closest('[data-group-card]');
            const isCollapsed = collapsedGroups.has(key);
            card.classList.toggle('collapsed', isCollapsed);
            groupBtn.setAttribute('aria-expanded', String(!isCollapsed));
            return;
        }

        const segBtn = e.target.closest('.seg-btn[data-setting-id]');
        if (segBtn) {
            if (segBtn.getAttribute('aria-checked') === 'true') return;
            const id = segBtn.dataset.settingId;
            const val = segBtn.dataset.optValue;
            const group = segBtn.closest('[role="radiogroup"]');
            const prevBtn = group?.querySelector('[aria-checked="true"]');
            group?.querySelectorAll('.seg-btn').forEach(b => b.setAttribute('aria-checked', String(b === segBtn)));
            requestSettingChange(id, val, () => {
                group?.querySelectorAll('.seg-btn').forEach(b => b.setAttribute('aria-checked', String(b === prevBtn)));
            });
            return;
        }

        if (e.target.closest('[data-reset-filters]')) {
            modifiedOnly = false;
            selectedCategory = 'all';
            renderSettings();
            return;
        }

        if (e.target.closest('[data-clear-search]')) {
            clearSearch();
            $('search-input').focus();
        }
    });

    document.addEventListener('change', e => {
        const sel = e.target.closest('select[data-setting-id]');
        if (!sel) return;
        const id = sel.dataset.settingId;
        const val = sel.value;
        const prev = sel.dataset.prevValue || val;
        requestSettingChange(id, val, () => { sel.value = prev; });
    });

    document.addEventListener('keydown', e => {
        if (e.key === 'Escape') {
            if ($('confirm-modal').classList.contains('visible')) {
                hideConfirmModal();
                return;
            }
            if ($('action-modal').classList.contains('visible') && !$('action-close-btn').disabled) {
                hideActionModal();
                return;
            }
            if (searchQuery) {
                clearSearch();
                return;
            }
        }
        if (e.key === '/' && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)) {
            if (!$('confirm-modal').classList.contains('visible') && !$('action-modal').classList.contains('visible')) {
                e.preventDefault();
                $('search-input').focus();
            }
        }
    });

    refreshAll();
}

init();
