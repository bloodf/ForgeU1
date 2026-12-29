---
title: "Trwały zapis danych"
---

# Trwały zapis danych {#data-persistence}

Dla zachowania stabilności oprogramowanie Snapmaker domyślnie cofa wszystkie zmiany systemowe przy ponownym uruchomieniu.

## Reguły urządzeń USB {#usb-device-rules}

W przypadku koncentratora USB lub adaptera szeregowego pozostaw wyłączony trwały zapis systemu i tryb debugowania ekranu dotykowego. Utwórz `/oem/printer_data/config/extended/udev.d/` i zapisz w nim zwykły plik tekstowy z rozszerzeniem `.rules`. Użyj jednego lub obu poniższych wierszy. Zastąp `2148` i `7022` czterocyfrowymi szesnastkowymi identyfikatorami producenta i produktu koncentratora, zapisanymi małymi literami.

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

Pierwszy wiersz wyłącza automatyczne usypianie pasujących urządzeń USB. Drugi nadaje grupie `lava` prawo odczytu i zapisu do portów szeregowych USB. Zachowaj dokładną liczbę spacji, kolejność pól i cudzysłowy. Dozwolone są puste wiersze i komentarze zaczynające się od `#`. Użyj maksymalnie 16 zwykłych plików po 4096 bajtów i łącznie do 16 różnych reguł. Dowiązania, polecenia do wykonania i inne reguły powodują pominięcie całego zestawu.

Gdy drukarka jest bezczynna, włącz **Ustawienia > Dostosowania > Reguły urządzeń USB** w konfiguracji oprogramowania układowego i uruchom drukarkę ponownie. Opcja jest domyślnie wyłączona. Włączenie sprawdza pliki i ustawia `/oem/.persist_udev`. Przy każdym uruchomieniu są ponownie sprawdzane przed startem Klippera, a reguły są zapisywane do `/run/udev/rules.d/`. Zmiany i wyłączenie zaczynają obowiązywać po ponownym uruchomieniu. Odzyskiwanie przez USB i działania resetowania w sekcji diagnostyki usuwają flagę.

## Włącz trwały zapis zmian systemowych {#enable-system-persistence}

Aby zachować zmiany systemowe w `/etc` (hasła SSH, autoryzowane klucze itd.):

```bash
touch /oem/.debug
```

Aby przywrócić czysty stan systemu:

```bash
rm /oem/.debug
reboot
```

## Dane drukarki {#printer-data}

Katalog `/home/lava/printer_data` jest zawsze zachowywany, niezależnie od `/oem/.debug`.

## Klucze SSH {#ssh-keys}

Klucze SSH przetrwają ponowne uruchomienia i aktualizacje oprogramowania układowego, niezależnie od `/oem/.debug`:

- `/oem/dropbear/` zawiera autoryzowane klucze `root` i klucz hosta ed25519. Tylko `root` może go otworzyć
- `/oem/printer_data/dropbear/authorized_keys_lava` zawiera autoryzowane klucze `lava`

Wcześniejsze wersje przechowywały je wszystkie w `/oem/printer_data/dropbear/`. Klucze `root` i klucz hosta są przenoszone do `/oem/dropbear/` jednorazowo, przy pierwszym uruchomieniu SSH po aktualizacji. Zobacz [Dostęp przez SSH](ssh_access.md#authorized-keys).

## Aktualizacje oprogramowania układowego {#firmware-upgrades}

**Aktualizacje oprogramowania układowego czyszczą nakładkę systemową i usuwają `/oem/.debug`.**

Po aktualizacji możesz w razie potrzeby ponownie włączyć trwały zapis:

```bash
touch /oem/.debug
```
