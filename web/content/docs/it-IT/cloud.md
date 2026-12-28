---
title: "Accesso remoto cloud (sperimentale)"
---

# Accesso remoto cloud (sperimentale) {#cloud-remote-access-experimental}


Controlla la stampante da remoto tramite fornitori di accesso cloud.

> **Nota**: i componenti dei fornitori cloud vengono scaricati su richiesta quando abilitati dall'utente. Vedi [progettazione dell'integrazione di terze parti](design/third_party.md) per i dettagli sulla gestione dei componenti esterni.

> **Attenzione**: questa funzione è sperimentale. I servizi cloud consumano CPU e memoria aggiuntive, che possono influire sulla qualità o sull'affidabilità delle stampe in corso. Si consiglia di monitorare attentamente le prestazioni del sistema.

## Fornitori supportati {#supported-providers}

- **none** - accesso cloud disabilitato (predefinito)
- **octoeverywhere** - accesso remoto tramite [OctoEverywhere.com](https://octoeverywhere.com)

## OctoEverywhere {#octoeverywhere}

- Accedi alla stampante da remoto ovunque ti trovi
- Rilevamento dei fallimenti di stampa con IA e notifiche
- Streaming webcam e timelapse
- Non richiede l'inoltro delle porte né la configurazione di una VPN

### Uso dell'interfaccia web firmware-config (consigliato) {#using-firmware-config-web-ui-preferred}

Apri l'interfaccia web [firmware-config](firmware_config.md), vai alla sezione Remote Access e seleziona OctoEverywhere in Cloud Provider. Il plugin OctoEverywhere verrà scaricato e installato automaticamente e verranno mostrate le istruzioni per collegare l'account.

### Configurazione manuale (avanzata) {#manual-setup-advanced}

**Passaggio 1:** scarica OctoEverywhere (richiede una connessione Internet):
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**Passaggio 2:** modifica `extended/extended2.cfg` e imposta `cloud`:
```ini
[remote_access]
cloud: octoeverywhere
```

**Passaggio 3:** avvia il servizio cloud:
```bash
/etc/init.d/S99cloud restart
```

**Passaggio 4:** collega l'account scaricando `octoeverywhere.log` da Mainsail o Fluidd per trovare l'URL di collegamento. Apri l'URL nel browser per collegare la stampante all'account OctoEverywhere.com.

**Serve aiuto?** Visita [Supporto OctoEverywhere per Snapmaker U1](https://octoeverywhere.com/s/snapmaker-u1).
