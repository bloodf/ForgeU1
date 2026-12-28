<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS {#https}

HTTPS è disattivato per impostazione predefinita. Abilitalo in **Firmware Config → Settings → Remote Access → HTTPS certificate**. HTTPS serve Fluidd, Mainsail, Firmware Config e i relativi proxy nginx, incluse le fotocamere, Syncthing e AI Assistant. Le impostazioni di autenticazione web esistenti restano valide.

Quando HTTPS è abilitato, apri la stampante sulla porta 443 usando `https://` e un nome coperto dal certificato del server. Le richieste esterne sulla porta 80 vengono reindirizzate a HTTPS, eccetto le richieste di verifica ACME. I servizi locali della stampante possono continuare a usare HTTP su loopback.

La modifica delle impostazioni HTTPS riavvia nginx e può chiudere la pagina che ha inviato la modifica. Se la pagina si disconnette, apri la stampante al nuovo URL. Usa **Disabled** per tornare a HTTP e disattivare l'obbligo del certificato client. Le impostazioni e l'azione di aggiornamento del certificato sono bloccate durante la stampa. I rinnovi ACME automatici ricaricano il certificato senza riavviare nginx.

Solo il traffico gestito da nginx riceve queste protezioni. Le porte dirette dei servizi, come Moonraker sulla porta 7125 e i flussi RTSP delle fotocamere, mantengono protocolli e regole di accesso esistenti. Usa l'impostazione Moonraker **Printer Only** se tutti i client Moonraker possono connettersi tramite nginx. Aggiorna gli slicer e gli altri client affinché usino l'URL HTTPS e considerino attendibile il certificato.

## File dei certificati {#certificate-files}

Usa una sessione SSH root autorizzata per creare la directory e installare i file richiesti dalla modalità scelta. Conserva i file originali di chiavi e credenziali fuori da archivi condivisi o sincronizzati.

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

Tutti i file di input in `/oem/forgeu1-https` devono essere file regolari di proprietà di root con modalità `0600`. Quando crei direttamente un file JSON nella directory, imposta prima `umask 077`. La directory contiene anche il certificato attivo e le chiavi dell'account ACME. Escludila dagli archivi condivisi e dai backup leggibili da altre persone.

### Autofirmato {#self-signed}

Seleziona **Self-signed** per creare un certificato valido per un anno. Copre il nome host della stampante, il suo nome `.local` e loopback. Aggiungi eventuali altri nomi DNS o indirizzi IP stabili che usi a `settings.json` prima di abilitarlo:

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

Copia il certificato pubblico da `/oem/forgeu1-https/active/fullchain.pem` attraverso la connessione SSH attendibile e importalo nell'archivio dei certificati attendibili del browser o del dispositivo, se supportato. Puoi confrontare la sua impronta SHA-256 con il certificato presentato dal browser:

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

Usa **Actions → Services → Update the HTTPS certificate** per rigenerarlo dopo aver aggiunto un nome o prima della scadenza. Rendi attendibile il nuovo certificato su ogni client.

### Manuale {#manual}

Installa `fullchain.pem` con il certificato finale seguito dagli intermedi e `key.pem` con la chiave PEM corrispondente non cifrata. Includi i nomi o gli indirizzi IP usati dai client nell'estensione Subject Alternative Name del certificato. Elenca i nomi host personalizzati sotto `names` in `settings.json` affinché Firmware Config possa accettarli. Seleziona **Manual certificate**. Dopo aver sostituito i file, esegui **Update the HTTPS certificate** per caricare la nuova coppia.

### ACME {#acme}

Aggiungi un oggetto `acme` a `settings.json`, quindi seleziona **ACME**. La directory predefinita è Let's Encrypt. La stampante necessita di DNS funzionante, orologio corretto e accesso alla directory ACME. Una CA privata può usare il proprio URL HTTPS della directory. Per una catena di attendibilità privata, installa il bundle CA come `/oem/forgeu1-https/acme-ca.pem` e considera attendibile la CA che ha emesso il certificato del server su ogni client.

```json
{
  "acme": {
    "domains": ["printer.example.net"],
    "challenge": "http-01",
    "email": "operator@example.net",
    "server": "https://acme-v02.api.letsencrypt.org/directory"
  }
}
```

HTTP-01 richiede che la CA raggiunga la porta 80 della stampante tramite ogni indirizzo DNS pubblicato per il dominio. Usa DNS-01 se non è disponibile l'accesso HTTP o se il certificato richiede un carattere jolly. Per un certificato con carattere jolly, aggiungi il nome host esatto della stampante all'elenco `names` di primo livello affinché Firmware Config accetti l'host. Per DNS-01, imposta `challenge` su `dns-01` e configura un server DNS che accetti aggiornamenti RFC 2136. Usa una chiave TSIG autorizzata solo per i record TXT `_acme-challenge` pertinenti. La CA deve poter interrogare tali record. Per configurare una CA privata che richiede External Account Binding (EAB), includi entrambi i campi EAB. Salva i campi pertinenti in `acme-secrets.json`:

```json
{
  "eab_kid": "account-key-id",
  "eab_hmac": "base64url-hmac-from-ca",
  "rfc2136": {
    "server": "dns.example.net",
    "port": 53,
    "zone": "example.net.",
    "key_name": "printer-acme.example.net.",
    "key_algorithm": "hmac-sha256",
    "key_secret": "base64-tsig-secret"
  }
}
```

Il rinnovo viene eseguito due volte al giorno. Usa **Update the HTTPS certificate** per applicare le modifiche alla directory ACME, ai nomi o alla verifica prima che vengano usate dal rinnovo automatico. Il rinnovo legge i file delle credenziali correnti. Se l'emissione fallisce, il certificato attivo rimane in uso.

## Certificati client {#client-certificates}

mTLS aggiunge la verifica del certificato client a nginx HTTPS. Ottieni un certificato client e la relativa chiave privata da una CA sotto il tuo controllo. Importali nel browser o nel client, generalmente come file PKCS#12 protetto da password. Installa solo il bundle CA pubblico che nginx deve considerare attendibile come `/oem/forgeu1-https/client-ca.pem`.

1. Abilita HTTPS e verifica che il browser consideri attendibile il certificato del server.
2. Scegli **Client certificates → Preflight**. Apri `https://<printer-name>/https-check` dal browser che amministrerà la stampante. Verrai reindirizzato alla porta 4443, che serve solo il controllo di verifica.
3. Seleziona il certificato client quando richiesto. Continua solo se il controllo restituisce `Client certificate verification: SUCCESS`. Verifica ogni browser o client che necessita di accesso prima di rendere obbligatorio mTLS.
4. Scegli **Required**, quindi riapri l'URL HTTPS normale. La porta 4443 si chiude. I client HTTPS necessitano di un certificato attendibile secondo il bundle CA verificato durante il controllo preliminare, oltre alle eventuali credenziali richieste dalle regole di autenticazione web esistenti.

Per sostituire la CA client, assicurati di avere una sessione amministrativa funzionante. Seleziona **Off**, installa il nuovo bundle e ripeti il controllo preliminare prima di scegliere **Required**.

## Ripristino {#recovery}

Se HTTPS o mTLS blocca l'accesso, inserisci un file vuoto chiamato `https-recover.txt` nella radice di un'unità USB e inseriscila nella stampante. Se nginx non è attivo, riavvia con l'unità inserita. Il ripristino disabilita HTTPS e mTLS e ripristina HTTP. La stampante rimuove il file indicatore dopo il ripristino. I file dei certificati rimangono disponibili per la diagnosi e la riconfigurazione.

Con accesso SSH root puoi eseguire `/usr/local/sbin/forgeu1-https recover` per ripristinare HTTP senza un'unità USB.
