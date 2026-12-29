---
title: "Dostęp przez SSH"
---

# Dostęp przez SSH {#ssh-access}

Od v1.2.0 interfejs drukarki obsługuje dostęp przez SSH bez dodatkowych narzędzi.

Przejdź do `Settings` > `Maintenance` > `Root Access` > Agree (przewiń w dół, aby zaakceptować) > `Open`.

Przełącz SSH z interfejsu WWW drukarki:

1. Otwórz `http://<printer-ip>/firmware-config/` w przeglądarce.
2. Przewiń w dół do sekcji dostępu przez SSH i wybierz jedną z opcji:
   - `Enabled` - Logowanie hasłem i kluczem publicznym
   - `Enabled (Public key only)` - Logowanie tylko kluczem publicznym, z wyłączonym logowaniem hasłem
   - `Disabled`

## Włączanie SSH przez USB {#enabling-ssh-via-usb}

Jeśli nie da się ukończyć wstępnej konfiguracji lub nie masz dostępu do ekranu dotykowego ani interfejsu WWW, np. po użyciu `extended-recover.txt` lub `full-recover.txt`, które przywracają `[remote_access]` `ssh` do `false`, możesz włączyć SSH przy uruchomieniu z nośnika USB w formacie FAT32:

1. Utwórz pusty plik o nazwie `enable-ssh.txt` na nośniku USB w formacie FAT32
   (W systemie Windows z ukrytymi rozszerzeniami plików rozpoznawana jest również nazwa `enable-ssh.txt.txt`).
2. Podłącz nośnik USB do drukarki i uruchom ją ponownie.
3. Podczas uruchamiania `S49extended-config` ustawia `[remote_access]` `ssh` na `true` w pliku
   `extended2.cfg`, usuwa plik wyzwalający tylko wtedy, gdy odczyt `[remote_access]` `ssh` zwróci `true`. Zapisuje dziennik diagnostyczny w `enable-ssh-log.txt` na nośniku USB (znacznik czasu UTC, wynik włączenia SSH i adresy IPv4 na `eth0` i `wlan0`) i synchronizuje zapis na nośniku. Jeśli nie można przetworzyć `extended2.cfg` lub odczyt `ssh` nie zwróci `true`, `enable-ssh.txt` pozostaje na nośniku USB, a `enable-ssh-log.txt` rejestruje błąd i sugeruje `extended-recover.txt`.
4. Drukarka czeka w tle do 90 sekund na odpowiedź usługi Dropbear i przydzielenie adresu IPv4. W dzienniku `dropbear` wskazuje, czy usługa odpowiada, a `ssh_enable` informuje, czy zastosowano ustawienie. Przed odłączeniem nośnika USB odczekaj pełne 2 minuty.
5. Odłącz nośnik USB i sprawdź `enable-ssh-log.txt`, jeśli potrzebujesz potwierdzić
   wynik lub odczytać adres IP drukarki.

`enable-ssh.txt` zawsze ustawia `ssh` na `true`. Jeśli `ssh` miało wartość `pubkey_only`, plik wyzwalający zmienia to ustawienie. Logowanie hasłem działa ponownie do czasu ponownego ustawienia `Enabled (Public key only)` w interfejsie internetowym.

