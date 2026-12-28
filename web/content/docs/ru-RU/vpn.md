---
title: "Удалённый доступ через VPN (экспериментально)"
---

# Удалённый доступ через VPN (экспериментально) {#vpn-remote-access-experimental}

Управляйте принтером удалённо через службу VPN.

> **Примечание.** Компоненты VPN загружаются только при включении. Подробнее об управлении ими см. [Устройство интеграции сторонних компонентов](design/third_party.md).

> **Предупреждение.** Это экспериментальная функция. Службы VPN дополнительно нагружают процессор и используют память. Это может повлиять на качество или надёжность печати. Рекомендуется отключать VPN на время печати или внимательно следить за производительностью системы.

## Поддерживаемые службы {#supported-providers}

- **none** — VPN отключён (по умолчанию).
- **tailscale** — доступ к принтеру из вашей сети [Tailnet](https://tailscale.com).

## Tailscale {#tailscale}

- Полный доступ к принтеру из любой сети.
- Перенаправление портов не требуется.

### Через веб-интерфейс настроек прошивки (рекомендуется) {#using-firmware-config-web-ui-preferred}

В веб-интерфейсе [настроек прошивки](firmware_config.md) откройте раздел «Удалённый доступ» и выберите Tailscale в поле службы VPN. Tailscale скачается и установится автоматически.

### Ручная настройка {#manual-setup-advanced}

Для настройки Tailscale нужен [доступ к принтеру по SSH](ssh_access.md).

**Шаг 1.** Загрузите Tailscale. Нужен доступ в интернет:
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**Шаг 2.** Измените `extended/extended2.cfg` и задайте `vpn`:
```ini
[remote_access]
vpn: tailscale
```

**Шаг 3.** Запустите службу VPN:
```bash
/etc/init.d/S99vpn restart
```

**Шаг 4.** Войдите в свою сеть Tailnet с помощью [команды tailscale up](https://tailscale.com/kb/1241/tailscale-up):
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

С помощью `tailscale up --ssh` можно включить [Tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh) для входа без обычных паролей и ключей SSH.

### Дополнительно: сертификаты SSL {#optional-enable-ssl-certificates}

Tailscale может выпустить сертификаты SSL от Let's Encrypt для принтера с помощью [Tailscale Serve](https://tailscale.com/kb/1312/serve):

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

Откройте по защищённому соединению: `https://lava.${YOUR_TAILNET}.ts.net/`

При первом открытии выпуск сертификата займёт около минуты.

Опытные пользователи могут включить [Funnel](https://tailscale.com/kb/1223/funnel), чтобы открыть Fluidd и Mainsail в интернете. Делайте это только в том случае, если знаете, как обеспечить безопасный доступ.
