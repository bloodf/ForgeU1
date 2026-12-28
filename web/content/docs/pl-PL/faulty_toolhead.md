---
title: "Ominięcie uszkodzonej głowicy"
---

# Ominięcie uszkodzonej głowicy {#faulty-toolhead-bypass}

To oprogramowanie dodaje dwie opcje odzyskiwania w konfiguracji oprogramowania układowego dla drukarek Snapmaker U1 z uszkodzoną głowicą:

- **Pomiń termistor**: dla błędu `0003-0523-0000-0002`, gdy
  MCU głowicy działa i komunikuje się przez USB, ale jej termistor jest uszkodzony. Na podstawie oficjalnej instrukcji Snapmaker: https://wiki.snapmaker.com/en/snapmaker_u1/troubleshooting/bypass_a_faulty_toolhead
- **Pomiń MCU (odłączony)**: gdy MCU głowicy jest uszkodzony lub
  przewód USB jest całkowicie odłączony, przez co Klipper w ogóle nie może się z nim skomunikować. Fabryczny Klipper traktuje to jako błąd krytyczny całej drukarki. Bez obejścia awaria jednej płytki unieruchamia wszystkie cztery głowice. Obejście przekierowuje `[mcu]` tej głowicy do symulatora programowego (patrz [Symulator MCU głowicy](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)), dzięki czemu Klipper nadal może się uruchomić.

## Ostrzeżenie {#warning}

Oba obejścia służą wyłącznie do uruchomienia drukarki i dalszego korzystania z pozostałych głowic do czasu wymiany lub ponownego podłączenia uszkodzonej części.

- **Pomiń termistor**: nie nagrzewaj uszkodzonej głowicy ani nie drukuj z jej użyciem,
  dopóki obejście jest włączone.
- **Pomiń MCU (odłączony)**: silnik krokowy i grzałka głowicy są
  całkowicie odłączone od sterowania w tym trybie. Głowica w ogóle nie może się poruszać, podawać filamentu ani grzać. **Przed włączeniem umieść głowicę w stacji dokującej lub wyjmij ją z drukarki. W tym trybie Klipper zawsze uznaje ją za zaparkowaną.**
- Po zakończeniu naprawy wyłącz obejście.

## Konfiguracja {#configure}

1. Włącz tryb zaawansowany na ekranie drukarki.
2. Otwórz `http://<printer-ip>/firmware-config/`.
3. Przejdź do **Ustawienia -> Diagnostyka**.
4. Użyj wiersza odpowiedniego dla każdej uszkodzonej głowicy:
   `Faulty Toolhead 1`, `Faulty Toolhead 2`, `Faulty Toolhead 3` lub `Faulty Toolhead 4`.
5. Zmień ustawienie wiersza z **Normalny** na **Pomiń termistor** (MCU działa,
   termistor jest uszkodzony) lub **Pomiń MCU (odłączony)** (MCU jest uszkodzony lub przewód odłączony).
6. Konfiguracja oprogramowania układowego automatycznie uruchomi ponownie symulator głowicy (jeśli jest używany) i
   Klippera.

Aby cofnąć zmianę po wymianie uszkodzonej części, ustaw wiersz każdej naprawionej głowicy z powrotem na **Normalny**.

## Co zmienia opcja Pomiń termistor {#what-bypass-thermistor-changes}

Dla wybranej głowicy konfiguracja zastępcza:

- Przypisuje ponownie `sensor_pin` temperatury ekstrudera do `PC5`
- Podnosi `max_temp` ekstrudera do `999`
- Ustawia `max_power` ekstrudera na `0.000001`, ponieważ Klipper odrzuca `0`
- Ustawia `heater_temp` odpowiedniego wentylatora chłodzenia dyszy na `999`
- Ustawia `fan_speed` odpowiedniego wentylatora chłodzenia dyszy na `0`
- Zmienia ostatni wpis `stepped_temp_table` z `260, 0.9` na `260, 0`

Mapowanie głowic:

- Głowica 1 -> `[extruder]` i `[heater_fan e0_nozzle_fan]`
- Głowica 2 -> `[extruder1]` i `[heater_fan e1_nozzle_fan]`
- Głowica 3 -> `[extruder2]` i `[heater_fan e2_nozzle_fan]`
- Głowica 4 -> `[extruder3]` i `[heater_fan e3_nozzle_fan]`

## Co zmienia opcja Pomiń MCU (odłączony) {#what-bypass-mcu-disconnected-changes}

Dla wybranej głowicy konfiguracja zastępcza:

- Przekierowuje `serial` w `[mcu eN]` do procesu symulatora MCU
  w miejsce brakującego fizycznego urządzenia szeregowego USB
- Przekierowuje `pin` czujnika stacji dokującej w `[park_detector extruderN]` do symulatora,
  dzięki czemu głowica jest rozpoznawana jako zaparkowana nawet po fizycznym wyjęciu z drukarki (zapobiega błędowi „Toolhead Swapping Anomaly ... detached”)
- Podnosi `max_temp` ekstrudera do `999`
- Ustawia `max_power` ekstrudera na `0.000001`, ponieważ Klipper odrzuca `0`
- Ustawia `heater_temp` odpowiedniego wentylatora chłodzenia dyszy na `999`
- Ustawia `fan_speed` odpowiedniego wentylatora chłodzenia dyszy na `0`
- Zmienia ostatni wpis `stepped_temp_table` z `260, 0.9` na `260, 0`

Mapowanie głowic:

- Głowica 1 -> `[mcu e0]`, `[extruder]`, `[heater_fan e0_nozzle_fan]`
- Głowica 2 -> `[mcu e1]`, `[extruder1]`, `[heater_fan e1_nozzle_fan]`
- Głowica 3 -> `[mcu e2]`, `[extruder2]`, `[heater_fan e2_nozzle_fan]`
- Głowica 4 -> `[mcu e3]`, `[extruder3]`, `[heater_fan e3_nozzle_fan]`

Sposób działania symulatora opisano w sekcji [Symulator MCU głowicy](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md).

## Szczegóły implementacji {#implementation-note}

Wnioski z oficjalnej instrukcji i fabrycznego `printer.cfg` U1:

- Oficjalna instrukcja zaleca zmianę końcówki nazwy pinu czujnika temperatury na `PC5`.
- Fabryczne konfiguracje U1 używają nazw pinów MCU osobnych dla każdej głowicy (`e0:PA2`, `e1:PA2`,
  `e2:PA2`, `e3:PA2`).
- To oprogramowanie przypisuje więc piny ponownie jako `e0:PC5`, `e1:PC5`,
  `e2:PC5` lub `e3:PC5` dla wybranej głowicy.

Aktywna konfiguracja zastępcza jest instalowana w:

```text
/oem/printer_data/config/extended/klipper/
```

Wzorzec nazwy pliku:

- `faulty_toolhead1.cfg` / `faulty_toolhead1_mcu.cfg`
- `faulty_toolhead2.cfg` / `faulty_toolhead2_mcu.cfg`
- `faulty_toolhead3.cfg` / `faulty_toolhead3_mcu.cfg`
- `faulty_toolhead4.cfg` / `faulty_toolhead4_mcu.cfg`

Na głowicę może przypadać tylko jedna aktywna konfiguracja zastępcza. Przełączenie między **Pomiń termistor** a **Pomiń MCU (odłączony)** usuwa plik znacznika drugiej konfiguracji. Różne głowice mogą jednocześnie korzystać z różnych obejść.
