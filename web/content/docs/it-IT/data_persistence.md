---
title: "Persistenza dei dati"
---

# Persistenza dei dati {#data-persistence}

Per impostazione predefinita, il firmware Snapmaker ripristina tutte le modifiche al sistema al riavvio per garantire la stabilità.

## Regole dispositivi USB {#usb-device-rules}

Per un hub USB o un adattatore seriale, lascia disattivate la persistenza del sistema e la modalità debug del touchscreen. Crea `/oem/printer_data/config/extended/udev.d/` e salva al suo interno un file di testo semplice con estensione `.rules`. Usa una o entrambe le righe seguenti. Sostituisci `2148` e `7022` con gli ID produttore e prodotto dell'hub in esadecimale minuscolo a quattro cifre.

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

La prima riga disabilita la sospensione automatica per i dispositivi USB corrispondenti. La seconda concede al gruppo `lava` accesso in lettura e scrittura alle porte seriali USB. Mantieni esattamente spaziatura, ordine dei campi e virgolette. Sono consentite righe vuote e commenti che iniziano con `#`. Usa al massimo 16 file regolari da 4096 byte ciascuno e 16 regole distinte in totale. Collegamenti, comandi eseguibili e altre regole causano l'esclusione dell'intero insieme.

Abilita **Impostazioni > Modifiche > Regole dispositivi USB** in Firmware Config mentre la stampante è inattiva, poi riavvia. L'impostazione è inizialmente disabilitata. L'abilitazione controlla i file e imposta `/oem/.persist_udev`. A ogni avvio i file vengono ricontrollati prima dell'avvio di Klipper e le regole vengono scritte in `/run/udev/rules.d/`. Le modifiche e la disabilitazione hanno effetto al riavvio. Il ripristino USB e le azioni di reset per la risoluzione dei problemi rimuovono il flag.

## Abilitare la persistenza del sistema {#enable-system-persistence}

Per rendere persistenti le modifiche di sistema in `/etc` (password SSH, chiavi autorizzate e così via):

```bash
touch /oem/.debug
```

Per ripristinare lo stato originale del sistema:

```bash
rm /oem/.debug
reboot
```

## Dati della stampante {#printer-data}

La directory `/home/lava/printer_data` è sempre persistente, indipendentemente da `/oem/.debug`.

## Chiavi SSH {#ssh-keys}

Le chiavi SSH persistono tra riavvii e aggiornamenti firmware, indipendentemente da `/oem/.debug`:

- `/oem/dropbear/` contiene le chiavi autorizzate di `root` e la chiave host ed25519. Solo `root` può aprirla
- `/oem/printer_data/dropbear/authorized_keys_lava` contiene le chiavi autorizzate di `lava`

Le versioni precedenti le memorizzavano tutte in `/oem/printer_data/dropbear/`. Le chiavi di `root` e la chiave host vengono spostate in `/oem/dropbear/` una sola volta, al primo avvio di SSH dopo l'aggiornamento. Vedi [Accesso SSH](ssh_access.md#authorized-keys).

## Aggiornamenti firmware {#firmware-upgrades}

**Gli aggiornamenti firmware cancellano l'overlay di sistema ed eliminano `/oem/.debug`.**

Dopo l'aggiornamento puoi riabilitare la persistenza, se necessario:

```bash
touch /oem/.debug
```
