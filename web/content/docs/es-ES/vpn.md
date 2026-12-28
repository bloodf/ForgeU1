---
title: "Acceso remoto por VPN (experimental)"
---

# Acceso remoto por VPN (experimental) {#vpn-remote-access-experimental}

Controle la impresora de forma remota mediante un proveedor de VPN.

> **Nota**: Los proveedores de VPN se descargan bajo demanda cuando el usuario los activa. Consulte el [diseño de integración de terceros](design/third_party.md) para conocer cómo se gestionan los componentes externos.

> **Advertencia**: Esta función es experimental. Los servicios VPN consumen recursos adicionales de CPU y memoria que pueden afectar a la calidad o fiabilidad de las impresiones activas. Se recomienda desactivar la VPN durante la impresión o supervisar de cerca el rendimiento del sistema.

## Proveedores compatibles {#supported-providers}

- **none** - VPN desactivada (predeterminado)
- **tailscale** - Acceda a la impresora desde su [Tailnet](https://tailscale.com)

## Tailscale {#tailscale}

- Acceda por completo a la impresora desde cualquier lugar
- No requiere redirección de puertos

### Usar la interfaz web de firmware-config (preferido) {#using-firmware-config-web-ui-preferred}

Abra la interfaz web de [firmware-config](firmware_config.md), vaya a la sección Acceso remoto y seleccione Tailscale como proveedor de VPN. Esto descargará e instalará Tailscale automáticamente.

### Configuración manual (avanzada) {#manual-setup-advanced}

La configuración de Tailscale requiere [acceso SSH](ssh_access.md) a la impresora.

**Paso 1:** Descargue Tailscale (requiere conexión a Internet):
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**Paso 2:** Edita `extended/extended2.cfg` y establece `vpn`:
```ini
[remote_access]
vpn: tailscale
```

**Paso 3:** Inicie el servicio VPN:
```bash
/etc/init.d/S99vpn restart
```

**Paso 4:** Inicie sesión en su tailnet con el [comando tailscale up](https://tailscale.com/kb/1241/tailscale-up):
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

Nota: Puede usar `tailscale up --ssh` para activar [Tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh) y prescindir de contraseñas y claves.

### Opcional: activar certificados SSL {#optional-enable-ssl-certificates}

Tailscale puede generar certificados SSL de Let's Encrypt para la impresora mediante [Tailscale Serve](https://tailscale.com/kb/1312/serve):

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

Acceda de forma segura a: `https://lava.${YOUR_TAILNET}.ts.net/`

Nota: La primera vez que abra esta dirección, la generación del certificado tardará un minuto.

Nota: Los usuarios avanzados pueden activar [Funnel](https://tailscale.com/kb/1223/funnel) para exponer Fluidd/Mainsail a Internet. Hágalo solo si sabe exactamente cómo mantener la seguridad.
