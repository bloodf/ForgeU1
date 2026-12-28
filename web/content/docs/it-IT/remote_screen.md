---
title: "Accesso remoto allo schermo"
---

# Accesso remoto allo schermo {#remote-screen-access}


Visualizza e controlla il touchscreen della stampante da qualsiasi browser web.

## Funzionalità {#features}

- Duplicazione dell'intero schermo con controllo touch
- Funziona nei browser su computer, tablet e telefono
- Autenticazione ereditata da Fluidd/Mainsail
- Supporto Progressive Web App (PWA)

## Accesso {#access}

Dopo l'abilitazione: `http://<printer-ip>/screen/`

## Abilitare lo schermo remoto {#enabling-remote-screen}

Lo schermo remoto è disabilitato per impostazione predefinita.

### Uso dell'interfaccia web firmware-config (consigliato) {#using-firmware-config-web-ui-preferred}

Apri l'interfaccia web [firmware-config](firmware_config.md), vai alla sezione Web e abilita Remote Screen Access.

### Configurazione manuale (avanzata) {#manual-setup-advanced}

**Passaggio 1:** modifica `/home/lava/printer_data/config/extended/extended2.cfg` e imposta remote_screen su true:
```ini
[web]
remote_screen: true
```

**Passaggio 2:** modifica `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg` e imposta enabled su true:
```ini
[webcam gui]
enabled: true
```

**Passaggio 3:** riavvia la stampante per applicare le modifiche.

**Modifica tramite Fluidd/Mainsail:**
1. Abilita **Advanced Mode** nelle impostazioni della stampante
2. Apri la scheda Configuration di Fluidd/Mainsail
3. Modifica i file di configurazione
4. Salva e riavvia

**Modifica tramite SSH:**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## Risoluzione dei problemi {#troubleshooting}

**Schermo remoto non accessibile:**
- Verifica che lo schermo remoto sia abilitato in entrambi i file di configurazione
- Riavvia la stampante dopo l'abilitazione
- Verifica che le interfacce web Fluidd/Mainsail funzionino normalmente

**Lo schermo sembra bloccato:**
- Aggiorna la pagina del browser
- Verifica che lo schermo fisico della stampante risponda
- Riavvia il servizio: `ssh lava@<printer-ip>` e poi `sudo /etc/init.d/S99fb-http restart`

## Modalità sola visualizzazione {#view-only-mode}

Cambia **Remote Screen Mode** in [firmware-config](firmware_config.md), sotto **Web**, per passare da `Control (Touch Enabled)` a `View Only (Touch Blocked)`. L'impostazione viene salvata in `[web] remote_screen_view_only` in `extended2.cfg` e controlla `/run/remote-screen-view-only`:

- `GET /screen/mode` restituisce `{"view_only":true}` o `{"view_only":false}` (con autenticazione).
- In modalità sola visualizzazione, `/screen/touch` restituisce `403` mentre `/screen/snapshot` e `/screen/stream` continuano a fornire i fotogrammi.

## Dettagli tecnici {#technical-details}

Lo schermo remoto usa un server HTTP Python leggero (`fb-http.py`) che acquisisce immagini del framebuffer ed elabora gli input touch, servito tramite nginx. Per i dettagli di implementazione, vedi il [README dell'overlay](../overlays/firmware-extended/61-app-remote-screen/README.md).
