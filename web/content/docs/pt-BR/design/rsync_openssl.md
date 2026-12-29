---
title: "rsync e OpenSSL"
---

# rsync e OpenSSL {#rsync-and-openssl}

Por que o ForgeU1 compila o rsync a partir do código-fonte em vez de distribuir um binário pré-compilado e quais condições a compilação deve preservar.

## Localização {#where-it-lives}

- Instalador: `overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  (compila o rsync 3.2.9 a partir do tarball de código-fonte upstream e instala o binário em `/usr/local/bin/rsync`).
- Notas do overlay: `overlays/firmware-extended/01-system-utils/README.md`.
- Teste: `overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  (verificações de vinculação com o rootfs original + execução de `qemu-aarch64`, sem necessidade de impressora).

## O erro (#632) {#the-bug-632}

O firmware inclui OpenSSL 3.2.1. Seu rootfs tem apenas `libcrypto.so.3` — não há `libcrypto.so.1.1` em nenhum lugar do rootfs original (verificado pela extração do firmware original `U1_2.1.2.159` com `scripts/extract_squashfs.sh`).

O binário rsync que o overlay instalava vinha do tarball aarch64 pré-compilado para CentOS 8 em `download.samba.org` (`rsync-3.2.7.tar.gz`, SHA-256 `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`). O CentOS 8 inclui OpenSSL 1.1, portanto esse binário foi compilado com OpenSSL 1.1:

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

e registra o requisito de versão `OPENSSL_1_1_0`. Na impressora, falhou exatamente como relatado em #632:

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

e após criar um link simbólico de `libcrypto.so` para `libcrypto.so.1.1`:

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

O link simbólico não resolve: os símbolos versionados que o binário exige não existem no OpenSSL 3. Não há rsync aarch64 pré-compilado em `download.samba.org` com OpenSSL 3 (as únicas compilações mais novas ali são x86_64/macOS/Cygwin), portanto trocar a URL de download não resolve — é necessário compilar o binário.

## Comportamento após a correção {#behaviour-after-the-fix}

`rsync_install.sh` baixa o tarball de **código-fonte** upstream (`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`, SHA-256 `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e` — coincide com o hash publicado pelo projeto original para o tarball da versão `v3.2.9`), armazena-o em cache como `rsync-src-3.2.9.tar.gz` (distinto da entrada de cache pré-compilada antiga `rsync-3.2.7.tar.gz`) e o compila de forma cruzada com a cadeia de ferramentas aarch64 do repositório usando os arquivos de desenvolvimento arm64 do OpenSSL 3 da imagem de compilação (`libssl-dev:arm64`, já instalado por `.github/dev/Dockerfile`).

Três invariantes (todas impostas pelo script ou pelo teste):

1. **O binário é vinculado ao OpenSSL incluído no firmware.** O binário
   compilado registra `NEEDED libcrypto.so.3` (além de apenas `libc.so.6`) e o requisito de versão `OPENSSL_3.0.0`, fornecido pelo `libcrypto.so.3` original (OpenSSL 3.2.1). O instalador se recusa a instalar um binário que não esteja vinculado a `libcrypto.so.3` ou que ainda esteja vinculado a `libcrypto.so.1.1`, portanto uma mudança futura no ambiente faz a compilação falhar em vez de distribuir um binário que não inicia.
2. **Nenhuma outra biblioteca pode entrar do host de compilação.** Cada
   biblioteca opcional que o firmware não inclui (xxhash, zstd, lz4, ACLs, xattrs) é explicitamente desativada na configuração, e popt e zlib incluídos são selecionados com `--with-included-popt --with-included-zlib` para que a compilação nunca vincule `libpopt` ou `libz` dinâmicos do host. O binário pré-compilado antigo também não vinculava nenhuma delas, portanto o conjunto de recursos permanece inalterado: `rsync --version` informa `openssl-crypto` e a lista de somas `md5 md4 sha1 none`, como antes.
3. **O binário permanece pequeno e exclusivo do destino.** Seus símbolos são removidos com
   o `strip` cruzado (mesma convenção de `01-v4l2-mpp.sh` de `60-app-camera`), e a verificação final do rootfs em `create_firmware.sh` rejeita binários não ARM.

Um detalhe da compilação: o próprio `libcrypto.so.3` do Debian precisa de `libz` e `libzstd` na vinculação, portanto a compilação passa `-Wl,-rpath-link,<multiarch-lib-dir>`. Essa opção é usada somente na vinculação — o binário não registra rpath e, em execução, o próprio `libcrypto.so.3` (Buildroot) do firmware é carregado, exigindo apenas `libc.so.6`.

## Verificação {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary> [old-rsync-binary]` executa sem impressora: verifica as entradas `NEEDED`, compara cada requisito de versão `GLIBC_*` / `OPENSSL_*` com as bibliotecas do rootfs original, executa `rsync --version` sob `qemu-aarch64` com o rootfs original como sysroot e faz uma sincronização funcional `rsync -a --checksum` (conteúdo, link simbólico, nova execução limpa). Com o binário antigo como terceiro argumento, também executa o controle negativo: o binário antigo deve falhar no mesmo ambiente com o erro `libcrypto.so.1.1` de #632, demonstrando que o ambiente detecta o erro.
