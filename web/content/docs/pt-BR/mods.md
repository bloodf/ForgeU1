---
title: "Mods"
---

# Mods {#mods}

`overlays/mods/<name>/` é um espaço para overlays pessoais e experimentais que não fazem parte da compilação mantida `firmware-extended`. Ele permite que quem mantém seu próprio fork ou conjunto de recursos registre esse trabalho em um único diretório de overlays combinável, em vez de manter um fork inteiro separado.

## Nomenclatura {#naming}

Para mods pessoais, use seu nome de usuário do GitHub como nome do diretório, não o recurso que ele adiciona:

```text
overlays/mods/<username>/
```

Isso evita colisões de nomes entre mods pessoais e esclarece quem os mantém. Mods mantidos pelo projeto podem usar o nome de um recurso quando o projeto publica um perfil específico para eles. Atualmente, incluem `devel`, `qemu`, `afc` e `multiace`.

## Adicionar um mod {#adding-a-mod}

1. Crie `overlays/mods/<username>/` com seus próprios overlays numerados
   (`patches/`, `root/`, `scripts/`, `pre-scripts/`), seguindo a mesma estrutura de qualquer outra categoria de overlay — consulte [Estrutura de overlays](development.md#overlay-structure).
2. Compile seu próprio firmware com ele:
   ```bash
   ./dev.sh make build PROFILE=extended-<username>
   ```
3. Mods são combináveis e aplicados na ordem informada, portanto podem ser encadeados
   entre si e com mods mantidos, por exemplo `extended-<username>-devel`.

### Organização dos diretórios {#directory-layout}

Um mod é apenas um diretório de overlays numerados sob seu nome de usuário, como qualquer outra categoria de overlay. Por exemplo, um mod chamado `alice` que adiciona um MOTD personalizado e desativa um serviço original poderia ser assim:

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

Cada diretório numerado (`01-custom-motd/`) é aplicado nesta ordem: primeiro `pre-scripts/`, depois `patches/`, em seguida `root/` é copiado e, por último, `scripts/` é executado. Quando há vários diretórios numerados no mesmo mod, toda essa sequência se repete em ordem numérica.

### Patches {#patches}

Arquivos em `patches/` são diffs unificados (formato `diff -u` / `git diff`), aplicados com `patch -p1` a partir da raiz do firmware. O caminho dentro de `patches/` espelha o caminho no firmware, portanto `patches/etc/init.d/S50motd.patch` aplica um patch a `$ROOTFS_DIR/etc/init.d/S50motd`:

```diff
--- a/etc/init.d/S50motd
+++ b/etc/init.d/S50motd
@@ -1,4 +1,4 @@
 #!/bin/sh
-echo "Welcome to Snapmaker U1"
+echo "Welcome to Snapmaker U1 (alice's build)"
 exit 0
```

Gere um patch a partir do arquivo original (por exemplo, de `./dev.sh make extract`, consulte [Extrair firmware](development.md#extract-firmware)) e reduza-o aos trechos necessários.

### Arquivos raiz {#root-files}

Arquivos em `root/` são copiados sem alteração para o sistema de arquivos raiz do firmware, preservando o caminho e as permissões; por exemplo, `root/etc/motd` se torna `$ROOTFS_DIR/etc/motd`. Use isso para arquivos novos; use `patches/` para modificar arquivos que já existem no firmware original. Certifique-se de que qualquer script de inicialização ou binário já tenha `chmod 755` na árvore `root/` do mod (e esteja registrado assim no commit) antes da cópia — ela não corrige permissões.

### Scripts {#scripts}

Arquivos em `scripts/` (e `pre-scripts/`, executados antes da aplicação de `patches/` e `root/`) são scripts de shell executáveis no ambiente `create_firmware.sh`, que exporta `$ROOTFS_DIR`:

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

Use `scripts/` para o que uma cópia simples ou patch não consegue expressar, como valores conhecidos apenas durante a compilação, download e compilação de uma dependência no rootfs ou uma etapa de instalação de pacote — não para inserir um arquivo estático, que pertence a `root/`.

## Regras {#rules}

- Mods pessoais não são mantidos por este projeto. Mantê-los funcionando
  com o firmware mais recente é responsabilidade do autor do mod.
- Não há garantia de que mods funcionem juntos. Se a combinação de dois mods causar
  problemas, cabe aos mods envolvidos resolvê-los, não a este repositório.
- Mods são excluídos dos lançamentos estáveis por padrão. Os perfis mantidos
  `afc` e `multiace` são distribuídos em lançamentos estáveis e compilações rolling como imagens de firmware experimentais separadas.
- Um mod que atinja maturidade suficiente pode ser promovido para
  `overlays/firmware-extended/` por meio de um PR normal.
