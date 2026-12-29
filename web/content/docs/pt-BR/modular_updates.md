---
title: "Atualizações modulares separadas de firmware"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Atualizações modulares separadas de firmware {#split-modular-firmware-updates}

ForgeU1 divide atualizações em três camadas. Após gravar a base `.bin`, você pode atualizar recursos estendidos e aplicativos incluídos separadamente pelos [lançamentos do ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Camadas {#layers}

| Camada | Artefato de lançamento | Tamanho típico | Quando é atualizada |
|---|---|---|---|
| Base `.bin` | `U1_<profile>_<version>_upgrade.bin` | ~260 MB | Atualizações do sistema operacional original da Snapmaker, atualizações de kernel/módulos, gravações de MCU ou mudanças em scripts de inicialização inicial/recuperação |
| Camada estendida | `U1_layer_<profile>_<version>.tar.gz` | ~8–15 MB | Interface/backend do Firmware Config, SpoolLink, Gerenciador de filamentos, configurações OpenRFID, Fluidd/Mainsail, trechos nginx, hooks e arquivos Python do Klipper/Moonraker com patches |
| Aplicativos independentes | `U1_apps_manifest_<version>.json` + `extended-pkg` | 2–25 MB cada | `helixscreen`, `octoeverywhere`, `tailscale`, `multiace`, `syncthing` (`v2.2.0`) |

O manifesto só atualiza aplicativos definidos na imagem base instalada. O [Syncthing](syncthing.md) exige o ForgeU1 Base `v1.1.0` ou posterior e o MultiACE exige o perfil `extended-multiace`.

Inicialização principal, SSH (`S50dropbear`), `S49extended-config`, `S49modular-layer`, `extended-module`, `fake-service`, `limits-helper.sh` e scripts de recuperação sempre permanecem na imagem base SquashFS somente leitura e não podem ser sobrescritos por uma camada modular.

## Como funciona {#how-it-works}

1. No Firmware Config (**Visão geral** ou **Atualizações e backup**), clique em **Verificar atualização modular** (usa `[components] fork_upgrade`, padrão `auto`).
   - Se o lançamento incluir `U1_apps_manifest_<version>.json`, `extended-module` verifica o prefixo da URL do repositório, tamanho em bytes e resumo SHA256, valida o nome de host HTTPS de cada entrada contra a definição do pacote base e grava substituições somente de dados em `/oem/modules/extended-pkg/<name>.override`.
   - Se o lançamento incluir `U1_layer_<profile>_<version>.tar.gz` correspondente a `/etc/BUILD_PROFILE` e uma versão mais recente, `extended-module` grava `/run/modular-upgrade/pending-layer.json`.
2. Clique em **Instalar camada estendida modular** para baixar, verificar tamanho e SHA256, extrair com segurança em `/oem/modules/extended/layer-<version>`, verificar `manifest.json` (`profile` e `base_version`), atualizar atomicamente os links simbólicos `active`/`previous` e reiniciar.
3. Na inicialização, `S49modular-layer` executa `extended-module boot-activate` após `S49extended-config` e antes de `S49nginx_conf`, `S50dropbear`, `S60klipper`, `S61moonraker` e `S90lmd`.
   - Montagens bind somente leitura substituem `bind_dirs` e `bind_files`, exceto `etc/nginx/fluidd.d`, que tenta primeiro `overlayfs` gravável em tmpfs (para que `bespok3d-pkg` possa criar links simbólicos `web-location`) e recorre a uma montagem bind somente leitura se `overlayfs` estiver indisponível.
   - `overlay_dirs` (`klippy`, `moonraker`, `origin_printer_data/config`) tentam primeiro `overlayfs` gravável em tmpfs, depois `overlayfs` somente leitura e recorrem a montagens bind somente leitura por arquivo se `overlayfs` estiver indisponível.
4. `S99modular-confirm` consulta em segundo plano (30 tentativas, a cada 3 s, ~90 s no total) e executa `extended-module confirm-boot` quando o Moonraker responde HTTP `200` ou `401` em `http://127.0.0.1:7125/server/info`, o Firmware Config responde HTTP `200` em `http://127.0.0.1:9091/api/enabled` (quando `[web] firmware_config` é `true` e `/oem/printer_data/.fluidd` existe) e o Klipper (`klippy.py`) está em execução. Não exige Klipper `ready` nem verifica `S50nginx` ou `S90lmd`; se outro serviço falhar enquanto essas verificações passam, use **Reverter camada modular** ou `extended-module rollback` manualmente.

## Segurança e recuperação {#safety-and-recovery}

- **Bloqueio por versão base:** As camadas exigem correspondência exata em `/etc/BASE_VERSION`. Se você gravar um `.bin` completo mais recente com outra versão base, `boot-activate` desativa a camada antiga e inicializa normalmente na Base.
- **Proteção contra ciclo de inicialização:** Se duas inicializações consecutivas não alcançarem `confirm-boot`, `S49modular-layer` reverte automaticamente `active` para `previous` (ou desativa a camada para inicializar na Base quando não existir `previous`).
- **Reversão manual:** Clique em **Reverter camada modular** no Firmware Config ou execute `extended-module rollback` por SSH.
- **Recuperação por USB:** `extended-recover.txt` limpa `active`, `.boot-pending` e `/oem/modules/extended-pkg/*.override`. `full-recover.txt` remove `/oem/modules` por completo.
- **Segurança das substituições:** `extended-pkg` nunca executa `source` em arquivos `.override`; interpreta apenas `PKG_VERSION`, `PKG_URL` (`https://`), `PKG_SHA256` (64 caracteres hexadecimais) e `PKG_STRIP_COMPONENTS` (`0` ou `1`).

## Compilar artefatos modulares localmente {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## Desativar atualizações modulares {#disabling-modular-updates}

Defina **Integrações → Atualizações modulares (camada e aplicativos)** como **Desativado** (`[components] modular_updates: false` em `extended2.cfg`).
