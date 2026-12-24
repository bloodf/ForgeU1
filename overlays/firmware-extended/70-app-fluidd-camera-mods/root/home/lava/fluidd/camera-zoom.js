// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
// SPDX-FileCopyrightText: Copyright (c) 2026 @intensivecarebear80

// Camera zoom for Fluidd: scroll to zoom (up to 8x), drag to pan, double-click to reset
(function () {
  'use strict';
  const MAX_ZOOM = 8, STEP = 1.2;
  const listeners = new WeakMap();
  function isCamera(el) {
    if (el instanceof HTMLIFrameElement) {
      if (!el.closest('.camera-container') || !el.src) return false;
      try { return new URL(el.src).origin === location.origin; } catch { return false; }
    }
    if (!(el instanceof HTMLImageElement || el instanceof HTMLVideoElement)) return false;
    if (el.closest('[class*="camera"]')) return true;
    return /webcam|stream|snapshot|\?action=/i.test(el.currentSrc || el.src || '');
  }
  function attach(el) {
    if (listeners.has(el)) return;
    const controller = new AbortController();
    listeners.set(el, controller);
    el.dataset.zoomAttached = '1';
    const { signal } = controller;
    if (el.parentElement) el.parentElement.style.overflow = 'hidden';
    let s = 1, tx = 0, ty = 0, dragging = false, sx = 0, sy = 0, stx = 0, sty = 0;
    el.style.transformOrigin = '0 0';
    el.draggable = false; el.style.pointerEvents = 'auto';
    function apply() {
      const w = el.offsetWidth, h = el.offsetHeight;
      tx = Math.min(0, Math.max(w * (1 - s), tx));
      ty = Math.min(0, Math.max(h * (1 - s), ty));
      el.style.transform = `translate(${tx}px, ${ty}px) scale(${s})`;
      el.style.cursor = s > 1 ? (dragging ? 'grabbing' : 'grab') : '';
    }
    const frame = el instanceof HTMLIFrameElement;
    function wheel(e) {
      if (frame && e.currentTarget === el.closest('.camera-container') &&
          e.target !== el && e.target !== e.currentTarget) return;
      e.preventDefault(); e.stopPropagation();
      const r = el.getBoundingClientRect();
      const inside = frame && e.currentTarget === el.contentDocument;
      const mx = inside ? tx + e.clientX * s : e.clientX - r.left + tx;
      const my = inside ? ty + e.clientY * s : e.clientY - r.top + ty;
      const px = (mx - tx) / s, py = (my - ty) / s;
      const ns = Math.min(MAX_ZOOM, Math.max(1, e.deltaY < 0 ? s * STEP : s / STEP));
      tx = mx - px * ns; ty = my - py * ns; s = ns; apply();
    }
    function point(e) {
      return frame ? [e.screenX, e.screenY] : [e.clientX, e.clientY];
    }
    function down(e) {
      if (s <= 1 || e.button !== 0) return;
      e.preventDefault(); e.stopPropagation();
      dragging = true; [sx, sy] = point(e); stx = tx; sty = ty; apply();
    }
    function move(e) {
      if (!dragging) return;
      const [x, y] = point(e);
      tx = stx + (x - sx); ty = sty + (y - sy); apply();
    }
    function up() { if (dragging) { dragging = false; apply(); } }
    function reset(e) {
      e.preventDefault(); e.stopPropagation();
      s = 1; tx = 0; ty = 0; apply();
    }
    function click(e) { if (s > 1) { e.preventDefault(); e.stopPropagation(); } }
    function bind(target, view) {
      target.addEventListener('wheel', wheel, { passive: false, signal });
      target.addEventListener('mousedown', down, { signal });
      view.addEventListener('mousemove', move, { signal });
      view.addEventListener('mouseup', up, { signal });
      target.addEventListener('click', click, { capture: true, signal });
      target.addEventListener('dblclick', reset, { signal });
    }
    if (frame) {
      // Events inside a player do not bubble out of its document.
      const bindPlayer = () => {
        if (isCamera(el) && el.contentDocument) bind(el.contentDocument, el.contentWindow);
      };
      el.addEventListener('load', bindPlayer, { signal });
      bindPlayer();
      el.closest('.camera-container').addEventListener('wheel', wheel, { passive: false, signal });
    }
    bind(el, window);
  }
  function detach(el) {
    if (!listeners.has(el)) return;
    listeners.get(el).abort();
    listeners.delete(el);
    delete el.dataset.zoomAttached;
    el.style.transform = el.style.cursor = el.style.transformOrigin = '';
  }
  function scan(root) {
    if (root.querySelectorAll) root.querySelectorAll('img, video, iframe').forEach((el) => { if (isCamera(el)) attach(el); });
  }
  scan(document);
  new MutationObserver((muts) => {
    for (const m of muts) {
      m.removedNodes.forEach(n => {
        if (n.nodeType !== 1 || n.isConnected) return;
        detach(n);
        n.querySelectorAll('img, video, iframe').forEach(detach);
      });
      m.addedNodes.forEach((n) => { if (n.nodeType === 1) { if (isCamera(n)) attach(n); scan(n); } });
      if (m.type === 'attributes') {
        if (isCamera(m.target)) attach(m.target);
        else detach(m.target);
      }
    }
  }).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['src', 'class'] });
})();
