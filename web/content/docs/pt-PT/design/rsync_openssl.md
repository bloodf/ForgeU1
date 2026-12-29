---
title: "rsync e OpenSSL"
---

# rsync e OpenSSL {#rsync-and-openssl}

Porque é que o ForgeU1 compila o rsync a partir do código-fonte em vez de distribuir um binário pré-compilado e o que a compilação tem de garantir.

## Localização {#where-it-lives}

- Instalador: `overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  (compila o rsync 3.2.9 a partir do tarball de código-fonte upstream e instala o binário em `/usr/local/bin/rsync`).
- Notas da overlay: `overlays/firmware-extended/01-system-utils/README.md`.
- Teste: `overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  (verificações de ligação face ao rootfs original + execução de `qemu-aarch64`, sem necessidade de impressora).

## O erro (#632) {#the-bug-632}

O firmware inclui OpenSSL 3.2.1. O seu rootfs contém apenas `libcrypto.so.3` — não existe `libcrypto.so.1.1` em lado nenhum do rootfs original (verificado extraindo o firmware original `U1_2.1.2.159` com `scripts/extract_squashfs.sh`).

O binário rsync anteriormente instalado pela overlay vinha do tarball aarch64 pré-compilado para CentOS 8 em `download.samba.org` (`rsync-3.2.7.tar.gz`, SHA-256 `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`). O CentOS 8 inclui OpenSSL 1.1, pelo que esse binário foi compilado com OpenSSL 1.1:

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

e regista o requisito de versão `OPENSSL_1_1_0`. Na impressora falhou exatamente como relatado em #632:

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

e após criar uma ligação simbólica de `libcrypto.so` para `libcrypto.so.1.1`:

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

A ligação simbólica não resolve: os símbolos versionados necessários ao binário não existem no OpenSSL 3. Não existe em `download.samba.org` um rsync aarch64 pré-compilado com OpenSSL 3 (as únicas compilações mais recentes aí são para x86_64/macOS/Cygwin), pelo que alterar o URL de transferência não resolve — é necessário compilar o binário.

## Comportamento após a correção {#behaviour-after-the-fix}

`rsync_install.sh` descarrega o tarball de **código-fonte** upstream (`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`, SHA-256 `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e` — coincide com o hash publicado pelo projeto original para o tarball da versão `v3.2.9`), guarda-o em cache como `rsync-src-3.2.9.tar.gz` (diferente da antiga entrada de cache pré-compilada `rsync-3.2.7.tar.gz`) e compila-o de forma cruzada com a cadeia de ferramentas aarch64 do repositório, utilizando os ficheiros de desenvolvimento arm64 OpenSSL 3 da imagem de compilação (`libssl-dev:arm64`, já instalado por `.github/dev/Dockerfile`).

Três invariantes (todos impostos pelo script ou pelo teste):

1. **O binário liga-se ao OpenSSL incluído no firmware.** O binário
   compilado regista `NEEDED libcrypto.so.3` (mais apenas `libc.so.6`) e o requisito de versão `OPENSSL_3.0.0`, disponibilizado pelo `libcrypto.so.3` original (OpenSSL 3.2.1). O instalador recusa instalar um binário que não esteja ligado a `libcrypto.so.3` ou que continue ligado a `libcrypto.so.1.1`, para que uma futura alteração do ambiente faça falhar a compilação em vez de distribuir um binário que não consegue iniciar.
2. **Nenhuma outra biblioteca pode entrar a partir do anfitrião de compilação.** Cada
   biblioteca opcional que o firmware não inclui (xxhash, zstd, lz4, ACL, xattrs) é explicitamente desativada na configuração, e o popt e o zlib incluídos são selecionados com `--with-included-popt --with-included-zlib` para que a compilação nunca se ligue aos `libpopt` ou `libz` dinâmicos do anfitrião. O binário pré-compilado anterior também não se ligava a nenhuma delas, pelo que as funcionalidades permanecem inalteradas: `rsync --version` comunica `openssl-crypto` e a lista de somas `md5 md4 sha1 none`, como anteriormente.
3. **O binário mantém-se pequeno e exclusivo para o destino.** É reduzido com o
   `strip` cruzado (mesma convenção que `01-v4l2-mpp.sh` de `60-app-camera`) e a verificação final do rootfs em `create_firmware.sh` rejeita binários que não sejam ARM.

Um detalhe da compilação: o próprio `libcrypto.so.3` do Debian precisa de `libz` e `libzstd` durante a ligação, pelo que a compilação passa `-Wl,-rpath-link,<multiarch-lib-dir>`. Essa opção aplica-se apenas durante a ligação — o binário não regista rpath e, na execução, é carregado o `libcrypto.so.3` do próprio firmware (Buildroot), que apenas precisa de `libc.so.6`.

## Verificação {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary> [old-rsync-binary]` é executado sem impressora: verifica as entradas `NEEDED`, verifica cada requisito de versão `GLIBC_*` / `OPENSSL_*` face às bibliotecas do rootfs original, executa `rsync --version` em `qemu-aarch64` com o rootfs original como sysroot e faz uma sincronização funcional `rsync -a --checksum` (conteúdo, ligação simbólica, nova execução limpa). Com o binário antigo como terceiro argumento, executa também o controlo negativo: o binário antigo tem de falhar no mesmo ambiente de teste com o erro `libcrypto.so.1.1` de #632, provando que o teste deteta o erro.
