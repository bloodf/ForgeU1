---
title: "Ask AI"
---

# Ask AI {#ask-ai}

Ask AI è un pannello sperimentale per la risoluzione dei problemi di Snapmaker U1. Mostra un'istantanea della stampante in sola lettura e brevi guide tratte dalla documentazione ForgeU1. Le guide funzionano senza accesso a Internet o un modello nel browser.

## Abilitare il pannello {#enable-the-panel}

1. Apri **Firmware Config → Impostazioni → Integrazioni**.
2. Abilita **Ask AI (sperimentale)** mentre la stampante è inattiva.
3. Ricarica Fluidd, Mainsail o Firmware Config e apri **Ask AI**.

L'impostazione è disabilitata per impostazione predefinita. Disabilitala e ricarica le schede aperte della stampante per rimuovere il pannello.

## Trova indicazioni locali {#find-local-guidance}

Fai una domanda su una stampa in pausa, un errore della testina, uno stream della telecamera, il primo livello o un tag RFID. Seleziona **Trova indicazioni locali** per controllare la stampante nella scheda corrente. Una domanda vuota mostra un'istantanea e può suggerire una guida per una stampa in pausa o non riuscita.

L'istantanea comprende lo stato della stampa, la testina attiva e le temperature misurate e target dei riscaldatori. Una lettura inferiore al target può indicare un normale riscaldamento. Confrontala con l'andamento in tempo reale nella dashboard. In caso di errori, annota il codice completo mostrato sullo schermo della stampante.

Le guide riconoscono parole chiave nella lingua del pannello e in inglese. Nello stato `standby` Klipper non segnala stampe attive. Potrebbe essere ancora in corso una calibrazione.

Quando Autenticazione web è abilitata, accedi prima di usare il pannello. Se Moonraker o Klipper non possono comunicare lo stato, le guide locali restano disponibili dopo il caricamento del pannello.

## Interrogare il modello del browser {#ask-the-browser-model}

**Chiedi all'IA sul dispositivo** invia la domanda, l'istantanea ripulita e una guida locale pertinente all'API `LanguageModel` integrata nel browser. Ogni clic autorizza una richiesta. Il browser deve esporre l'API su una pagina sicura e avere già il modello disponibile. Le indicazioni locali funzionano anche su HTTP semplice all'indirizzo LAN della stampante.

L'assistente non avvia alcun download. Se il browser non dispone di un modello installato, rifiuta una richiesta o raggiunge il limite di 20 secondi per il modello, usa le indicazioni locali. Le risposte del modello possono contenere errori. Verificale sullo schermo della stampante e nella guida ForgeU1 indicata.

## Dati e uso delle risorse {#data-and-resource-use}

Le domande sono limitate a 480 caratteri. L'assistente legge una singola richiesta di stato Moonraker fissa per ogni domanda. Scarta i campi non riconosciuti, inclusi nomi dei file, log e messaggi di stato in testo libero. Non inserire password o altri segreti nelle domande.

La stampante serve risorse statiche e inoltra la richiesta di stato tramite il server web esistente. Il recupero delle indicazioni e l'inferenza del modello avvengono nel browser. L'assistente non dispone di account presso provider, chiavi API o connessione cloud. Non memorizza la cronologia delle conversazioni e cancella il pannello alla chiusura. Non può inviare comandi alla stampante né modificare le impostazioni.

La memoria usata dal modello del browser dipende dal dispositivo e dal browser utilizzati. L'uso della memoria della stampante insieme ad altri componenti opzionali non è ancora stato misurato.
