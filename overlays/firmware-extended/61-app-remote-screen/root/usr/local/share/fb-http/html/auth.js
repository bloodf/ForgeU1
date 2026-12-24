// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
// SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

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

// Check authentication with Moonraker
async function checkAuth() {
    const jwt = getJWT();
    
    const headers = {};
    if (jwt) {
        headers['Authorization'] = `Bearer ${jwt}`;
    }

    try {
        let response = await fetch('/access/oneshot_token', {
            headers: headers
        });
        if (response.status === 401 && jwt) {
            response = await fetch('/access/oneshot_token');
        }

        if (!response.ok) {
            // If 401, redirect to login
            if (response.status === 401) {
                console.log('Authentication required, redirecting to login...');
                window.location.href = '/';
                return false;
            }
            console.warn(`Auth check returned: ${response.status} ${response.statusText}`);
            return false;
        }

        // Verify response contains valid token (works with auth enabled or disabled)
        const data = await response.json();
        const token = data.result || data;
        
        if (!token) {
            console.error('Invalid auth response: no token received');
            return false;
        }

        return true;
    } catch (err) {
        console.error("Authentication error:", err);
        return false;
    }
}

// Initialize authentication check on page load
async function initAuth() {
    const authenticated = await checkAuth();
    if (!authenticated) {
        console.log('Authentication check failed');
    }
    return authenticated;
}

// Get auth headers for API requests
function getAuthHeaders() {
    const jwt = getJWT();
    const headers = {};
    if (jwt) {
        headers['Authorization'] = `Bearer ${jwt}`;
    }
    return headers;
}
