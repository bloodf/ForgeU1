---
title: "Zdalny dostęp przez chmurę (eksperymentalny)"
---

# Zdalny dostęp przez chmurę (eksperymentalny) {#cloud-remote-access-experimental}


Steruj drukarką zdalnie za pomocą dostawców usług dostępu przez chmurę.

> **Uwaga:** pakiety dostawców chmurowych są pobierane na żądanie po włączeniu. Zobacz [projekt integracji zewnętrznych](design/third_party.md), aby poznać zasady zarządzania komponentami zewnętrznymi.

> **Ostrzeżenie:** funkcja jest eksperymentalna. Usługi chmurowe zużywają dodatkowy czas procesora i pamięć, co może wpłynąć na jakość lub niezawodność druku. Uważnie obserwuj wydajność systemu.

## Obsługiwani dostawcy {#supported-providers}

- **none** – dostęp przez chmurę wyłączony (domyślnie)
- **octoeverywhere** – zdalny dostęp przez [OctoEverywhere.com](https://octoeverywhere.com)

## OctoEverywhere {#octoeverywhere}

- Zdalny dostęp do drukarki z dowolnego miejsca
- Wykrywanie błędów druku przez AI i powiadomienia
- Strumień z kamery i filmy poklatkowe
- Bez przekierowania portów i konfiguracji VPN

### Zalecana konfiguracja przez interfejs WWW {#using-firmware-config-web-ui-preferred}

Otwórz [Konfigurację oprogramowania układowego](firmware_config.md), przejdź do sekcji Zdalny dostęp i wybierz OctoEverywhere w ustawieniu Dostawca chmury. Panel automatycznie pobierze i zainstaluje wtyczkę OctoEverywhere oraz pokaże instrukcję powiązania konta.

### Konfiguracja ręczna (zaawansowana) {#manual-setup-advanced}

**Krok 1.** Pobierz OctoEverywhere (wymaga dostępu do internetu):
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**Krok 2.** Edytuj `extended/extended2.cfg` i ustaw `cloud`:
```ini
[remote_access]
cloud: octoeverywhere
```

**Krok 3.** Uruchom usługę chmurową:
```bash
/etc/init.d/S99cloud restart
```

**Krok 4.** Aby powiązać konto, pobierz `octoeverywhere.log` z Mainsail lub Fluidd i znajdź adres URL powiązania. Otwórz go w przeglądarce, aby powiązać drukarkę z kontem OctoEverywhere.com.

**Potrzebujesz pomocy?** Odwiedź [wsparcie OctoEverywhere dla Snapmaker U1](https://octoeverywhere.com/s/snapmaker-u1).
