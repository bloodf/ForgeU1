// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
// SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

'use strict';

const { t, message, messageAttr } = window.U1I18n;

// Subscribe to all fields so we get state[] push updates too
const QUERY_OBJECTS = {
    filament_detect: null,
    print_task_config: null,
};

const FD_STATE_IDLE      = 0;
const FD_STATE_DETECTING = 1;

let ws = null;
let wsReady = false;
let connecting = true;
let requestId = 1;
const pendingRequests = new Map();
let channelsData = [];
let subscribed = false;
let initialized = false;
let refreshing = false;
let spoolmanActive = false;
let spoolmanUrl = null;
let forceGenericVendor = false;
// SpoolLink's `tag_store`: card UIDs live in native tags, or in `card_uids`.
let spoolmanTagApi = false;
let spoolmanSpools = new Map();
let spoolPickerChannel = null;
let spoolRefreshTimer = null;
const SPOOL_REFRESH_ACTIVE_MS = 3000;
const SPOOL_REFRESH_IDLE_MS = 30000;
let spoolPickerSpools = [];
let spoolPickerCurrentId = null;
let spoolPickerSuggestedIds = new Set();
let spoolAssignmentBusy = false;
let createSpoolContext = null;
let confirmResolve = null;

// Last known full status — merged incrementally from notify_status_update
let cachedStatus = {
    filament_detect: { info: [{}, {}, {}, {}], state: [0, 0, 0, 0] },
    print_task_config: {},
};

document.addEventListener('DOMContentLoaded', () => {
    if (initialized) return;
    initialized = true;
    initializeWebSocket();
    initializeEventListeners();
    initializeModals();
    document.addEventListener('u1-localechange', () => {
        renderConnectionStatus();
        renderRefreshButton();
        if (channelsData.length) renderChannels();
        if (document.getElementById('spoolman-modal').open) {
            const tab = document.getElementById('spool-tab-create').classList.contains('active') ? 'create' : 'assign';
            showSpoolTab(tab);
            document.getElementById('spoolman-modal-title').textContent =
                t("ui.spoolman-extruder", "Spoolman — Extruder {channel}", { channel: spoolPickerChannel + 1 });
            if (spoolPickerSpools.length) renderSpoolList(document.getElementById('spoolman-search').value);
        }
    });
});

