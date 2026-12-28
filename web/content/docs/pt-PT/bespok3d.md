---
title: "Plugins Bespok3d"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Plugins Bespok3d {#bespok3d-plugins}

O ForgeU1 inclui `bespok3d-pkg`, um gestor de pacotes GPL-3.0 desenvolvido de forma independente que permite consultar e instalar plugins comunitários `.b3` compatíveis do catálogo [Bespok3d](https://github.com/Bespok3d) sem sair do Firmware Config.

O formato e o índice `.b3` são mantidos pelos contribuidores do Bespok3d sob `AGPL-3.0-or-later`. Nenhum código-fonte Bespok3d nem arquivo `.b3` está incluído no ForgeU1; os pacotes são transferidos pela impressora quando necessário através de HTTPS.

## Como funciona no ForgeU1 {#how-it-works-on-forgeu1}

Abra **Atualizações e plugins** no [Firmware Config](firmware_config.md) e selecione a secção **Bespok3d**:

1. Clique em **Atualizar catálogo** para obter `index.json` de `Bespok3d/main-index`.
2. Consulte entradas marcadas como **Compatível**, como `panda-pwr`, `u1-audio` ou `layer-intervalometer`.
3. Instale, atualize, controle serviços (`start`, `stop`, `restart`) ou desinstale diretamente a partir da interface Web.

O ForgeU1 mantém o `S90lmd` original intacto e executa serviços de plugins em segundo plano sob `S99bespok3d-plugins`, com um limite de memória cgroup `96M` e supervisão opcional `fake-service`.

## Proteções contra conflitos e verificação {#conflict-guards-and-verification}

Antes de instalar qualquer arquivo `.b3`, `bespok3d-pkg`:

- Recusa plugins já integrados no ForgeU1 (incluindo `fluidd`, `mainsail`, `camera-hw-accel`, `remote-screen`, `spoolman`, `tailscale`, `octoeverywhere`, `pushraker`, `moonraker-auth`, `afc-lite`, `panda-breath`, `timelapse`, `u1-base-*` e `rfid-*`).
- Recusa diferenças `install.instrument`, colocações `kernel-module` e colisões de ficheiros com caminhos que não lhe pertencem.
- Rejeita URL que não sejam HTTPS, arquivos demasiado grandes (`> 48 MB`), caminhos absolutos, travessia `..`, ligações simbólicas ZIP e ficheiros não listados em `manifest.json["files"]` (exceto `manifest.json` e `manifest.json.sig`).
- Verifica o resumo de deteção de alterações `fingerprint` do catálogo (quando presente) e verifica cada entrada `sha256` listada em `manifest.json["files"]`. As assinaturas GPG separadas (`manifest.json.sig`) ainda não são verificadas.

Cada ficheiro instalado e descritor de serviço é registado em `/oem/bespok3d/installed/<name>.json` para que a desinstalação remova corretamente todas as ligações simbólicas e descritores colocados.

## Requisito de camada modular ativa e verificações nginx {#active-modular-layer-requirement-and-nginx-checks}

- **Sobreposições rootfs graváveis:** As colocações destinadas a `/etc/nginx/fluidd.d` (`web-location`), `/home/lava/klipper/klippy/extras` (`klipper-extra`) ou `/home/lava/moonraker/moonraker/components` (`moonraker-component`) exigem uma [camada alargada modular](modular_updates.md) ativa para que `extended-module boot-activate` monte esses diretórios com um `overlayfs` gravável suportado por tmpfs. Num arranque pela base SquashFS sem camada modular ativa, esses diretórios permanecem só de leitura e `bespok3d-pkg` recusa a instalação durante a verificação prévia de escrita.
- **Validação nginx:** `bespok3d-pkg` valida a configuração nginx com `nginx -t` na instalação e atualização (revertendo em caso de erro) e durante `S49zbespok3d-relink` no arranque (criando `/var/log/nginx` e `/var/cache/nginx` se faltarem e removendo as ligações de excertos `bespok3d-*` se a validação falhar para que `S50nginx` possa iniciar). Não recarrega automaticamente um `nginx` em execução após instalação ou desinstalação; recarregue `S50nginx` ou reinicie para ativar rotas novas ou removidas.

## Configuração {#configuration}

Ative ou desative o suporte de plugins Bespok3d em **Definições → Integrações → Plugins Bespok3d (.b3)** ou em `extended2.cfg`:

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
