---
title: "Zdalny dostęp przez VPN (eksperymentalny)"
---

# Zdalny dostęp przez VPN (eksperymentalny) {#vpn-remote-access-experimental}

Steruj drukarką zdalnie za pomocą dostawcy VPN.

> **Uwaga:** pakiety dostawców VPN są pobierane na żądanie po włączeniu. Zasady zarządzania komponentami zewnętrznymi opisuje [projekt integracji zewnętrznych](design/third_party.md).

> **Ostrzeżenie:** funkcja jest eksperymentalna. Usługi VPN zużywają dodatkowy czas procesora i pamięć, co może wpłynąć na jakość lub niezawodność druku. Wyłącz VPN na czas druku lub uważnie obserwuj wydajność systemu.

## Obsługiwani dostawcy {#supported-providers}

- **none** – VPN wyłączony (domyślnie)
- **tailscale** – dostęp do drukarki w swojej sieci [Tailnet](https://tailscale.com)

## Tailscale {#tailscale}

- Pełny dostęp do drukarki z dowolnego miejsca
- Bez przekierowywania portów

### Zalecana konfiguracja przez interfejs WWW {#using-firmware-config-web-ui-preferred}

Otwórz [Konfigurację oprogramowania układowego](firmware_config.md), przejdź do sekcji Zdalny dostęp i wybierz Tailscale w ustawieniu Dostawca VPN. Panel automatycznie pobierze i zainstaluje Tailscale.

### Konfiguracja ręczna (zaawansowana) {#manual-setup-advanced}

Konfiguracja Tailscale wymaga [dostępu SSH](ssh_access.md) do drukarki.

**Krok 1.** Pobierz Tailscale (wymaga dostępu do internetu):
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**Krok 2.** Edytuj `extended/extended2.cfg` i ustaw `vpn`:
```ini
[remote_access]
vpn: tailscale
```

**Krok 3.** Uruchom usługę VPN:
```bash
/etc/init.d/S99vpn restart
```

**Krok 4.** Zaloguj się do swojej sieci Tailnet za pomocą [polecenia tailscale up](https://tailscale.com/kb/1241/tailscale-up):
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

Uwaga: opcja `tailscale up --ssh` włącza [Tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh) z uwierzytelnianiem przez Tailscale, bez używania haseł i kluczy SSH.

### Opcjonalne włączanie certyfikatów SSL {#optional-enable-ssl-certificates}

Tailscale może wygenerować certyfikaty SSL Let's Encrypt dla drukarki za pomocą [Tailscale Serve](https://tailscale.com/kb/1312/serve):

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

Otwórz bezpieczny adres `https://lava.${YOUR_TAILNET}.ts.net/`

Uwaga: przy pierwszym otwarciu wygenerowanie certyfikatu potrwa około minuty.

Uwaga: zaawansowani użytkownicy mogą włączyć [Funnel](https://tailscale.com/kb/1223/funnel), aby udostępnić Fluidd lub Mainsail w publicznym internecie. Włącz tę opcję tylko wtedy, gdy wiesz, jak zabezpieczyć dostęp.
