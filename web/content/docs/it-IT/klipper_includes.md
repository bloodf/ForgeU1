---
title: "Include personalizzati per Klipper e Moonraker"
---

# Include personalizzati per Klipper e Moonraker {#klipper-and-moonraker-custom-includes}


Aggiungi file di configurazione personalizzati di Klipper e Moonraker tramite l'interfaccia web Fluidd/Mainsail.

I file di configurazione sono inclusi automaticamente da:
- Klipper: `extended/klipper/*.cfg`
- Moonraker: `extended/moonraker/*.cfg`

## Utilizzo {#usage}

1. Apri Fluidd o Mainsail (`http://<printer-ip>`)
2. Vai alla scheda **Configuration**
3. Vai alla cartella **extended/klipper/** o **extended/moonraker/**
4. Crea file `.cfg` con la tua configurazione personalizzata
5. Riavvia il servizio corrispondente dopo le modifiche

### Esempio: macro Klipper personalizzata {#example-custom-klipper-macro}

Crea `extended/klipper/custom-macros.cfg`:

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

Per esempi di configurazione della telecamera, vedi [Supporto telecamere](camera_support.md#configuration).

## Note importanti {#important-notes}

- Tutti i file `.cfg` in `extended/klipper/` e `extended/moonraker/` vengono inclusi automaticamente
- I file di configurazione persistono dopo i riavvii
- Non modificare né rimuovere i file segnaposto `00_keep.cfg`
- Una configurazione non valida impedirà l'avvio di Klipper/Moonraker
- Prova attentamente le modifiche prima di stampare

## Ripristino della configurazione {#configuration-recovery}

Se una configurazione non valida compromette Moonraker e la stampante non si connette al WiFi, consulta [Firmware Configuration - Ripristino e azzeramento](firmware_config.md#recovery--reset) per le istruzioni di ripristino.

## Vedi anche {#see-also}

- [Hook di stampa Klipper](klipper_hooks.md) - Reagisci agli eventi `PRINT_START`, `PRINT_END` e `CANCEL_PRINT` dai tuoi include personalizzati