Możesz umieścić `enable-ssh.txt` obok `extended-recover.txt` na tym samym nośniku USB, aby zresetować konfigurację bez utraty dostępu przez SSH. Szczegóły znajdziesz w sekcji [Ponowne włączanie SSH przez USB](firmware_config.md#re-enabling-ssh-via-usb).

## Dane logowania {#credentials}

- Użytkownik: `root` / Hasło: `snapmaker`
- Użytkownik: `lava` / Hasło: `snapmaker`

Przy ustawieniu `Enabled (Public key only)` te hasła nie są akceptowane. Zaloguj się kluczem.

## Konfigurowanie logowania kluczem publicznym {#setting-up-public-key-login}

Przesłanie klucza publicznego wymaga logowania hasłem, więc zrób to przed przełączeniem na `Enabled (Public key only)`:

1. Ustaw SSH na `Enabled` w interfejsie internetowym.
2. Skopiuj klucz publiczny do drukarki dla każdego potrzebnego użytkownika, używając powyższego hasła:

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id` dopisuje klucz do `~/.ssh/authorized_keys` na drukarce, czyli do dowiązania do pliku w pamięci trwałej (patrz [Autoryzowane klucze](#authorized-keys)).
3. Zaloguj się kluczem, aby sprawdzić, czy działa:

   ```bash
   ssh root@<printer-ip>
   ```

4. Ustaw SSH na `Enabled (Public key only)` w interfejsie internetowym.

Jeśli przełączysz na `Enabled (Public key only)` przed przesłaniem klucza, utracisz możliwość logowania przez SSH. W interfejsie WWW ustaw SSH z powrotem na `Enabled` i prześlij klucz.

## Łączenie {#connecting}

```bash
ssh root@<printer-ip>
```

Zastąp `<printer-ip>` adresem IP drukarki.

## Autoryzowane klucze {#authorized-keys}

Klucze publiczne są przechowywane w osobnym katalogu dla każdego użytkownika:

- `root`: `/oem/dropbear/authorized_keys_root`
- `lava`: `/oem/printer_data/dropbear/authorized_keys_lava`

Tylko `root` może otworzyć `/oem/dropbear/`. Fabryczne oprogramowanie układowe przy każdym uruchomieniu przekazuje całą zawartość `/oem/printer_data/` użytkownikowi `lava`, dlatego klucze `root` są trzymane poza tym katalogiem.

Przy pierwszym uruchomieniu SSH plik `~/.ssh/authorized_keys` każdego użytkownika jest tworzony jako dowiązanie symboliczne do jego odpowiedniego pliku wymienionego wyżej. Dodane tam klucze przetrwają ponowne uruchomienia. Jeśli `~/.ssh/authorized_keys` już istnieje jako zwykły plik, pozostaje bez zmian i nie jest przenoszony do `/oem`.

Wcześniejsze wersje przechowywały klucze `root` w pliku `authorized_keys_root` w `/oem/printer_data/dropbear/`. Przy pierwszym uruchomieniu SSH po aktualizacji plik ten jest przenoszony do `/oem/dropbear/`, a dowiązanie symboliczne `/root/.ssh/authorized_keys` do starej ścieżki jest zastępowane dowiązaniem do nowej. Przeniesienie następuje tylko raz. `lava` mógł zapisywać do starego pliku, więc sprawdź, czy `/oem/dropbear/authorized_keys_root` zawiera tylko klucze, które rozpoznajesz.

Konfiguracja SSH pomija pliki i katalogi kluczy będące dowiązaniami symbolicznymi i zapisuje ścieżkę w logu.

## Klucz hosta {#host-key}

Klucz hosta ed25519 znajduje się w `/oem/dropbear/dropbear_ed25519_host_key` i może go odczytać tylko `root`. Jeśli nie istnieje, jest generowany za pomocą `dropbearkey`. Klucz `dropbear_ed25519_host_key` znajdujący się wcześniej w `/oem/printer_data/dropbear/` jest tam przenoszony jednorazowo, przy pierwszym uruchomieniu SSH po aktualizacji. Jeśli go nie ma, przenoszony jest klucz z `/etc/dropbear/dropbear_ed25519_host_key`. W obu przypadkach drukarka zachowuje klucz hosta, a klienci SSH nie zgłaszają jego zmiany.

Przy aktualizacji z wcześniejszych kompilacji przeniesiony klucz hosta był poprzednio przechowywany w `/oem/printer_data/dropbear/`, gdzie `lava` mógł go odczytać. Aby wygenerować nowy klucz, usuń `/oem/dropbear/dropbear_ed25519_host_key` oraz `/etc/dropbear/dropbear_ed25519_host_key`, jeśli istnieje, a następnie uruchom ponownie SSH. Klienci SSH zgłoszą wtedy zmianę klucza.

## Zmiana haseł {#changing-passwords}

Aby zmienione hasła przetrwały ponowne uruchomienie, włącz trwały zapis danych. Zobacz [Trwały zapis danych](data_persistence.md).

## Bezpieczeństwo {#security-considerations}

- SSH zapewnia pełny dostęp do systemu drukarki
- Włączaj SSH tylko w zaufanych sieciach
- Rozważ wyłączenie SSH, gdy go nie używasz
- Po pierwszym logowaniu zmień domyślne dane logowania lub użyj uwierzytelniania kluczem publicznym
