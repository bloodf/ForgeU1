---
title: "rsync y OpenSSL"
---

# rsync y OpenSSL {#rsync-and-openssl}

Por qué ForgeU1 compila rsync desde el código fuente en lugar de distribuir un binario precompilado y qué debe garantizar la compilación.

## Ubicación {#where-it-lives}

- Instalador: `overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  (compila rsync 3.2.9 desde el archivo tar del código fuente original e instala el binario en `/usr/local/bin/rsync`).
- Notas de la capa: `overlays/firmware-extended/01-system-utils/README.md`.
- Prueba: `overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  (comprobaciones de enlace contra el rootfs original y ejecución de `qemu-aarch64`, sin necesidad de impresora).

## El error (#632) {#the-bug-632}

El firmware incluye OpenSSL 3.2.1. Su rootfs solo tiene `libcrypto.so.3`: no hay `libcrypto.so.1.1` en ningún lugar del rootfs original (verificado al extraer el firmware original `U1_2.1.2.159` con `scripts/extract_squashfs.sh`).

El binario rsync que la capa instalaba anteriormente procedía del archivo tar precompilado CentOS 8 aarch64 de `download.samba.org` (`rsync-3.2.7.tar.gz`, SHA-256 `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`). CentOS 8 incluye OpenSSL 1.1, por lo que ese binario se compiló contra OpenSSL 1.1:

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

y registra el requisito de versión `OPENSSL_1_1_0`. En la impresora falló exactamente como se informó en #632:

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

y después de enlazar simbólicamente `libcrypto.so` a `libcrypto.so.1.1`:

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

El enlace simbólico no puede ayudar: los símbolos versionados que necesita el binario no existen en OpenSSL 3. No hay un rsync aarch64 precompilado en `download.samba.org` compilado contra OpenSSL 3 (las únicas compilaciones más recientes allí son x86_64/macOS/Cygwin), por lo que cambiar la URL de descarga no puede corregirlo: hay que compilar el binario.

## Comportamiento después de la corrección {#behaviour-after-the-fix}

`rsync_install.sh` descarga el archivo tar de **código fuente** original (`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`, SHA-256 `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e`, coincide con el hash que el proyecto original publica para el archivo de la versión `v3.2.9`), lo guarda en caché como `rsync-src-3.2.9.tar.gz` (distinto de la entrada `rsync-3.2.7.tar.gz` del antiguo binario precompilado) y lo compila de forma cruzada con la cadena de herramientas aarch64 del repositorio contra los archivos de desarrollo arm64 de OpenSSL 3 de la imagen de compilación (`libssl-dev:arm64`, ya instalado por `.github/dev/Dockerfile`).

Tres invariantes (todos exigidos por el script o la prueba):

1. **El binario enlaza con el OpenSSL incluido en el firmware.** El binario
   compilado registra `NEEDED libcrypto.so.3` (más solo `libc.so.6`) y el requisito de versión `OPENSSL_3.0.0`, que proporciona el `libcrypto.so.3` original (OpenSSL 3.2.1). El instalador rechaza instalar un binario que no enlace `libcrypto.so.3` o que aún enlace `libcrypto.so.1.1`, de modo que un cambio futuro del entorno haga fallar la compilación en lugar de distribuir un binario que no puede arrancar.
2. **Ninguna otra biblioteca puede incorporarse desde el host de compilación.** Cada
   biblioteca opcional que el firmware no incluye (xxhash, zstd, lz4, ACL, xattrs) se desactiva explícitamente durante la configuración y se seleccionan popt y zlib incluidos mediante `--with-included-popt --with-included-zlib`, para que la compilación nunca enlace `libpopt` o `libz` dinámicos del host. El antiguo binario precompilado tampoco enlazaba ninguno de ellos, por lo que el conjunto de funciones no cambia: `rsync --version` informa `openssl-crypto` y la lista de sumas `md5 md4 sha1 none`, igual que antes.
3. **El binario sigue siendo pequeño y exclusivo del destino.** Se eliminan sus símbolos con
   el `strip` cruzado (la misma convención que `01-v4l2-mpp.sh` de `60-app-camera`) y la comprobación final del rootfs en `create_firmware.sh` rechaza binarios que no sean ARM.

Un detalle de compilación: `libcrypto.so.3` de Debian necesita `libz` y `libzstd` durante el enlace, por lo que la compilación pasa `-Wl,-rpath-link,<multiarch-lib-dir>`. Esa opción solo afecta al enlace: el binario no registra ningún rpath y, en ejecución, se carga el `libcrypto.so.3` propio del firmware (Buildroot), que solo necesita `libc.so.6`.

## Verificación {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary> [old-rsync-binary]` se ejecuta sin impresora: comprueba las entradas `NEEDED`, verifica cada requisito de versión `GLIBC_*` / `OPENSSL_*` contra las bibliotecas del rootfs original, ejecuta `rsync --version` bajo `qemu-aarch64` con el rootfs original como sysroot y realiza una sincronización funcional `rsync -a --checksum` (contenido, enlace simbólico, nueva ejecución limpia). Con el binario antiguo como tercer argumento también ejecuta el control negativo: el binario antiguo debe fallar en el mismo entorno de prueba con el error `libcrypto.so.1.1` de #632, demostrando que el entorno detecta el fallo.
