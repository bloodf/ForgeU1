# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
# SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf

from pathlib import Path
import shutil
import subprocess
import unittest


APP_JS = Path(__file__).resolve().parents[1] / "root/usr/local/share/firmware-config/html/app.js"

# Runs the real save and refresh functions. Only the DOM, the network and the
# refresh timer are faked, so each response stays pending until the test settles it.
HARNESS = """
const assert = require('assert');
const drain = () => new Promise(setImmediate);
const timers = [];
const setTimeout = run => timers.push({ run, cleared: false }) - 1;
const clearTimeout = id => { timers[id].cleared = true; };
const nodes = {};
const node = () => ({ replaceChildren() {}, querySelector: () => node() });
const $ = id => nodes[id] ??= node();
let requests, result, rendered;
function apiFetch(url, options = {}) {
    if (url.startsWith('api/settings/')) return Promise.resolve({ body: new Response('SUCCESS: ok').body });
    return new Promise((resolve, reject) => {
        options.signal.addEventListener('abort', () => reject(new Error('aborted')));
        requests.push({ url, ok: data => resolve({ json: async () => data }), fail: () => reject(new Error('failed')) });
    });
}
const state = { selectedCategory: 'all' };
const window = {};
const t = (key, fallback) => fallback;
const element = () => ({});
const svgIcon = () => '';
const nothing = () => {};
const showActionModal = nothing, setStages = nothing, appendLog = nothing, flushLog = nothing,
    findAction = nothing, renderUpdates = nothing, renderSettings = nothing, revealPendingItem = nothing,
    updateNavCounts = nothing, renderHealthSummary = nothing, renderLastRefresh = nothing,
    renderOverviewIdentity = nothing, renderTelemetry = nothing, rebuildAllActions = nothing,
    renderQuickActions = nothing, renderActions = nothing;
const renderQuickLinks = () => rendered.push(state.links);
const finishActionModal = (message, type) => { result = type; };

async function save(pending, settingsOk = true) {
    requests = []; result = undefined; rendered = []; timers.length = 0;
    doUpdateSetting('key', 'value'); // not awaited: the assertions run while one read is pending
    await drain();
    assert.strictEqual(requests.length, 6);
    for (const request of requests) {
        if (request.url === pending) continue;
        if (request.url === 'api/settings' && !settingsOk) request.fail();
        else request.ok({});
    }
    await drain();
}

(async () => {
    for (const url of ['updates/overview', 'status', 'links', 'quick-actions', 'actions']) {
        await save('api/' + url);
        assert.strictEqual(result, 'success', `confirmation waited for api/${url}`);
        assert.strictEqual($('refresh-btn').disabled, true);
        assert.strictEqual(timers[0].cleared, false);
        timers[0].run();
        await drain();
        assert.strictEqual($('refresh-btn').disabled, false);
        assert.strictEqual(timers[0].cleared, true);
    }

    await save('api/settings');
    assert.strictEqual(result, undefined, 'confirmed while settings was pending');
    assert.strictEqual($('refresh-btn').disabled, true);
    timers[0].run();
    await drain();
    assert.strictEqual(result, 'warning');
    assert.strictEqual($('refresh-btn').disabled, false);

    await save('api/settings');
    requests = [];
    refreshAll(); // replaces the refresh the save is still waiting on
    await drain();
    assert.strictEqual(result, 'warning');
    assert.strictEqual($('refresh-btn').disabled, true, 'replaced refresh released the button');
    for (const request of requests) request.ok({});
    await drain();
    assert.strictEqual($('refresh-btn').disabled, false);

    await save('api/status', false);
    assert.strictEqual(result, 'warning');

    await save('api/links');
    const stale = requests.find(r => r.url === 'api/links');
    requests = []; rendered = [];
    refreshAll();
    stale.ok('stale');
    await drain();
    assert.deepStrictEqual(rendered, []);
    assert.strictEqual($('refresh-btn').disabled, true);
    for (const request of requests) request.ok('current');
    await drain();
    assert.deepStrictEqual(rendered, ['current']);
    assert.strictEqual($('refresh-btn').disabled, false);
    process.stdout.write('done');
})().catch(error => { console.error(error.message); process.exit(1); });
"""


def between(source, start, end):
    first = source.index(start)
    return source[first:source.index(end, first)]


class WebSaveConfirmTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js is required")
    def test_save_confirmation_waits_only_for_settings(self):
        source = APP_JS.read_text(encoding="utf-8")
        script = "".join((
            between(source, "async function refreshAll(", "// ── Command Palette Search"),
            between(source, "async function streamResponse(", "// ── Setting & Action Mutations"),
            between(source, "async function doUpdateSetting(", "function runAction("),
        ))
        result = subprocess.run(["node", "-e", script + HARNESS], text=True, capture_output=True)
        # "done" guards against Node exiting while a promise is still pending
        self.assertEqual((result.returncode, result.stdout), (0, "done"), result.stderr)


if __name__ == "__main__":
    unittest.main()
