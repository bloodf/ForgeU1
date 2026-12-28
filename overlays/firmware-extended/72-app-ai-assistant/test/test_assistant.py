#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

"""Test assistant behavior with Node and optionally verify the live nginx contract."""

from http.client import HTTPConnection
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import time
import unittest

OVERLAY = Path(__file__).resolve().parents[1]
ASSETS = OVERLAY / "root/usr/local/share/forgeu1-assistant"
CONF = OVERLAY / "root/etc/nginx/fluidd.d/ai-assistant.conf"
AUTH = OVERLAY.parent / "02-firmware-config/root/etc/nginx/fluidd.d/firmware-config.conf"
CATALOGS = OVERLAY.parent / "02-firmware-config/root/usr/local/share/firmware-config/html/i18n"
STATUS = (
    "/printer/objects/query?print_stats=state&toolhead=extruder&heater_bed=temperature,target"
    "&extruder=temperature,target&extruder1=temperature,target&extruder2=temperature,target"
    "&extruder3=temperature,target"
)


class AssistantTest(unittest.TestCase):
    def test_routes_use_cookie_auth_and_fixed_read_only_query(self):
        config = CONF.read_text()
        for location in ("^~ /ai-assistant/", "= /ai-assistant/status"):
            with self.subTest(location=location):
                block = config.split(f"location {location} {{", 1)[1].split("\n}", 1)[0]
                self.assertIn("auth_request /firmware-config/auth_check;", block)
                self.assertIn('add_header Cache-Control "no-store" always;', block)
        self.assertIn('$cookie_moonraker_token', config)
        self.assertNotIn("sub_filter", config)
        self.assertIn(f'set $assistant_query "{STATUS}";', config)
        self.assertIn("proxy_pass http://apiserver$assistant_query;", config)
        self.assertIn('if ($request_method != GET)', config)
        self.assertIn("proxy_pass_request_body off;", config)
        self.assertNotIn("$args", config)
        self.assertNotIn("$request_uri", config)

    def test_local_guidance_and_browser_model_contract(self):
        subprocess.run(
            ["node", "--input-type=module", "-"],
            input="import { readFileSync, readdirSync } from 'node:fs';\n"
            + f'const catalogs = {json.dumps(str(CATALOGS))};\n'
            + f'const source = readFileSync({json.dumps(str(ASSETS / "assistant.js"))});\n'
            + "const assistant = await import('data:text/javascript;base64,' + source.toString('base64'));\n"
            + r'''
import assert from 'node:assert/strict';

const data = { result: { status: {
  print_stats: { state: 'paused', filename: 'private.gcode', message: '<script>secret</script>' },
  toolhead: { extruder: 'extruder2', position: [123, 456, 789] },
  extruder2: { temperature: 177.77, target: 210 },
  extruder3: { temperature: NaN, target: 999 },
  heater_bed: { temperature: '60', target: 60 },
  configfile: { settings: { api_key: 'private' } },
} } };
const { sanitizeStatus, describeStatus, findGuide, readStatus, askModel } = assistant;
const snapshot = sanitizeStatus(data);
assert.deepEqual(snapshot, {
  print: 'paused', activeTool: 'T2', heaters: {
    heater_bed: { measured: null, target: 60 },
    extruder2: { measured: 177.8, target: 210 },
  },
});
assert.equal(sanitizeStatus({ result: { status: { print_stats: { state: '<b>fake</b>' } } } }), null);
assert.equal(findGuide('', snapshot).id, 'pause');
assert.equal(findGuide('', { print: 'error' }).id, 'fault');
assert.equal(findGuide('0003-0523-0000-0002').id, 'thermistor');
assert.equal(findGuide('webcam disconnected', snapshot).id, 'camera');
assert.equal(findGuide('why is the sky blue'), null);
assert.match(describeStatus({ snapshot }).join('\n'), /T2 is below its target/);
assert.match(describeStatus({ login: true }).join('\n'), /Sign in/);

const signal = new AbortController().signal;
assert.deepEqual(await readStatus(signal, (url, settings) => {
  assert.equal(url, '/ai-assistant/status');
  assert.equal(settings.method, 'GET');
  assert.equal(settings.credentials, 'same-origin');
  assert.equal(settings.redirect, 'error');
  return new Response(JSON.stringify(data));
}), { snapshot });
assert.deepEqual(await readStatus(signal, () => new Response('', { status: 401 })), { login: true });
assert.deepEqual(await readStatus(signal, () => new Response('x'.repeat(4097))), {});
assert.deepEqual(await readStatus(signal, () => new Response('<html>')), {});

let creates = 0;
const model = {
  availability: async () => 'downloadable',
  create: async ({ signal }) => {
    creates++;
    assert.equal(signal.aborted, false);
    return {
      promptStreaming(prompt, options) {
        assert.equal(options.signal, signal);
        const context = JSON.parse(prompt);
        assert.equal(context.question.length, 480);
        assert.deepEqual(context.printerSnapshot, snapshot);
        assert.equal(context.guide, findGuide('', snapshot).text());
        return new ReadableStream({
          start(controller) {
            controller.enqueue('<script>');
            controller.enqueue('x'.repeat(2000));
            controller.close();
          },
        });
      },
      destroy() {
        creates--;
      },
    };
  },
};
assert.equal(await askModel('pause', snapshot, null, signal, model), null);
assert.equal(creates, 0);
model.availability = async () => 'available';
const answer = await askModel('x'.repeat(800), snapshot, findGuide('', snapshot), signal, model);
assert.equal(answer.length, 1400);
assert.equal(creates, 0);

for (const name of readdirSync(catalogs).filter(n => n.endsWith('.json'))) {
  const locale = name.slice(0, -5);
  const words = JSON.parse(readFileSync(catalogs + '/' + name));
  globalThis.U1I18n = { locale, t: (key, fallback) => words[key] ?? fallback };
  assert.equal(findGuide(words['assistant.questionExample'])?.id, 'pause', locale);
  for (const id of ['pause', 'thermistor', 'camera', 'mesh', 'rfid', 'fault']) {
    const title = words['assistant.guide.' + id + '.title'];
    assert.equal(findGuide(title)?.id, id, locale + ': ' + title);
  }
  assert.equal(findGuide('', { print: 'standby' }), null);
  assert.equal(findGuide('0003-0523-0000-0002')?.id, 'thermistor');
  model.availability = async ({ expectedInputs, expectedOutputs }) => {
    const language = locale.split('-')[0];
    assert.ok(expectedInputs[0].languages.includes(language));
    assert.deepEqual(expectedOutputs[0].languages, [language]);
    return 'unavailable';
  };
  assert.equal(await askModel('pause', snapshot, null, signal, model), null);
}
delete globalThis.U1I18n;
assert.match(describeStatus({ snapshot: { print: 'standby', heaters: {} } })[0], /calibration/i);
''',
            text=True,
            timeout=10,
            check=True,
        )
        source = (ASSETS / "assistant.js").read_text()
        self.assertNotRegex(source, r"\b(?:innerHTML|outerHTML|insertAdjacentHTML)\b")
        self.assertIn("event.submitter === ai", source)
        self.assertIn("node.textContent = text;", source)

    @unittest.skipUnless(os.environ.get("FORGEU1_ASSISTANT_TEST_NGINX"), "enable local Docker test explicitly")
    def test_nginx_force_logins_cookie_and_read_only_proxy(self):
        # The second nginx listener stands in for Moonraker with force_logins enabled.
        # Use the real shared auth block on the browser-facing listener.
        with TemporaryDirectory() as directory:
            nginx = Path(directory) / "nginx.conf"
            nginx.write_text(f"""
events {{}}
http {{
    include /etc/nginx/mime.types;
    upstream apiserver {{ server 127.0.0.1:7125; }}
    server {{
        listen 8080;
        include /test/firmware-config.conf;
        include /test/ai-assistant.conf;
    }}
    server {{
        listen 127.0.0.1:7125;
        if ($http_authorization != "Bearer authenticated-browser") {{ return 401; }}
        location = /server/info {{ return 200; }}
        location = /printer/objects/query {{
            if ($request_uri != "{STATUS}") {{ return 400; }}
            if ($request_method != GET) {{ return 405; }}
            if ($http_x_api_key != "") {{ return 400; }}
            default_type application/json;
            return 200 '{{"result":{{"status":{{"print_stats":{{"state":"paused"}}}}}}}}';
        }}
    }}
}}
""")
            args = ["docker", "run", "-d", "--pull", "never", "-p", "127.0.0.1::8080"]
            for source, target in (
                (nginx, "/etc/nginx/nginx.conf"),
                (AUTH, "/test/firmware-config.conf"),
                (CONF, "/test/ai-assistant.conf"),
                (ASSETS, "/usr/local/share/forgeu1-assistant"),
            ):
                args += ["-v", f"{source}:{target}:ro"]
            container = subprocess.check_output(args + ["nginx:alpine"], text=True, timeout=20).strip()
            try:
                address = subprocess.check_output(
                    ["docker", "port", container, "8080/tcp"], text=True, timeout=10,
                ).strip()
                port = int(address.rsplit(":", 1)[1])

                def get(path, headers=None, method="GET"):
                    connection = HTTPConnection("127.0.0.1", port, timeout=3)
                    try:
                        connection.request(method, path, headers=headers or {})
                        response = connection.getresponse()
                        return response.status, dict(response.getheaders()), response.read()
                    finally:
                        connection.close()

                for _ in range(20):
                    try:
                        get("/ai-assistant/inject.js")
                        break
                    except OSError:
                        time.sleep(0.1)
                else:
                    self.fail(subprocess.check_output(["docker", "logs", container], text=True, timeout=10,
                                                      stderr=subprocess.STDOUT))

                cookie = {"Cookie": "moonraker_token=authenticated-browser"}
                for name in ("inject.js", "assistant.js", "assistant.css", "status"):
                    path = f"/ai-assistant/{name}"
                    with self.subTest(path=path):
                        self.assertEqual(get(path)[0], 401)
                        code, headers, body = get(path, cookie)
                        self.assertEqual(code, 200)
                        self.assertEqual(headers["Cache-Control"], "no-store")
                        self.assertTrue(body)
                        if name.endswith(".js"):
                            self.assertIn("javascript", headers["Content-Type"])
                self.assertEqual(get("/ai-assistant/status?configfile&print_stats=filename", cookie)[0], 200)
                self.assertEqual(get("/ai-assistant/status", cookie, "POST")[0], 405)
                self.assertEqual(get("/firmware-config/auth_check", cookie)[0], 404)
            finally:
                subprocess.run(["docker", "rm", "-f", container], capture_output=True, timeout=10, check=True)


if __name__ == "__main__":
    unittest.main()
