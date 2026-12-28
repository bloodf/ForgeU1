// SPDX-License-Identifier: GPL-3.0-or-later

(function () {
  'use strict';

  const endpoint = 'api/gui-language';
  const codePattern = '[a-z]{2,3}(?:-[A-Z][a-z]{3})?(?:-(?:[A-Z]{2}|[0-9]{3}))?';
  const uiFilename = new RegExp('^(' + codePattern + ')\\.json$');
  let card;
  let request;
  let confirmAction;
  let refreshSettings;
  let snapshot;
  let busy = false;
  let feedback = null;
  let heading, description, uiLabel, errorsLabel, uiFile, errorsFile, upload, active, list, status;

  function element(tag, className, parent) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    parent.append(node);
    return node;
  }

  function button(text, kind, parent, onClick) {
    const node = element('button', 'btn btn-sm ' + kind, parent);
    node.type = 'button';
    node.textContent = text;
    node.disabled = busy;
    node.addEventListener('click', onClick);
    return node;
  }

  function fileField(parent, id) {
    const field = element('p', 'row-description', parent);
    const label = element('label', 'field-label', field);
    const input = element('input', 'input', field);
    input.id = id;
    input.type = 'file';
    input.accept = '.json';
    label.htmlFor = id;
    return [label, input];
  }

  function errorText(error) {
    switch (error) {
      case 'invalidCode':
        return window.U1I18n.t("guiLanguage.error.invalidCode", "Use a language tag such as cs-CZ or sr-Latn-RS for the touchscreen file.");
      case 'reservedCode':
        return window.U1I18n.t("guiLanguage.error.reservedCode", "This language is built in.");
      case 'mismatchedFiles':
        return window.U1I18n.t("guiLanguage.error.mismatchedFiles", "Both filenames must have the same language tag.");
      case 'fileTooLarge':
        return window.U1I18n.t("guiLanguage.error.fileTooLarge", "Keep each file under 256 KiB.");
      case 'invalidJson':
        return window.U1I18n.t("guiLanguage.error.invalidJson", "Each file must contain a valid JSON object with unique keys.");
      case 'invalidName':
        return window.U1I18n.t("guiLanguage.error.invalidName", "Add a printable language_name of up to 80 characters to the touchscreen file.");
      case 'invalidValue':
        return window.U1I18n.t("guiLanguage.error.invalidValue", "Check that keys, value types, and the number of # and % placeholders match the stock English files.");
      case 'insufficientCoverage':
        return window.U1I18n.t("guiLanguage.error.insufficientCoverage", "Translate at least half of the texts in each file.");
      case 'activeUpload':
        return window.U1I18n.t("guiLanguage.error.activeUpload", "Switch to stock or another language before replacing the active files.");
      case 'storageFull':
        return window.U1I18n.t("guiLanguage.error.storageFull", "Delete an uploaded language to make room for another.");
      case 'unsafeStorage':
        return window.U1I18n.t("guiLanguage.error.unsafeStorage", "The printer could not safely access the uploaded language files.");
      case 'notFound':
        return window.U1I18n.t("guiLanguage.error.notFound", "This uploaded language is no longer available.");
      case 'restartFailed':
        return window.U1I18n.t("guiLanguage.error.restartFailed", "The touchscreen did not restart. The previous language was restored.");
      default:
        return window.U1I18n.t("guiLanguage.error.request", "Touchscreen language request failed. {error}", {error});
    }
  }

  function drawFeedback() {
    status.className = feedback?.error ? 'field-hint error-state' : 'field-hint';
    status.textContent = '';
    if (busy) {
      status.textContent = window.U1I18n.t("guiLanguage.working", "Applying changes…");
    } else if (feedback?.error) {
      status.textContent = errorText(feedback.error);
    } else if (feedback?.action === 'upload') {
      status.textContent = window.U1I18n.t("guiLanguage.uploaded", "Language files saved. Enable the language to show it on the touchscreen.");
    } else if (feedback?.action === 'select') {
      status.textContent = window.U1I18n.t("guiLanguage.changed", "Touchscreen language changed. Select English on the touchscreen.");
    } else if (feedback?.action === 'delete') {
      status.textContent = window.U1I18n.t("guiLanguage.deleted", "Uploaded language removed.");
    }
  }

  function render() {
    if (!card || !snapshot?.available) return;
    card.hidden = false;
    card.setAttribute('aria-busy', String(busy));
    heading.textContent = window.U1I18n.t("guiLanguage.title", "Touchscreen language files");
    description.textContent = window.U1I18n.t("guiLanguage.description", "Upload a touchscreen translation and its error messages. Select English on the touchscreen to see it.");
    uiLabel.textContent = window.U1I18n.t("guiLanguage.uiFile", "Touchscreen text ({filename})", {filename: 'cs-CZ.json'});
    errorsLabel.textContent = window.U1I18n.t("guiLanguage.errorsFile", "Error messages ({filename})", {filename: 'exception_cs-CZ.json'});
    upload.textContent = window.U1I18n.t("guiLanguage.upload", "Upload language files");
    upload.disabled = busy || !uiFile.files.length || !errorsFile.files.length;
    uiFile.disabled = errorsFile.disabled = busy;
    const { selected, languages } = snapshot;
    const stock = window.U1I18n.t("guiLanguage.stock", "Stock");
    active.textContent = window.U1I18n.t("guiLanguage.selected", "Selected: {language}", {
      language: selected === 'stock' ? stock : selected
    });

    list.replaceChildren();
    if (selected !== 'stock') {
      button(window.U1I18n.t("guiLanguage.useStock", "Use stock languages"), 'btn-secondary', list,
        () => ask('select', 'stock', stock));
    }
    for (const {code, name} of languages) {
      const row = element('div', 'action-row', list);
      const label = element('span', 'row-description', row);
      const langName = element('bdi', '', label);
      langName.textContent = name;
      label.append(' (' + code + ')');
      const controls = element('div', 'row-control', row);
      if (code === selected) {
        element('span', 'badge badge-modified', controls).textContent = window.U1I18n.t("guiLanguage.enabled", "Selected");
      } else {
        button(window.U1I18n.t("guiLanguage.enable", "Enable"), 'btn-secondary', controls,
          () => ask('select', code, name));
      }
      button(window.U1I18n.t("guiLanguage.delete", "Delete"), 'btn-ghost', controls,
        () => ask('delete', code, name));
    }
    drawFeedback();
  }

  function ask(action, code, name) {
    if (busy) return;
    const deleting = action === 'delete';
    const restart = window.U1I18n.t("guiLanguage.restart", "The touchscreen will restart to apply the change.");
    const prompt = deleting
      ? window.U1I18n.t("guiLanguage.confirmDelete", "Delete the uploaded files for {language}?", {language: name})
      : window.U1I18n.t("guiLanguage.confirmSelect", "Select {language} on the touchscreen?", {language: name});
    const label = deleting
      ? window.U1I18n.t("guiLanguage.delete", "Delete")
      : window.U1I18n.t("guiLanguage.enable", "Enable");
    confirmAction({
      title: heading.textContent,
      message: prompt + (deleting && code !== snapshot.selected ? '' : '\n\n' + restart),
      literal: true,
      confirmLabel: label,
      danger: deleting,
      onConfirm: () => change(action, () => ({ code }))
    });
  }

  async function change(action, readPayload) {
    if (busy) return;
    busy = true;
    feedback = null;
    render();
    try {
      const fields = await readPayload();
      const body = JSON.stringify({action, ...fields});
      if (new TextEncoder().encode(body).length > snapshot.maxRequestBytes) {
        throw new Error('fileTooLarge');
      }
      const response = await request(endpoint, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body
      });
      snapshot = await response.json();
      feedback = { action };
      if (action === 'upload') {
        uiFile.value = errorsFile.value = '';
      }
    } catch (error) {
      feedback = { error: error.message };
    } finally {
      busy = false;
      render();
    }
    if (action !== 'upload') refreshSettings();
  }

  async function refresh() {
    if (!card || busy) return;
    const previous = snapshot;
    try {
      const response = await request(endpoint, {cache: 'no-store'});
      const next = await response.json();
      if (!busy && snapshot === previous) {
        snapshot = next;
        render();
      }
    } catch (error) {
      if (snapshot?.available && !busy) {
        feedback = {error: error.message};
        render();
      }
    }
  }

  function mount({apiFetch, confirm, refreshSettings: reload}) {
    card = document.getElementById('gui-language-card');
    if (!card) return;
    request = apiFetch;
    confirmAction = confirm;
    refreshSettings = reload;
    const header = element('div', 'card-heading', card);
    heading = element('h2', '', header);
    heading.id = 'gui-language-title';
    card.setAttribute('aria-labelledby', heading.id);
    description = element('p', 'row-description', card);
    const form = element('form', '', card);
    [uiLabel, uiFile] = fileField(form, 'gui-language-ui-file');
    [errorsLabel, errorsFile] = fileField(form, 'gui-language-errors-file');
    upload = element('button', 'btn btn-primary btn-sm', form);
    upload.type = 'submit';
    for (const input of [uiFile, errorsFile]) input.addEventListener('change', render);
    form.addEventListener('submit', event => {
      event.preventDefault();
      const ui = uiFile.files[0];
      const errors = errorsFile.files[0];
      if (!ui || !errors) return;
      change('upload', async () => {
        const code = uiFilename.exec(ui.name)?.[1];
        if (!code) throw new Error('invalidCode');
        if (errors.name !== 'exception_' + code + '.json') throw new Error('mismatchedFiles');
        if ([ui, errors].some(file => file.size > snapshot.maxFileBytes)) throw new Error('fileTooLarge');
        const decoder = new TextDecoder('utf-8', {fatal: true, ignoreBOM: true});
        try {
          const [uiBytes, errorBytes] = await Promise.all([ui.arrayBuffer(), errors.arrayBuffer()]);
          return {uiName: ui.name, errorsName: errors.name, ui: decoder.decode(uiBytes), errors: decoder.decode(errorBytes)};
        } catch {
          throw new Error('invalidJson');
        }
      });
    });
    status = element('p', 'field-hint', card);
    status.setAttribute('role', 'status');
    active = element('p', 'row-description', card);
    list = element('div', 'row-list', card);
  }

  window.U1GuiLanguage = {mount, refresh, render};
})();
