---
title: "Canais de atualização de firmware"
---

# Canais de atualização de firmware {#firmware-upgrade-channels}

ForgeU1 atualiza diretamente dos lançamentos do [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) no GitHub pelo Firmware Config e bloqueia verificações OTA da Snapmaker original e de `paxx12`.

## Atualizações pelos lançamentos do ForgeU1 no GitHub {#forgeu1-github-releases-updates}

Toda compilação de `bloodf/ForgeU1` (local, pull request, contínua e lançamento) incorpora `https://github.com/bloodf/ForgeU1` em `/etc/FIRMWARE_SOURCE_URL`, omite `/etc/FIRMWARE_UPGRADE_URL` e recusa URLs de espelho `paxx12` originais na compilação (`01_store_version.sh`) e na inicialização (`10-firmware-imposter.sh`). Impressoras existentes gravadas com a URL de origem legada `bloodf/SnapmakerU1-Extended-Firmware` ainda podem baixar arquivos de lançamento verificados de `bloodf/ForgeU1`.

Configure o canal em **Integrações → Canal de atualização de firmware** no Firmware Config, armazenado em `extended/extended2.cfg`:

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto** (padrão) — verifica `rolling` quando `/etc/FULLVERSION` contém `-develop-`, e `stable` em compilações de lançamento.
- **stable** — consulta `https://api.github.com/repos/<owner>/<repo>/releases/latest` para a compilação mais recente que não seja pré-lançamento.
- **testing** — consulta `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` e escolhe o lançamento mais recente que não seja rascunho, exceto `rolling`.
- **rolling** — consulta `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` para a compilação contínua `develop`.
- **none** — desativa as verificações de atualização do ForgeU1 e oculta **Verificar atualização de firmware**.

Este atualizador é executado pelo Firmware Config (`fork-firmware-upgrade.py`) usando `/usr/local/bin/curl` (quando instalado) com `--proto =https --proto-redir =https` e não requer Snapmaker Cloud nem reinicialização ao mudar de canal:

1. **Verificar atualização de firmware** lê `/etc/FIRMWARE_SOURCE_URL`, `/etc/BUILD_PROFILE` (`extended`, `extended-afc` ou `extended-multiace`) e `/etc/FULLVERSION`, identifica o arquivo `U1_<profile>_*_upgrade.bin` do perfil atual, verifica se a URL de download corresponde ao prefixo `bloodf/ForgeU1` permitido (ou ao prefixo do repositório GitHub configurado no dispositivo), interpreta seu tamanho em bytes e resumo SHA256 da tabela `## Checksums` nas notas de lançamento, compara a versão do lançamento com `/etc/FULLVERSION` e grava `/run/fork-upgrade/pending.json` (em um diretório com modo `0700`) quando há atualização disponível.
2. **Instalar atualização de firmware** aparece quando `/run/fork-upgrade/pending.json` está presente, verifica se `pending.json` corresponde a `/etc/BUILD_PROFILE` e ao prefixo `releases/download/` do repositório permitido em `github.com`, baixa o arquivo `.bin` correspondente somente por HTTPS, verifica o tamanho exato em bytes e o resumo SHA256 contra os metadados do lançamento verificado (removendo o arquivo temporário e interrompendo em caso de divergência) e executa `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`.

O Firmware Config e a API de atualização da tela sensível ao toque exibem os parágrafos e os itens de lista de `## Notice` antes das alterações da versão. Leia esses avisos antes de instalar uma imagem base ou uma camada modular.

Nas versões que mantêm a ação antiga **Instalar atualização de firmware**, a impressora verifica a URL de download salva antes de executar `curl`. Ela só aceita arquivos de versões disponíveis por HTTPS no repositório do GitHub indicado em `/etc/FIRMWARE_SOURCE_URL`. Se o arquivo de configuração não existir, a impressora usa `bloodf/ForgeU1`.

Tanto `firmware-upgrade-install` quanto `fork-firmware-upgrade-install` definem `block_while_printing: true` para que o Firmware Config recuse iniciar uma atualização enquanto houver impressão ativa.

Consulte [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware) para a implementação.

Para atualizações menores de ~8–15 MB sem regravar a imagem `.bin` completa, consulte [Atualizações modulares separadas de firmware](modular_updates.md).

## Firmware dos MCUs {#mcu-firmware}

O firmware original grava o MCU principal e todos os MCUs das cabeças de impressão em cada atualização. Quando **Integrações → Ignorar gravação de MCUs atualizados** está ativado (`[components] skip_current_mcu_flash: true` em `extended/extended2.cfg`), `systemUpgrade.sh` primeiro lê a versão em execução de cada MCU e ignora os que já executam a versão do arquivo de atualização. Isso acelera atualizações entre compilações da mesma base original, mas ainda grava MCUs que diferem ou não podem ser lidos.

Por padrão (`skip_current_mcu_flash: false`), `systemUpgrade.sh` grava todos os MCUs como o firmware original.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

A atualização é realizada pelo firmware a partir do qual se atualiza, portanto ativar a opção entra em vigor a partir da próxima atualização de firmware.

Consulte [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu) para a implementação.

## Endpoint OTA da interface da tela sensível ao toque {#touchscreen-gui-ota-endpoint}

O firmware original consulta periodicamente `https://id.snapmaker.com/api/device/firmware/latest` sobre novas compilações enquanto conectado à Snapmaker Cloud.

ForgeU1 redireciona verificações de atualização `unisrv` por `libfirmware-imposter.so` (`10-firmware-imposter.sh`) para `https://forgeu1.vercel.app/api/device/firmware/latest` (a menos que `[components] fork_upgrade` seja `none`), enviando apenas parâmetros de compilação não pessoais: `channel`, `version`, `fullversion` (Base `/etc/FULLVERSION`), `build_version` e `build_profile`. `libfirmware-imposter.so` remove o cabeçalho `Authorization` tanto da solicitação `/latest` reescrita quanto de solicitações posteriores à mesma origem (como `/api/device/firmware/upgrade_desc` e `/api/device/firmware/current`).

ForgeU1 omite `/etc/FIRMWARE_UPGRADE_URL`, oculta `components.upgrade` legado no Firmware Config e rejeita URLs de espelho `paxx12` / `snapmakeru1-extended-firmware.pages.dev` tanto na compilação quanto na inicialização.
