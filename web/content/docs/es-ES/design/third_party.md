---
title: "Integraciones de terceros"
---

# Integraciones de terceros {#third-party-integrations}

Las integraciones de terceros de este firmware se gestionan mediante un sistema de descarga bajo demanda con verificación criptográfica.

## Principios de diseño {#design-principles}

Los componentes externos que no son esenciales para las operaciones principales de la impresora y tienen un tamaño considerable no se incluyen en la imagen del firmware. En su lugar:

1. Se descargan bajo demanda cuando el usuario los activa
2. Se fijan a versiones específicas
3. Se verifican mediante sumas SHA256

Esto reduce el tamaño de la imagen del firmware, permite actualizar componentes de forma independiente y mantiene separadas las funciones principales y las opcionales.

## Patrón de implementación {#implementation-pattern}

Los componentes externos los instala `extended-pkg`, un gestor de paquetes único compartido por todas las integraciones. La obtención del archivo, la verificación de su suma, la extracción y la actualización del destino de `latest` ocurren allí; una integración solo declara *qué* obtener en un archivo de definición que `extended-pkg` carga desde `/usr/local/share/extended-pkg/<name>`.

`extended-pkg` se distribuye en la capa `01-system-utils`; cada definición se distribuye con la capa propietaria de la aplicación.

### Ejemplo {#example}

La integración VPN (`extended-pkg tailscale`) muestra este patrón:

```bash
PKG_LABEL="Tailscale"
PKG_VERSION=1.92.5
PKG_URL="https://pkgs.tailscale.com/stable/tailscale_${PKG_VERSION}_arm64.tgz"
PKG_SHA256=13a59c3181337dfc9fdf9dea433b04c1fbf73f72ec059f64d87466b79a3a313c
PKG_BINARIES="tailscale tailscaled"
```

Características:
- Versión fijada a `1.92.5`
- Descargas desde el repositorio de paquetes original
- Suma SHA256 codificada para verificación
- No se incluye en la imagen del firmware
- Instalado en `/oem/apps/tailscale/tailscale-${PKG_VERSION}`, con `/oem/apps/tailscale/latest` apuntando a él

### Referencia de definición {#definition-reference}

Se requieren tres variables:

| Variable | Significado |
| --- | --- |
| `PKG_VERSION` | Versión fijada. |
| `PKG_URL` | URL del archivo: un `.zip` o un archivo tar comprimido con gzip. |
| `PKG_SHA256` | Suma esperada de ese archivo. |

Las demás son opcionales y sus valores predeterminados se derivan de `<name>`:

| Variable | Valor predeterminado | Significado |
| --- | --- | --- |
| `PKG_LABEL` | `<name>` | Nombre legible usado en mensajes. |
| `PKG_APP_DIR` | `/oem/apps/<name>` | Raíz de instalación. |
| `PKG_PREFIX` | `<name>` | Nombre de directorio versionado, sin `-$PKG_VERSION`. Establézcalo cuando el archivo no se extraiga en `<name>-<version>`. |
| `PKG_STRIP_COMPONENTS` | `1` | Directorios iniciales descartados al extraer, `1` o `0`. Establezca `0` cuando los archivos estén en el nivel superior del archivo comprimido en vez de dentro de un único directorio. |
| `PKG_BINARIES` | *(ninguno)* | Rutas relativas al directorio de instalación que deben existir y ser ejecutables para considerar instalado el paquete. Si está vacío, solo debe existir el directorio. |
| `PKG_CLEAN_PATHS` | *(ninguno)* | Rutas adicionales que `clean` elimina, como directorios de estado fuera de la raíz de instalación. |
| `PKG_LEGACY_DIR` | *(ninguno)* | Directorio de instalación anterior a `latest`. Se usa hasta que una actualización lo sustituye y se elimina cuando lo hace. |

Una definición que necesite algo más que una descarga puede definir:

```bash
pkg_post_install() {
    local staging=$1
    ...
}
```

Se ejecuta después de la extracción, pero antes de colocar la instalación en su ubicación definitiva, sobre el directorio temporal; devolver un valor distinto de cero hace fallar la instalación. OctoEverywhere lo usa para crear su entorno virtual.

### Añadir una integración {#adding-an-integration}

1. Coloque una definición en
   `overlays/firmware-extended/<overlay>/root/usr/local/share/extended-pkg/<name>` que establezca al menos `PKG_VERSION`, `PKG_URL` y `PKG_SHA256`.
2. Establezca `PKG_BINARIES` para que `check` pueda distinguir una instalación completa de una parcial.
3. Llame a `extended-pkg <name> download` desde la acción firmware-config de la capa,
   y a `extended-pkg <name> exec <binary>` dondequiera que se inicie la aplicación.
4. Documente el componente según los requisitos siguientes.

No deberían ser necesarios cambios en `extended-pkg`; si lo son, deben estar detrás de un nuevo ajuste `PKG_*` en lugar de un caso especial basado en el nombre de la aplicación.

## Control estricto de versiones {#strict-versioning}

Cada componente externo está fijado a una versión específica:
- Los números de versión están codificados en la definición del paquete
- Sin actualizaciones automáticas
- Las actualizaciones requieren una actualización del firmware con nueva versión y suma de verificación
- La misma versión del firmware obtiene la misma versión del componente externo

Las descargas se verifican con sumas SHA256. Si falla la verificación, se cancela la instalación.

## Interfaz del gestor de paquetes {#package-manager-interface}

`extended-pkg <name> <command>` proporciona:

- `check` - verificar si el componente está instalado
- `needs_upgrade` - informar si la versión instalada difiere de la fijada
- `download` - descargar, verificar e instalar el componente
- `upgrade` - volver a descargar y reinstalar sobre una instalación existente
- `clean` - eliminar el componente instalado
- `exec <binary> [args...]` - ejecutar un binario del componente instalado

## Requisitos de documentación {#documentation-requirements}

Los componentes de terceros deben documentarse en el archivo de categoría correspondiente (por ejemplo, `docs/vpn.md`, `docs/cloud.md`) con:

1. **Descripción técnica neutral** - explicar lo que hace el componente sin lenguaje promocional
2. **Instrucciones de instalación** - cómo activar y descargar el componente
3. **Configuración** - cualquier paso de preparación o configuración necesario
4. **Uso** - cómo usar el componente una vez instalado
5. **Limitaciones** - restricciones o problemas conocidos
6. **Referencia a este documento** - enlace a este documento de diseño para detalles técnicos

La documentación debe seguir siendo objetiva y neutral, evitando material promocional o afirmaciones subjetivas.
