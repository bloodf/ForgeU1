// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
// SPDX-FileCopyrightText: Copyright (c) 2026 @bloodf
//
// Offline Help & Docs loader, canonical link resolver, XSS-safe DOM-only
// Markdown renderer, full Docs tab, contextual slide-over Help Drawer, and
// unified search index for Firmware Config.

(function () {
  'use strict';

  const t = window.U1I18n?.t || ((key, fallback) => fallback);

  const GITHUB_DOCS_BASE = 'https://github.com/bloodf/ForgeU1/blob/develop/docs/';
  const GITHUB_REPO_BASE = 'https://github.com/bloodf/ForgeU1/blob/develop/';
  const PAGES_HOSTS = new Set([
    'forgeu1.vercel.app',
    'forgeu1.dev',
    'snapmakeru1-extended-firmware.pages.dev',
  ]);
  const GITHUB_DOC_PREFIXES = [
    '/bloodf/ForgeU1/blob/develop/docs/',
    '/bloodf/ForgeU1/blob/main/docs/',
    '/bloodf/SnapmakerU1-Extended-Firmware/blob/develop/docs/',
    '/bloodf/SnapmakerU1-Extended-Firmware/blob/main/docs/',
    '/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/blob/develop/docs/',
    '/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/blob/main/docs/'
  ];

  // Keep in sync with `scripts/build_docs_bundle.py`.
  const EXTERNAL_ALIASES = Object.freeze({
    'https://afcproject.dev/initial-startup/01-overview.html#snapmaker-u1': ['development', 'experimental-afc-mod']
  });

  const DOC_ALIASES = Object.freeze({
    'rfid_support#alternative-detection-systems': ['design/rfid', 'enabling-openrfid'],
    'firmware_config#heated-bed-type': ['tweaks', 'heated-bed-type'],
    'camera_support#moonraker-camera-configuration': ['camera_support', 'configuration'],
    'firmware_upgrade#fork-github-releases-updates': ['firmware_upgrade', 'forgeu1-github-releases-updates'],
    'nfc_spoolman_setup#1-extended-firmware': ['nfc_spoolman_setup', '1-forgeu1']
  });

  const quickHelpCards = () => [
    {
      title: t("docs.first-time-setup", "First-time setup"),
      desc: t("docs.flash-forgeu1-enable-advanced-mode-and-confirm-your-initial-configuration", "Flash ForgeU1, enable Advanced Mode, and confirm your initial configuration."),
      primary: ['install', 'installation-steps'],
      secondary: [
        [t("docs.post-installation", "Post-installation"), 'install', 'post-installation'],
        [t("docs.firmware-config-guide", "Firmware Config guide"), 'firmware_config', null]
      ]
    },
    {
      title: t("docs.safe-upgrades-and-modular-layers", "Safe upgrades and modular layers"),
      desc: t("docs.compare-8-15-mb-modular-layer-updates-against-full-firmware-images-and-rollback-rules", "Compare ~8–15 MB modular layer updates against full firmware images and rollback rules."),
      primary: ['firmware_upgrade', null],
      secondary: [
        [t("docs.modular-safety-and-rollback", "Modular safety and rollback"), 'modular_updates', 'safety-and-recovery']
      ]
    },
    {
      title: t("docs.usb-recovery-and-ssh", "USB recovery and SSH"),
      desc: t("docs.recover-a-broken-config-with-extended-recover-txt-or-re-enable-ssh-from-a-fat32-usb-drive", "Recover a broken config with extended-recover.txt or re-enable SSH from a FAT32 USB drive."),
      primary: ['firmware_config', 're-enabling-ssh-via-usb'],
      secondary: [
        [t("docs.ssh-access-guide", "SSH access guide"), 'ssh_access', 'enabling-ssh-via-usb'],
        [t("docs.flash-recovery", "Flash recovery"), 'install', 'flash-recovery']
      ]
    },
    {
      title: t("docs.spoolman-and-rfid-setup", "Spoolman and RFID setup"),
      desc: t("docs.tag-spools-configure-openrfid-or-spoollink-and-troubleshoot-tag-detection", "Tag spools, configure OpenRFID or SpoolLink, and troubleshoot tag detection."),
      primary: ['nfc_spoolman_setup', null],
      secondary: [
        [t("docs.enabling-openrfid", "Enabling OpenRFID"), 'design/rfid', 'enabling-openrfid'],
        [t("docs.spoolman-troubleshooting", "Spoolman troubleshooting"), 'spoolman', 'troubleshooting']
      ]
    },
    {
      title: t("docs.keyboard-shortcuts", "Keyboard shortcuts"),
      desc: t("docs.navigate-settings-actions-and-docs-quickly-using-keyboard-shortcuts", "Navigate settings, actions, and docs quickly using keyboard shortcuts."),
      primary: ['firmware_config', 'keyboard-shortcuts'],
      secondary: []
    }
  ];

  const MAX_DEPTH = 16;

  let primaryPromise = null;
  let referencePromise = null;
  let primaryData = null;
  let referenceData = null;
  const docMap = new Map();
  const headingSets = new Map();

  let currentViewDoc = null;
  let currentViewAnchor = null;
  let filterText = '';
  let drawerHistory = [];
  let drawerTrigger = null;
  let drawerPrevFocus = null;
  let navGeneration = 0;
  let viewObserver = null;
  let onNavigateToFullDocs = null;

  // Keep original URLs for offline resolution and original values for copying.
  function displayText(value) {
    return String(value ?? '')
      .replace(/paxx12-snapmaker-u1\/SnapmakerU1-Extended-Firmware/gi, 'upstream firmware')
      .replace(/paxx12(?:-snapmaker-u1)?/gi, 'upstream')
      .replace(/Updates & backup/gi, 'Updates & Plugins');
  }

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = displayText(text);
    return node;
  }

  function safeExternalUrl(raw) {
    const value = String(raw || '').trim();
    if (!/^https?:\/\/[^/]/i.test(value) || value.includes('\\')) return null;
    if (/[\u0000-\u001f\u007f]/.test(value)) return null;
    try {
      const u = new URL(value);
      if (u.protocol !== 'http:' && u.protocol !== 'https:') return null;
      if (u.username || u.password) return null;
      return u.href;
    } catch {
      return null;
    }
  }

  function safeDecodeOnce(value) {
    if (value.includes('\\')) return null;
    const low = value.toLowerCase();
    if (low.includes('%2f') || low.includes('%5c') || low.includes('%00')) return null;
    try {
      const decoded = decodeURIComponent(value);
      if (/[\u0000-\u001f\u007f\\]/.test(decoded)) return null;
      return decoded;
    } catch {
      return null;
    }
  }

  function posixNorm(path) {
    const parts = path.split('/');
    const out = [];
    for (const part of parts) {
      if (!part || part === '.') continue;
      if (part === '..') {
        if (out.length && out[out.length - 1] !== '..') out.pop();
        else out.push('..');
      } else {
        out.push(part);
      }
    }
    return out.join('/');
  }

  function posixDir(path) {
    const i = path.lastIndexOf('/');
    return i === -1 ? '' : path.slice(0, i);
  }

  function resolveLink(rawUrl, sourceSlug) {
    const raw = String(rawUrl || '').trim();
    if (!raw) return { kind: 'unavailable', reason: 'Empty link' };

    if (Object.hasOwn(EXTERNAL_ALIASES, raw)) {
      const [slug, anchor] = EXTERNAL_ALIASES[raw];
      if (docMap.has(slug)) {
        const hs = headingSets.get(slug);
        return {
          kind: 'doc',
          slug,
          anchor: anchor && hs.has(anchor) ? anchor : null,
          missingAnchor: anchor && !hs.has(anchor) ? anchor : null
        };
      }
    }

    if (raw.startsWith('//') || raw.includes('\\') || /[\u0000-\u001f\u007f]/.test(raw)) {
      return { kind: 'unavailable', reason: 'Unsupported URL' };
    }

    let parsedPath = raw;
    let fragment = '';
    const hashIdx = raw.indexOf('#');
    if (hashIdx !== -1) {
      parsedPath = raw.slice(0, hashIdx);
      fragment = raw.slice(hashIdx + 1);
    }
    const qIdx = parsedPath.indexOf('?');
    if (qIdx !== -1) parsedPath = parsedPath.slice(0, qIdx);

    if (/^[a-zA-Z][a-zA-Z0-9+.-]*:/.test(raw)) {
      const safe = safeExternalUrl(raw);
      if (!safe) return { kind: 'unavailable', reason: 'Disallowed URL scheme' };
      const u = new URL(safe);
      const host = u.hostname.toLowerCase();
      if (PAGES_HOSTS.has(host)) {
        parsedPath = u.pathname || '/';
        if (parsedPath === '/docs' || parsedPath === '/docs/') {
          parsedPath = '/';
        } else if (parsedPath.startsWith('/docs/')) {
          parsedPath = '/' + parsedPath.slice('/docs/'.length);
        }
        fragment = u.hash ? u.hash.slice(1) : '';
      } else if (host === 'github.com') {
        const prefix = GITHUB_DOC_PREFIXES.find(p => u.pathname.startsWith(p));
        if (!prefix) return { kind: 'external', url: safe };
        parsedPath = '/' + u.pathname.slice(prefix.length);
        fragment = u.hash ? u.hash.slice(1) : '';
      } else {
        return { kind: 'external', url: safe };
      }
    }

    const decodedPath = safeDecodeOnce(parsedPath);
    const decodedFrag = fragment ? safeDecodeOnce(fragment) : '';
    if (decodedPath === null || decodedFrag === null) {
      return { kind: 'unavailable', reason: 'Malformed encoding' };
    }

    let targetSlug = '';
    if (!decodedPath) {
      targetSlug = sourceSlug || 'index';
    } else if (decodedPath.startsWith('/')) {
      const norm = posixNorm(decodedPath.replace(/^\/+/, ''));
      if (norm === '..' || norm.startsWith('../')) {
        return { kind: 'unavailable', reason: 'Invalid doc path' };
      }
      targetSlug = norm || 'index';
    } else {
      const baseDir = posixDir(sourceSlug || '');
      const norm = posixNorm(baseDir ? `${baseDir}/${decodedPath}` : decodedPath);
      if (norm === '..' || norm.startsWith('../')) {
        const repoRel = posixNorm(`docs/${norm}`);
        if (repoRel === '..' || repoRel.startsWith('../')) {
          return { kind: 'unavailable', reason: 'Escapes repository' };
        }
        const safeRepo = safeExternalUrl(GITHUB_REPO_BASE + repoRel + (decodedFrag ? `#${decodedFrag}` : ''));
        return safeRepo ? { kind: 'external', url: safeRepo } : { kind: 'unavailable', reason: 'Invalid link' };
      }
      targetSlug = norm || 'index';
    }

    targetSlug = targetSlug.replace(/\/+$/, '');
    if (targetSlug.endsWith('.md')) targetSlug = targetSlug.slice(0, -3);
    else if (targetSlug.endsWith('.html')) targetSlug = targetSlug.slice(0, -5);
    if (!targetSlug) targetSlug = 'index';

    let anchor = decodedFrag.trim() || null;
    const aliasKey = `${targetSlug}#${anchor || ''}`;
    if (Object.hasOwn(DOC_ALIASES, aliasKey)) {
      [targetSlug, anchor] = DOC_ALIASES[aliasKey];
    }

    if (!docMap.has(targetSlug)) {
      return { kind: 'unavailable', reason: `Document not found: ${targetSlug}` };
    }

    const hs = headingSets.get(targetSlug);
    const missingAnchor = anchor && !hs.has(anchor) ? anchor : null;
    return {
      kind: 'doc',
      slug: targetSlug,
      anchor: missingAnchor ? null : anchor,
      missingAnchor
    };
  }

  function validateBundle(data) {
    if (!data || data.version !== 1 || !Array.isArray(data.categories) || !Array.isArray(data.docs)) {
      throw new Error(t("docs.unrecognized-bundle", "Unrecognized documentation bundle format."));
    }
    if (!data.generated || typeof data.generated.source_sha256 !== 'string') {
      throw new Error(t("docs.bundle-missing-digest", "Documentation bundle missing source digest."));
    }
  }

  async function fetchJson(file, forceReload) {
    const url = new URL(`./${file}`, document.baseURI);
    const resp = await fetch(url, {
      credentials: 'same-origin',
      cache: forceReload ? 'reload' : 'no-cache',
      redirect: 'error'
    });
    if (!resp.ok) throw new Error(t("docs.bundle-http-error", "Failed to load {file} (HTTP {code})", { file, code: resp.status }));
    return resp.json();
  }

  function indexPrimary(data) {
    primaryData = data;
    docMap.clear();
    headingSets.clear();
    for (const doc of data.docs) {
      docMap.set(doc.slug, doc);
      headingSets.set(doc.slug, new Set((doc.headings || []).map(h => h.id)));
    }
  }

  function loadPrimary(forceReload = false) {
    if (!forceReload && primaryPromise) return primaryPromise;
    primaryPromise = fetchJson('docs-bundle.json', forceReload)
      .then(data => {
        validateBundle(data);
        indexPrimary(data);
        return data;
      })
      .catch(err => {
        primaryPromise = null;
        throw err;
      });
    return primaryPromise;
  }

  async function loadReference(forceReload = false) {
    if (!primaryData) await loadPrimary(forceReload);
    if (!forceReload && referencePromise) return referencePromise;
    referencePromise = fetchJson('docs-reference.json', forceReload)
      .then(async ref => {
        if (!ref || ref.version !== 1 || !ref.markdown || typeof ref.markdown !== 'object') {
          throw new Error(t("docs.invalid-reference-bundle", "Invalid reference documentation bundle."));
        }
        if (ref.source_sha256 !== primaryData.generated.source_sha256) {
          if (!forceReload) {
            referencePromise = null;
            primaryPromise = null;
            await loadPrimary(true);
            return loadReference(true);
          }
          throw new Error(t("docs.bundle-version-mismatch", "Documentation bundle versions do not match."));
        }
        referenceData = ref;
        for (const [slug, md] of Object.entries(ref.markdown)) {
          const rec = docMap.get(slug);
          if (rec && rec.markdown === null) rec.markdown = md;
        }
        return ref;
      })
      .catch(err => {
        referencePromise = null;
        throw err;
      });
    return referencePromise;
  }

  async function ensureDocBody(doc) {
    if (typeof doc.markdown === 'string') return doc.markdown;
    await loadReference();
    if (typeof doc.markdown === 'string') return doc.markdown;
    throw new Error(t("docs.article-content-missing", "Article content is unavailable."));
  }

  function docGithubUrl(slug) {
    if (!/^[a-zA-Z0-9/_-]+$/.test(slug) || slug.includes('..')) return null;
    return safeExternalUrl(`${GITHUB_DOCS_BASE}${slug}.md`);
  }

  function makeSafeExternalLink(url, label) {
    const safe = safeExternalUrl(url);
    if (!safe) return el('span', null, label);
    const a = el('a', null, label);
    a.href = safe;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    a.referrerPolicy = 'no-referrer';
    return a;
  }

  function copyWithFallback(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).then(() => true).catch(() => fallbackCopy(text));
    }
    return Promise.resolve(fallbackCopy(text));
  }

  function fallbackCopy(text) {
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

  // ── Pure DOM-node XSS-safe Markdown Renderer ───────────────────────

  function parseTableCells(line) {
    let s = line.trim();
    if (s.startsWith('|')) s = s.slice(1);
    if (s.endsWith('|') && !s.endsWith('\\|')) s = s.slice(0, -1);
    const cells = [];
    let cur = '';
    let inCode = false;
    let tickLen = 0;
    for (let i = 0; i < s.length; i++) {
      const ch = s[i];
      if (ch === '\\' && i + 1 < s.length && !inCode) {
        if (s[i + 1] === '|') {
          cur += '|';
          i++;
          continue;
        }
        cur += ch;
        continue;
      }
      if (ch === '`') {
        let j = i;
        while (j < s.length && s[j] === '`') j++;
        const len = j - i;
        if (!inCode) { inCode = true; tickLen = len; }
        else if (len === tickLen) { inCode = false; tickLen = 0; }
        cur += s.slice(i, j);
        i = j - 1;
        continue;
      }
      if (ch === '|' && !inCode) {
        cells.push(cur.trim());
        cur = '';
        continue;
      }
      cur += ch;
    }
    cells.push(cur.trim());
    return cells;
  }

  function isTableDelimiter(line) {
    const t = line.trim();
    if (!t.includes('|') && !t.includes('-')) return false;
    const cells = parseTableCells(t);
    return cells.length > 0 && cells.every(c => /^:?-{3,}:?$/.test(c));
  }

  function appendInline(parent, text, ctx, depth) {
    if (depth > MAX_DEPTH) {
      parent.appendChild(document.createTextNode(displayText(text)));
      return;
    }
    let i = 0;
    const n = text.length;
    let buf = '';

    function flush() {
      if (buf) {
        parent.appendChild(document.createTextNode(displayText(buf)));
        buf = '';
      }
    }

    while (i < n) {
      // Backslash escapes
      if (text[i] === '\\' && i + 1 < n && /[\\`*_{}[\]()#+\-.!|>~]/.test(text[i + 1])) {
        buf += text[i + 1];
        i += 2;
        continue;
      }

      // Raw HTML comment <!-- ... -->
      if (text.startsWith('<!--', i)) {
        const end = text.indexOf('-->', i + 4);
        if (end !== -1) {
          i = end + 3;
          continue;
        }
      }

      // Standalone <br> / <br/> / <br />
      const brMatch = text.slice(i).match(/^<br\s*\/?>/i);
      if (brMatch) {
        flush();
        parent.appendChild(document.createElement('br'));
        i += brMatch[0].length;
        continue;
      }

      // Raw <img ...> converted strictly to alt caption text (never instantiated)
      if (/^<img\b/i.test(text.slice(i))) {
        const gt = text.indexOf('>', i);
        if (gt !== -1) {
          const tag = text.slice(i, gt + 1);
          const altM = tag.match(/\balt\s*=\s*(?:"([^"]*)"|'([^']*)')/i);
          const altText = altM ? (altM[1] || altM[2] || '').trim() : '';
          flush();
          parent.appendChild(el('span', 'doc-image-caption', altText ? `Screenshot — ${altText}` : 'Image available in the online documentation.'));
          i = gt + 1;
          continue;
        }
      }

      // Inline code span
      if (text[i] === '`') {
        let j = i;
        while (j < n && text[j] === '`') j++;
        const len = j - i;
        const closeRe = new RegExp('(?<!`)' + '`'.repeat(len) + '(?!`)');
        const rest = text.slice(j);
        const cm = closeRe.exec(rest);
        if (cm) {
          flush();
          let codeText = rest.slice(0, cm.index);
          if (codeText.length >= 2 && codeText.startsWith(' ') && codeText.endsWith(' ') && codeText.trim()) {
            codeText = codeText.slice(1, -1);
          }
          const isDriver = /^(firmware_config|camera_support)$/.test(ctx.slug) && /^paxx12$/i.test(codeText);
          parent.appendChild(el('code', null, isDriver ? 'Hardware Accelerated' : codeText));
          i = j + cm.index + len;
          continue;
        }
        buf += text.slice(i, j);
        i = j;
        continue;
      }

      // Markdown image ![alt](url) -> inert caption only
      if (text[i] === '!' && text[i + 1] === '[') {
        const closeBracket = findMatchingBracket(text, i + 1);
        if (closeBracket !== -1 && text[closeBracket + 1] === '(') {
          const closeParen = findMatchingParen(text, closeBracket + 1);
          if (closeParen !== -1) {
            const alt = text.slice(i + 2, closeBracket).trim();
            flush();
            parent.appendChild(el('span', 'doc-image-caption', alt ? `Screenshot — ${alt}` : 'Image available in the online documentation.'));
            i = closeParen + 1;
            continue;
          }
        }
      }

      // Markdown link [label](url)
      if (text[i] === '[') {
        const closeBracket = findMatchingBracket(text, i);
        if (closeBracket !== -1 && text[closeBracket + 1] === '(') {
          const closeParen = findMatchingParen(text, closeBracket + 1);
          if (closeParen !== -1) {
            const rawLabel = text.slice(i + 1, closeBracket);
            const rawDest = text.slice(closeBracket + 2, closeParen).trim().split(/\s+/)[0] || '';
            const badgeM = rawLabel.match(/^!\[([^\]]*)\]\([^)]*\)$/);
            const labelText = badgeM ? (badgeM[1] || 'Link') : rawLabel;
            const resolved = resolveLink(rawDest, ctx.slug);
            flush();
            if (resolved.kind === 'doc') {
              const btn = el('button', 'doc-inline-btn');
              btn.type = 'button';
              appendInline(btn, labelText, ctx, depth + 1);
              btn.addEventListener('click', () => ctx.onDocLink(resolved.slug, resolved.anchor, resolved.missingAnchor));
              parent.appendChild(btn);
            } else if (resolved.kind === 'external') {
              const a = makeSafeExternalLink(resolved.url, '');
              if (a.tagName === 'A') {
                appendInline(a, labelText, ctx, depth + 1);
                parent.appendChild(a);
              } else {
                appendInline(parent, labelText, ctx, depth + 1);
              }
            } else {
              appendInline(parent, labelText, ctx, depth + 1);
            }
            i = closeParen + 1;
            continue;
          }
        }
      }

      // Bold **...**
      if (text.startsWith('**', i)) {
        const close = text.indexOf('**', i + 2);
        if (close > i + 2) {
          flush();
          const strong = document.createElement('strong');
          appendInline(strong, text.slice(i + 2, close), ctx, depth + 1);
          parent.appendChild(strong);
          i = close + 2;
          continue;
        }
      }

      // Strikethrough ~~...~~
      if (text.startsWith('~~', i)) {
        const close = text.indexOf('~~', i + 2);
        if (close > i + 2) {
          flush();
          const del = document.createElement('del');
          appendInline(del, text.slice(i + 2, close), ctx, depth + 1);
          parent.appendChild(del);
          i = close + 2;
          continue;
        }
      }

      // Italic *...* (avoid matching list/spaces)
      if (text[i] === '*' && text[i + 1] && text[i + 1] !== ' ' && text[i + 1] !== '*') {
        const close = text.indexOf('*', i + 1);
        if (close > i + 1 && text[close - 1] !== ' ') {
          flush();
          const em = document.createElement('em');
          appendInline(em, text.slice(i + 1, close), ctx, depth + 1);
          parent.appendChild(em);
          i = close + 1;
          continue;
        }
      }

      // Bare http(s):// URL
      if ((text.startsWith('https://', i) || text.startsWith('http://', i)) && (i === 0 || /[\s(]/.test(text[i - 1]))) {
        const um = text.slice(i).match(/^https?:\/\/[^\s<>)"]+/);
        if (um) {
          let rawUrl = um[0];
          let trail = '';
          while (/[.,;:!?]$/.test(rawUrl)) {
            trail = rawUrl.slice(-1) + trail;
            rawUrl = rawUrl.slice(0, -1);
          }
          const resolved = resolveLink(rawUrl, ctx.slug);
          flush();
          if (resolved.kind === 'doc') {
            const btn = el('button', 'doc-inline-btn', rawUrl);
            btn.type = 'button';
            btn.addEventListener('click', () => ctx.onDocLink(resolved.slug, resolved.anchor, resolved.missingAnchor));
            parent.appendChild(btn);
          } else if (resolved.kind === 'external') {
            parent.appendChild(makeSafeExternalLink(resolved.url, rawUrl));
          } else {
            parent.appendChild(document.createTextNode(displayText(rawUrl)));
          }
          buf += trail;
          i += um[0].length;
          continue;
        }
      }

      buf += text[i];
      i++;
    }
    flush();
  }

  function findMatchingBracket(text, start) {
    let depth = 0;
    for (let i = start; i < text.length; i++) {
      if (text[i] === '\\') { i++; continue; }
      if (text[i] === '[') depth++;
      else if (text[i] === ']') {
        depth--;
        if (depth === 0) return i;
      }
    }
    return -1;
  }

  function findMatchingParen(text, start) {
    let depth = 0;
    for (let i = start; i < text.length; i++) {
      if (text[i] === '\\') { i++; continue; }
      if (text[i] === '(') depth++;
      else if (text[i] === ')') {
        depth--;
        if (depth === 0) return i;
      }
    }
    return -1;
  }

  function buildCodeBlock(lang, codeText) {
    const wrap = el('div', 'doc-code-wrap');
    const bar = el('div', 'doc-code-bar');
    const cleanLang = /^[a-z0-9_+-]+$/i.test(lang || '') ? lang.toLowerCase() : 'text';
    const caption = displayText(codeText) === codeText ? cleanLang : cleanLang + t("docs.copy-restores-original-identifiers", " · Copy restores original identifiers");
    bar.appendChild(el('span', null, caption));
    const copyBtn = el('button', 'btn btn-ghost btn-sm', t("docs.copy", "Copy"));
    copyBtn.type = 'button';
    copyBtn.addEventListener('click', async () => {
      const ok = await copyWithFallback(codeText);
      copyBtn.textContent = ok ? t("docs.copied", "Copied") : t("docs.copy-failed", "Copy failed");
      setTimeout(() => { copyBtn.textContent = t("docs.copy", "Copy"); }, 1400);
    });
    bar.appendChild(copyBtn);
    const pre = document.createElement('pre');
    const preview = codeText.replace(/paxx12(?:-snapmaker-u1)?/gi, '[legacy identifier]');
    pre.appendChild(el('code', null, preview));
    wrap.appendChild(bar);
    wrap.appendChild(pre);
    return wrap;
  }

  function renderBlocks(container, lines, ctx, depth) {
    if (depth > MAX_DEPTH) {
      container.appendChild(el('pre', null, lines.join('\n')));
      return;
    }
    let i = 0;
    while (i < lines.length) {
      const line = lines[i];
      if (!line.trim()) {
        i++;
        continue;
      }

      // Fenced code block (``` or ~~~)
      const fm = line.match(/^[ \t]{0,3}(`{3,}|~{3,})(.*)$/);
      if (fm) {
        const marker = fm[1];
        const ch = marker[0];
        const minLen = marker.length;
        const lang = fm[2].trim().split(/\s+/)[0] || '';
        const bodyLines = [];
        i++;
        while (i < lines.length) {
          const closeM = lines[i].match(/^[ \t]{0,3}(`{3,}|~{3,})[ \t]*$/);
          if (closeM && closeM[1][0] === ch && closeM[1].length >= minLen) {
            i++;
            break;
          }
          bodyLines.push(lines[i]);
          i++;
        }
        container.appendChild(buildCodeBlock(lang, bodyLines.join('\n')));
        continue;
      }

      // ATX Heading H1-H4
      const hm = line.match(/^[ \t]{0,3}(#{1,4})[ \t]+(.+?)[ \t]*$/);
      if (hm) {
        const level = hm[1].length;
        const rawText = hm[2].replace(/[ \t]+#+[ \t]*$/, '').trim();
        const headingMeta = ctx.headings[ctx.headingCursor++];
        const hEl = document.createElement(`h${level}`);
        if (headingMeta) {
          const domId = `${ctx.idPrefix}-${ctx.slug.replace(/[^a-zA-Z0-9_-]/g, '-')}-${headingMeta.id}`;
          hEl.id = domId;
          ctx.headingNodes.set(headingMeta.id, hEl);
        }
        appendInline(hEl, rawText, ctx, depth + 1);
        container.appendChild(hEl);
        i++;
        continue;
      }

      // Horizontal rule
      if (/^[ \t]{0,3}(?:(-[ \t]*){3,}|(\*[ \t]*){3,}|(_[ \t]*){3,})$/.test(line)) {
        container.appendChild(document.createElement('hr'));
        i++;
        continue;
      }

      // Blockquote / GitHub Alert / bold warning quote
      if (/^[ \t]{0,3}>/.test(line)) {
        const quoteLines = [];
        while (i < lines.length && /^[ \t]{0,3}>/.test(lines[i])) {
          quoteLines.push(lines[i].replace(/^[ \t]{0,3}> ?/, ''));
          i++;
        }
        const first = (quoteLines[0] || '').trim();
        const alertM = first.match(/^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]$/i);
        if (alertM) {
          const kind = alertM[1].toLowerCase();
          const box = el('div', `doc-alert ${kind}`);
          box.appendChild(el('div', 'doc-alert-title', kind.charAt(0).toUpperCase() + kind.slice(1)));
          renderBlocks(box, quoteLines.slice(1), ctx, depth + 1);
          container.appendChild(box);
        } else {
          const prefixM = first.match(/^\*\*(Note|Warning|Important|Safety)(?:\s+[^*]*)?:?\*\*:?\s*/i);
          if (prefixM) {
            const pKind = prefixM[1].toLowerCase();
            const tone = (pKind === 'warning' || pKind === 'safety') ? 'warning' : 'note';
            const box = el('div', `doc-alert ${tone}`);
            box.appendChild(el('div', 'doc-alert-title', prefixM[1]));
            const restFirst = first.slice(prefixM[0].length);
            const rest = restFirst ? [restFirst, ...quoteLines.slice(1)] : quoteLines.slice(1);
            renderBlocks(box, rest, ctx, depth + 1);
            container.appendChild(box);
          } else {
            const bq = document.createElement('blockquote');
            renderBlocks(bq, quoteLines, ctx, depth + 1);
            container.appendChild(bq);
          }
        }
        continue;
      }

      // Table (header + delimiter row)
      if (line.includes('|') && i + 1 < lines.length && isTableDelimiter(lines[i + 1])) {
        const headerCells = parseTableCells(line);
        const bodyRows = [];
        i += 2;
        while (i < lines.length && lines[i].trim() && lines[i].includes('|')) {
          bodyRows.push(parseTableCells(lines[i]));
          i++;
        }
        const wrap = el('div', 'doc-table-wrap');
        wrap.tabIndex = 0;
        const table = document.createElement('table');
        const thead = document.createElement('thead');
        const hr = document.createElement('tr');
        for (const c of headerCells) {
          const th = document.createElement('th');
          th.scope = 'col';
          appendInline(th, c, ctx, depth + 1);
          hr.appendChild(th);
        }
        thead.appendChild(hr);
        table.appendChild(thead);
        const tbody = document.createElement('tbody');
        for (const row of bodyRows) {
          const tr = document.createElement('tr');
          for (let ci = 0; ci < headerCells.length; ci++) {
            const td = document.createElement('td');
            appendInline(td, row[ci] || '', ctx, depth + 1);
            tr.appendChild(td);
          }
          tbody.appendChild(tr);
        }
        table.appendChild(tbody);
        wrap.appendChild(table);
        container.appendChild(wrap);
        continue;
      }

      // Ordered or unordered list (supports nested items and indented fences)
      const ulM = line.match(/^([ \t]*)([-*+])[ \t]+(.*)$/);
      const olM = line.match(/^([ \t]*)(\d+)[.)][ \t]+(.*)$/);
      if (ulM || olM) {
        const ordered = Boolean(olM);
        const baseIndent = (ulM || olM)[1].length;
        const listEl = document.createElement(ordered ? 'ol' : 'ul');
        if (ordered && Number(olM[2]) !== 1) listEl.start = Number(olM[2]);

        while (i < lines.length) {
          const cur = lines[i];
          const itemM = ordered
            ? cur.match(/^([ \t]*)(\d+)[.)][ \t]+(.*)$/)
            : cur.match(/^([ \t]*)([-*+])[ \t]+(.*)$/);
          if (!itemM || itemM[1].length !== baseIndent) break;

          const itemLines = [itemM[3]];
          i++;
          while (i < lines.length) {
            const next = lines[i];
            if (!next.trim()) {
              if (i + 1 < lines.length && /^[ \t]+/.test(lines[i + 1])) {
                itemLines.push('');
                i++;
                continue;
              }
              break;
            }
            const nextSame = ordered
              ? next.match(/^([ \t]*)(\d+)[.)][ \t]+/)
              : next.match(/^([ \t]*)([-*+])[ \t]+/);
            if (nextSame && nextSame[1].length === baseIndent) break;
            const nextIndent = next.match(/^([ \t]*)/)[1].length;
            if (nextIndent > baseIndent) {
              itemLines.push(next.slice(Math.min(nextIndent, baseIndent + 2)));
              i++;
            } else {
              break;
            }
          }
          const li = document.createElement('li');
          if (itemLines.length === 1 && !/^[ \t]*([-*+]|\d+[.)]|```|~~~|>)/.test(itemLines[0])) {
            appendInline(li, itemLines[0], ctx, depth + 1);
          } else {
            renderBlocks(li, itemLines, ctx, depth + 1);
          }
          listEl.appendChild(li);
        }
        container.appendChild(listEl);
        continue;
      }

      // Paragraph
      const paraLines = [];
      while (i < lines.length && lines[i].trim()) {
        if (
          paraLines.length &&
          (/^[ \t]{0,3}(`{3,}|~{3,}|#{1,4}[ \t]|>|[-*+][ \t]|\d+[.)][ \t])/.test(lines[i]) ||
            (lines[i].includes('|') && i + 1 < lines.length && isTableDelimiter(lines[i + 1])))
        ) {
          break;
        }
        paraLines.push(lines[i]);
        i++;
      }
      const p = document.createElement('p');
      appendInline(p, paraLines.join(' '), ctx, depth + 1);
      container.appendChild(p);
    }
  }

  function renderMarkdownInto(target, markdown, doc, idPrefix, onDocLink) {
    target.replaceChildren();
    if (!markdown || !markdown.trim()) {
      target.appendChild(el('p', 'field-hint', t("docs.no-documentation-is-available-for-this-article", "No documentation is available for this article.")));
      return new Map();
    }
    const ctx = {
      slug: doc.slug,
      idPrefix,
      headings: doc.headings || [],
      headingCursor: 0,
      headingNodes: new Map(),
      onDocLink
    };
    renderBlocks(target, markdown.replace(/\r\n/g, '\n').split('\n'), ctx, 0);
    return ctx.headingNodes;
  }

  function flashHeading(node) {
    if (!node) return;
    node.classList.add('prose-heading-flash');
    setTimeout(() => node.classList.remove('prose-heading-flash'), 1500);
  }

  // ── Full Help & Docs View ──────────────────────────────────────────

  function renderLandingCards(parent, openFn) {
    const grid = el('div', 'docs-landing-grid');
    for (const card of quickHelpCards()) {
      const box = el('article', 'docs-landing-card');
      box.appendChild(el('h3', null, card.title));
      box.appendChild(el('p', null, card.desc));
      const links = el('div', 'docs-landing-links');
      const primaryBtn = el('button', 'docs-link-btn', t("docs.open-guide", "Open guide"));
      primaryBtn.type = 'button';
      primaryBtn.addEventListener('click', () => openFn(card.primary[0], card.primary[1]));
      links.appendChild(primaryBtn);
      for (const [label, slug, anchor] of card.secondary) {
        const b = el('button', 'docs-link-btn', label);
        b.type = 'button';
        b.addEventListener('click', () => openFn(slug, anchor));
        links.appendChild(b);
      }
      box.appendChild(links);
      grid.appendChild(box);
    }
    parent.appendChild(grid);
  }

  function renderSidebarIndex(navContainer, onSelect) {
    navContainer.replaceChildren();
    const wrap = el('div', 'docs-filter-wrap');
    const input = el('input', 'docs-filter-input');
    input.type = 'search';
    input.placeholder = t("docs.filter-articles", "Filter articles…");
    input.value = filterText;
    input.setAttribute('aria-label', t("docs.filter-documentation-articles", "Filter documentation articles"));
    wrap.appendChild(input);
    navContainer.appendChild(wrap);

    const listHost = el('div');
    navContainer.appendChild(listHost);

    function drawList() {
      listHost.replaceChildren();
      const q = filterText.trim().toLowerCase();
      for (const cat of primaryData.categories) {
        const items = primaryData.docs.filter(d => {
          if (d.category !== cat.id) return false;
          if (!q) return true;
          if (d.title.toLowerCase().includes(q) || d.slug.toLowerCase().includes(q)) return true;
          return (d.headings || []).some(h => h.text.toLowerCase().includes(q));
        });
        if (!items.length) continue;
        listHost.appendChild(el('div', 'docs-cat-title', t(`docs.category.${cat.id}`, cat.title)));
        const ul = el('ul', 'docs-nav-list');
        for (const d of items) {
          const li = document.createElement('li');
          const b = el('button', 'docs-nav-btn', d.title);
          b.type = 'button';
          if (d.slug === currentViewDoc) b.setAttribute('aria-current', 'page');
          b.addEventListener('click', () => onSelect(d.slug, null));
          li.appendChild(b);
          ul.appendChild(li);
        }
        listHost.appendChild(ul);
      }
      if (!listHost.childNodes.length) {
        const empty = el('p', 'field-hint', t("docs.no-matching-articles", "No matching articles."));
        listHost.appendChild(empty);
      }
    }

    input.addEventListener('input', () => {
      filterText = input.value;
      drawList();
    });
    drawList();
  }

  async function renderDocsView(slug = null, anchor = null, missingAnchor = null) {
    const root = document.getElementById('docs-view-root');
    if (!root) return;
    const myGen = ++navGeneration;

    try {
      await loadPrimary();
    } catch (err) {
      root.replaceChildren();
      const box = el('div', 'error-state');
      box.appendChild(el('p', null, t("docs.offline-docs-error", "Could not load offline documentation: {error}", { error: err.message })));
      const retry = el('button', 'btn btn-secondary btn-sm', t("docs.retry", "Retry"));
      retry.type = 'button';
      retry.addEventListener('click', () => renderDocsView(slug, anchor));
      box.appendChild(retry);
      root.appendChild(box);
      return;
    }
    if (myGen !== navGeneration) return;

    currentViewDoc = slug && docMap.has(slug) ? slug : null;
    currentViewAnchor = anchor;

    if (viewObserver) {
      viewObserver.disconnect();
      viewObserver = null;
    }

    root.replaceChildren();
    const layout = el('div', 'docs-layout');

    // Left sidebar
    const sidebar = el('nav', 'docs-sidebar');
    sidebar.setAttribute('aria-label', t("docs.documentation-articles", "Documentation articles"));
    renderSidebarIndex(sidebar, (s, a) => {
      if (onNavigateToFullDocs) onNavigateToFullDocs(s, a, true);
      else renderDocsView(s, a);
    });
    layout.appendChild(sidebar);

    // Center article card
    const article = el('article', 'docs-article-card');

    // Mobile/tablet collapsible controls
    const mobileCtrls = el('div', 'docs-mobile-controls');
    const browseDetails = el('details', 'docs-collapse docs-mobile-browse');
    browseDetails.appendChild(el('summary', null, t("docs.browse-articles", "Browse articles")));
    const mobileNav = el('div');
    renderSidebarIndex(mobileNav, (s, a) => {
      browseDetails.open = false;
      if (onNavigateToFullDocs) onNavigateToFullDocs(s, a, true);
      else renderDocsView(s, a);
    });
    browseDetails.appendChild(mobileNav);
    mobileCtrls.appendChild(browseDetails);
    article.appendChild(mobileCtrls);

    if (!currentViewDoc) {
      const h = el('h2', null, t("docs.quick-help", "Quick help"));
      article.appendChild(h);
      article.appendChild(el('p', 'page-subtitle', t("docs.choose-a-topic-or-browse-the-article-list", "Choose a topic or browse the article list.")));
      renderLandingCards(article, (s, a) => {
        if (onNavigateToFullDocs) onNavigateToFullDocs(s, a, true);
        else renderDocsView(s, a);
      });
      layout.appendChild(article);
      layout.appendChild(el('aside', 'docs-toc'));
      root.appendChild(layout);
      return;
    }

    const doc = docMap.get(currentViewDoc);
    const metaBar = el('div', 'docs-article-meta');
    const catObj = primaryData.categories.find(c => c.id === doc.category);
    metaBar.appendChild(el('span', null, `${catObj ? catObj.title : doc.category} · ${doc.source_path}`));
    const ghUrl = docGithubUrl(doc.slug);
    if (ghUrl) {
      metaBar.appendChild(makeSafeExternalLink(ghUrl, t("docs.open-on-github", "Open on GitHub ↗")));
    }
    article.appendChild(metaBar);

    if (missingAnchor) {
      article.appendChild(el('div', 'doc-section-warn', t("docs.this-section-is-unavailable-in-this-firmware-showing-the-start-of-the-article", "This section is unavailable in this firmware. Showing the start of the article.")));
    }

    const prose = el('div', 'prose');
    prose.dir = 'ltr';
    article.appendChild(prose);

    let md;
    try {
      md = await ensureDocBody(doc);
    } catch (err) {
      if (myGen !== navGeneration) return;
      prose.appendChild(el('div', 'error-state', t("docs.article-content-error", "Article content unavailable: {error}", { error: err.message })));
      layout.appendChild(article);
      root.appendChild(layout);
      return;
    }
    if (myGen !== navGeneration) return;

    const headingNodes = renderMarkdownInto(prose, md, doc, 'docs', (s, a, missing) => {
      if (onNavigateToFullDocs) onNavigateToFullDocs(s, a, true, missing);
      else renderDocsView(s, a, missing);
    });

    // Prev / Next footer
    const ordered = primaryData.docs;
    const idx = ordered.findIndex(d => d.slug === doc.slug);
    const footer = el('footer', 'docs-article-footer');
    if (idx > 0) {
      const prev = ordered[idx - 1];
      const pb = el('button', 'btn btn-ghost btn-sm', `← ${prev.title}`);
      pb.type = 'button';
      pb.addEventListener('click', () => {
        if (onNavigateToFullDocs) onNavigateToFullDocs(prev.slug, null, true);
        else renderDocsView(prev.slug, null);
      });
      footer.appendChild(pb);
    } else {
      footer.appendChild(el('span'));
    }
    if (idx >= 0 && idx < ordered.length - 1) {
      const next = ordered[idx + 1];
      const nb = el('button', 'btn btn-ghost btn-sm', `${next.title} →`);
      nb.type = 'button';
      nb.addEventListener('click', () => {
        if (onNavigateToFullDocs) onNavigateToFullDocs(next.slug, null, true);
        else renderDocsView(next.slug, null);
      });
      footer.appendChild(nb);
    }
    article.appendChild(footer);
    layout.appendChild(article);

    // Right TOC
    const toc = el('nav', 'docs-toc');
    toc.setAttribute('aria-label', t("docs.on-this-page", "On this page"));
    const tocItems = (doc.headings || []).filter(h => h.level >= 2 && h.level <= 4);
    if (tocItems.length) {
      toc.appendChild(el('div', 'docs-toc-title', t("docs.on-this-page", "On this page")));
      const ul = el('ul', 'docs-toc-list');
      const tocBtns = new Map();
      for (const h of tocItems) {
        const li = document.createElement('li');
        const b = el('button', `docs-toc-btn level-${h.level}`, h.text);
        b.type = 'button';
        b.addEventListener('click', () => {
          const node = headingNodes.get(h.id);
          if (node) {
            node.scrollIntoView({ behavior: 'smooth', block: 'start' });
            flashHeading(node);
            if (onNavigateToFullDocs) onNavigateToFullDocs(doc.slug, h.id, false);
          }
        });
        tocBtns.set(h.id, b);
        li.appendChild(b);
        ul.appendChild(li);
      }
      toc.appendChild(ul);

      if ('IntersectionObserver' in window) {
        viewObserver = new IntersectionObserver(entries => {
          const vis = entries.find(e => e.isIntersecting);
          if (!vis) return;
          for (const [id, node] of headingNodes.entries()) {
            const btn = tocBtns.get(id);
            if (btn) btn.classList.toggle('active', node === vis.target);
          }
        }, { rootMargin: '-80px 0px -65% 0px' });
        for (const node of headingNodes.values()) viewObserver.observe(node);
      }
    }
    layout.appendChild(toc);

    root.appendChild(layout);

    if (anchor && headingNodes.has(anchor)) {
      const targetNode = headingNodes.get(anchor);
      requestAnimationFrame(() => {
        targetNode.scrollIntoView({ behavior: 'auto', block: 'start' });
        flashHeading(targetNode);
      });
    } else {
      window.scrollTo({ top: 0, behavior: 'auto' });
    }
  }

  // ── Contextual Slide-Over Help Drawer ──────────────────────────────

  function isUnderlyingModalOpen() {
    const c = document.getElementById('confirm-modal');
    const a = document.getElementById('action-modal');
    return Boolean((c && c.open) || (a && a.open));
  }

  function showDialogSafe(dialog) {
    if (typeof dialog.showModal === 'function') {
      if (!dialog.open) dialog.showModal();
    } else {
      dialog.setAttribute('open', '');
    }
    document.body.classList.add('modal-open');
  }

  function closeDialogSafe(dialog) {
    if (typeof dialog.close === 'function' && dialog.open) dialog.close();
    else dialog.removeAttribute('open');
    if (!document.querySelector('dialog[open]')) {
      document.body.classList.remove('modal-open');
    }
  }

  function closeDrawer() {
    const dialog = document.getElementById('help-drawer');
    if (!dialog || !dialog.open) return;
    closeDialogSafe(dialog);
    const restore = drawerTrigger && drawerTrigger.isConnected ? drawerTrigger : drawerPrevFocus;
    drawerTrigger = null;
    drawerPrevFocus = null;
    if (restore && restore.isConnected && typeof restore.focus === 'function') {
      restore.focus();
    }
  }

  async function renderDrawerContent(slug, anchor, missingAnchor = null, pushHistory = true) {
    const root = document.getElementById('help-drawer-root');
    if (!root) return;
    if (pushHistory) drawerHistory.push({ slug, anchor, missingAnchor });

    root.replaceChildren();
    const head = el('header', 'help-drawer-head');
    const left = el('div', 'help-drawer-head-left');
    if (drawerHistory.length > 1) {
      const back = el('button', 'btn btn-ghost btn-sm', t("docs.back", "‹ Back"));
      back.type = 'button';
      back.addEventListener('click', () => {
        drawerHistory.pop();
        const prev = drawerHistory[drawerHistory.length - 1];
        if (prev) renderDrawerContent(prev.slug, prev.anchor, prev.missingAnchor, false);
      });
      left.appendChild(back);
    }
    const titleEl = el('h2', null, t("ui.help-docs", "Help & Docs"));
    titleEl.id = 'help-drawer-title';
    left.appendChild(titleEl);
    head.appendChild(left);

    const closeBtn = el('button', 'btn btn-ghost btn-square btn-sm', '×');
    closeBtn.type = 'button';
    closeBtn.setAttribute('aria-label', t("docs.close-help-drawer", "Close help drawer"));
    closeBtn.addEventListener('click', closeDrawer);
    head.appendChild(closeBtn);
    root.appendChild(head);

    const body = el('div', 'help-drawer-body');
    root.appendChild(body);

    const foot = el('footer', 'help-drawer-foot');
    root.appendChild(foot);

    try {
      await loadPrimary();
    } catch (err) {
      body.appendChild(el('div', 'error-state', t("docs.offline-docs-error", "Could not load offline documentation: {error}", { error: err.message })));
      return;
    }

    if (!slug) {
      titleEl.textContent = t("docs.quick-help", "Quick help");
      renderLandingCards(body, (s, a) => renderDrawerContent(s, a, null, true));
      const fullBtn = el('button', 'btn btn-secondary btn-sm', t("docs.open-full-docs-view", "Open full Docs view"));
      fullBtn.type = 'button';
      fullBtn.addEventListener('click', () => {
        if (isUnderlyingModalOpen()) {
          window.open('#tab=docs', '_blank', 'noopener');
        } else {
          closeDrawer();
          if (onNavigateToFullDocs) onNavigateToFullDocs(null, null, true);
        }
      });
      foot.appendChild(fullBtn);
      return;
    }

    if (!docMap.has(slug)) {
      body.appendChild(el('div', 'error-state', t("docs.document-not-bundled", "Document \"{slug}\" is not bundled in this firmware.", { slug })));
      return;
    }

    const doc = docMap.get(slug);
    titleEl.textContent = displayText(doc.title);

    if (missingAnchor) {
      body.appendChild(el('div', 'doc-section-warn', t("docs.this-section-is-unavailable-in-this-firmware-showing-the-start-of-the-article", "This section is unavailable in this firmware. Showing the start of the article.")));
    }

    const prose = el('div', 'prose');
    prose.dir = 'ltr';
    body.appendChild(prose);

    let md;
    try {
      md = await ensureDocBody(doc);
    } catch (err) {
      prose.appendChild(el('div', 'error-state', `Article unavailable: ${err.message}`));
      return;
    }

    const headingNodes = renderMarkdownInto(prose, md, doc, 'drawer', (s, a, missing) => {
      renderDrawerContent(s, a, missing, true);
    });

    const fullBtn = el('button', 'btn btn-secondary btn-sm', t("docs.open-full-docs-view", "Open full Docs view"));
    fullBtn.type = 'button';
    fullBtn.addEventListener('click', () => {
      const hash = `#tab=docs&doc=${encodeURIComponent(slug)}${anchor ? `&section=${encodeURIComponent(anchor)}` : ''}`;
      if (isUnderlyingModalOpen()) {
        window.open(hash, '_blank', 'noopener');
      } else {
        closeDrawer();
        if (onNavigateToFullDocs) onNavigateToFullDocs(slug, anchor, true);
      }
    });
    foot.appendChild(fullBtn);

    const ghUrl = docGithubUrl(slug);
    if (ghUrl) {
      foot.appendChild(makeSafeExternalLink(ghUrl, t("docs.github", "GitHub ↗")));
    }

    if (anchor && headingNodes.has(anchor)) {
      const targetNode = headingNodes.get(anchor);
      requestAnimationFrame(() => {
        body.scrollTop = Math.max(0, targetNode.offsetTop - body.offsetTop - 16);
        flashHeading(targetNode);
      });
    } else {
      body.scrollTop = 0;
    }
  }

  function openDrawer(slug, anchor, triggerEl, missingAnchor = null) {
    const dialog = document.getElementById('help-drawer');
    if (!dialog) return;
    drawerTrigger = triggerEl || document.activeElement;
    drawerPrevFocus = document.activeElement;
    drawerHistory = [];
    showDialogSafe(dialog);
    renderDrawerContent(slug || null, anchor || null, missingAnchor, true);
  }

  async function openHelpUrl(rawUrl, triggerEl) {
    if (!rawUrl) {
      openDrawer(null, null, triggerEl);
      return;
    }
    try {
      await loadPrimary();
    } catch {
      openDrawer(null, null, triggerEl);
      return;
    }
    const resolved = resolveLink(rawUrl, 'index');
    if (resolved.kind === 'doc') {
      openDrawer(resolved.slug, resolved.anchor, triggerEl, resolved.missingAnchor);
    } else {
      openDrawer(null, null, triggerEl);
    }
  }

  async function searchDocs(query, limit = 5) {
    const q = String(query || '').trim().toLowerCase();
    if (!q) return [];
    await loadPrimary();
    // Try loading reference bodies for full-corpus body search, ignore errors gracefully.
    await loadReference().catch(() => {});

    const scored = [];
    for (const doc of primaryData.docs) {
      let score = 0;
      let matchedHeading = null;
      let snippet = doc.summary || '';
      const tLow = doc.title.toLowerCase();
      if (tLow === q || doc.slug.toLowerCase() === q) score = Math.max(score, 100);
      else if (tLow.startsWith(q)) score = Math.max(score, 80);
      else if (tLow.includes(q) || doc.slug.toLowerCase().includes(q)) score = Math.max(score, 60);

      for (const h of doc.headings || []) {
        const hl = h.text.toLowerCase();
        if (hl === q) {
          if (50 > score) { score = 50; matchedHeading = h; }
        } else if (hl.includes(q)) {
          if (40 > score) { score = 40; matchedHeading = h; }
          else if (!matchedHeading) matchedHeading = h;
        }
      }

      if (typeof doc.markdown === 'string') {
        const lowBody = doc.markdown.toLowerCase();
        const pos = lowBody.indexOf(q);
        if (pos !== -1) {
          if (score < 15) score = 15;
          const start = Math.max(0, pos - 40);
          const end = Math.min(doc.markdown.length, pos + q.length + 80);
          snippet = doc.markdown.slice(start, end).replace(/\s+/g, ' ').trim();
          if (start > 0) snippet = '…' + snippet;
          if (end < doc.markdown.length) snippet += '…';
        }
      }

      if (score > 0) {
        scored.push({
          kind: 'doc',
          id: doc.slug,
          title: doc.title,
          group: matchedHeading ? matchedHeading.text : (primaryData.categories.find(c => c.id === doc.category)?.title || doc.category),
          section: matchedHeading ? matchedHeading.id : null,
          snippet,
          score
        });
      }
    }

    scored.sort((a, b) => b.score - a.score);
    return scored.slice(0, limit);
  }

  document.addEventListener('u1-localechange', () => {
    const active = drawerHistory.at(-1);
    if (active && document.getElementById('help-drawer')?.open) {
      renderDrawerContent(active.slug, active.anchor, active.missingAnchor, false);
    }
  });

  function initDrawerListeners() {
    const dialog = document.getElementById('help-drawer');
    if (!dialog) return;
    dialog.addEventListener('cancel', e => {
      e.preventDefault();
      closeDrawer();
    });
    dialog.addEventListener('click', e => {
      if (e.target === dialog) closeDrawer();
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initDrawerListeners);
  } else {
    initDrawerListeners();
  }

  window.U1Docs = {
    displayText,
    loadPrimary,
    loadReference,
    resolveLink,
    renderDocsView,
    openDrawer,
    openHelpUrl,
    closeDrawer,
    searchDocs,
    renderMarkdownInto,
    setFullDocsNavigator(fn) { onNavigateToFullDocs = fn; }
  };
})();
