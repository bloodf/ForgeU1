---
title: Ask AI
---

# Ask AI

Ask AI is an experimental troubleshooting panel for Snapmaker U1. It shows a read-only printer snapshot and short guides drawn from the ForgeU1 documentation. Those guides work without internet access or a browser model.

## Enable the panel

1. Open **Firmware Config → Settings → Integrations**.
2. Enable **Ask AI (Experimental)** while the printer is idle.
3. Reload Fluidd, Mainsail, or Firmware Config and open **Ask AI**.

The setting defaults to disabled. Disable it and reload open printer tabs to remove the panel.

## Find local guidance

Ask about a paused print, toolhead error, camera stream, first layer, or RFID tag. Choose **Find local guidance** to check the printer in the current tab. An empty question gives a snapshot and can suggest a guide for a paused or failed print.

The snapshot includes the print state, active toolhead, and measured and target heater temperatures. A reading below target can reflect normal warm-up. Compare it with the live trend in the dashboard. For errors, record the full code shown on the printer screen.

The guides match keywords in the panel language and in English. Klipper’s `standby` state means it reports no active print. Calibration can still be running.

When Web Authentication is enabled, sign in before using the panel. If Moonraker or Klipper cannot report status, the local guides remain available once the panel is loaded.

## Ask the browser model

**Ask on-device AI** gives the question, sanitized snapshot, and a relevant local guide to the browser’s built-in `LanguageModel` API. Each click authorizes one request. The browser must expose the API on a secure page and already have the model available. Plain HTTP on a printer’s LAN address can still use local guidance.

The assistant starts no downloads. If the browser lacks an installed model, rejects a request, or reaches the 20-second model deadline, use the local guidance. Model answers can contain mistakes. Check them against the printer display and the referenced ForgeU1 guide.

## Data and resource use

Questions are limited to 480 characters. The assistant reads a single fixed Moonraker status query per request. It discards unrecognized fields, including filenames, logs, and free-text status messages. Leave passwords and other secrets out of questions.

The printer serves static assets and proxies the status request through its existing web server. Guidance retrieval and model inference run in your browser. The assistant has no provider account, API key, or cloud connection. It stores no conversation history and clears the panel on close. It cannot send printer commands or change settings.

Browser model memory depends on the device and browser you use. Printer memory use with other optional components remains unmeasured.
