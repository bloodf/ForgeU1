---
title: "Canais de atualização de firmware"
---

# Canais de atualização de firmware {#firmware-upgrade-channels}

O ForgeU1 atualiza diretamente a partir dos lançamentos GitHub de [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) através do Firmware Config e bloqueia verificações OTA da Snapmaker e de `paxx12` originais.

## Atualizações dos lançamentos ForgeU1 no GitHub {#forgeu1-github-releases-updates}

Cada compilação de `bloodf/ForgeU1` (local, pull request, contínua e lançamento) inclui `https://github.com/bloodf/ForgeU1` em `/etc/FIRMWARE_SOURCE_URL`, omite `/etc/FIRMWARE_UPGRADE_URL` e recusa URL de espelho `paxx12` originais durante a compilação (`01_store_version.sh`) e no arranque (`10-firmware-imposter.sh`). As impressoras existentes instaladas com o URL de origem antigo `bloodf/SnapmakerU1-Extended-Firmware` ainda podem transferir ficheiros de lançamento verificados de `bloodf/ForgeU1`.

Configure o canal em **Integrações → Canal de atualização de firmware** no Firmware Config, guardado em `extended/extended2.cfg`:

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto** (predefinição) — verifica `rolling` quando `/etc/FULLVERSION` contém `-develop-` e `stable` nas compilações de lançamento.
- **stable** — consulta `https://api.github.com/repos/<owner>/<repo>/releases/latest` para obter a compilação mais recente que não seja pré-lançamento.
- **testing** — consulta `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` e escolhe o lançamento mais recente que não seja rascunho nem `rolling`.
- **rolling** — consulta `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` para obter a compilação contínua `develop`.
- **none** — desativa as verificações de atualização ForgeU1 e oculta **Procurar atualização de firmware**.

Este atualizador é executado a partir do Firmware Config (`fork-firmware-upgrade.py`) usando `/usr/local/bin/curl` (quando instalado) com `--proto =https --proto-redir =https` e não requer Snapmaker Cloud nem reinício ao mudar de canal:

1. **Procurar atualização de firmware** lê `/etc/FIRMWARE_SOURCE_URL`, `/etc/BUILD_PROFILE` (`extended`, `extended-afc` ou `extended-multiace`) e `/etc/FULLVERSION`, identifica o ficheiro `U1_<profile>_*_upgrade.bin` para o perfil atual, verifica se o URL de transferência corresponde ao prefixo `bloodf/ForgeU1` permitido (ou ao prefixo do repositório GitHub configurado no dispositivo), obtém o tamanho em bytes e o resumo SHA256 da tabela `## Checksums` nas notas de lançamento, compara a versão do lançamento com `/etc/FULLVERSION` e escreve `/run/fork-upgrade/pending.json` (num diretório com modo `0700`) quando existe uma atualização disponível.
2. **Instalar atualização de firmware** aparece quando `/run/fork-upgrade/pending.json` está presente, verifica se `pending.json` corresponde a `/etc/BUILD_PROFILE` e ao prefixo `releases/download/` do repositório permitido em `github.com`, transfere o ficheiro `.bin` correspondente apenas por HTTPS, verifica o tamanho exato em bytes e o resumo SHA256 face aos metadados do lançamento verificado (removendo o ficheiro temporário e abortando perante qualquer discrepância) e executa `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`.

O Firmware Config e a API de atualização do ecrã tátil mostram os parágrafos e os itens de lista de `## Notice` antes das alterações da versão. Leia estes avisos antes de instalar uma imagem de base ou uma camada modular.

Nas versões que mantêm a ação antiga **Instalar atualização de firmware**, a impressora verifica o URL de transferência guardado antes de executar `curl`. Só aceita ficheiros de versões disponíveis por HTTPS no repositório do GitHub indicado em `/etc/FIRMWARE_SOURCE_URL`. Se o ficheiro de configuração não existir, a impressora usa `bloodf/ForgeU1`.

Tanto `firmware-upgrade-install` como `fork-firmware-upgrade-install` definem `block_while_printing: true` para que o Firmware Config recuse iniciar uma atualização enquanto uma impressão está ativa.

Consulte [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware) para a implementação.

Para atualizações mais leves de ~8–15 MB sem reinstalar a imagem `.bin` completa, consulte [Atualizações modulares divididas de firmware](modular_updates.md).

## Firmware dos MCU {#mcu-firmware}

O firmware original instala firmware no MCU principal e em todos os MCU das cabeças de impressão em cada atualização. Quando **Integrações → Ignorar instalação em MCU atualizados** está ativado (`[components] skip_current_mcu_flash: true` em `extended/extended2.cfg`), `systemUpgrade.sh` lê primeiro a versão em execução de cada MCU e ignora os que já executam a versão do ficheiro de atualização. Isto acelera as atualizações entre compilações da mesma base original, continuando a instalar firmware nos MCU diferentes ou que não possam ser lidos.

Por predefinição (`skip_current_mcu_flash: false`), `systemUpgrade.sh` instala firmware em todos os MCU de forma idêntica ao firmware original.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

A atualização é executada pelo firmware a partir do qual se atualiza, pelo que ativar a opção só tem efeito a partir da próxima atualização de firmware.

Consulte [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu) para a implementação.

## Endpoint OTA da interface do ecrã tátil {#touchscreen-gui-ota-endpoint}

O firmware original pergunta periodicamente a `https://id.snapmaker.com/api/device/firmware/latest` se está disponível uma nova compilação enquanto existe sessão iniciada na Snapmaker Cloud.

O ForgeU1 redireciona verificações de atualização `unisrv` através de `libfirmware-imposter.so` (`10-firmware-imposter.sh`) para `https://forgeu1.vercel.app/api/device/firmware/latest` (a menos que `[components] fork_upgrade` seja `none`), enviando apenas parâmetros de compilação não pessoais: `channel`, `version`, `fullversion` (Base `/etc/FULLVERSION`), `build_version` e `build_profile`. `libfirmware-imposter.so` remove o cabeçalho `Authorization` tanto no pedido `/latest` reescrito como nos pedidos seguintes para a mesma origem (como `/api/device/firmware/upgrade_desc` e `/api/device/firmware/current`).

O ForgeU1 omite `/etc/FIRMWARE_UPGRADE_URL`, oculta `components.upgrade` antigo no Firmware Config e rejeita URL de espelho `paxx12` / `snapmakeru1-extended-firmware.pages.dev` tanto durante a compilação como no arranque.
