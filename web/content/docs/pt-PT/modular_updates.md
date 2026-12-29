---
title: "Atualizações modulares divididas de firmware"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Atualizações modulares divididas de firmware {#split-modular-firmware-updates}

O ForgeU1 divide as atualizações em três camadas. Depois de instalar a base `.bin`, pode atualizar funcionalidades alargadas e aplicações incluídas separadamente a partir dos [lançamentos ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Camadas {#layers}

| Camada | Artefacto de lançamento | Tamanho típico | Quando é atualizada |
|---|---|---|---|
| Base `.bin` | `U1_<profile>_<version>_upgrade.bin` | ~260 MB | Atualizações do sistema operativo original Snapmaker, atualizações de kernel/módulos, instalações em MCU ou alterações aos scripts de arranque inicial/recuperação |
| Camada alargada | `U1_layer_<profile>_<version>.tar.gz` | ~8–15 MB | Interface/backend Firmware Config, SpoolLink, Gestor de filamentos, configurações OpenRFID, Fluidd/Mainsail, excertos nginx, rotinas e ficheiros Python Klipper/Moonraker corrigidos |
| Aplicações autónomas | `U1_apps_manifest_<version>.json` + `extended-pkg` | 2–25 MB cada | `helixscreen`, `octoeverywhere`, `tailscale`, `multiace`, `syncthing` (`v2.2.0`) |

O manifesto só atualiza aplicações definidas na imagem base instalada. O [Syncthing](syncthing.md) requer o ForgeU1 Base `v1.1.0` ou posterior e o MultiACE requer o perfil `extended-multiace`.

O arranque principal, SSH (`S50dropbear`), `S49extended-config`, `S49modular-layer`, `extended-module`, `fake-service`, `limits-helper.sh` e os scripts de recuperação permanecem sempre na imagem base SquashFS só de leitura e não podem ser substituídos por uma camada modular.

## Como funciona {#how-it-works}

1. No Firmware Config (**Visão geral** ou **Atualizações e cópia de segurança**), clique em **Procurar atualização modular** (usa `[components] fork_upgrade`, predefinição `auto`).
   - Se o lançamento incluir `U1_apps_manifest_<version>.json`, `extended-module` verifica o prefixo do URL do repositório, o tamanho em bytes e o resumo SHA256, valida o nome de anfitrião HTTPS de cada entrada face à definição do pacote base e escreve substituições apenas de dados em `/oem/modules/extended-pkg/<name>.override`.
   - Se o lançamento incluir `U1_layer_<profile>_<version>.tar.gz` correspondente a `/etc/BUILD_PROFILE` e uma versão mais recente, `extended-module` escreve `/run/modular-upgrade/pending-layer.json`.
2. Clique em **Instalar camada alargada modular** para transferir, verificar o tamanho e SHA256, extrair em segurança para `/oem/modules/extended/layer-<version>`, verificar `manifest.json` (`profile` e `base_version`), atualizar atomicamente as ligações simbólicas `active`/`previous` e reiniciar.
3. No arranque, `S49modular-layer` executa `extended-module boot-activate` depois de `S49extended-config` e antes de `S49nginx_conf`, `S50dropbear`, `S60klipper`, `S61moonraker` e `S90lmd`.
   - Montagens bind só de leitura substituem `bind_dirs` e `bind_files`, exceto `etc/nginx/fluidd.d`, que tenta primeiro um `overlayfs` gravável suportado por tmpfs (para que `bespok3d-pkg` possa colocar ligações simbólicas `web-location`) e recorre a uma montagem bind só de leitura se `overlayfs` estiver indisponível.
   - `overlay_dirs` (`klippy`, `moonraker`, `origin_printer_data/config`) tenta primeiro `overlayfs` gravável suportado por tmpfs, depois `overlayfs` só de leitura e recorre a montagens bind só de leitura por ficheiro se `overlayfs` estiver indisponível.
4. `S99modular-confirm` verifica em segundo plano (30 tentativas, com 3 s de intervalo, ~90 s no total) e executa `extended-module confirm-boot` assim que o Moonraker responder HTTP `200` ou `401` em `http://127.0.0.1:7125/server/info`, o Firmware Config responder HTTP `200` em `http://127.0.0.1:9091/api/enabled` (quando `[web] firmware_config` for `true` e `/oem/printer_data/.fluidd` existir) e o Klipper (`klippy.py`) estiver em execução. Não exige Klipper `ready` nem verifica `S50nginx` ou `S90lmd`; se outro serviço falhar enquanto essas verificações forem bem-sucedidas, use **Reverter camada modular** ou `extended-module rollback` manualmente.

## Segurança e recuperação {#safety-and-recovery}

- **Bloqueio da versão base:** As camadas exigem correspondência exata em `/etc/BASE_VERSION`. Se instalar um `.bin` completo mais recente com uma versão base diferente, `boot-activate` desativa a camada antiga e arranca diretamente na base.
- **Proteção contra ciclos de arranque:** Se dois arranques consecutivos não atingirem `confirm-boot`, `S49modular-layer` reverte automaticamente `active` para `previous` (ou desativa a camada para arrancar na base quando `previous` não existe).
- **Reversão manual:** Clique em **Reverter camada modular** no Firmware Config ou execute `extended-module rollback` por SSH.
- **Recuperação por USB:** `extended-recover.txt` limpa `active`, `.boot-pending` e `/oem/modules/extended-pkg/*.override`. `full-recover.txt` remove `/oem/modules` por completo.
- **Segurança das substituições:** `extended-pkg` nunca executa `source` em ficheiros `.override`; apenas interpreta `PKG_VERSION`, `PKG_URL` (`https://`), `PKG_SHA256` (64 caracteres hexadecimais) e `PKG_STRIP_COMPONENTS` (`0` ou `1`).

## Compilar artefactos modulares localmente {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## Desativar atualizações modulares {#disabling-modular-updates}

Defina **Integrações → Atualizações modulares (camada e aplicações)** como **Desativado** (`[components] modular_updates: false` em `extended2.cfg`).
