---
title: "Integrazioni di terze parti"
---

# Integrazioni di terze parti {#third-party-integrations}

Le integrazioni di terze parti in questo firmware sono gestite tramite un sistema di download su richiesta con verifica crittografica.

## Principi di progettazione {#design-principles}

I componenti esterni non essenziali al funzionamento principale della stampante e di dimensioni significative non sono inclusi nell'immagine firmware. Invece sono:

1. Scaricati su richiesta quando abilitati dall'utente
2. Fissati a versioni specifiche
3. Verificati tramite checksum SHA256

Questo riduce la dimensione dell'immagine firmware, permette aggiornamenti indipendenti dei componenti e mantiene separate le funzioni principali da quelle facoltative.

## Schema di implementazione {#implementation-pattern}

I componenti esterni vengono installati da `extended-pkg`, un unico gestore pacchetti condiviso da tutte le integrazioni. Download dell'archivio, verifica del checksum, estrazione e aggiornamento del collegamento `latest` avvengono lì; un'integrazione dichiara solo *cosa* scaricare in un file di definizione che `extended-pkg` carica da `/usr/local/share/extended-pkg/<name>`.

`extended-pkg` è distribuito nell'overlay `01-system-utils`; ogni definizione viene distribuita con l'overlay che gestisce l'app.

### Esempio {#example}

L'integrazione VPN (`extended-pkg tailscale`) dimostra questo schema:

```bash
PKG_LABEL="Tailscale"
PKG_VERSION=1.92.5
PKG_URL="https://pkgs.tailscale.com/stable/tailscale_${PKG_VERSION}_arm64.tgz"
PKG_SHA256=13a59c3181337dfc9fdf9dea433b04c1fbf73f72ec059f64d87466b79a3a313c
PKG_BINARIES="tailscale tailscaled"
```

Caratteristiche:
- Versione fissata a `1.92.5`
- Download dal repository di pacchetti upstream
- Checksum SHA256 incorporato per la verifica
- Non incluso nell'immagine firmware
- Installato in `/oem/apps/tailscale/tailscale-${PKG_VERSION}`, con `/oem/apps/tailscale/latest` che punta a tale percorso

### Riferimento delle definizioni {#definition-reference}

Sono richieste tre variabili:

| Variabile | Significato |
| --- | --- |
| `PKG_VERSION` | Versione fissata. |
| `PKG_URL` | URL dell'archivio: un `.zip` o un tarball compresso con gzip. |
| `PKG_SHA256` | Checksum previsto dell'archivio. |

Le altre sono facoltative e hanno un valore predefinito derivato da `<name>`:

| Variabile | Predefinito | Significato |
| --- | --- | --- |
| `PKG_LABEL` | `<name>` | Nome leggibile usato nei messaggi. |
| `PKG_APP_DIR` | `/oem/apps/<name>` | Radice di installazione. |
| `PKG_PREFIX` | `<name>` | Nome della directory con versione, senza `-$PKG_VERSION`. Impostalo quando l'archivio non si estrae in `<name>-<version>`. |
| `PKG_STRIP_COMPONENTS` | `1` | Directory iniziali eliminate durante l'estrazione, `1` o `0`. Imposta `0` quando i file dell'archivio sono al livello principale invece che in un'unica directory. |
| `PKG_BINARIES` | *(nessuno)* | Percorsi relativi alla directory di installazione che devono esistere ed essere eseguibili affinché il pacchetto sia considerato installato. Se vuoto, basta che la directory esista. |
| `PKG_CLEAN_PATHS` | *(nessuno)* | Percorsi aggiuntivi rimossi da `clean`, come directory di stato esterne alla radice di installazione. |
| `PKG_LEGACY_DIR` | *(nessuno)* | Directory di installazione precedente a `latest`. Usata fino alla sostituzione con un aggiornamento, quindi rimossa. |

Una definizione che richiede più di un download può definire:

```bash
pkg_post_install() {
    local staging=$1
    ...
}
```

Viene eseguito dopo l'estrazione ma prima che l'installazione venga spostata nella posizione finale, sulla directory temporanea; un valore di ritorno diverso da zero fa fallire l'installazione. OctoEverywhere lo usa per compilare il proprio virtualenv.

### Aggiungere un'integrazione {#adding-an-integration}

1. Inserisci una definizione in
   `overlays/firmware-extended/<overlay>/root/usr/local/share/extended-pkg/<name>` impostando almeno `PKG_VERSION`, `PKG_URL` e `PKG_SHA256`.
2. Imposta `PKG_BINARIES` affinché `check` possa distinguere un'installazione completa da una parziale.
3. Chiama `extended-pkg <name> download` dall'azione firmware-config dell'overlay,
   e `extended-pkg <name> exec <binary>` ovunque venga avviata l'app.
4. Documenta il componente secondo i requisiti sotto.

Non dovrebbero essere necessarie modifiche a `extended-pkg` stesso; se ne serve una, deve essere controllata da una nuova opzione `PKG_*` anziché da un caso speciale basato sul nome dell'app.

## Versionamento rigoroso {#strict-versioning}

Ogni componente esterno è fissato a una versione specifica:
- I numeri di versione sono incorporati nella definizione del pacchetto
- Nessun aggiornamento automatico
- Gli aggiornamenti richiedono un aggiornamento firmware con nuova versione e checksum
- La stessa versione firmware scarica la stessa versione del componente esterno

I download sono verificati tramite checksum SHA256. Se la verifica fallisce, l'installazione viene interrotta.

## Interfaccia del gestore pacchetti {#package-manager-interface}

`extended-pkg <name> <command>` fornisce:

- `check` - verifica se il componente è installato
- `needs_upgrade` - segnala se la versione installata differisce da quella fissata
- `download` - scarica, verifica e installa il componente
- `upgrade` - scarica nuovamente e reinstalla su un'installazione esistente
- `clean` - rimuove il componente installato
- `exec <binary> [args...]` - esegue un binario del componente installato

## Requisiti della documentazione {#documentation-requirements}

I componenti di terze parti devono essere documentati nel file della categoria pertinente (per esempio `docs/vpn.md`, `docs/cloud.md`) con:

1. **Descrizione tecnica neutrale** - spiega cosa fa il componente senza linguaggio promozionale
2. **Istruzioni di installazione** - come abilitare e scaricare il componente
3. **Configurazione** - eventuali passaggi di configurazione necessari
4. **Uso** - come usare il componente una volta installato
5. **Limitazioni** - vincoli o problemi noti
6. **Riferimento a questo documento** - collegamento a questo documento di progettazione per i dettagli tecnici

La documentazione deve rimanere fattuale e neutrale, evitando materiale di marketing o affermazioni soggettive.
