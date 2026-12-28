---
title: "Acceso remoto en la nube (experimental)"
---

# Acceso remoto en la nube (experimental) {#cloud-remote-access-experimental}


Controla la impresora a distancia mediante proveedores de acceso remoto basados en la nube.

> **Nota**: Los proveedores de nube se descargan a demanda cuando el usuario los activa. Consulta el [diseño de integración de terceros](design/third_party.md) para obtener detalles sobre cómo se gestionan los componentes externos.

> **Advertencia**: Esta función es experimental. Los servicios de nube consumen recursos adicionales de CPU y memoria que pueden afectar a la calidad o fiabilidad de las impresiones en curso. Se recomienda vigilar de cerca el rendimiento del sistema.

## Proveedores compatibles {#supported-providers}

- **none** - Acceso a la nube desactivado (predeterminado)
- **octoeverywhere** - Acceso remoto mediante [OctoEverywhere.com](https://octoeverywhere.com)

## OctoEverywhere {#octoeverywhere}

- Accede a la impresora a distancia desde cualquier lugar
- Detección de fallos de impresión por IA y notificaciones
- Transmisión de cámara y capturas a intervalos
- No requiere redirección de puertos ni configuración VPN

### Usar la interfaz web de firmware-config (preferido) {#using-firmware-config-web-ui-preferred}

Abre la interfaz web de [firmware-config](firmware_config.md), ve a la sección Remote Access y selecciona OctoEverywhere bajo Cloud Provider. Esto descargará e instalará automáticamente el complemento OctoEverywhere y mostrará las instrucciones para vincular la cuenta.

### Configuración manual (avanzada) {#manual-setup-advanced}

**Paso 1:** Descarga OctoEverywhere (requiere conexión a internet):
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**Paso 2:** Edita `extended/extended2.cfg` y establece `cloud`:
```ini
[remote_access]
cloud: octoeverywhere
```

**Paso 3:** Inicia el servicio de nube:
```bash
/etc/init.d/S99cloud restart
```

**Paso 4:** Vincula tu cuenta descargando `octoeverywhere.log` desde Mainsail o Fluidd para encontrar la URL de vinculación de cuenta. Abre la URL en tu navegador para vincular la impresora a tu cuenta de OctoEverywhere.com.

**¿Necesitas ayuda?** Visita [Soporte de OctoEverywhere para Snapmaker U1](https://octoeverywhere.com/s/snapmaker-u1).
