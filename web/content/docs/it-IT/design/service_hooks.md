---
title: "Hook dei servizi"
---

# Hook dei servizi {#service-hooks}

Questo è il contratto di estensione per gli overlay firmware. Sostituisce le patch delle funzioni agli script init dei servizi originali con file hook gestiti indipendentemente.

Gli script init di Klipper, Moonraker e LMD caricano hook shell facoltativi prima di gestire un'azione del servizio. Gli hook forniscono un punto di estensione stabile per le funzioni firmware e gli overlay locali senza aggiungere ulteriori patch agli script init originali.

| Servizio | Directory degli hook |
| --- | --- |
| Klipper | `/etc/hooks/klipper.d/` |
| Moonraker | `/etc/hooks/moonraker.d/` |
| LMD | `/etc/hooks/lmd.d/` |

Ogni file `*.sh` leggibile viene caricato in ordine lessicale. Un hook riceve l'azione del servizio come `$1`: `start`, `stop` o `restart`. Gli hook condividono l'ambiente shell dello script init, quindi possono modificare le variabili d'ambiente esportate o le variabili del servizio prima del suo avvio.

Usa prefissi numerici nei nomi dei file quando l'ordine è importante. Per esempio, `20-camera-selection.sh` viene eseguito dopo `10-firmware-imposter.sh`.

## Esempio {#example}

Crea `/etc/hooks/moonraker.d/10-example.sh`:

```sh
if [ "$1" = start ]; then
    export EXAMPLE_OPTION=enabled
fi
```

Gli hook che devono impedire intenzionalmente un'azione possono usare `exit 0`; questo termina correttamente lo script init chiamante. Non usare `exit` per la normale configurazione, perché impedisce l'esecuzione degli hook successivi e dell'azione originale del servizio.
