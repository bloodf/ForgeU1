---
title: "Accesso SSH"
---

# Accesso SSH {#ssh-access}

A partire dalla v1.2.0, l'accesso SSH è supportato nativamente tramite l'interfaccia della stampante.

Vai a `Settings` > `Maintenance` > `Root Access` > Agree (scorri verso il basso per accettare) > `Open`.

Abilita o disabilita SSH dall'interfaccia web della stampante:

1. Apri `http://<printer-ip>/firmware-config/` in un browser.
2. Scorri fino alla sezione di accesso SSH e scegli una delle opzioni:
   - `Enabled` - accesso con password e chiave pubblica
   - `Enabled (Public key only)` - accesso solo con chiave pubblica, accesso con password disabilitato
   - `Disabled`

## Abilitare SSH tramite USB {#enabling-ssh-via-usb}

Se la configurazione iniziale non può essere completata o non riesci a raggiungere il touchscreen o l'interfaccia web, per esempio dopo aver usato `extended-recover.txt` o `full-recover.txt`, che ripristinano entrambi `[remote_access]` `ssh` a `false`, puoi abilitare SSH all'avvio con un'unità USB FAT32:

1. Crea un file vuoto chiamato `enable-ssh.txt` su un'unità USB FAT32
   (anche `enable-ssh.txt.txt` è riconosciuto su Windows con estensioni dei file nascoste).
2. Inserisci l'unità USB nella stampante e riavviala.
3. Durante l'avvio, `S49extended-config` imposta `[remote_access]` `ssh` su `true` in
   `extended2.cfg`, elimina il file di attivazione solo se `[remote_access]` `ssh` viene riletto come `true`, scrive un log diagnostico in `enable-ssh-log.txt` sull'unità USB (data e ora UTC, risultato dell'abilitazione SSH e indirizzi IPv4 su `eth0` e `wlan0`) e sincronizza l'unità. Se `extended2.cfg` non può essere analizzato o `ssh` non viene riletto come `true`, `enable-ssh.txt` rimane sull'unità USB e `enable-ssh-log.txt` registra l'errore e suggerisce `extended-recover.txt`.
4. La stampante attende in background fino a 90 secondi che Dropbear risponda e che venga assegnato un indirizzo IPv4. Nel registro, `dropbear` indica se il servizio risponde e `ssh_enable` se l'impostazione è stata applicata. Attendi 2 minuti interi prima di rimuovere l'unità USB.
5. Rimuovi l'unità USB e controlla `enable-ssh-log.txt` se devi confermare
   il risultato o trovare l'indirizzo IP della stampante.

`enable-ssh.txt` imposta sempre `ssh` su `true`. Se `ssh` era `pubkey_only`, il file di attivazione lo sovrascrive e l'accesso con password funziona di nuovo finché non imposti nuovamente `Enabled (Public key only)` nell'interfaccia web.

Puoi inserire `enable-ssh.txt` accanto a `extended-recover.txt` sulla stessa unità USB per ripristinare la configurazione senza perdere l'accesso SSH. Vedi [Riabilitare SSH tramite USB](firmware_config.md#re-enabling-ssh-via-usb) per i dettagli.

## Credenziali {#credentials}

- Utente: `root` / Password: `snapmaker`
- Utente: `lava` / Password: `snapmaker`

Con `Enabled (Public key only)`, queste password non vengono accettate; accedi invece con una chiave.

## Configurare l'accesso con chiave pubblica {#setting-up-public-key-login}

Per caricare la chiave pubblica è necessario l'accesso con password, quindi fallo prima di passare a `Enabled (Public key only)`:

1. Imposta SSH su `Enabled` nell'interfaccia web.
2. Copia la chiave pubblica sulla stampante per ogni utente necessario, usando la password indicata sopra:

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id` aggiunge la chiave a `~/.ssh/authorized_keys` sulla stampante, che è un collegamento a un file nella memoria persistente (vedi [Chiavi autorizzate](#authorized-keys)).
3. Accedi con la chiave per confermare che funzioni:

   ```bash
   ssh root@<printer-ip>
   ```

4. Imposta SSH su `Enabled (Public key only)` nell'interfaccia web.

Se passi a `Enabled (Public key only)` prima di caricare una chiave, non potrai più accedere tramite SSH. Usa l'interfaccia web per riportare SSH a `Enabled` e carica una chiave.

## Connessione {#connecting}

```bash
ssh root@<printer-ip>
```

Sostituisci `<printer-ip>` con l'indirizzo IP della stampante.

## Chiavi autorizzate {#authorized-keys}

Le chiavi pubbliche sono memorizzate in una directory separata per ogni utente:

- `root`: `/oem/dropbear/authorized_keys_root`
- `lava`: `/oem/printer_data/dropbear/authorized_keys_lava`

Solo `root` può aprire `/oem/dropbear/`. Il firmware originale assegna a `lava` tutto il contenuto di `/oem/printer_data/` a ogni avvio, perciò le chiavi di `root` sono tenute al di fuori.

Al primo avvio di SSH, l'`~/.ssh/authorized_keys` di ogni utente viene creato come collegamento simbolico al rispettivo file sopra indicato, così le chiavi aggiunte persistono tra i riavvii. Se `~/.ssh/authorized_keys` esiste già come file regolare, viene lasciato invariato e non viene spostato in `/oem`.

Le versioni precedenti memorizzavano le chiavi di `root` in `authorized_keys_root` sotto `/oem/printer_data/dropbear/`. Al primo avvio di SSH dopo l'aggiornamento, quel file viene spostato in `/oem/dropbear/`, e un collegamento simbolico `/root/.ssh/authorized_keys` al vecchio percorso viene sostituito con uno al nuovo. Lo spostamento avviene una sola volta. `lava` poteva scrivere nel vecchio file, quindi controlla che `/oem/dropbear/authorized_keys_root` elenchi solo chiavi che riconosci.

La configurazione SSH salta i file o le directory delle chiavi che sono collegamenti simbolici e registra il percorso nel log.

## Chiave host {#host-key}

La chiave host ed25519 è memorizzata in `/oem/dropbear/dropbear_ed25519_host_key`, leggibile solo da `root`. Se non esiste, viene generata con `dropbearkey`. Una chiave `dropbear_ed25519_host_key` precedentemente in `/oem/printer_data/dropbear/` viene spostata lì una sola volta, al primo avvio di SSH dopo l'aggiornamento. Se non ce n'è nessuna, viene spostata invece la chiave in `/etc/dropbear/dropbear_ed25519_host_key`. In entrambi i casi la stampante mantiene la stessa chiave host e i client SSH non mostrano un avviso di chiave modificata.

Negli aggiornamenti da build precedenti, la chiave host migrata era memorizzata in `/oem/printer_data/dropbear/`, dove `lava` poteva leggerla. Per generare una chiave nuova, elimina `/oem/dropbear/dropbear_ed25519_host_key`, e `/etc/dropbear/dropbear_ed25519_host_key` se esiste, quindi riavvia SSH. I client SSH mostreranno allora un avviso di chiave modificata.

## Cambiare le password {#changing-passwords}

Per mantenere le modifiche alle password tra i riavvii, abilita la persistenza dei dati. Vedi [Persistenza dei dati](data_persistence.md).

## Considerazioni sulla sicurezza {#security-considerations}

- SSH fornisce accesso completo al sistema della stampante
- Abilita SSH solo su reti attendibili
- Valuta di disabilitare SSH quando non è necessario
- Cambia le credenziali predefinite dopo il primo accesso o usa l'autenticazione con chiave pubblica
