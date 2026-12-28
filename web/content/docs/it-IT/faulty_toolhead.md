---
title: "Esclusione testina guasta"
---

# Esclusione testina guasta {#faulty-toolhead-bypass}

Questo firmware aggiunge due opzioni di ripristino a Firmware Config per le stampanti Snapmaker U1 con una testina danneggiata:

- **Bypass Thermistor**: per l'errore `0003-0523-0000-0002`, quando la MCU di una testina
  è attiva e comunica tramite USB, ma il suo termistore è guasto. Basato sulla guida ufficiale Snapmaker: https://wiki.snapmaker.com/en/snapmaker_u1/troubleshooting/bypass_a_faulty_toolhead
- **Bypass MCU (Disconnected)**: quando la MCU di una testina è guasta o
  il suo cavo USB è completamente scollegato e Klipper non può comunicare con essa. Klipper originale considera questo errore fatale per l'intera stampante: senza questo bypass, una scheda della testina guasta blocca tutte e quattro. L'opzione reindirizza `[mcu]` della testina a un simulatore software (vedi [Simulatore MCU della testina](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)) invece che alla scheda reale, consentendo comunque l'avvio di Klipper.

## Attenzione {#warning}

Entrambi i bypass servono solo a consentire l'avvio della stampante e l'uso delle altre testine fino alla sostituzione o al ricollegamento del componente danneggiato.

- **Bypass Thermistor**: non riscaldare né stampare con la testina guasta mentre
  il bypass è abilitato.
- **Bypass MCU (Disconnected)**: il motore passo-passo e il riscaldatore della testina sono
  completamente inattivi mentre questo bypass è abilitato: la testina non può muoversi, estrudere o riscaldarsi, non si tratta solo di evitare di riscaldarla. **Prima di abilitarlo, inserisci la testina nella sua sede o rimuovila dalla stampante. Con questo bypass Klipper la rileva sempre come parcheggiata.**
- Disabilita nuovamente il bypass al termine della riparazione.

## Configurazione {#configure}

1. Abilita la modalità avanzata sullo schermo della stampante.
2. Apri `http://<printer-ip>/firmware-config/`.
3. Vai a **Settings -> Troubleshooting**.
4. Usa la riga relativa a ciascuna testina interessata:
   `Faulty Toolhead 1`, `Faulty Toolhead 2`, `Faulty Toolhead 3` o `Faulty Toolhead 4`.
5. Cambia la riga da **Normal** a **Bypass Thermistor** (MCU attiva,
   termistore guasto) o **Bypass MCU (Disconnected)** (MCU guasta o cavo scollegato).
6. Firmware Config riavvierà automaticamente il simulatore della testina, se applicabile, e
   Klipper.

Dopo aver sostituito il componente guasto, ripristina **Normal** nella riga di ciascuna testina interessata.

## Modifiche di Bypass Thermistor {#what-bypass-thermistor-changes}

Per la testina selezionata, la sostituzione:

- rimappa la temperatura dell'estrusore `sensor_pin` su `PC5`
- aumenta `max_temp` dell'estrusore a `999`
- imposta `max_power` dell'estrusore su `0.000001` perché Klipper rifiuta `0`
- imposta `heater_temp` della ventola di raffreddamento dell'ugello corrispondente su `999`
- imposta `fan_speed` della ventola di raffreddamento dell'ugello corrispondente su `0`
- cambia l'ultima voce `stepped_temp_table` da `260, 0.9` a `260, 0`

Mappatura delle testine:

- Testina 1 -> `[extruder]` e `[heater_fan e0_nozzle_fan]`
- Testina 2 -> `[extruder1]` e `[heater_fan e1_nozzle_fan]`
- Testina 3 -> `[extruder2]` e `[heater_fan e2_nozzle_fan]`
- Testina 4 -> `[extruder3]` e `[heater_fan e3_nozzle_fan]`

## Modifiche di Bypass MCU (Disconnected) {#what-bypass-mcu-disconnected-changes}

Per la testina selezionata, la sostituzione:

- reindirizza `serial` di `[mcu eN]` a un processo simulatore MCU fittizio invece
  che al dispositivo seriale USB fisico mancante
- reindirizza `pin` del sensore della sede di `[park_detector extruderN]` al simulatore,
  affinché la testina risulti parcheggiata anche quando è stata fisicamente rimossa dalla stampante, evitando l'errore «Toolhead Swapping Anomaly ... detached»
- aumenta `max_temp` dell'estrusore a `999`
- imposta `max_power` dell'estrusore su `0.000001` perché Klipper rifiuta `0`
- imposta `heater_temp` della ventola di raffreddamento dell'ugello corrispondente su `999`
- imposta `fan_speed` della ventola di raffreddamento dell'ugello corrispondente su `0`
- cambia l'ultima voce `stepped_temp_table` da `260, 0.9` a `260, 0`

Mappatura delle testine:

- Testina 1 -> `[mcu e0]`, `[extruder]`, `[heater_fan e0_nozzle_fan]`
- Testina 2 -> `[mcu e1]`, `[extruder1]`, `[heater_fan e1_nozzle_fan]`
- Testina 3 -> `[mcu e2]`, `[extruder2]`, `[heater_fan e2_nozzle_fan]`
- Testina 4 -> `[mcu e3]`, `[extruder3]`, `[heater_fan e3_nozzle_fan]`

Vedi [Simulatore MCU della testina](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md) per il funzionamento del simulatore.

## Nota sull'implementazione {#implementation-note}

Deduzione dalla guida ufficiale e da `printer.cfg` originale di U1:

- La guida ufficiale indica di cambiare il suffisso del pin del sensore di temperatura in `PC5`.
- Le configurazioni originali di U1 usano nomi di pin MCU specifici per ogni testina (`e0:PA2`, `e1:PA2`,
  `e2:PA2`, `e3:PA2`).
- Questo firmware implementa quindi la rimappatura come `e0:PC5`, `e1:PC5`,
  `e2:PC5` o `e3:PC5` per la testina selezionata.

La sostituzione attiva viene installata in:

```text
/oem/printer_data/config/extended/klipper/
```

Schema del nome file:

- `faulty_toolhead1.cfg` / `faulty_toolhead1_mcu.cfg`
- `faulty_toolhead2.cfg` / `faulty_toolhead2_mcu.cfg`
- `faulty_toolhead3.cfg` / `faulty_toolhead3_mcu.cfg`
- `faulty_toolhead4.cfg` / `faulty_toolhead4_mcu.cfg`

Per ogni testina è attiva una sola sostituzione alla volta: il passaggio tra **Bypass Thermistor** e **Bypass MCU (Disconnected)** rimuove il file marcatore dell'altra sostituzione. Testine diverse possono avere bypass diversi abilitati contemporaneamente.
