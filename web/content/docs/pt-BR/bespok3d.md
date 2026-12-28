---
title: "Plugins Bespok3d"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Plugins Bespok3d {#bespok3d-plugins}

ForgeU1 inclui `bespok3d-pkg`, um gerenciador de pacotes GPL-3.0 desenvolvido independentemente que permite explorar e instalar plugins `.b3` compatíveis da comunidade do catálogo [Bespok3d](https://github.com/Bespok3d) sem sair do Firmware Config.

O formato e o índice `.b3` são mantidos pelos colaboradores do Bespok3d sob `AGPL-3.0-or-later`. Nenhum código-fonte Bespok3d ou arquivo `.b3` está incluído no ForgeU1; os pacotes são baixados sob demanda por HTTPS pela impressora.

## Como funciona no ForgeU1 {#how-it-works-on-forgeu1}

Abra **Atualizações e plugins** no [Firmware Config](firmware_config.md) e selecione a seção **Bespok3d**:

1. Clique em **Atualizar catálogo** para buscar `index.json` de `Bespok3d/main-index`.
2. Explore entradas marcadas como **Compatível**, como `panda-pwr`, `u1-audio` ou `layer-intervalometer`.
3. Instale, atualize, controle serviços (`start`, `stop`, `restart`) ou desinstale diretamente pela interface web.

ForgeU1 mantém `S90lmd` original intacto e executa serviços de plugins em segundo plano sob `S99bespok3d-plugins` com limite de memória de cgroup `96M` e supervisão opcional `fake-service`.

## Proteções contra conflitos e verificação {#conflict-guards-and-verification}

Antes de instalar qualquer arquivo `.b3`, `bespok3d-pkg`:

- Recusa plugins já integrados ao ForgeU1 (incluindo `fluidd`, `mainsail`, `camera-hw-accel`, `remote-screen`, `spoolman`, `tailscale`, `octoeverywhere`, `pushraker`, `moonraker-auth`, `afc-lite`, `panda-breath`, `timelapse`, `u1-base-*` e `rfid-*`).
- Recusa diffs `install.instrument`, posicionamentos `kernel-module` e colisões de arquivos com caminhos não pertencentes ao pacote.
- Rejeita URLs que não sejam HTTPS, arquivos grandes demais (`> 48 MB`), caminhos absolutos, travessia `..`, links simbólicos ZIP e arquivos não listados em `manifest.json["files"]` (exceto `manifest.json` e `manifest.json.sig`).
- Verifica o resumo de detecção de alterações `fingerprint` do catálogo (quando presente) e cada entrada `sha256` listada em `manifest.json["files"]`. Assinaturas GPG destacadas (`manifest.json.sig`) ainda não são verificadas.

Cada arquivo instalado e descritor de serviço é registrado em `/oem/bespok3d/installed/<name>.json` para que a desinstalação remova todos os links simbólicos e descritores criados.

## Requisito de camada modular ativa e verificações nginx {#active-modular-layer-requirement-and-nginx-checks}

- **Sobreposições rootfs graváveis:** Posicionamentos destinados a `/etc/nginx/fluidd.d` (`web-location`), `/home/lava/klipper/klippy/extras` (`klipper-extra`) ou `/home/lava/moonraker/moonraker/components` (`moonraker-component`) exigem uma [camada estendida modular](modular_updates.md) ativa para que `extended-module boot-activate` monte esses diretórios com `overlayfs` gravável em tmpfs. Em uma inicialização da base SquashFS sem camada modular ativa, esses diretórios permanecem somente leitura e `bespok3d-pkg` recusa a instalação na verificação prévia de gravação.
- **Validação nginx:** `bespok3d-pkg` valida a configuração nginx com `nginx -t` na instalação e atualização (revertendo em caso de erro) e durante `S49zbespok3d-relink` na inicialização (criando `/var/log/nginx` e `/var/cache/nginx` se ausentes e desvinculando trechos `bespok3d-*` se a validação falhar para que `S50nginx` possa iniciar). Não recarrega automaticamente um `nginx` em execução após instalar ou desinstalar; recarregue `S50nginx` ou reinicie para ativar rotas novas ou removidas.

## Configuração {#configuration}

Ative ou desative o suporte a plugins Bespok3d em **Configurações → Integrações → Plugins Bespok3d (.b3)** ou em `extended2.cfg`:

```ini
[components]
bespok3d_plugins: true
```

Comandos CLI na impressora:

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
