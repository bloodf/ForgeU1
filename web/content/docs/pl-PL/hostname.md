---
title: "Nazwa hosta drukarki"
---

# Nazwa hosta drukarki {#printer-hostname}

Podczas pobierania adresu IP przez DHCP drukarka może przekazać routerowi fabryczną nazwę hosta (`U1`), skonfigurowaną nazwę drukarki lub nazwę własną. Większość domowych routerów dodaje nazwę hosta do lokalnego DNS, więc można wejść na drukarkę pod adresem takim jak `http://workshop-u1.home.lan` zamiast używać jej adresu IP.

Domyślna opcja ForgeU1 to **Fabryczna (U1)**. Drukarka zachowuje się tak jak na fabrycznym oprogramowaniu układowym, dopóki nie wybierzesz nazwy automatycznej lub własnej w panelu Konfiguracja oprogramowania układowego.

## Tryby {#modes}

Wybierz tryb w [Konfiguracji oprogramowania układowego](firmware_config.md), w sekcji **Ustawienia → Sieć → Nazwa hosta**, lub w `extended/extended2.cfg` pod `[network]`:

```ini
[network]
hostname_mode: stock   # stock (default), auto, or custom
# hostname: shop-printer
```

- **Fabryczna (U1)** (`stock`, domyślnie) — zachowuje systemową nazwę hosta `U1` i nie uruchamia w tle śledzenia zmiany nazwy. Powrót z `auto` lub `custom` przywraca `U1` i odnawia dzierżawę DHCP.
- **Automatyczna (nazwa drukarki)** (`auto`) — zamienia nazwę drukarki ustawioną na ekranie dotykowym lub w Fluidd na prawidłową nazwę hosta i śledzi zmiany. W ciągu kilku sekund od zmiany nazwa hosta zostaje zaktualizowana, a drukarka odnawia dzierżawę DHCP.
- **Własna…** (`custom`) — używa stałej nazwy hosta zapisanej w `[network] hostname`, składającej się z 1–63 liter, cyfr lub łączników.

## Zmiana nazwy drukarki {#renaming-the-printer}

Gdy wybrano **Automatyczna (nazwa drukarki)**, nazwa drukarki jest zamieniana na etykietę nazwy hosta zgodną z RFC 1123:

- wielkie litery zamieniają się na małe
- apostrofy są usuwane
- spacje i inne znaki zamieniają się na `-`
- powtarzające się znaki `-` są scalane, a znaki `-` z początku i końca są usuwane
- wynik jest przycinany do 63 znaków

| Nazwa drukarki | Nazwa hosta |
|--------------|----------|
| `U1` (domyślna) | `u1` |
| `Kim's U1 #2` | `kims-u1-2` |
| `Workshop U1` | `workshop-u1` |
| `打印机` | `u1` (nie pozostały żadne prawidłowe znaki) |

## Ustawianie nazwy hosta w panelu {#configuring-in-firmware-config}

1. Otwórz [Konfigurację oprogramowania układowego](firmware_config.md).
2. Przejdź do **Ustawienia → Sieć → Nazwa hosta** i wybierz **Fabryczna (U1)**, **Automatyczna (nazwa drukarki)** lub **Własna…**.
3. W przypadku **Własna…** wpisz nazwę hosta złożoną z 1–63 liter, cyfr lub łączników.

![Ustawienie nazwy hosta w panelu Konfiguracja oprogramowania układowego](screenshots/hostname-setting.png)

![Wprowadzanie własnej nazwy hosta](screenshots/hostname-custom.png)

Aby zmienić istniejącą własną nazwę hosta, wybierz **Fabryczna (U1)** lub **Automatyczna (nazwa drukarki)**, a następnie ponownie **Własna…**.

Sekcja **Sieć** u góry panelu pokazuje bieżącą nazwę hosta z domeną DNS routera, jeśli router ją podaje. Przykład: `workshop-u1.home.lan`.

![Bieżąca nazwa hosta w sekcji stanu sieci](screenshots/hostname-status.png)

Jeśli nazwa nie jest rozpoznawana, sprawdź ustawienia routera. Niektóre routery nie rejestrują nazw hostów DHCP w DNS albo wymagają włączenia opcji „DHCP hostname registration” lub „Local DNS”.
