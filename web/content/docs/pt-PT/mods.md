---
title: "Mods"
---

# Mods {#mods}

`overlays/mods/<name>/` é um espaço para overlays pessoais e experimentais que não fazem parte da compilação `firmware-extended` mantida. Permite a quem mantém o seu próprio fork ou conjunto de funcionalidades guardar esse trabalho num único diretório de overlays combináveis, em vez de manter um fork totalmente separado.

## Nomes {#naming}

Para mods pessoais, dê ao diretório o nome do seu utilizador GitHub, não o da funcionalidade adicionada:

```text
overlays/mods/<username>/
```

Isto evita colisões entre nomes de mods pessoais e identifica claramente o responsável. Os mods mantidos pelo projeto podem utilizar o nome de uma funcionalidade quando o projeto publica um perfil específico para estes. Atualmente incluem `devel`, `qemu`, `afc` e `multiace`.

## Adicionar um mod {#adding-a-mod}

1. Crie `overlays/mods/<username>/` com as suas próprias overlays numeradas
   (`patches/`, `root/`, `scripts/`, `pre-scripts/`), seguindo a mesma estrutura de qualquer outra categoria de overlays — consulte [Estrutura de uma overlay](development.md#overlay-structure).
2. Compile o seu próprio firmware com esse mod:
   ```bash
   ./dev.sh make build PROFILE=extended-<username>
   ```
3. Os mods são combináveis e aplicados pela ordem indicada, pelo que podem ser encadeados
   entre si e com mods mantidos, por exemplo `extended-<username>-devel`.

### Organização de diretórios {#directory-layout}

Um mod é um diretório de overlays numeradas sob o seu nome de utilizador, tal como qualquer outra categoria de overlays. Por exemplo, um mod chamado `alice` que adiciona um MOTD personalizado e desativa um serviço original poderia ser assim:

```text
overlays/mods/alice/
└── 01-custom-motd/
    ├── patches/
    │   └── etc/init.d/S50motd.patch
    ├── root/
    │   └── etc/motd
    └── scripts/
        └── 01-install-motd.sh
```

Cada diretório numerado (`01-custom-motd/`) é aplicado por esta ordem: primeiro `pre-scripts/`, depois `patches/`, em seguida `root/` é copiado e, por último, `scripts/` é executado. Com vários diretórios numerados no mesmo mod, toda esta sequência repete-se por ordem numérica.

### Patches {#patches}

Os ficheiros em `patches/` são diffs unificados (formato `diff -u` / `git diff`), aplicados com `patch -p1` a partir da raiz do firmware. O caminho dentro de `patches/` espelha o caminho no firmware, pelo que `patches/etc/init.d/S50motd.patch` aplica um patch a `$ROOTFS_DIR/etc/init.d/S50motd`:

```diff
--- a/etc/init.d/S50motd
+++ b/etc/init.d/S50motd
@@ -1,4 +1,4 @@
 #!/bin/sh
-echo "Welcome to Snapmaker U1"
+echo "Welcome to Snapmaker U1 (alice's build)"
 exit 0
```

Gere um a partir do ficheiro original (por exemplo, de `./dev.sh make extract`; consulte [Extrair o firmware](development.md#extract-firmware)) e reduza-o aos blocos necessários.

### Ficheiros raiz {#root-files}

Os ficheiros em `root/` são copiados tal como estão para o sistema de ficheiros raiz do firmware, preservando o caminho e o modo; por exemplo, `root/etc/motd` torna-se `$ROOTFS_DIR/etc/motd`. Utilize isto para ficheiros novos; utilize `patches/` para modificar ficheiros que já existem no firmware original. Certifique-se de que qualquer script de inicialização ou binário já tem `chmod 755` na árvore `root/` do mod (e que foi submetido assim) antes de ser copiado — a cópia não corrige as permissões.

### Scripts {#scripts}

Os ficheiros em `scripts/` (e `pre-scripts/`, executados antes de serem aplicados `patches/` e `root/`) são scripts de shell executáveis no ambiente `create_firmware.sh`, que exporta `$ROOTFS_DIR`:

```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

echo "Custom build by alice: $(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$ROOTFS_DIR/etc/alice-build-info"
```

Utilize `scripts/` para o que uma simples cópia de ficheiros ou um patch não consegue expressar, por exemplo valores conhecidos apenas na compilação, transferência e compilação de uma dependência no rootfs ou instalação de um pacote — não para colocar um ficheiro estático, que deve ficar em `root/`.

## Regras {#rules}

- Os mods pessoais não são mantidos por este projeto. Mantê-los funcionais
  com o firmware mais recente é da responsabilidade do autor do mod.
- Não há garantia de que os mods funcionem em conjunto. Se a combinação de dois mods causar
  problemas, cabe aos responsáveis pelos mods resolvê-los, não a este repositório.
- Os mods são excluídos dos lançamentos estáveis por predefinição. Os perfis mantidos
  `afc` e `multiace` são incluídos em lançamentos estáveis e compilações rolling como imagens de firmware experimentais separadas.
- Um mod que atinja maturidade suficiente pode ser promovido para
  `overlays/firmware-extended/` através de um PR normal.