// Moonraker authentication: Get JWT from Fluidd/Mainsail localStorage
function getJWT() {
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

// ── WebSocket ─────────────────────────────────────────────────────────────

function initializeWebSocket() {
    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
    const jwt = getJWT();
    ws = new WebSocket(`${protocol}//${location.host}/websocket`);

    ws.onopen = () => {
        const identifyBase = {
            client_name: 'filament-manager',
            version: '1.0.0',
            type: 'web',
            url: location.href,
        };
        const identifyWithAuth = jwt ? { ...identifyBase, access_token: jwt } : identifyBase;
        sendRPC('server.connection.identify', identifyWithAuth)
            .catch(error => {
                if (jwt && isAuthError(error)) {
                    return sendRPC('server.connection.identify', identifyBase);
                }
                throw error;
            })
            .then(() => {
                wsReady = true;
                connecting = false;
                renderConnectionStatus();
                renderRefreshButton();
                loadInitialData();
            }).catch(error => {
                if (isAuthError(error)) {
                    showStatus(t("ui.login-required-log-in-to-fluidd-or-mainsail-in-this-browser-then-reload-this-page", "Login required. Log in to Fluidd or Mainsail in this browser, then reload this page"), 'error');
                } else {
                    showStatus(t("ui.failed-to-connect-to-moonraker", "Failed to connect to Moonraker"), 'error');
                }
            });
    };

    ws.onclose = () => {
        wsReady = false;
        subscribed = false;
        connecting = false;
        renderConnectionStatus();
        renderRefreshButton();
        showStatus(t("ui.disconnected-reconnecting", "Disconnected — reconnecting…"), 'error');
        setTimeout(initializeWebSocket, 2000);
    };

    ws.onerror = () => showStatus(t("ui.websocket-error", "WebSocket error"), 'error');

    ws.onmessage = (event) => {
        const msg = JSON.parse(event.data);

        // Push update from subscription
        if (msg.method === 'notify_status_update') {
            const update = msg.params[0];
            if (update.filament_detect) {
                Object.assign(cachedStatus.filament_detect, update.filament_detect);
            }
            if (update.print_task_config) {
                Object.assign(cachedStatus.print_task_config, update.print_task_config);
            }
            rebuildFromCache();
            return;
        }

        if (msg.method === 'notify_spoolman_status_changed') {
            setSpoolmanActive(!!msg.params?.[0]?.spoolman_connected);
            return;
        }

        // RPC response
        if (msg.id && pendingRequests.has(msg.id)) {
            const { resolve, reject } = pendingRequests.get(msg.id);
            pendingRequests.delete(msg.id);
            if (msg.error) reject(msg.error); else resolve(msg.result);
        }
    };
}

// Moonraker answers 401 when a login is missing, or when a saved one has expired
function isAuthError(error) {
    return error?.code === 401 || /unauthorized|jwt/i.test(error?.message || '');
}

function sendRPC(method, params = {}) {
    return new Promise((resolve, reject) => {
        if (!ws || ws.readyState !== WebSocket.OPEN) {
            reject(new Error(t("ui.websocket-not-connected", "WebSocket not connected")));
            return;
        }
        const id = requestId++;
        pendingRequests.set(id, { resolve, reject });
        ws.send(JSON.stringify({ jsonrpc: '2.0', method, params, id }));
        setTimeout(() => {
            if (pendingRequests.has(id)) {
                pendingRequests.delete(id);
                reject(new Error(t("ui.request-timeout", "Request timeout")));
            }
        }, 30000);
    });
}

async function sendGcode(gcode) {
    try {
        return await sendRPC('printer.gcode.script', { script: gcode });
    } catch (error) {
        if (error.message && error.message.includes('!!')) {
            const m = error.message.match(/!!\s*(.+)/);
            if (m) throw new Error(m[1]);
        }
        throw error;
    }
}

// Text for a quoted G-code parameter. A quote or line break would end the value,
// and Klipper cuts the command off at `#`, `*` or `;`, even inside quotes.
function sanitizeGcodeStr(val) {
    return String(val ?? '').replace(/[\\"#*;\x00-\x1f\x7f]/g, '').trim();
}

function sanitizeFilamentType(val) {
    const type = String(val ?? '').trim();
    if (!/^[A-Za-z0-9+ _-]+$/.test(type)) throw new Error(t("ui.filament-type-has-unsupported-characters", "Filament type has unsupported characters"));
    return type;
}

// Assigns a spool through SpoolLink's endpoint, which does not wait for G-code
// that is running. A spoolId of 0 clears the channel. Moonraker builds without
// the endpoint get the SET_SPOOL_ID macro. Returns whether the endpoint was used:
// it answers once the spool is applied and the tag is linked, the macro before.
async function assignSpool(channel, spoolId, cardUid) {
    try {
        await sendRPC('server.spoollink.assign',
            { channel, spool_id: spoolId, card_uid: cardUid || '' });
        return true;
    } catch (error) {
        if (error.code !== -32601 && !error.message?.includes('Method not found')) throw error;
        await sendGcode(`SET_SPOOL_ID LANE=E${channel} SPOOL_ID=${spoolId}`);
        return false;
    }
}

async function queryAndSubscribe() {
    if (!subscribed) {
        await sendRPC('printer.objects.subscribe', { objects: QUERY_OBJECTS });
        subscribed = true;
    }
    const result = await sendRPC('printer.objects.query', { objects: QUERY_OBJECTS });
    return result.status;
}

// ── Connection status ─────────────────────────────────────────────────────

function renderConnectionStatus() {
    const dot = document.getElementById('connection-status');
    const text = document.getElementById('connection-text');
    if (dot) dot.className = 'status-dot ' + (wsReady ? 'connected' : 'disconnected');
    if (text) text.textContent = connecting ? t("ui.connecting", "Connecting…")
        : wsReady ? t("ui.connected", "Connected") : t("ui.disconnected", "Disconnected");
}

function renderRefreshButton() {
    const btn = document.getElementById('refresh-all');
    if (!btn) return;
    btn.disabled = refreshing || !wsReady;
    btn.querySelector('.spinner').hidden = !refreshing;
    document.getElementById('refresh-label').textContent = refreshing
        ? t("ui.reading", "Reading…") : t("ui.read-spool-tags", "Read spool tags");
}

// ── Initial data load (no gcodes — shows existing printer state) ──────────

function setSpoolmanActive(active) {
    if (active === spoolmanActive) return;
    spoolmanActive = active;
    rebuildFromCache();
    refreshSpoolsNow();
}

function loadSpoolmanStatus() {
    sendRPC('server.spoolman.status')
        .then(status => setSpoolmanActive(!!status.spoolman_connected))
        .catch(() => {});

    sendRPC('server.config').then(config => {
        spoolmanUrl = config.config?.spoolman?.server || null;

        const rawForceGeneric =
            config.config?.spoollink?.force_generic_vendor;

        forceGenericVendor =
            rawForceGeneric === true ||
            String(rawForceGeneric).toLowerCase() === 'true';

        spoolmanTagApi =
            String(config.config?.spoollink?.tag_store).toLowerCase() === 'native';

        // Config may arrive after the first channel render.
        rebuildFromCache();
    }).catch(() => {});
}

async function loadInitialData() {
    try {
        const [status] = await Promise.all([queryAndSubscribe(), loadSpoolmanStatus()]);
        mergeStatus(status);
        rebuildFromCache();
        if (spoolmanActive) await refreshSpoolWeights();
    } catch (err) {
        showStatus(t("ui.load-failed", "Load failed: {error}", { error: err.message }), 'error');
    }
}

async function spoolmanRequest(requestMethod, path, options = {}) {
    const params = { request_method: requestMethod, path };
    if (options.query) params.query = options.query;
    if (options.body !== undefined) params.body = options.body;
    return await sendRPC('server.spoolman.proxy', params);
}

async function fetchSpoolmanList(path) {
    const limit = 1000;
    const isSpool = path === '/v1/spool';
    const spools = new Map();
    for (let offset = 0;; offset += limit) {
        const query = isSpool ? `limit=${limit}&offset=${offset}` : `limit=${limit}`;
        const page = await spoolmanRequest('GET', path, { query });
        if (!Array.isArray(page)) throw new Error(t("ui.spoolman-invalid-list", "Spoolman returned an invalid list for {path}", { path }));
        if (!isSpool) return page;
        const count = spools.size;
        for (const spool of page) {
            if (!Number.isSafeInteger(spool?.id)) throw new Error(t("ui.spoolman-invalid-id", "Spoolman returned an invalid spool ID"));
            spools.set(spool.id, spool);
        }
        if (page.length < limit) return [...spools.values()];
        if (spools.size === count) throw new Error(t("ui.spoolman-repeated-page", "Spoolman repeated a page of spools"));
    }
}

async function fetchSpoolmanSpool(id) {
    try {
        const spool = await spoolmanRequest('GET', `/v1/spool/${id}`);
        return Number.isSafeInteger(spool?.id) && spool.id === Number(id) ? spool : null;
    } catch { return null; }
}

async function refreshSpoolWeights() {
    if (!spoolmanActive || !wsReady) return;
    const activeIds = [...new Set(channelsData.map(ch => ch.spool_id).filter(id => id != null))];
    if (activeIds.length === 0) return;
    await Promise.all(activeIds.map(async id => {
        const spool = await fetchSpoolmanSpool(id);
        if (spool) spoolmanSpools.set(id, spool);
    }));
    rebuildFromCache();
}

// Polls while the page is visible and Spoolman is connected. Keeps a single
// timer, as a refresh that is still running schedules the next one itself.
function scheduleSpoolRefresh() {
    clearTimeout(spoolRefreshTimer);
    if (document.hidden || !spoolmanActive) return;
    const hasActiveSpool = channelsData.some(ch => ch.spool_id != null);
    const delay = hasActiveSpool ? SPOOL_REFRESH_ACTIVE_MS : SPOOL_REFRESH_IDLE_MS;
    spoolRefreshTimer = setTimeout(async () => {
        await refreshSpoolWeights();
        scheduleSpoolRefresh();
    }, delay);
}

function refreshSpoolsNow() {
    if (!document.hidden) refreshSpoolWeights();
    scheduleSpoolRefresh();
}

function mergeStatus(status) {
    if (status.filament_detect)   Object.assign(cachedStatus.filament_detect,   status.filament_detect);
    if (status.print_task_config) Object.assign(cachedStatus.print_task_config, status.print_task_config);
}

function rebuildFromCache() {
    const fd  = cachedStatus.filament_detect;
    const ptc = cachedStatus.print_task_config;
    const detectInfo = fd.info || [{}, {}, {}, {}];
    const fdState    = fd.state || [0, 0, 0, 0];

    channelsData = [];
    for (let i = 0; i < 4; i++) {
        channelsData.push(parseChannelInfo(i, detectInfo[i] || {}, fdState[i] || 0, ptc));
    }
    renderChannels();
}

// ── Manual refresh (runs FILAMENT_DT gcodes) ──────────────────────────────

async function refreshAllChannels() {
    if (refreshing) return;
    if (!wsReady) { showStatus(t("ui.waiting-for-connection", "Waiting for connection…"), 'info'); return; }

    refreshing = true;
    renderRefreshButton();

    try {
        const gcodes = [];
        for (let i = 0; i < 4; i++) gcodes.push(`FILAMENT_DT_CLEAR CHANNEL=${i}`);
        for (let i = 0; i < 4; i++) gcodes.push(`FILAMENT_DT_UPDATE CHANNEL=${i}`);
        await sendGcode(gcodes.join('\n'));
    } catch (err) {
        showStatus(t("ui.refresh-failed", "Refresh failed: {error}", { error: err.message }), 'error');
    } finally {
        refreshing = false;
        renderRefreshButton();
    }
}

async function refreshSingleChannel(channel) {
    if (!wsReady) { showStatus(t("ui.waiting-for-connection", "Waiting for connection…"), 'info'); return; }
    try {
        await sendGcode(`FILAMENT_DT_CLEAR CHANNEL=${channel}\nFILAMENT_DT_UPDATE CHANNEL=${channel}`);
    } catch (err) {
        showStatus(t("ui.refresh-failed", "Refresh failed: {error}", { error: err.message }), 'error');
    }
}

// ── Channel parsing ───────────────────────────────────────────────────────

function parseChannelInfo(i, fd, fdState, ptc) {
    // CARD_UID always from filament_detect
    const uid = fd.CARD_UID || [];
    const hasUid = uid.length > 0;
    const cardType = fd.CARD_TYPE || null;
    const fdMainType = fd.MAIN_TYPE && fd.MAIN_TYPE !== 'NONE' ? fd.MAIN_TYPE : null;
    const present = fdState === FD_STATE_DETECTING || hasUid;

    // official flag and existence from print_task_config
    const isOfficial = !!(ptc.filament_official && ptc.filament_official[i]);
    const filamentExists = !!(ptc.filament_exist && ptc.filament_exist[i]);

    // Basic info from print_task_config
    const ptcType       = ptc.filament_type       && ptc.filament_type[i];
    const ptcVendor     = ptc.filament_vendor      && ptc.filament_vendor[i];
    const ptcSubType    = ptc.filament_sub_type    && ptc.filament_sub_type[i];
    const ptcColorMulti = ptc.filament_color_multi && ptc.filament_color_multi[i];
    const ptcColorRgba  = ptc.filament_color_rgba  && ptc.filament_color_rgba[i];
    const spoolId       = ptc.filament_spool_id?.[i] > 0
        ? ptc.filament_spool_id[i] : null;

    const type    = ptcType    && ptcType    !== 'NONE' ? ptcType    : null;
    const vendor  = ptcVendor  && ptcVendor  !== 'NONE' ? ptcVendor  : null;
    const subtype = (ptcSubType == null || ptcSubType === 'NONE') ? null : ptcSubType;

    // Color from print_task_config
    let firstColor = null, alpha = 0xFF, additionalColors = [];
    if (ptcColorMulti && ptcColorMulti.nums > 0 && ptcColorMulti.colors) {
        const cols = ptcColorMulti.colors.slice(0, ptcColorMulti.nums);
        if (cols[0]) firstColor = cols[0].toUpperCase();
        alpha = ptcColorMulti.alpha !== undefined ? ptcColorMulti.alpha : 0xFF;
        additionalColors = cols.slice(1).map(c => c ? c.toUpperCase() : null).filter(Boolean);
    } else if (ptcColorRgba && ptcColorRgba.length >= 6) {
        firstColor = ptcColorRgba.substring(0, 6).toUpperCase();
        alpha = ptcColorRgba.length >= 8 ? parseInt(ptcColorRgba.substring(6, 8), 16) : 0xFF;
    }

    const spoolInfo = spoolId != null ? (spoolmanSpools.get(spoolId) ?? null) : null;
    const remainingWeight = spoolInfo != null && spoolInfo.remaining_weight != null
        ? Math.round(spoolInfo.remaining_weight) : null;

    // A bare UID card (third-party / unprogrammed) carries no filament
    // metadata, so the tag reports sentinel defaults — RGB_1 reads back as
    // FFFFFF (white) and the temps/diameter come back as zeros. Only
    // the Card UID is trustworthy in that case, so suppress the derived fields
    // unless the tag actually carries filament data (a material type or vendor).
    const rfidVendor  = fd.VENDOR && fd.VENDOR !== 'NONE' ? fd.VENDOR : null;
    const rfidHasData = !!(fdMainType || rfidVendor);
    const rawRfidSubtype = fd.SUB_TYPE && fd.SUB_TYPE !== 'NONE' ? fd.SUB_TYPE : null;
    const rfidData = hasUid ? {
        type:     fdMainType,
        sub_type: rawRfidSubtype && rawRfidSubtype !== 'Basic' ? rawRfidSubtype : null,
        variant:  rawRfidSubtype,
        vendor:   rfidVendor,
        color:    rfidHasData && fd.RGB_1 != null ? (fd.RGB_1 & 0xFFFFFF).toString(16).padStart(6, '0').toUpperCase() : null,
        min_temp: rfidHasData ? (fd.HOTEND_MIN_TEMP || null) : null,
        max_temp: rfidHasData ? (fd.HOTEND_MAX_TEMP || null) : null,
        bed_temp: rfidHasData ? (fd.BED_TEMP        || null) : null,
        diameter: rfidHasData && fd.DIAMETER ? fd.DIAMETER / 100.0 : null,
        weight:   rfidHasData ? (fd.WEIGHT          || null) : null,
    } : null;

    const cmpStr = (a, b) => !!(a && b && a.toLowerCase() !== b.toLowerCase());

    const spoolmanVendor = spoolInfo?.filament?.vendor?.name || null;
    const forceGenericApplied =
        forceGenericVendor &&
        rfidData?.vendor?.toLowerCase() === 'generic' &&
        !!spoolmanVendor &&
        spoolmanVendor.toLowerCase() !== 'generic' &&
        spoolmanVendor.toLowerCase() !== 'snapmaker';

    let mismatch = false;
    if (rfidData && spoolInfo) {
        const sm = spoolInfo.filament || {};
        const smColor = sm.color_hex ? sm.color_hex.replace('#', '').toUpperCase() : null;
        if (cmpStr(rfidData.type, sm.material)) mismatch = true;
        if (!forceGenericApplied && cmpStr(rfidData.vendor, sm.vendor?.name)) mismatch = true;
        if (rfidData.color && smColor && rfidData.color !== smColor) mismatch = true;
    } else if (rfidData) {
        if (cmpStr(rfidData.type,     type))    mismatch = true;
        if (cmpStr(rfidData.vendor,   vendor))  mismatch = true;
        if (cmpStr(rfidData.sub_type, subtype)) mismatch = true;
        if (rfidData.color && firstColor && rfidData.color !== firstColor) mismatch = true;
    }

    const ptcSources = [];
    if (isOfficial) ptcSources.push('official');
    if (spoolId > 0) ptcSources.push('spoolman');
    if (ptcSources.length === 0) {
        if (type)                ptcSources.push('user');
        else if (filamentExists) ptcSources.push('unknown');
    }

    return {
        channel: i,
        present,
        filament_exists: filamentExists,
        official: isOfficial,
        uid,
        card_type: cardType,
        spool_id: spoolId,
        rfid_data: rfidData,
        mismatch,
        force_generic_applied: forceGenericApplied,
        display_vendor: forceGenericApplied ? spoolmanVendor : vendor,
        ptc_sources: ptcSources,
        filament: {
            type,
            brand: vendor,
            subtype,
            first_color: firstColor,
            alpha,
            additional_colors: additionalColors,
            remaining_weight: remainingWeight,
            // Extended fields only available via RFID
            diameter:     isOfficial && fd.DIAMETER         ? fd.DIAMETER / 100.0     : null,
            min_temp:     isOfficial                        ? fd.HOTEND_MIN_TEMP || null : null,
            max_temp:     isOfficial                        ? fd.HOTEND_MAX_TEMP || null : null,
            weight:       isOfficial                        ? fd.WEIGHT     || null   : null,
        },
    };
}

// ── Rendering ─────────────────────────────────────────────────────────────

function renderChannels() {
    const grid = document.getElementById('channels-grid');
    grid.innerHTML = '';
    channelsData.forEach(ch => grid.appendChild(createChannelCard(ch)));
}

function createChannelCard(channel) {
    const card = document.createElement('div');
    card.className = 'channel-card';
    card.dataset.channel = channel.channel;

    const displayCh = channel.channel + 1;
    const { present, filament_exists: filamentExists, official: isOfficial,
            filament, card_type, uid,
            spool_id: spoolId, mismatch, display_vendor: displayVendor,
            ptc_sources: ptcSources } = channel;
    const hasUid = uid.length > 0;
    const hasPtcInfo = !!filament.type;
    const showBody = present || filamentExists || hasPtcInfo || spoolmanActive;

    // ── Header ──
    const header = document.createElement('div');
    header.className = 'channel-header';

    const titleEl = document.createElement('span');
    titleEl.className = 'channel-title';
    titleEl.textContent = t("ui.extruder-number", "Extruder {channel}", { channel: displayCh });
    header.appendChild(titleEl);

    const badgesDiv = document.createElement('div');
    badgesDiv.className = 'header-badges';

    // Slot 1: [Empty] when nothing else to show
    if (ptcSources.length === 0 && !hasUid && !present) {
        const b = document.createElement('span');
        b.className = 'tag-type-badge';
        b.textContent = t("ui.empty", "Empty");
        badgesDiv.appendChild(b);
    }

    // Slot 2: config source — Official / Spoolman / User / Unknown
    for (const src of ptcSources) {
        const b = document.createElement('span');
        if (src === 'official') {
            b.className = 'tag-type-badge official';
            b.textContent = t("ui.official", "Official");
        } else if (src === 'spoolman') {
            b.className = 'tag-type-badge spoolman';
            b.textContent = 'Spoolman';
            b.addEventListener('mouseenter', () => {
                const spool = spoolId != null ? spoolmanSpools.get(spoolId) : null;
                if (!spool) return;
                const rows = [{ label: 'ID', value: `#${spool.id}` }];
                if (spool.filament.name)            rows.push({ label: t("ui.name", "Name"),      value: spool.filament.name });
                if (spool.filament.vendor?.name)    rows.push({ label: t("ui.brand", "Brand"),     value: spool.filament.vendor.name });
                if (spool.filament.material)        rows.push({ label: t("ui.material", "Material"),  value: spool.filament.material });
                const smHexes = spool.filament.multi_color_hexes
                    ? spool.filament.multi_color_hexes.split(',').map(c => c.trim()).filter(Boolean)
                    : (spool.filament.color_hex ? [spool.filament.color_hex] : null);
                if (smHexes && smHexes.length > 0) {
                    const html = smHexes.map(normalizeSwatchColor).filter(Boolean).map(c =>
                        `<span class="color-swatch" style="background:#${escHtml(c)}" title="#${escHtml(c)}"></span><span>#${escHtml(c)}</span>`
                    ).join(' ');
                    rows.push({ label: t("ui.color", "Color"), html });
                }
                if (spool.remaining_weight != null) rows.push({ label: t("ui.remaining", "Remaining"), value: `${Math.round(spool.remaining_weight)} g` });
                if (spool.filament.weight  != null) rows.push({ label: t("ui.total", "Total"),     value: `${spool.filament.weight} g` });
                const storedUids = parseCardUids(spool);
                rows.push({ label: t("ui.rfid-tags", "RFID tags"), html: storedUids.length
                    ? storedUids.map(uidHtml).join(', ')
                    : message("ui.none-stored", "none stored") });
                showPopover(b, rows);
            });
            b.addEventListener('mouseleave', hidePopover);
        } else if (src === 'unknown') {
            b.className = 'tag-type-badge unknown';
            b.textContent = t("ui.unknown", "Unknown");
        } else {
            b.className = 'tag-type-badge user';
            b.textContent = t("ui.user", "User");
        }
        badgesDiv.appendChild(b);
    }

    // Slot 3: physical presence — RFID (tag read) or Detecting (in progress)
    if (hasUid) {
        const b = document.createElement('span');
        b.className = 'tag-type-badge rfid';
        b.textContent = 'RFID';
        if (channel.rfid_data) {
            b.addEventListener('mouseenter', () => {
                const rfid = channel.rfid_data;
                const rows = [];
                if (rfid.type     != null) rows.push({ label: t("ui.type", "Type"),    value: rfid.type });
                if (rfid.sub_type != null) rows.push({ label: t("ui.subtype", "Subtype"), value: rfid.sub_type });
                if (rfid.vendor   != null) rows.push({ label: t("ui.vendor", "Vendor"),  value: rfid.vendor });
                if (rfid.color    != null) rows.push({ label: t("ui.color", "Color"),   value: `#${rfid.color}` });
                if (rfid.bed_temp != null) rows.push({ label: t("ui.bed", "Bed"),     value: `${rfid.bed_temp} °C` });
                if (rfid.min_temp != null) rows.push({ label: t("ui.hotend", "Hotend"),  value: `${rfid.min_temp}–${rfid.max_temp ?? '?'} °C` });
                rows.push({ label: 'UID', value: uid.map(b => b.toString(16).padStart(2, '0').toUpperCase()).join(':') });
                showPopover(b, rows);
            });
            b.addEventListener('mouseleave', hidePopover);
        }
        badgesDiv.appendChild(b);
    } else if (present) {
        const b = document.createElement('span');
        b.className = 'tag-type-badge detecting';
        b.textContent = t("ui.detecting", "Detecting");
        badgesDiv.appendChild(b);
    }

    const mBadge = document.createElement('span');
    mBadge.className = 'tag-type-badge' + (mismatch ? ' mismatch' : '');
    mBadge.textContent = t("ui.mismatch", "⚠ Mismatch");
    mBadge.style.display = mismatch ? '' : 'none';
    mBadge.addEventListener('click', e => { e.stopPropagation(); openMismatchModal(channel.channel); });
    badgesDiv.appendChild(mBadge);

    header.appendChild(badgesDiv);
    card.appendChild(header);

    // ── Body ──
    const body = document.createElement('div');
    body.className = 'channel-body';

    if (!showBody) {
        const empty = document.createElement('div');
        empty.className = 'channel-empty';
        empty.textContent = t("ui.no-spool-detected", "No spool detected");
        body.appendChild(empty);
    } else {
        const grid = document.createElement('div');
        grid.className = 'field-grid';

        const addRow = (label, html) => {
            const lEl = document.createElement('span');
            lEl.className = 'field-label';
            lEl.textContent = label;
            const vEl = document.createElement('span');
            vEl.className = 'field-value';
            vEl.innerHTML = html;
            grid.appendChild(lEl);
            grid.appendChild(vEl);
        };

        const na = '<span class="field-unknown">N/A</span>';

        if (filament.type) {
            const subtypePart = filament.subtype ? ` ${filament.subtype}` : '';
            const profileName = `${displayVendor || filament.brand || 'Generic'} ${filament.type}${subtypePart}`.trim();
            addRow(t("ui.material", "Material"),
                `<span class="orca-profile-name">${escHtml(profileName)}</span>` +
                `<button type="button" class="copy-name-btn" aria-label="Copy name">⧉</button>`);
            grid.lastElementChild.querySelector('.copy-name-btn').addEventListener('click', () => {
                copyToClipboard(profileName)
                    .then(() => showStatus(t("ui.filament-name-copied", "Filament name copied"), 'success'))
                    .catch(() => showStatus(t("ui.failed-to-copy-filament-name", "Failed to copy filament name"), 'error'));
            });
        } else {
            addRow(t("ui.material", "Material"), na);
        }

        if (spoolmanActive) {
            let spoolIdHtml = na;
            if (spoolId != null) {
                const safeSpoolId = escHtml(spoolId);
                spoolIdHtml = `#${safeSpoolId}`;
                if (spoolmanUrl && /^https?:\/\//i.test(spoolmanUrl)) {
                    const safeUrl = escHtml(spoolmanUrl.replace(/\/+$/, ''));
                    spoolIdHtml += ` <a href="${safeUrl}/spool/show/${encodeURIComponent(String(spoolId))}" target="_blank" rel="noopener">↗</a>`;
                }
            }
            addRow(t("ui.spool-id", "Spool ID"), spoolIdHtml);
            addRow(t("ui.remaining", "Remaining"), filament.remaining_weight != null
                ? `<span class="spool-remaining">${escHtml(filament.remaining_weight)} g</span>`
                : na);
        }

        if (filament.first_color) {
            const alphaStr = filament.alpha < 0xFF ? ` ${(filament.alpha / 255 * 100).toFixed(0)}%` : '';
            const colorHtml = [filament.first_color, ...filament.additional_colors].map(h => {
                const sh = normalizeColor(h) || 'CCCCCC';
                return `<span class="color-swatch" style="background:#${sh}" title="#${sh}"></span><span>#${sh}</span>`;
            }).join(' ') + alphaStr;
            addRow(t("ui.color", "Color"), colorHtml);
        } else {
            addRow(t("ui.color", "Color"), na);
        }

        const uidHex = hasUid
            ? uid.map(b => b.toString(16).padStart(2, '0').toUpperCase()).join(':')
            : null;
        const uidDisplay = uidHex
            ? `<span class="uid-value">${uidHex}</span>${card_type ? ` (${escHtml(card_type)})` : ''}`
            : na;
        addRow(t("ui.card-uid", "Card UID"), uidDisplay);

        body.appendChild(grid);
    }
    card.appendChild(body);

    // ── Actions ──
    const actions = document.createElement('div');
    actions.className = 'channel-actions';

    const mkBtn = (text, extra, handler) => {
        const btn = document.createElement('button');
        btn.className = 'channel-action-btn' + (extra ? ' ' + extra : '');
        btn.textContent = text;
        btn.addEventListener('click', handler);
        return btn;
    };

    actions.appendChild(mkBtn(t("ui.refresh", "↻ Refresh"), '', () => refreshSingleChannel(channel.channel)));
    actions.appendChild(mkBtn(t("ui.user-message", "✎ User"), '', () => openOverwriteModal(channel.channel)));
    actions.appendChild(mkBtn(t("ui.reset", "Reset"), '', () => resetChannel(channel.channel)));
    if (spoolmanActive) {
        actions.appendChild(mkBtn(t("ui.spoolman", "⊕ Spoolman"), '', () => openSpoolPicker(channel.channel)));
    }

    card.appendChild(actions);
    return card;
}

// ── Info popover ──────────────────────────────────────────────────────────

function showPopover(anchorEl, rows) {
    const popover = document.getElementById('info-popover');
    popover.innerHTML = rows.map(r =>
        `<div class="popover-row">` +
        `<span class="popover-label">${escHtml(r.label)}</span>` +
        `<span class="popover-value">${r.html !== undefined ? r.html : escHtml(r.value)}</span>` +
        `</div>`
    ).join('');

    popover.style.visibility = 'hidden';
    popover.style.display = 'block';

    const rect = anchorEl.getBoundingClientRect();
    const pw = popover.offsetWidth;
    const ph = popover.offsetHeight;
    let top  = rect.bottom + 6;
    let left = rect.left;

    if (left + pw > window.innerWidth - 8)  left = window.innerWidth  - pw - 8;
    if (top  + ph > window.innerHeight - 8) top  = rect.top - ph - 6;

    popover.style.top  = `${top}px`;
    popover.style.left = `${left}px`;
    popover.style.visibility = '';
}

function hidePopover() {
    document.getElementById('info-popover').style.display = 'none';
}

// ── Spoolman helpers ──────────────────────────────────────────────────────

// UID and colour normalisation, the card UID stores (native tags, or the
// SpoolLink `card_uids` wire format), filament matching, and the Spoolman
// payload builders.

function cleanText(value) {
    return value == null ? '' : String(value).trim();
}

function normalizeText(value) {
    return cleanText(value).toLowerCase();
}

function finiteNumber(value) {
    if (value === '' || value == null) return null;
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : null;
}

function normalizeUid(value) {
    if (Array.isArray(value) || ArrayBuffer.isView(value)) {
        const bytes = Array.from(value);
        if (bytes.length === 0 || bytes.every(byte => Number(byte) === 0)) return '';
        if (bytes.some(byte => !Number.isInteger(Number(byte)) || Number(byte) < 0 || Number(byte) > 255)) return '';
        return bytes.map(byte => Number(byte).toString(16).padStart(2, '0')).join('').toUpperCase();
    }

    let uid = cleanText(value).replace(/^0x/i, '').replace(/[\s:,.-]/g, '');
    if (!uid || uid.length % 2 !== 0 || !/^[0-9a-f]+$/i.test(uid) || /^0+$/.test(uid)) return '';
    return uid.toUpperCase();
}

function decodeExtraString(value) {
    let decoded = cleanText(value);
    if (decoded.length >= 2 && decoded.startsWith('"') && decoded.endsWith('"')) {
        try {
            const parsed = JSON.parse(decoded);
            if (typeof parsed === 'string') decoded = parsed;
        } catch {
            decoded = decoded.slice(1, -1);
        }
    }
    return decoded;
}

function encodeExtraString(value) {
    return JSON.stringify(cleanText(value));
}

function parseCardUids(spool) {
    const values = spoolmanTagApi
        ? (spool?.tags || []).map(tag => tag?.uid)
        : decodeExtraString(spool?.extra?.card_uids || '').split(',');
    const seen = new Set();
    const uids = [];
    for (const value of values) {
        const uid = normalizeUid(value);
        if (uid && !seen.has(uid)) {
            seen.add(uid);
            uids.push(uid);
        }
    }
    return uids;
}

function normalizeColor(value) {
    const color = cleanText(value).replace(/^#/, '').toUpperCase();
    return /^[0-9A-F]{6}$/.test(color) ? color : '';
}

function normalizeSwatchColor(value) {
    const color = cleanText(value).replace(/^#/, '').toUpperCase();
    return /^[0-9A-F]{6}([0-9A-F]{2})?$/.test(color) ? color : '';
}

function materialDensity(material) {
    const wanted = cleanText(material).toUpperCase();
    return MATERIALS.find(([name]) => name === wanted)?.[1] || 1.24;
}

// A rough colour word for the seeded filament name. It only has to read better
// than a hex code: the field stays editable, and filament matching compares the
// RGB value rather than the name.
function colorName(value) {
    const color = normalizeColor(value);
    if (!color) return '';
    const [red, green, blue] = [0, 2, 4].map(at => parseInt(color.slice(at, at + 2), 16));
    const max = Math.max(red, green, blue);
    const min = Math.min(red, green, blue);
    if (max - min < 32) return max > 200 ? t("ui.white", "White") : (max < 64 ? t("ui.black", "Black") : t("ui.gray", "Gray"));

    const degrees = 60 * (max === red
        ? (((green - blue) / (max - min)) + 6) % 6
        : max === green
            ? ((blue - red) / (max - min)) + 2
            : ((red - green) / (max - min)) + 4);
    if (degrees >= 10 && degrees < 40 && max < 160) return t("ui.brown", "Brown");
    if (degrees < 15)  return t("ui.red", "Red");
    if (degrees < 40)  return t("ui.orange", "Orange");
    if (degrees < 70)  return t("ui.yellow", "Yellow");
    if (degrees < 165) return t("ui.green", "Green");
    if (degrees < 195) return t("ui.cyan", "Cyan");
    if (degrees < 255) return t("ui.blue", "Blue");
    if (degrees < 290) return t("ui.purple", "Purple");
    if (degrees < 330) return t("ui.magenta", "Magenta");
    return t("ui.red", "Red");
}

function defaultFilamentName(material, variant, color) {
    const parts = [cleanText(material), cleanText(variant), colorName(color)].filter(Boolean);
    const deduped = parts.filter((part, at) => at === 0 || normalizeText(part) !== normalizeText(parts[at - 1]));
    return deduped.join(' ') || t("ui.custom-filament", "Custom Filament");
}

function canCreateSpool(channel) {
    // A channel that already has a spool needs the Assign tab to change it,
    // not a second spool for the same filament. Only the UID is required:
    // SpoolLink resolves by UID, so a blank tag works as well as a coded one.
    return !!(channel?.spool_id == null && normalizeUid(channel?.uid));
}

// Whether the tag carries enough filament data to seed the whole form.
function hasTagFilament(metadata) {
    return !!(cleanText(metadata?.vendor) && cleanText(metadata?.type) && normalizeColor(metadata?.color));
}

// Exact vendor/material/variant/colour identity, with blank and `Basic`
// variants treated as equivalent. Returns null when the metadata is too
// incomplete to identify anything, so callers can skip matching entirely.
function metadataKey(metadata) {
    const vendor = normalizeText(metadata?.vendor);
    const material = normalizeText(metadata?.material || metadata?.type);
    const color = normalizeColor(metadata?.color);
    if (!vendor || !material || !color) return null;
    // A blank variant and `Basic` mean the same thing.
    const variant = normalizeText(metadata?.variant || metadata?.sub_type);
    return `${vendor}|${material}|${variant === 'basic' ? '' : variant}|${color}`;
}

function filamentKey(filament) {
    return metadataKey({
        vendor: filament?.vendor?.name,
        material: filament?.material,
        variant: decodeExtraString(filament?.extra?.variant || ''),
        color: filament?.color_hex,
    });
}

function findMatchingFilaments(filaments, metadata) {
    const key = metadataKey(metadata);
    if (!key) return [];
    return (filaments || []).filter(filament => filamentKey(filament) === key);
}

// Spools whose filament is the same vendor/material/variant/colour as the
// tag, so the picker can suggest them instead of a duplicate spool.
function findMatchingSpools(spools, metadata) {
    const key = metadataKey(metadata);
    if (!key) return [];
    return (spools || []).filter(spool => filamentKey(spool?.filament) === key);
}

function buildFilamentPayload(values, vendorId) {
    const diameter = finiteNumber(values?.diameter);
    const density = finiteNumber(values?.density);
    const color = normalizeColor(values?.color);
    const name = cleanText(values?.name);
    const material = cleanText(values?.material);
    if (!name) throw new Error(t("ui.filament-name-is-required", "Filament name is required"));
    if (!material) throw new Error(t("ui.material-is-required", "Material is required"));
    if (!color) throw new Error(t("ui.a-valid-six-digit-colour-is-required", "A valid six-digit colour is required"));
    if (diameter == null || diameter <= 0) throw new Error(t("ui.diameter-must-be-greater-than-zero", "Diameter must be greater than zero"));
    if (density == null || density <= 0) throw new Error(t("ui.density-must-be-greater-than-zero", "Density must be greater than zero"));

    const payload = {
        name,
        material,
        color_hex: color,
        diameter,
        density,
    };
    if (Number.isInteger(Number(vendorId)) && Number(vendorId) > 0) payload.vendor_id = Number(vendorId);

    const weight = finiteNumber(values?.net_weight);
    const tare = finiteNumber(values?.tare_weight);
    const nozzle = finiteNumber(values?.nozzle_temp);
    const bed = finiteNumber(values?.bed_temp);
    if (weight != null && weight > 0) payload.weight = weight;
    if (tare != null && tare >= 0) payload.spool_weight = tare;
    if (nozzle != null && nozzle > 0) payload.settings_extruder_temp = Math.round(nozzle);
    if (bed != null && bed > 0) payload.settings_bed_temp = Math.round(bed);

    const variant = cleanText(values?.variant);
    if (variant) payload.extra = { variant: encodeExtraString(variant) };
    return payload;
}

// Native tags cannot be set on create, so they are linked right after;
// otherwise the UID is seeded into `card_uids`.
function buildSpoolPayload(filamentId, values) {
    const id = Number(filamentId);
    const uid = normalizeUid(values?.uid);
    const netWeight = finiteNumber(values?.net_weight);
    const tareWeight = finiteNumber(values?.tare_weight);
    if (!Number.isInteger(id) || id <= 0) throw new Error(t("ui.a-valid-filament-is-required", "A valid filament is required"));
    if (!uid) throw new Error(t("ui.a-valid-rfid-uid-is-required", "A valid RFID UID is required"));
    if (netWeight == null || netWeight <= 0) throw new Error(t("ui.net-weight-must-be-greater-than-zero", "Net weight must be greater than zero"));

    const payload = {
        filament_id: id,
        initial_weight: netWeight,
        remaining_weight: netWeight,
    };
    if (!spoolmanTagApi) payload.extra = { card_uids: encodeExtraString(uid) };
    if (tareWeight != null && tareWeight >= 0) payload.spool_weight = tareWeight;
    return payload;
}

function findUidOwners(spools, uidValue) {
    const uid = normalizeUid(uidValue);
    if (!uid) return [];
    return (spools || []).filter(spool => parseCardUids(spool).includes(uid));
}

// ── Spoolman picker ───────────────────────────────────────────────────────

function escHtml(str) {
    return String(str)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;')
        .replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

// navigator.clipboard requires a secure context, which this UI may not have
// when served over plain HTTP on the local network — fall back to the
// legacy execCommand approach in that case.
function copyToClipboard(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
        return navigator.clipboard.writeText(text);
    }
    return new Promise((resolve, reject) => {
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();
        try {
            document.execCommand('copy') ? resolve() : reject(new Error('execCommand failed'));
        } catch (err) {
            reject(err);
        } finally {
            textarea.remove();
        }
    });
}

function currentChannelUid(channel) {
    const current = channelsData.find(item => item.channel === channel);
    return normalizeUid(current?.uid);
}

function formatUid(uid) {
    const normalized = normalizeUid(uid);
    return normalized ? normalized.match(/.{2}/g).join(':') : 'none';
}

function uidHtml(uid) {
    return `<span class="uid-value">${escHtml(formatUid(uid))}</span>`;
}

function describeSpool(spool) {
    const name = spool?.filament?.name || spool?.filament?.material || t("ui.unknown-filament", "Unknown filament");
    return t("ui.spool-description", "Spool #{id} ({name})", { id: spool?.id, name });
}

function ensureChannelUid(channel, expectedUid) {
    const actualUid = currentChannelUid(channel);
    if (actualUid !== normalizeUid(expectedUid)) {
        throw new Error(t("ui.extruder-rfid-changed", "The RFID in Extruder {channel} changed. Read the spool tag again before continuing.", { channel: channel + 1 }));
    }
}

function resolveConfirmation(accepted) {
    closeModal('confirm-modal');
    if (!confirmResolve) return;
    const resolve = confirmResolve;
    confirmResolve = null;
    resolve(accepted);
}

function requestConfirmation(title, rows) {
    if (confirmResolve) resolveConfirmation(false);
    document.getElementById('confirm-title').textContent = title;
    document.getElementById('confirm-content').innerHTML = rows.map(row =>
        `<div class="confirm-row">` +
        `<span class="confirm-label">${escHtml(row.label)}</span>` +
        `<span class="confirm-value">${row.html !== undefined ? row.html : escHtml(row.value)}</span>` +
        `</div>`
    ).join('');
    openModal('confirm-modal');
    return new Promise(resolve => { confirmResolve = resolve; });
}

async function executeSpoolAssignment(channel, targetSpool, uid) {
    ensureChannelUid(channel, uid);
    const confirmed = await assignSpool(channel, targetSpool.id, uid);
    if (confirmed || !uid) {
        // The assignment already succeeded, so a failed refresh must not be reported
        // as a failed assignment; the periodic refresh catches up.
        const spool = await fetchSpoolmanSpool(targetSpool.id);
        if (spool) spoolmanSpools.set(Number(spool.id), spool);
        rebuildFromCache();
        return;
    }

    // The SET_SPOOL_ID fallback returns before the UID has moved: Moonraker
    // dispatches the remote method asynchronously and SpoolLink then does its own
    // retried lookups and writes, so poll until the target spool owns the UID on
    // its own.
    for (const wait of [500, 750, 1000, 1500, 2000, 2000]) {
        await new Promise(resolve => setTimeout(resolve, wait));
        const spools = await fetchSpoolmanList('/v1/spool').catch(() => null);
        const owners = spools ? findUidOwners(spools, uid) : [];
        if (owners.length === 1 && Number(owners[0].id) === Number(targetSpool.id)) {
            spoolmanSpools.set(Number(targetSpool.id), owners[0]);
            rebuildFromCache();
            return;
        }
    }
    rebuildFromCache();
    throw new Error(t("ui.assignment-could-not-be-verified", "RFID {uid} assignment could not be verified", { uid: formatUid(uid) }));
}

const spoolTabIntro = tab => tab === 'create'
    ? t("ui.create-spool-intro", "Creates a Spoolman spool for this tag and assigns it to the extruder. The form uses the filament data stored on the tag and reuses a filament with the same brand, material, subtype and colour.")
    : t("ui.assign-spool-intro", "Assigns an existing Spoolman spool and tracks its remaining weight while printing. The tag in the extruder is linked to that spool so it can find it again on the next scan.");

function showSpoolTab(tab) {
    const create = tab === 'create';
    document.getElementById('spoolman-intro').textContent = spoolTabIntro(tab);
    document.getElementById('spool-tab-assign').classList.toggle('active', !create);
    document.getElementById('spool-tab-create').classList.toggle('active', create);
    document.getElementById('spool-panel-assign').style.display = create ? 'none' : '';
    document.getElementById('spool-panel-create').style.display = create ? '' : 'none';
    document.getElementById('spool-actions-assign').style.display = create ? 'none' : '';
    document.getElementById('spool-actions-create').style.display = create ? '' : 'none';
}

async function openSpoolPicker(channel) {
    spoolPickerChannel = channel;
    const ch = channelsData.find(item => item.channel === channel);
    document.getElementById('spoolman-modal-title').textContent = t("ui.spoolman-extruder", "Spoolman — Extruder {channel}", { channel: channel + 1 });
    document.getElementById('spoolman-search').value = '';
    prepareCreateSpoolForm(channel);
    document.getElementById('spool-tab-create').disabled = !canCreateSpool(ch);
    showSpoolTab('assign');
    const list = document.getElementById('spoolman-list');
    list.innerHTML = `<div class="spoolman-loading"><span class="spinner"></span> ${message("ui.loading", "Loading…")}</div>`;
    // The search box re-renders from this state, so clear the previous channel's.
    spoolPickerSpools = [];
    spoolPickerCurrentId = null;
    spoolPickerSuggestedIds = new Set();
    openModal('spoolman-modal');

    try {
        const spools = await fetchSpoolmanList('/v1/spool');
        spoolPickerSpools = spools;
        spoolPickerCurrentId = ch ? ch.spool_id : null;
        spoolPickerSuggestedIds = new Set(
            findMatchingSpools(spools, ch?.rfid_data).map(spool => Number(spool.id)));
        renderSpoolList('');
    } catch (err) {
        list.innerHTML = `<div class="spoolman-empty">${message("ui.failed-to-load-spoolman", "Failed to load Spoolman: {error}", { error: err.message })}</div>`;
    }
}

function spoolPickerItem(spool) {
    const item = document.createElement('button');
    item.type = 'button';
    const suggested = spoolPickerSuggestedIds.has(spool.id);
    item.className = 'spoolman-item'
        + (spool.id === spoolPickerCurrentId ? ' active' : '')
        + (suggested ? ' suggested' : '');
    function add(parent, name, text = '') {
        const span = document.createElement('span');
        span.className = 'spoolman-' + name;
        span.textContent = text;
        parent.appendChild(span);
        return span;
    }
    const name     = spool.filament.name || spool.filament.material || t("ui.unknown", "Unknown");
    const vendor   = spool.filament.vendor?.name || '';
    const material = spool.filament.material || '';
    const meta     = [vendor, material].filter(Boolean).join(' · ');
    const weight   = spool.remaining_weight != null ? `${Math.round(spool.remaining_weight)} g` : '—';
    const multiHexes = spool.filament.multi_color_hexes
        ? spool.filament.multi_color_hexes.split(',').map(c => c.trim()).filter(Boolean)
        : null;
    const swatchColors = (multiHexes && multiHexes.length > 0) ? multiHexes : [spool.filament.color_hex || 'CCCCCC'];
    const swatches = add(item, 'swatches');
    for (const color of swatchColors) {
        add(swatches, 'swatch').style.background = '#' + (normalizeSwatchColor(color) || 'CCCCCC');
    }
    const uids = parseCardUids(spool);
    const info = add(item, 'info');
    const title = add(info, 'name', name);
    if (suggested) add(title, 'badge', t("ui.suggested", "suggested"));
    add(info, 'meta', meta);
    add(info, 'uids', uids.length ? uids.map(formatUid).join(', ') : t("ui.no-rfid-tags", "no RFID tags"));
    const right = add(item, 'right');
    add(right, 'weight', weight);
    add(right, 'id', '#' + spool.id);
    item.addEventListener('click', () => pickSpool(spool.id));
    return item;
}

function renderSpoolList(filter) {
    const list = document.getElementById('spoolman-list');
    const lower = filter.toLowerCase();
    // Archived spools are invisible to SpoolLink, so they are never offered.
    const filtered = spoolPickerSpools.filter(s => {
        if (!Number.isSafeInteger(s?.id) || s.archived || s.is_archived) return false;
        if (!lower) return true;
        const name    = (s.filament.name     || '').toLowerCase();
        const material= (s.filament.material || '').toLowerCase();
        const vendor  = (s.filament.vendor?.name || '').toLowerCase();
        return name.includes(lower) || material.includes(lower)
            || vendor.includes(lower) || String(s.id).includes(lower);
    });

    if (filtered.length === 0) {
        list.innerHTML = `<div class="spoolman-empty">${message("ui.no-spools-found", "No spools found")}</div>`;
        return;
    }

    const currentId = Number(spoolPickerCurrentId);
    const current = [], suggested = [], rest = [];
    for (const spool of filtered) {
        if (Number(spool.id) === currentId) current.push(spool);
        else if (spoolPickerSuggestedIds.has(Number(spool.id))) suggested.push(spool);
        else rest.push(spool);
    }

    list.innerHTML = '';
    const groups = [
        [t("ui.assigned-to-this-extruder", "Assigned to this extruder"), current],
        [t("ui.suggested-spools", "Suggested spools"), suggested],
        [t("ui.all-spools", "All spools"), rest],
    ].filter(([, spools]) => spools.length > 0);
    for (const [label, spools] of groups) {
        // A single group is the whole list, so it needs no heading.
        if (groups.length > 1) {
            const heading = document.createElement('div');
            heading.className = 'spoolman-group';
            heading.textContent = label;
            list.appendChild(heading);
        }
        spools.forEach(spool => list.appendChild(spoolPickerItem(spool)));
    }
}

async function pickSpool(spoolId) {
    if (spoolPickerChannel === null || spoolAssignmentBusy) return;
    const channel = spoolPickerChannel;
    spoolAssignmentBusy = true;
    try {
        const uid = currentChannelUid(channel);
        const spools = await fetchSpoolmanList('/v1/spool');
        ensureChannelUid(channel, uid);
        const target = spools.find(spool => Number(spool.id) === Number(spoolId));
        if (!target) throw new Error(t("ui.spool-no-longer-exists", "Spool #{id} no longer exists", { id: spoolId }));

        const owners = uid ? findUidOwners(spools, uid) : [];
        if (owners.length > 1) {
            throw new Error(t("ui.duplicate-spool-rfid", "RFID {uid} is already stored on multiple spools ({spools}). Resolve the duplicate in Spoolman first.", { uid: formatUid(uid), spools: owners.map(owner => `#${owner.id}`).join(', ') }));
        }
        const other = owners.find(owner => Number(owner.id) !== Number(target.id)) || null;
        const targetUids = parseCardUids(target);

        // Storing the first UID on a spool is the expected case; taking one off
        // another spool, or adding to a spool that already has tags, is not.
        if (uid && (other || (targetUids.length > 0 && !targetUids.includes(uid)))) {
            const rows = [{ label: t("ui.rfid-tag", "RFID tag"), html: uidHtml(uid) }];
            if (other) rows.push({ label: t("ui.currently-on", "Currently on"), value: describeSpool(other) });
            rows.push({ label: other ? t("ui.moving-to", "Moving to") : t("ui.adding-to", "Adding to"), value: describeSpool(target) });
            if (targetUids.length > 0) {
                rows.push({ label: t("ui.already-has", "Already has"), html: targetUids.map(uidHtml).join(', ') });
            }
            if (!await requestConfirmation(other ? t("ui.move-rfid", "Move RFID") : t("ui.add-another-rfid", "Add Another RFID"), rows)) return;
            ensureChannelUid(channel, uid);
        }

        closeModal('spoolman-modal');
        showStatus(t("ui.assigning-spool", "Assigning spool…"), 'info');
        await executeSpoolAssignment(channel, target, uid);
        showStatus(t("ui.spool-assigned", "Spool #{id} assigned to Extruder {channel}", { id: spoolId, channel: channel + 1 }), 'success');
    } catch (err) {
        showStatus(t("ui.failed-to-assign-spool", "Failed to assign spool: {error}", { error: err.message }), 'error');
    } finally {
        spoolAssignmentBusy = false;
    }
}

async function clearSpoolForChannel(channel) {
    const assigned = spoolPickerCurrentId != null ? spoolmanSpools.get(Number(spoolPickerCurrentId)) : null;
    const rows = [
        { label: t("ui.extruder", "Extruder"), value: String(channel + 1) },
        { label: t("ui.assigned-to", "Assigned to"), value: assigned ? describeSpool(assigned)
            : spoolPickerCurrentId != null ? t("ui.spool-number", "Spool #{id}", { id: spoolPickerCurrentId }) : t("ui.nothing", "Nothing") },
    ];
    // SpoolLink unlinks the tag in the extruder too, so the next scan does not
    // reassign the same spool.
    const uid = currentChannelUid(channel);
    if (uid) rows.push({ label: t("ui.unlinks-rfid", "Unlinks RFID"), html: uidHtml(uid) });
    if (!await requestConfirmation(t("ui.clear-spool", "Clear Spool"), rows)) return;

    closeModal('spoolman-modal');
    try {
        showStatus(t("ui.clearing-spool", "Clearing spool…"), 'info');
        const confirmed = await assignSpool(channel, 0, uid);
        showStatus(t("ui.extruder-spool-cleared", "Extruder {channel} spool cleared", { channel: channel + 1 }), 'success');
        if (uid && assigned) {
            // With the SET_SPOOL_ID fallback, the unlink runs after the gcode returns.
            if (!confirmed) await new Promise(resolve => setTimeout(resolve, 1500));
            const spool = await fetchSpoolmanSpool(assigned.id);
            if (spool) spoolmanSpools.set(Number(spool.id), spool);
            rebuildFromCache();
        }
    } catch (err) {
        showStatus(t("ui.failed-to-clear-spool", "Failed to clear spool: {error}", { error: err.message }), 'error');
    }
}

// ── Spool creation ────────────────────────────────────────────────────────

// Spoolman records are created directly, and the new spool gets its UID right
// away. Moving a UID between spools still goes through assignSpool, so
// SpoolLink stays the single writer for UID movement.

function setCreateSpoolNotice(message, type = 'warning') {
    const notice = document.getElementById('create-spool-notice');
    notice.textContent = message || '';
    notice.className = `overwrite-warning${type === 'error' ? ' error' : ''}`;
    notice.style.display = message ? '' : 'none';
}

function setCreateSpoolBusy(busy) {
    if (createSpoolContext) createSpoolContext.busy = busy;
    document.getElementById('create-spool-submit').textContent = busy ? t("ui.working", "Working…") : t("ui.create-and-assign", "Create and Assign");
    for (const id of ['create-spool-submit', 'create-spool-cancel',
                      'spool-tab-assign', 'spool-tab-create']) {
        document.getElementById(id).disabled = busy;
    }
}

function setCreateSpoolColor(hex) {
    const color = normalizeColor(hex) || 'CCCCCC';
    document.getElementById('cs-color-value').value = color;
    document.getElementById('cs-color-picker').value = `#${color}`;
}

// Seed the form from the tag, filling what it omits from the palette defaults
// and the density table. A blank tag gets the defaults alone.
function applyCreateSpoolDefaults(metadata) {
    const elements = document.getElementById('create-spool-form').elements;
    const reportedWeight = finiteNumber(metadata.weight);

    setFilamentValue('createMaterial', cleanText(metadata.type));
    setFilamentValue('createBrand', cleanText(metadata.vendor));
    setFilamentValue('createSubtype', cleanText(metadata.variant || metadata.sub_type));
    setCreateSpoolColor(metadata.color);

    elements.net_weight.value = reportedWeight != null && reportedWeight > 0 ? reportedWeight : 1000;
    elements.tare_weight.value = '';
    elements.diameter.value = finiteNumber(metadata.diameter) || 1.75;
    elements.nozzle_temp.value = finiteNumber(metadata.max_temp) ?? '';
    elements.bed_temp.value = finiteNumber(metadata.bed_temp) ?? '';
    syncCreateSpoolDerived();
}

// Keep the filament name and density in step with material, subtype and
// colour until the user edits them, as a blank tag is filled in by hand.
function syncCreateSpoolDerived() {
    const context = createSpoolContext;
    if (!context) return;
    const elements = document.getElementById('create-spool-form').elements;
    if (!context.edited.has('name')) {
        elements.name.value = defaultFilamentName(
            elements.material.value, elements.variant.value, elements.color.value);
    }
    if (!context.edited.has('density')) {
        elements.density.value = materialDensity(elements.material.value);
    }
}

function prepareCreateSpoolForm(channelNumber) {
    const channel = channelsData.find(item => item.channel === channelNumber);
    createSpoolContext = null;
    document.getElementById('create-spool-form').reset();
    setCreateSpoolNotice('');
    setCreateSpoolBusy(false);
    if (!canCreateSpool(channel)) return;

    const uid = normalizeUid(channel.uid);
    const metadata = channel.rfid_data || {};
    createSpoolContext = { channel: channelNumber, uid, metadata, edited: new Set(), busy: false };
    document.getElementById('create-spool-uid').textContent = formatUid(uid);
    applyCreateSpoolDefaults(metadata);
    if (!hasTagFilament(metadata)) {
        setCreateSpoolNotice(t("ui.tag-incomplete-filament-data", "This tag does not contain complete filament data. Fill in the filament details. The new spool links to the tag by its UID."));
    }
}

function finishCreateSpool(message) {
    closeModal('spoolman-modal');
    createSpoolContext = null;
    showStatus(message, 'success');
}

// Reuse a vendor case-insensitively, lowest ID first, so repeated creates
// converge on one record instead of fanning out near-duplicates.
async function ensureSpoolmanVendor(vendors, vendorName, created) {
    const wanted = normalizeText(vendorName);
    const existing = (vendors || [])
        .filter(vendor => normalizeText(vendor.name) === wanted)
        .sort((left, right) => Number(left.id) - Number(right.id))[0];
    if (existing) return existing;

    const vendor = await spoolmanRequest('POST', '/v1/vendor', { body: { name: cleanText(vendorName) } });
    if (!vendor?.id) throw new Error(t("ui.spoolman-did-not-return-the-created-vendor-id", "Spoolman did not return the created vendor ID"));
    created.push(t("ui.created-vendor", "vendor #{id}", { id: vendor.id }));
    return vendor;
}

async function handleCreateSpool(event) {
    event.preventDefault();
    if (!createSpoolContext || createSpoolContext.busy) return;
    const context = createSpoolContext;
    if (!event.currentTarget.reportValidity()) return;

    const created = [];
    setCreateSpoolBusy(true);
    setCreateSpoolNotice(t("ui.rechecking-spoolman-before-creating-records", "Rechecking Spoolman before creating records…"));

    try {
        const values = Object.fromEntries(new FormData(event.currentTarget));
        // Validate before writing anything, so a rejected field cannot leave a
        // half-created vendor behind.
        const filamentPayload = buildFilamentPayload(values, null);
        const vendorName = cleanText(values.vendor);
        if (!vendorName) throw new Error(t("ui.brand-is-required", "Brand is required"));

        ensureChannelUid(context.channel, context.uid);
        const [spools, vendors, filaments] = await Promise.all([
            fetchSpoolmanList('/v1/spool'),
            fetchSpoolmanList('/v1/vendor'),
            fetchSpoolmanList('/v1/filament'),
        ]);
        ensureChannelUid(context.channel, context.uid);

        const owners = findUidOwners(spools, context.uid);
        if (owners.length > 1) {
            const ids = owners.map(owner => `#${owner.id}`).join(', ');
            throw new Error(t("ui.tag-multiple-spools", "This tag is stored on multiple spools ({spools}). Resolve the duplicate in Spoolman first.", { spools: ids }));
        }
        if (owners.length === 1) {
            // SpoolLink linked the tag while the dialog was open; honour that
            // instead of creating a spool that would fight it for the UID.
            const owner = owners[0];
            setCreateSpoolNotice(t("ui.tag-linked-to-spool", "The tag was linked to spool #{id} while this dialog was open. Assigning that spool instead…", { id: owner.id }));
            await executeSpoolAssignment(context.channel, owner, context.uid);
            finishCreateSpool(t("ui.existing-spool-assigned", "Existing spool #{id} assigned to Extruder {channel}", { id: owner.id, channel: context.channel + 1 }));
            return;
        }

        let filament = findMatchingFilaments(filaments, values)[0] || null;
        if (!filament) {
            const vendor = await ensureSpoolmanVendor(vendors, vendorName, created);
            filament = await spoolmanRequest('POST', '/v1/filament',
                { body: { ...filamentPayload, vendor_id: Number(vendor.id) } });
            if (!filament?.id) throw new Error(t("ui.spoolman-did-not-return-the-created-filament-id", "Spoolman did not return the created filament ID"));
            created.push(t("ui.created-filament", "filament #{id}", { id: filament.id }));
        }

        const spool = await spoolmanRequest('POST', '/v1/spool', {
            body: buildSpoolPayload(filament.id, {
                uid: context.uid,
                net_weight: values.net_weight,
                tare_weight: values.tare_weight,
            }),
        });
        if (!Number.isSafeInteger(spool?.id)) throw new Error(t("ui.spoolman-did-not-return-the-created-spool-id", "Spoolman did not return the created spool ID"));
        created.push(t("ui.created-spool", "spool #{id}", { id: spool.id }));

        if (spoolmanTagApi) {
            setCreateSpoolNotice(t("ui.attaching-spool-rfid", "Spool #{id} created. Attaching its RFID tag…", { id: spool.id }));
            await spoolmanRequest('POST', `/v1/spool/${spool.id}/tag`, { body: { uid: context.uid } });
            created.push(t("ui.created-tag", "tag {uid} on spool #{id}", { uid: formatUid(context.uid), id: spool.id }));
        }

        setCreateSpoolNotice(t("ui.verifying-spool-rfid", "Spool #{id} created. Linking and verifying its RFID…", { id: spool.id }));
        await executeSpoolAssignment(context.channel, spool, context.uid);
        finishCreateSpool(t("ui.spool-created-and-assigned", "Spool #{id} created and assigned to Extruder {channel}", { id: spool.id, channel: context.channel + 1 }));
    } catch (err) {
        // Nothing is rolled back: each record is valid on its own, and a retry
        // reuses them rather than creating a second set.
        const retained = created.length
            ? t("ui.records-kept", "{error} Records already created were kept for a safe retry: {records}.", {
                error: err.message, records: new Intl.ListFormat(window.U1I18n.locale).format(created),
            })
            : err.message;
        setCreateSpoolNotice(retained, 'error');
        showStatus(t("ui.create-spool-failed", "Create spool failed: {error}", { error: err.message }), 'error');
    } finally {
        if (createSpoolContext === context) setCreateSpoolBusy(false);
    }
}

// ── Mismatch modal ────────────────────────────────────────────────────────

function openMismatchModal(channel) {
    const ch = channelsData.find(c => c.channel === channel);
    if (!ch) return;

    const forceGenericApplied = !!ch.force_generic_applied;

    document.getElementById('mismatch-modal-title').textContent =
        t("ui.tag-mismatch-extruder", "Tag Mismatch — Extruder {channel}", { channel: channel + 1 });
    document.getElementById('mismatch-apply').dataset.channel = channel;

    const rfid      = ch.rfid_data || {};
    const f         = ch.filament;
    const spoolInfo = ch.spool_id != null ? spoolmanSpools.get(ch.spool_id) : null;
    const sm        = spoolInfo?.filament || null;
    const smColor   = sm?.color_hex ? sm.color_hex.replace('#', '').toUpperCase() : null;

    const otherLabel   = sm ? 'Spoolman' : t("ui.printer-config", "Printer Config");
    const otherType    = sm ? sm.material          : f.type;
    const otherVendor  = sm ? sm.vendor?.name      : f.brand;
    const otherSubtype = sm ? null                 : f.subtype;
    const otherColor   = sm ? smColor              : f.first_color;

    const cmpStr = (a, b) => !!(a && b && a.toLowerCase() !== b.toLowerCase());
    const cmpHex = (a, b) => !!(a && b && a !== b);
    const hexVal = h => h ? `#${h}` : '—';

    const rows = [];
    if (rfid.type     || otherType)    rows.push({ label: t("ui.type", "Type"),    rfid: rfid.type     || '—', other: otherType    || '—', differs: cmpStr(rfid.type,     otherType) });
    if (rfid.vendor || otherVendor) rows.push({ label: t("ui.vendor", "Vendor"), rfid: rfid.vendor || '—', other: otherVendor || '—', differs: !forceGenericApplied && cmpStr(rfid.vendor, otherVendor) });
    if (rfid.sub_type || otherSubtype) rows.push({ label: t("ui.subtype", "Subtype"), rfid: rfid.sub_type || '—', other: otherSubtype || '—', differs: cmpStr(rfid.sub_type, otherSubtype) });
    if (rfid.color    || otherColor)   rows.push({ label: t("ui.color", "Color"),   rfid: hexVal(rfid.color),   other: hexVal(otherColor),  differs: cmpHex(rfid.color, otherColor) });
    if (rfid.bed_temp != null) rows.push({ label: t("ui.bed", "Bed"),    rfid: `${rfid.bed_temp} °C`,                          other: '—', differs: false });
    if (rfid.min_temp != null) rows.push({ label: t("ui.hotend", "Hotend"), rfid: `${rfid.min_temp}–${rfid.max_temp ?? '?'} °C`, other: '—', differs: false });

    const content = document.getElementById('mismatch-content');
    content.innerHTML = '';

    const hdr = document.createElement('div');
    hdr.className = 'mismatch-row mismatch-header';
    hdr.innerHTML = `<span></span><span>${message("ui.rfid-tag", "RFID tag")}</span><span>${escHtml(otherLabel)}</span>`;
    content.appendChild(hdr);

    rows.forEach(r => {
        const row = document.createElement('div');
        row.className = 'mismatch-row' + (r.differs ? ' mismatch-differs' : '');
        row.innerHTML =
            `<span class="mismatch-label">${escHtml(r.label)}</span>` +
            `<span class="mismatch-val">${escHtml(r.rfid)}</span>` +
            `<span class="mismatch-val">${escHtml(r.other)}</span>`;
        content.appendChild(row);
    });

    openModal('mismatch-modal');
}

// ── Modals ────────────────────────────────────────────────────────────────

function openModal(id) {
    const dialog = document.getElementById(id);
    dialog.showModal();
    document.body.classList.add('modal-open');
}

function closeModal(id) {
    document.getElementById(id).close();
    if (!document.querySelector('.tag-edit-overlay[open]')) {
        document.body.classList.remove('modal-open');
    }
}

function initializeModals() {
    document.querySelectorAll('.tag-edit-overlay').forEach(dialog => {
        dialog.addEventListener('cancel', event => {
            event.preventDefault();
            if (dialog.id === 'confirm-modal') resolveConfirmation(false);
            else closeModal(dialog.id);
        });
    });

    document.getElementById('confirm-close').addEventListener('click', () => resolveConfirmation(false));
    document.getElementById('confirm-cancel').addEventListener('click', () => resolveConfirmation(false));
    document.getElementById('confirm-accept').addEventListener('click', () => resolveConfirmation(true));
    document.getElementById('confirm-modal').addEventListener('click', e => {
        if (e.target.id === 'confirm-modal') resolveConfirmation(false);
    });

    document.getElementById('create-spool-cancel').addEventListener('click', () => closeModal('spoolman-modal'));
    document.getElementById('create-spool-form').addEventListener('submit', handleCreateSpool);
    document.getElementById('cs-color-picker').addEventListener('input', e => setCreateSpoolColor(e.target.value));
    document.getElementById('cs-color-value').addEventListener('input', e => {
        const color = normalizeColor(e.target.value);
        if (color) document.getElementById('cs-color-picker').value = `#${color}`;
    });
    document.getElementById('create-spool-form').addEventListener('input', e => {
        if (e.target.name === 'name' || e.target.name === 'density') {
            createSpoolContext?.edited.add(e.target.name);
        }
        syncCreateSpoolDerived();
    });

    document.getElementById('mismatch-close').addEventListener('click', () => closeModal('mismatch-modal'));
    document.getElementById('mismatch-cancel').addEventListener('click', () => closeModal('mismatch-modal'));
    document.getElementById('mismatch-modal').addEventListener('click', e => {
        if (e.target.id === 'mismatch-modal') closeModal('mismatch-modal');
    });
    document.getElementById('mismatch-apply').addEventListener('click', async () => {
        const channel = parseInt(document.getElementById('mismatch-apply').dataset.channel);
        const ch = channelsData.find(c => c.channel === channel);
        const rfid = ch?.rfid_data;
        closeModal('mismatch-modal');
        if (!rfid || !rfid.type) {
            showStatus(t("ui.no-rfid-filament-data-to-apply", "No RFID filament data to apply"), 'error');
            return;
        }
        // Push the tag's data straight into print_task_config rather than
        // re-reading the tag (FILAMENT_DT_UPDATE), which would fan out to a
        // Spoolman card-UID resolve and possibly overwrite the tag data.
        const colors = rfid.color ? [rfid.color] : [];
        try {
            const gcode = [
                'SET_PRINT_FILAMENT_CONFIG',
                `CONFIG_EXTRUDER=${channel}`,
                `VENDOR="${sanitizeGcodeStr(rfid.vendor) || 'Generic'}"`,
                `FILAMENT_TYPE="${sanitizeFilamentType(rfid.type)}"`,
                `FILAMENT_SUBTYPE="${sanitizeGcodeStr(rfid.sub_type)}"`,
                `COLOR_NUMS=${colors.length}`,
                `COLORS=${colors.join(',')}`,
                'MULTI_MODE=0',
                'ALPHA=255',
                'FORCE=1',
            ].join(' ');
            showStatus(t("ui.applying-rfid-data", "Applying RFID data…"), 'info');
            await sendGcode(gcode);
            showStatus(t("ui.rfid-data-applied", "RFID data applied"), 'success');
        } catch (err) {
            showStatus(t("ui.failed-detail", "Failed: {error}", { error: err.message }), 'error');
        }
    });

    document.getElementById('spoolman-close').addEventListener('click', () => closeModal('spoolman-modal'));
    document.getElementById('spool-tab-assign').addEventListener('click', () => showSpoolTab('assign'));
    document.getElementById('spool-tab-create').addEventListener('click', () => showSpoolTab('create'));
    document.getElementById('spoolman-cancel').addEventListener('click', () => closeModal('spoolman-modal'));
    document.getElementById('spoolman-clear').addEventListener('click', () => {
        if (spoolPickerChannel !== null) clearSpoolForChannel(spoolPickerChannel);
    });
    document.getElementById('spoolman-modal').addEventListener('click', e => {
        if (e.target.id === 'spoolman-modal') closeModal('spoolman-modal');
    });
    document.getElementById('spoolman-search').addEventListener('input', e => {
        renderSpoolList(e.target.value);
    });

    document.querySelectorAll('.modal-close-ow').forEach(btn => {
        btn.addEventListener('click', () => closeModal('overwrite-modal'));
    });
    document.getElementById('overwrite-modal').addEventListener('click', e => {
        if (e.target.id === 'overwrite-modal') closeModal('overwrite-modal');
    });

    document.getElementById('overwrite-form').addEventListener('submit', handleOverwriteFilament);

    document.getElementById('ow-color-opacity').addEventListener('input', updateAllColorPreviews);
    initColorSlots();

    for (const name of Object.keys(FILAMENT_PALETTES)) initFilamentPalette(name);
    document.getElementById('ow-brand-custom').addEventListener('input', e => {
        document.getElementById('ow-brand-value').value = e.target.value.trim();
    });
    document.getElementById('cs-brand-custom').addEventListener('input', e => {
        document.getElementById('cs-brand-value').value = e.target.value.trim();
    });
}

// ── Reset channel ─────────────────────────────────────────────────────────

async function resetChannel(channel) {
    if (!wsReady) return;
    try {
        showStatus(t("ui.resetting-extruder", "Resetting extruder {channel}…", { channel: channel + 1 }), 'info');
        await sendGcode(`FILAMENT_DT_CLEAR CHANNEL=${channel}`);
        showStatus(t("ui.extruder-reset", "Extruder {channel} reset", { channel: channel + 1 }), 'success');
    } catch (err) {
        showStatus(t("ui.reset-failed", "Reset failed: {error}", { error: err.message }), 'error');
    }
}

// ── User filament ─────────────────────────────────────────────────────────

const FILAMENT_MAX_COLORS = 3;

// Tap-to-select palettes (mirrors repos/PrintTag-Web's material-palette pattern)
// Palette materials with their nominal densities in g/cm³, used to seed the
// density field, as tags do not report one.
const MATERIALS = [
    ['PLA',     1.24], ['PETG',    1.27], ['ABS',    1.04], ['ASA',    1.07],
    ['TPU',     1.21], ['PC',      1.19], ['PVA',    1.19], ['NYLON',  1.12],
    ['PLA-CF',  1.24], ['PETG-CF', 1.27], ['PA-CF',  1.12], ['ABS-GF', 1.04],
    ['PA',      1.12], ['PC-ABS',  1.19], ['HIPS',   1.04], ['BVOH',   1.19],
];
const BRAND_ITEMS = ['Generic', 'Bambu Lab', 'Hatchbox', 'eSun', 'Overture',
                     'SUNLU', 'Polymaker', 'Prusament', 'Snapmaker', 'Jayo'];
const SUBTYPE_ITEMS = [{ get label() { return t("ui.none", "None"); }, value: '' }, 'Basic', 'Matte', 'SnapSpeed',
                       'Silk', 'Support', 'HF', '95A', '95A HF', '90A', '85A',
                       'Wood', 'Translucent'];

const FILAMENT_PALETTES = {
    material: {
        paletteId: 'ow-material-palette',
        valueId: 'ow-material-value',
        items: MATERIALS.map(([name]) => name),
        defaultValue: 'PLA',
    },
    brand: {
        paletteId: 'ow-brand-palette',
        valueId: 'ow-brand-value',
        items: BRAND_ITEMS,
        defaultValue: 'Generic',
        customInputId: 'ow-brand-custom',
    },
    subtype: {
        paletteId: 'ow-subtype-palette',
        valueId: 'ow-subtype-value',
        items: SUBTYPE_ITEMS,
        defaultValue: 'Basic',
    },
    // The Create Spool dialog offers the same choices, over its own inputs.
    createMaterial: {
        onChange: () => syncCreateSpoolDerived(),
        paletteId: 'cs-material-palette',
        valueId: 'cs-material-value',
        items: MATERIALS.map(([name]) => name),
        defaultValue: 'PLA',
    },
    createBrand: {
        paletteId: 'cs-brand-palette',
        valueId: 'cs-brand-value',
        items: BRAND_ITEMS,
        defaultValue: 'Generic',
        customInputId: 'cs-brand-custom',
    },
    createSubtype: {
        onChange: () => syncCreateSpoolDerived(),
        paletteId: 'cs-subtype-palette',
        valueId: 'cs-subtype-value',
        items: SUBTYPE_ITEMS,
        defaultValue: 'Basic',
    },
};

function itemLabel(item) { return typeof item === 'object' ? item.label : item; }
function itemValue(item) { return typeof item === 'object' ? item.value : item; }

function createPaletteTile(label, value, onSelect) {
    const tile = document.createElement('div');
    tile.className = 'palette-tile';
    tile.textContent = label;
    tile.dataset.value = value;
    tile.setAttribute('role', 'button');
    tile.setAttribute('tabindex', '0');
    tile.addEventListener('click', onSelect);
    tile.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onSelect(); }
    });
    return tile;
}

function initFilamentPalette(name) {
    const config = FILAMENT_PALETTES[name];
    const palette = document.getElementById(config.paletteId);
    palette.innerHTML = '';
    config.items.forEach(item => {
        const value = itemValue(item);
        palette.appendChild(createPaletteTile(itemLabel(item), value, () => setFilamentPaletteValue(name, value)));
    });
    if (config.customInputId) {
        palette.appendChild(createPaletteTile(t("ui.custom", "Custom"), 'custom', () => setFilamentPaletteValue(name, 'custom')));
    }
}

function setFilamentPaletteValue(name, value) {
    const config = FILAMENT_PALETTES[name];
    const valueInput = document.getElementById(config.valueId);
    const isCustom = !!config.customInputId && value === 'custom';

    if (config.customInputId) {
        const customInput = document.getElementById(config.customInputId);
        if (isCustom) {
            customInput.style.display = '';
            customInput.focus();
            valueInput.value = customInput.value.trim() || '';
        } else {
            customInput.style.display = 'none';
            valueInput.value = value;
        }
    } else {
        valueInput.value = value;
    }

    const selectedTileValue = isCustom ? 'custom' : value;
    document.querySelectorAll(`#${config.paletteId} .palette-tile`).forEach(tile => {
        tile.classList.toggle('selected', tile.dataset.value === selectedTileValue);
    });
    config.onChange?.();
}

// Selects `value`, adding a one-off tile for it first if it isn't one of the
// known items (e.g. a subtype set previously via free text, or RFID data).
function setFilamentValue(name, value) {
    const config = FILAMENT_PALETTES[name];
    if (value == null) { setFilamentPaletteValue(name, config.defaultValue); return; }
    if (config.items.some(item => itemValue(item) === value)) { setFilamentPaletteValue(name, value); return; }
    if (!value) { setFilamentPaletteValue(name, config.defaultValue); return; }
    if (config.customInputId) {
        document.getElementById(config.customInputId).value = value;
        setFilamentPaletteValue(name, 'custom');
        return;
    }
    const palette = document.getElementById(config.paletteId);
    if (![...palette.children].some(t => t.dataset.value === value)) {
        palette.appendChild(createPaletteTile(value, value, () => setFilamentPaletteValue(name, value)));
    }
    setFilamentPaletteValue(name, value);
}

// ── HSV color picker (ported from repos/PrintTag-Web/public/color.js) ──────

function hsvToRgb(h, s, v) {
    let r, g, b;
    const i = Math.floor(h * 6);
    const f = h * 6 - i;
    const p = v * (1 - s);
    const q = v * (1 - f * s);
    const t = v * (1 - (1 - f) * s);
    switch (i % 6) {
        case 0: r = v; g = t; b = p; break;
        case 1: r = q; g = v; b = p; break;
        case 2: r = p; g = v; b = t; break;
        case 3: r = p; g = q; b = v; break;
        case 4: r = t; g = p; b = v; break;
        case 5: r = v; g = p; b = q; break;
    }
    return [Math.round(r * 255), Math.round(g * 255), Math.round(b * 255)];
}

function rgbToHsv(r, g, b) {
    r /= 255; g /= 255; b /= 255;
    const max = Math.max(r, g, b), min = Math.min(r, g, b);
    let h, s, v = max;
    const d = max - min;
    s = max === 0 ? 0 : d / max;
    if (max === min) {
        h = 0;
    } else {
        switch (max) {
            case r: h = (g - b) / d + (g < b ? 6 : 0); break;
            case g: h = (b - r) / d + 2; break;
            case b: h = (r - g) / d + 4; break;
        }
        h /= 6;
    }
    return [h, s, v];
}

function hexToHsv(hex) {
    const val = hex.replace('#', '').trim();
    if (!/^[0-9a-fA-F]{6}$/.test(val)) return null;
    return rgbToHsv(parseInt(val.slice(0, 2), 16), parseInt(val.slice(2, 4), 16), parseInt(val.slice(4, 6), 16));
}

function hsvToHex(h, s, v) {
    return hsvToRgb(h, s, v).map(c => c.toString(16).padStart(2, '0').toUpperCase()).join('');
}

function drawHueArea(ctx, w, h) {
    const grad = ctx.createLinearGradient(0, 0, w, 0);
    for (let i = 0; i <= 6; i++) {
        const stop = i / 6;
        const [r, g, b] = hsvToRgb(stop, 1, 1);
        grad.addColorStop(stop, `rgb(${r},${g},${b})`);
    }
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h);
}

function drawSVSquare(ctx, w, h, hue) {
    const [r, g, b] = hsvToRgb(hue, 1, 1);
    ctx.fillStyle = `rgb(${r},${g},${b})`;
    ctx.fillRect(0, 0, w, h);
    const white = ctx.createLinearGradient(0, 0, w, 0);
    white.addColorStop(0, 'rgba(255,255,255,1)');
    white.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = white;
    ctx.fillRect(0, 0, w, h);
    const black = ctx.createLinearGradient(0, 0, 0, h);
    black.addColorStop(0, 'rgba(0,0,0,0)');
    black.addColorStop(1, 'rgba(0,0,0,1)');
    ctx.fillStyle = black;
    ctx.fillRect(0, 0, w, h);
}

function drawSVMarker(ctx, w, h, s, v) {
    const x = Math.max(0, Math.min(w, Math.round(s * w)));
    const y = Math.max(0, Math.min(h, Math.round((1 - v) * h)));
    const r = Math.max(4, Math.floor(Math.min(w, h) * 0.04));
    ctx.save();
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.lineWidth = 2;
    ctx.strokeStyle = 'rgba(255,255,255,0.95)';
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(x, y, r - 2, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(0,0,0,0.65)';
    ctx.stroke();
    ctx.restore();
}

function drawHueMarker(ctx, w, h, hue) {
    const x = Math.max(0, Math.min(w, Math.round(hue * w)));
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, h);
    ctx.lineWidth = 2;
    ctx.strokeStyle = 'rgba(255,255,255,0.95)';
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(x + 3, 0);
    ctx.lineTo(x + 3, h);
    ctx.strokeStyle = 'rgba(0,0,0,0.5)';
    ctx.stroke();
    ctx.restore();
}

function sizeCanvas(canvas) {
    const dpr = window.devicePixelRatio || 1;
    canvas.width = Math.max(1, Math.floor(canvas.clientWidth * dpr));
    canvas.height = Math.max(1, Math.floor(canvas.clientHeight * dpr));
}

// ── Color slots (up to FILAMENT_MAX_COLORS, pre-created and toggleable) ────

const colorSlotState = Array.from({ length: FILAMENT_MAX_COLORS }, () => ({ hue: 0, s: 0, v: 1, enabled: false }));
colorSlotState[0].enabled = true;

function redrawColorSlot(index) {
    const slot = document.querySelector(`.color-slot[data-index="${index}"]`);
    const st = colorSlotState[index];
    const sv = slot.querySelector('.color-sv');
    const hue = slot.querySelector('.color-hue');
    if (!sv || !hue) return;

    const svCtx = sv.getContext('2d');
    drawSVSquare(svCtx, sv.width, sv.height, st.hue);
    drawSVMarker(svCtx, sv.width, sv.height, st.s, st.v);

    const hueCtx = hue.getContext('2d');
    drawHueArea(hueCtx, hue.width, hue.height);
    drawHueMarker(hueCtx, hue.width, hue.height, st.hue);
}

function updateColorSlotPreview(index) {
    const st = colorSlotState[index];
    const slot = document.querySelector(`.color-slot[data-index="${index}"]`);
    const preview = slot && slot.querySelector('.color-preview');
    if (!preview) return;
    const percent = parseInt(document.getElementById('ow-color-opacity').value, 10) || 0;
    const [r, g, b] = hsvToRgb(st.hue, st.s, st.v);
    preview.style.setProperty('--preview-color', `rgba(${r}, ${g}, ${b}, ${percent / 100})`);
}

function updateAllColorPreviews() {
    const percent = parseInt(document.getElementById('ow-color-opacity').value, 10) || 0;
    const alphaHex = Math.round(percent / 100 * 255).toString(16).padStart(2, '0').toUpperCase();
    document.getElementById('ow-color-alpha').value = alphaHex;
    document.getElementById('ow-color-opacity-value').textContent = `${percent}%`;
    colorSlotState.forEach((st, i) => { if (st.enabled) updateColorSlotPreview(i); });
}

function applyColorSlotChange(index) {
    const st = colorSlotState[index];
    const slot = document.querySelector(`.color-slot[data-index="${index}"]`);
    const hexInput = slot.querySelector('.color-hex-input');
    hexInput.value = hsvToHex(st.hue, st.s, st.v);
    redrawColorSlot(index);
    updateColorSlotPreview(index);
}

function attachDrag(el, onPick) {
    const pick = (clientX, clientY) => {
        const rect = el.getBoundingClientRect();
        onPick((clientX - rect.left) / rect.width, (clientY - rect.top) / rect.height);
    };
    let dragging = false;
    el.addEventListener('mousedown', e => { dragging = true; pick(e.clientX, e.clientY); });
    el.addEventListener('mousemove', e => { if (dragging) pick(e.clientX, e.clientY); });
    window.addEventListener('mouseup', () => { dragging = false; });
    el.addEventListener('touchstart', e => { pick(e.touches[0].clientX, e.touches[0].clientY); }, { passive: true });
    el.addEventListener('touchmove', e => {
        pick(e.touches[0].clientX, e.touches[0].clientY);
        e.preventDefault();
    }, { passive: false });
}

function renderColorSlotContent(index) {
    const slot = document.querySelector(`.color-slot[data-index="${index}"]`);
    const st = colorSlotState[index];

    slot.innerHTML =
        `<div class="color-slot-header">` +
            `<input type="text" class="color-hex-input" ${messageAttr("ui.hex-color", "Hex color", "aria-label")} maxlength="6" spellcheck="false">` +
            `<div class="color-preview" aria-hidden="true"></div>` +
            (index === 0 ? '' : `<button type="button" class="color-toggle-btn" ${messageAttr("ui.remove-color", "Remove color", "aria-label")}>&times;</button>`) +
        `</div>` +
        `<canvas class="color-sv"></canvas>` +
        `<canvas class="color-hue"></canvas>`;

    const hexInput = slot.querySelector('.color-hex-input');
    const svCanvas = slot.querySelector('.color-sv');
    const hueCanvas = slot.querySelector('.color-hue');

    hexInput.addEventListener('input', () => {
        const hsv = hexToHsv(hexInput.value);
        if (!hsv) return;
        [st.hue, st.s, st.v] = hsv;
        redrawColorSlot(index);
        updateColorSlotPreview(index);
    });

    attachDrag(svCanvas, (x, y) => {
        st.s = Math.max(0, Math.min(1, x));
        st.v = 1 - Math.max(0, Math.min(1, y));
        applyColorSlotChange(index);
    });
    attachDrag(hueCanvas, (x) => {
        st.hue = Math.max(0, Math.min(1, x));
        applyColorSlotChange(index);
    });

    if (index !== 0) {
        slot.querySelector('.color-toggle-btn').addEventListener('click', () => disableColorSlot(index));
    }

    sizeCanvas(svCanvas);
    sizeCanvas(hueCanvas);
    applyColorSlotChange(index);
}

// Renders exactly the currently-enabled slots, followed by a single
// "+ Add color" button (hidden once FILAMENT_MAX_COLORS is reached).
function renderColorList() {
    const list = document.getElementById('ow-color-list');
    list.innerHTML = '';

    let activeCount = 0;
    colorSlotState.forEach((st, i) => {
        if (!st.enabled) return;
        activeCount++;
        const slot = document.createElement('div');
        slot.className = 'color-slot';
        slot.dataset.index = i;
        list.appendChild(slot);
        renderColorSlotContent(i);
    });

    if (activeCount < FILAMENT_MAX_COLORS) {
        const addBtn = document.createElement('button');
        addBtn.type = 'button';
        addBtn.className = 'color-slot-add-btn';
        addBtn.textContent = t("ui.add-color", "+ Add color");
        addBtn.addEventListener('click', () => {
            const next = colorSlotState.findIndex(st => !st.enabled);
            if (next !== -1) enableColorSlot(next);
        });
        list.appendChild(addBtn);
    }
}

function enableColorSlot(index) {
    colorSlotState[index].enabled = true;
    colorSlotState[index].hue = 0;
    colorSlotState[index].s = 0;
    colorSlotState[index].v = 1;
    renderColorList();
}

function disableColorSlot(index) {
    colorSlotState[index].enabled = false;
    renderColorList();
}

function initColorSlots() {
    renderColorList();
}

function setColorSlots(hexes) {
    const list = hexes.length ? hexes : ['FFFFFF'];
    colorSlotState.forEach((st, i) => {
        st.enabled = i === 0 || i < list.length;
        const hsv = hexToHsv(list[i] || 'FFFFFF') || [0, 0, 1];
        [st.hue, st.s, st.v] = hsv;
    });
    renderColorList();
}

function resizeVisibleColorCanvases() {
    colorSlotState.forEach((st, i) => {
        if (!st.enabled) return;
        const slot = document.querySelector(`.color-slot[data-index="${i}"]`);
        sizeCanvas(slot.querySelector('.color-sv'));
        sizeCanvas(slot.querySelector('.color-hue'));
        redrawColorSlot(i);
    });
}

function openOverwriteModal(channel) {
    const form = document.getElementById('overwrite-form');
    document.getElementById('overwrite-modal-title').textContent = t("ui.user-filament-extruder", "User Filament — Extruder {channel}", { channel: channel + 1 });
    form.reset();
    form.elements.channel.value = channel;
    setFilamentValue('material', 'PLA');
    setFilamentValue('brand', 'Generic');
    setFilamentValue('subtype', 'Basic');
    document.getElementById('ow-color-opacity').value = 100;
    setColorSlots(['FFFFFF']);

    const ch = channelsData.find(c => c.channel === channel);
    if (ch && ch.filament && ch.filament.type) {
        setFilamentValue('material', ch.filament.type);
        if (ch.filament.brand)   setFilamentValue('brand', ch.filament.brand);
        if (ch.filament.subtype != null) setFilamentValue('subtype', ch.filament.subtype);
        if (ch.filament.first_color) {
            setColorSlots([ch.filament.first_color, ...(ch.filament.additional_colors || [])]);
            const alpha = ch.filament.alpha !== undefined ? ch.filament.alpha : 0xFF;
            document.getElementById('ow-color-opacity').value = Math.round(alpha / 255 * 100);
        }
    }

    const sources = [];
    if (ch && ch.official) sources.push(t("ui.an-rfid-tag", "an RFID tag"));
    if (ch && ch.spool_id != null) sources.push('Spoolman');
    const warningEl = document.getElementById('overwrite-warning');
    if (sources.length) {
        warningEl.textContent = t("ui.overwrite-filament-warning", "This extruder's filament is currently set from {sources}. Saving here will overwrite it.", { sources: new Intl.ListFormat(window.U1I18n.locale).format(sources) });
        warningEl.style.display = '';
    } else {
        warningEl.style.display = 'none';
    }

    updateAllColorPreviews();
    openModal('overwrite-modal');
    resizeVisibleColorCanvases();
}

async function handleOverwriteFilament(e) {
    e.preventDefault();
    const formData = new FormData(e.target);
    const channel  = formData.get('channel');
    const type     = formData.get('type');
    const brand    = sanitizeGcodeStr(formData.get('brand')) || 'Generic';
    const subtype  = sanitizeGcodeStr(formData.get('subtype'));
    const alphaHex = (formData.get('alpha') || 'FF').trim().toUpperCase();
    const alphaDec = parseInt(alphaHex, 16);

    const colors = colorSlotState
        .filter(st => st.enabled)
        .map(st => hsvToHex(st.hue, st.s, st.v));

    try {
        const gcode = [
            'SET_PRINT_FILAMENT_CONFIG',
            `CONFIG_EXTRUDER=${channel}`,
            `VENDOR="${brand}"`,
            `FILAMENT_TYPE="${sanitizeFilamentType(type)}"`,
            `FILAMENT_SUBTYPE="${subtype}"`,
            `COLOR_NUMS=${colors.length}`,
            `COLORS=${colors.join(',')}`,
            'MULTI_MODE=0',
            `ALPHA=${alphaDec}`,
            'FORCE=1',
        ].join(' ');
        showStatus(t("ui.setting-filament", "Setting filament…"), 'info');
        await sendGcode(gcode);
        closeModal('overwrite-modal');
        showStatus(t("ui.extruder-filament-set", "Extruder {channel} filament set", { channel: parseInt(channel) + 1 }), 'success');
    } catch (err) {
        showStatus(t("ui.failed-detail", "Failed: {error}", { error: err.message }), 'error');
    }
}

// ── Event listeners ───────────────────────────────────────────────────────

function initializeEventListeners() {
    const btn = document.getElementById('refresh-all');
    if (btn) btn.addEventListener('click', refreshAllChannels);
    document.addEventListener('visibilitychange', refreshSpoolsNow);
}

// ── Status toast ──────────────────────────────────────────────────────────

let statusHideTimer;

function showStatus(message, type = 'info') {
    clearTimeout(statusHideTimer);
    const el = document.getElementById('status-message');
    if (!el) return;
    el.textContent = message;
    el.className = `status-message status-${type}`;
    el.classList.add('show');
    if (type !== 'error') statusHideTimer = setTimeout(() => el.classList.remove('show'), 5000);
}
