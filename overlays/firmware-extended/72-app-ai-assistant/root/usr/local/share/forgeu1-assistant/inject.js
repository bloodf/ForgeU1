// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1

(() => {
  if (window.U1Assistant) return;

  const t = (key, fallback) => window.U1I18n?.t?.(key, fallback) ?? fallback;
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'fwcfg-tb ask-ai-tb';
  function updateLabel() {
    button.lang = window.U1I18n?.locale || 'en-GB';
    button.dir = 'auto';
    button.textContent = t("assistant.launcher", "Ask AI");
  }
  updateLabel();
  document.addEventListener('u1-localechange', updateLabel);
  button.setAttribute('aria-haspopup', 'dialog');

  async function open() {
    if (button.disabled || window.__u1IsLocalPrinter?.() === false) return;
    button.disabled = true;
    try {
      const assistant = await import('/ai-assistant/assistant.js');
      if (window.__u1IsLocalPrinter?.() === false) return;
      button.disabled = false;
      updateLabel();
      // A disabled opener cannot receive focus when the dialog closes.
      button.focus({ preventScroll: true });
      assistant.open();
    } catch {
      button.textContent = t("assistant.loadFailed", "Ask AI unavailable. Retry");
    } finally {
      button.disabled = false;
    }
  }

  button.addEventListener('click', open);
  window.U1Assistant = Object.freeze({ open });

  function mount() {
    if (window.__u1IsLocalPrinter?.() === false) {
      button.remove();
      return;
    }
    const slot = document.querySelector(
      'header.v-app-bar .toolbar-supplemental, header.topbar .v-toolbar__content'
    );
    if (slot && button.parentElement !== slot) slot.insertBefore(button, slot.lastElementChild);
  }

  let frame = 0;
  function scheduleMount() {
    if (frame) return;
    frame = requestAnimationFrame(() => {
      frame = 0;
      mount();
    });
  }

  function start() {
    if (location.pathname.startsWith('/firmware-config/')) {
      const slot = document.querySelector('[data-u1-assistant-slot], .command-bar .command-actions');
      button.classList.add('btn', 'btn-ghost');
      slot?.prepend(button);
      return;
    }
    new MutationObserver(scheduleMount).observe(document.body, { childList: true, subtree: true });
    mount();
  }

  if (document.body) start();
  else document.addEventListener('DOMContentLoaded', start, { once: true });
})();
