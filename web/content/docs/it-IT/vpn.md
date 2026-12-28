---
title: "Accesso remoto VPN (sperimentale)"
---

# Accesso remoto VPN (sperimentale) {#vpn-remote-access-experimental}

Controlla la stampante da remoto tramite un fornitore VPN.

> **Nota**: i componenti VPN vengono scaricati su richiesta quando abilitati dall'utente. Vedi [progettazione dell'integrazione di terze parti](design/third_party.md) per i dettagli sulla gestione dei componenti esterni.

> **Attenzione**: questa funzione è sperimentale. I servizi VPN consumano CPU e memoria aggiuntive, che possono influire sulla qualità o sull'affidabilità delle stampe in corso. Si consiglia di disabilitare la VPN durante la stampa o monitorare attentamente le prestazioni del sistema.

## Fornitori supportati {#supported-providers}

- **none** - VPN disabilitata (predefinito)
- **tailscale** - accedi alla stampante sulla tua [Tailnet](https://tailscale.com)

## Tailscale {#tailscale}

- Ottieni accesso completo alla stampante ovunque ti trovi
- Non richiede l'inoltro delle porte

### Uso dell'interfaccia web firmware-config (consigliato) {#using-firmware-config-web-ui-preferred}

Apri l'interfaccia web [firmware-config](firmware_config.md), vai alla sezione Remote Access e seleziona Tailscale in VPN Provider. Tailscale verrà scaricato e installato automaticamente.

### Configurazione manuale (avanzata) {#manual-setup-advanced}

La configurazione di Tailscale richiede l'[accesso SSH](ssh_access.md) alla stampante.

**Passaggio 1:** scarica Tailscale (richiede una connessione Internet):
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**Passaggio 2:** modifica `extended/extended2.cfg` e imposta `vpn`:
```ini
[remote_access]
vpn: tailscale
```

**Passaggio 3:** avvia il servizio VPN:
```bash
/etc/init.d/S99vpn restart
```

**Passaggio 4:** accedi alla tua tailnet usando il [comando tailscale up](https://tailscale.com/kb/1241/tailscale-up):
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

Nota: puoi usare `tailscale up --ssh` per abilitare [tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh) ed evitare password e chiavi.

### Facoltativo: abilitare i certificati SSL {#optional-enable-ssl-certificates}

Tailscale può generare certificati SSL Let's Encrypt per la stampante usando [Tailscale Serve](https://tailscale.com/kb/1312/serve):

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

Accedi in sicurezza a: `https://lava.${YOUR_TAILNET}.ts.net/`

Nota: il primo caricamento richiederà un minuto per generare il certificato.

Nota: gli utenti esperti possono abilitare [Funnel](https://tailscale.com/kb/1223/funnel) per esporre Fluidd/Mainsail su Internet. Fallo solo se sai esattamente come mantenere la sicurezza.
