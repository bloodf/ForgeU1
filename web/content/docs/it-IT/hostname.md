---
title: "Nome host della stampante"
---

# Nome host della stampante {#printer-hostname}

Quando richiede un indirizzo IP tramite DHCP, la stampante può inviare al router il nome host originale (`U1`), il nome configurato della stampante o un nome personalizzato. La maggior parte dei router domestici aggiunge il nome host al DNS locale, consentendo di raggiungere la stampante con un indirizzo come `http://workshop-u1.home.lan` invece del suo indirizzo IP.

Per impostazione predefinita, questo fork usa **Stock (U1)** per mantenere il comportamento del firmware originale finché non abiliti nomi host automatici o personalizzati in Firmware Config.

## Modalità {#modes}

Configura la modalità in [Firmware Config](firmware_config.md) sotto **Settings > Network > Hostname**, oppure in `extended/extended2.cfg` sotto `[network]`:

```ini
[network]
hostname_mode: stock   # stock (default), auto, or custom
# hostname: shop-printer
```

- **Stock (U1)** (`stock`, predefinito) — mantiene il nome host di sistema `U1` e non esegue il controllo in background dei cambi di nome. Tornare da `auto` o `custom` ripristina `U1` e rinnova il lease DHCP.
- **Automatic (Printer Name)** (`auto`) — converte il nome della stampante impostato sul touchscreen o in Fluidd in un nome host valido e controlla eventuali modifiche. Entro pochi secondi dalla modifica, il nome host viene aggiornato e la stampante rinnova il lease DHCP.
- **Custom…** (`custom`) — usa il nome host fisso memorizzato in `[network] hostname` (da 1 a 63 lettere, cifre o trattini).

## Cambiare il nome della stampante {#renaming-the-printer}

Quando è selezionato **Automatic (Printer Name)**, il nome della stampante viene convertito in un'etichetta hostname RFC 1123:

- le lettere diventano minuscole
- gli apostrofi vengono rimossi
- gli spazi e gli altri caratteri diventano `-`
- i caratteri `-` ripetuti vengono ridotti a uno e i caratteri `-` iniziali e finali vengono rimossi
- il risultato viene troncato a 63 caratteri

| Nome stampante | Nome host |
|--------------|----------|
| `U1` (predefinito) | `u1` |
| `Kim's U1 #2` | `kims-u1-2` |
| `Workshop U1` | `workshop-u1` |
| `打印机` | `u1` (non rimane nulla di utilizzabile) |

## Configurazione in Firmware Config {#configuring-in-firmware-config}

1. Apri [Firmware Config](firmware_config.md).
2. Vai a **Settings > Network > Hostname** e scegli **Stock (U1)**, **Automatic (Printer Name)** o **Custom…**.
3. Per **Custom…**, inserisci un nome host da 1 a 63 lettere, cifre o trattini.

![Impostazione del nome host in Firmware Config](screenshots/hostname-setting.png)

![Inserimento di un nome host personalizzato](screenshots/hostname-custom.png)

Per cambiare un nome host personalizzato esistente, scegli **Stock (U1)** o **Automatic (Printer Name)**, poi scegli nuovamente **Custom…**.

La sezione **Network** in cima a Firmware Config mostra il nome host corrente, con il dominio DNS del router aggiunto se disponibile. Per esempio: `workshop-u1.home.lan`.

![Nome host corrente nella sezione di stato della rete](screenshots/hostname-status.png)

Se il nome non viene risolto, controlla le impostazioni del router. Alcuni router non registrano i nomi host DHCP nel DNS oppure richiedono l'attivazione di «DHCP hostname registration» o «Local DNS».
