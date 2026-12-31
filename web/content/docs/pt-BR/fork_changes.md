---
title: "Alterações do fork"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Alterações do fork {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1) é um fork `GPL-3.0-or-later` de [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware). Ele combina o firmware original Snapmaker U1 `2.2.0.262` com patches da comunidade e adaptações de `Snapmaker/u1-klipper` e `Snapmaker/u1-moonraker`. O ForgeU1 não é afiliado à Snapmaker.

## Identidade do fork e configuração de compilação {#fork-identity-and-build-configuration}

- **Repositório**: `bloodf/ForgeU1` (renomeado de `bloodf/SnapmakerU1-Extended-Firmware`; avisos em [README.md](../README.md), [RELEASE.md](../RELEASE.md) e [RELEASE.dev.md](../RELEASE.dev.md)).
- **Base original**: `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`, configurada em [vars.mk](../vars.mk)).
- **Esquema de versões**: Os lançamentos seguem o versionamento semântico (`vMAJOR.MINOR.PATCH`, começando em `v1.0.0`, padrão em `FORGEU1_VERSION` em [vars.mk](../vars.mk)) por meio de [`scripts/next_version.sh`](../scripts/next_version.sh) e [`scripts/generate_changelog.py`](../scripts/generate_changelog.py), ignorando tags upstream antigas `*-paxx12-*`. Pré-visualizações rolling manuais usam `v<next>-develop-<sha>`, e pull requests usam `v<next>-pr<num>`. `GET /firmware-config/api/capabilities` mantém `"fork": "bloodf"` e `"codename": "bloodf"` para compatibilidade com `u1control`.
- **Atualizações OTA**: Toda compilação incorpora `https://github.com/bloodf/ForgeU1` (`FORK_SOURCE_URL` em [vars.mk](../vars.mk)) em `/etc/FIRMWARE_SOURCE_URL` e recusa espelhos de atualização upstream `paxx12` durante a compilação e a inicialização. Impressoras existentes gravadas com `bloodf/SnapmakerU1-Extended-Firmware` continuam autorizadas a baixar arquivos de lançamento `bloodf/ForgeU1`. **Firmware Upgrade Channel** no Firmware Config usa `auto` por padrão (`stable` em compilações de lançamento, `rolling` em compilações rolling), suporta `testing` e `none`, verifica o prefixo do repositório, perfil de compilação, tamanho e soma SHA-256 antes da gravação e usa `/usr/local/bin/curl` com redirecionamentos somente HTTPS. A atualização local por USB no [Guia de instalação](install.md) continua disponível.
- **Proteção do Cloudflare Pages**: [`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) é restrito a `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware` para que envios ao fork não executem publicações da documentação upstream.
- **Modelo de sincronização upstream**: Alterações upstream são integradas por `git merge upstream/develop`, mantendo os arquivos de identidade do fork e branches de PRs incorporados sobre os commits upstream.

## ForgeU1 develop {#forgeu1-develop}

- Em `64-app-openrfid`, o OpenRFID reconhece o código de material Creality `01004` como Hyper Stardust PLA. Ele informa `0` na temperatura e no tempo de secagem porque o perfil não especifica dados de secagem.
- O HelixScreen foi atualizado de `1.1.6` para `1.1.7`. A nova versão inclui correções upstream nas telas de input shaper e parafusos da mesa da U1 e impede mover o cabeçote pela tela de movimento durante uma impressão. Se o HelixScreen já estiver instalado, execute **Atualizar HelixScreen** no Firmware Config depois de atualizar o firmware. Não testado em uma U1 física.
- O Pushraker `0.4.10` substitui a `0.4.9`, limita a memória dos modelos de notificação e envia as notificações de arquivos G-code com tempo, peso ou nome fora do comum.

## ForgeU1 1.3.0 {#forgeu1-130}

Instale o arquivo Base `.bin` completo do seu perfil para atualizar o leitor de manifestos do `extended-module`. Esta versão ainda não foi testada em uma U1 física.

- O perfil experimental `extended-multiace` agora usa o multiACE `2.02`. O Firmware Config e o instalador ignoram versões anteriores definidas localmente, como a `2.01.1`. Atualize o pacote separadamente com a impressora ociosa. Ela será reiniciada.
- Em `64-app-openrfid`, o OpenRFID agora reconhece mais 72 IDs de marcas TigerTag (210 ao todo), e o modelo `vendor` exibe os nomes correspondentes. O `unique_id` muda para essas 72 marcas antes desconhecidas, algo relevante para exportadores personalizados.
- O ID de material TigerTag 10222 (MABS) agora é reconhecido e informado como `ABS`. Os demais mapeamentos de materiais não mudam. As temperaturas continuam vindo da etiqueta. MABS e ABS agora têm valores de `unique_id` distintos.
- Em `64-app-openrfid`, `headers` em `[webhook_exporter]` de `openrfid_user.cfg` agora aceita um objeto JSON com nomes e valores de texto, como `headers = {"X-Source": "OpenRFID"}`. Sem cabeçalhos, omita a opção ou use `{}`. Uma opção vazia, `null` ou outro valor inválido impede só esse envio, e o serviço continua ativo. Erros de envio são registrados no log sem a URL.
- Em `64-app-openrfid`, o OpenRFID agora preserva o modo de cor (`MULTI_MODE`) das etiquetas Snapmaker M1, para que gradientes não sejam exibidos como cores segmentadas.
- Em `64-app-openrfid`, o OpenRFID agora informa um subtipo vazio para etiquetas Snapmaker M1 com código de subtipo 0, como o firmware original, em vez de `Reserved`. O `unique_id` não muda.
- No Firmware Config, uma configuração salva é confirmada assim que as configurações são recarregadas, sem esperar consultas mais lentas de status ou de atualizações.

## ForgeU1 1.2.0 {#forgeu1-120}

Instale a imagem Base completa (`.bin`) do seu perfil para atualizar o SSH, os scripts de inicialização, os binários da câmera, o exportador do Prometheus, as ferramentas de HTTPS e o `rsync`. Esta versão ainda não foi testada em uma U1 física.

- `64-app-openrfid` traz o `OpenRFID#40` (o layout OpenTag3D 2.004, para que etiquetas 2.004 não registrem mais um aviso de versão mais nova) e o `OpenRFID#31` (uma atualização do banco de dados TigerTag que adiciona 17 materiais e 20 marcas).
- Os hooks de serviço executados como root (`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`) e a persistência de Wi-Fi (`49-feature-wifi-persistence`) preparam arquivos temporários em `/oem/.hook-tmp` (`0700`), acessível somente ao root e fora dos diretórios pertencentes ao `lava`. Os hooks de câmera fixam uma configuração existente com um hard link antes de copiar os backups `.bak`.
- `S49extended-config` e `S49modular-layer` sincronizam os arquivos padrão com `sync-extended-config`, ignorando caminhos em que `printer_data`, `config`, `extended` ou uma subpasta sejam links simbólicos, e a recuperação pula qualquer entrada `extended.backup.N` existente, inclusive links simbólicos. A restauração de configuração em `firmware-config.py` prepara os arquivos em `/oem/.firmware-config-restore` (`0700`), acessível somente ao root, usa `lchown` e recusa links simbólicos nos destinos de preparação ou de troca. Quando executado como root, `extended-config.py` recusa configurações que sejam links simbólicos e só chama `fchown` em arquivos de lock que ele cria com exclusividade. Também rejeita arquivos não regulares, como FIFOs, ao ler ou bloquear. A CI de pull requests executa `test_extended_config_sync.py`.
- `67-app-monitoring` atualiza o `prometheus-klipper-exporter` para `v0.19.0`, que já traz upstream os coletores da U1, e mantém a validação hexadecimal da cor do filamento do ForgeU1. Ele exporta as demais leituras de uma extrusora mesmo quando `temperature` está ausente ou é `null`, omite campos ausentes e mantém os zeros informados.
- `60-app-camera` descarta os quadros V4L2 excedentes antes da codificação, para que as transmissões da câmera interna mantenham a taxa de quadros solicitada.
- Os scripts de init da tela remota, OpenRFID, nuvem, VPN e exportador Prometheus informam `FAIL` quando o daemon não pode ser iniciado, e o `extended-pkg` informa uma falha quando não consegue remover um pacote.
- `30-feature-ssh` armazena `authorized_keys_root` e `dropbear_ed25519_host_key` em `/oem/dropbear/` (`0700`), acessível somente ao root e fora de `/oem/printer_data/`, que pertence a `lava`. Os arquivos existentes são migrados uma única vez e os links simbólicos antigos de `/root/.ssh/authorized_keys` são redirecionados. `authorized_keys_lava` continua em `/oem/printer_data/dropbear/`. Armazenamentos de chaves que não sejam arquivos regulares, como FIFOs ou diretórios, são recusados para que o `S50dropbear` não trave na inicialização. [Acesso SSH](ssh_access.md) explica como gerar novamente uma chave de host migrada.
- Os hooks de serviço executados como root (`60-app-camera`, `38-feature-spoollink`, `46-feature-u1-apis` e `69-app-helixscreen`) verificam se há links simbólicos nos caminhos de `printer_data` e gravam os arquivos de configuração de forma atômica por meio de arquivos temporários, evitando a sobrescrita por links simbólicos e que um `chown` recursivo escape da árvore.
- O `18_firmware_upgrade.yaml` legado armazena o estado da atualização pendente em `/run/firmware-upgrade` (`0700`), acessível somente ao root, em vez de `/tmp`. O `export-extended-config` cria os backups com o `tarfile` do Python, omitindo hard links entre proprietários diferentes e links simbólicos que apontam para fora de `extended/` e `/usr/local/share/`.
- A CI das pull requests executa `test_init_launch.py`, `test_dropbear_keys.py` (também com o `S50dropbear` original), `test_camera_hooks.py`, `test_fps_pacer.py`, `test_moonraker_hook.py`, `test_config_backup.py` e as suítes `#941` de miniaturas do Moonraker em subdiretórios (`test_metadata_thumbnails_941.py` e `test_metadata_thumbnails_941_slic3rpe.py`).
- `64-app-openrfid` incorpora `OpenRFID#28`, a correção da temperatura da mesa de `OpenRFID#32` e as melhorias no tratamento de várias cores de `OpenRFID#37`. Quando `bed_temp` não está definido, o OpenTag3D usa `min_bed_temp` ou `max_bed_temp`. O TigerTag informa a temperatura da mesa gravada na etiqueta em vez de `0`. O OpenSpool ignora valores de `additional_color_hexes` que não sejam listas e inclui todas as cores decodificadas no cálculo do hash de `unique_id`.
- A CI das pull requests executa `spool_history_test.py`, `test_openrfid_wrapper.py`, `test_helixscreen_wifi_hook.py` e `test_multiace_config_sanitizer.sh`. O loop de testes do pacote OpenRFID instalado pula o teste independente do wrapper.
- `48-feature-https` atualiza o `acme.sh` para `3.1.8` e o `dnspython` para `2.9.2`. O `forgeu1-https` solicita chaves `ec-384` e usa a rotação gradual de chaves do `acme.sh` durante `--issue` para que as renovações agendadas migrem certificados `ec-256` existentes sem `--force`.
- `01-system-utils` compila o `rsync` `3.2.9` (3.2 LTS) a partir do código-fonte contra o OpenSSL 3, trazendo as correções de segurança e proteção de dados das versões `3.2.8` e `3.2.9` mantendo o protocolo 31.

- `octoeverywhered` lê a chave da API do Moonraker no próprio serviço. A chave fica fora dos argumentos JSON de inicialização, das variáveis de ambiente, dos registros de inicialização e do `syslog`. O serviço cria `octoeverywhere.conf` com permissões `0600` se o arquivo estiver ausente, recusa links simbólicos e interrompe a inicialização se não conseguir salvar a configuração do serviço auxiliar. Se você usava o OctoEverywhere com a autenticação do Moonraker ativada, gere uma nova chave da API do Moonraker após a atualização.
- `15_settings_security.yaml` envia a nova senha da conta `admin` do Moonraker ao `curl` pela entrada padrão (`--data-binary @-`) em vez da linha de comando. `extended-config.py` abre os arquivos de bloqueio com `O_NOFOLLOW` e fecha o descritor em caso de erro. `S49extended-config` remove links simbólicos quebrados antes de copiar os arquivos padrão e assim restaura `extended2.cfg` antes da recuperação do acesso SSH por USB.
- `30-helixscreen.sh` verifica se `/oem/printer_data/gui/wpa_supplicant.conf` ou algum diretório superior é um link simbólico antes de acessar o arquivo. Aplica permissões `0600` à configuração de Wi-Fi salva e não reinicia `wpa_supplicant` se `chmod` ou `chown` falhar.
- `S99openrfid` passa o caminho `/var/run/openrfid.cfg` para `openrfid.py`, que grava a configuração combinada com `O_NOFOLLOW` e define as permissões do arquivo como `0600`. Abre o diretório de registros com `O_DIRECTORY | O_NOFOLLOW`, verifica `openrfid.log` com `fstat` e evita links simbólicos na rotação à meia-noite e na limpeza de cópias de segurança. Se a gravação em arquivo for recusada, as mensagens continuam em `syslog` e `stderr`.
- `OpenRFID#47` O OpenRFID repete a leitura quando o UID está vazio, até o limite habitual. As solicitações recebidas durante a leitura mantêm todas as tentativas.
- `#725` O SpoolLink registra o consumo em milímetros por carretel no histórico de trabalhos do Moonraker (`spool_usage`). O Moonraker usa a estratégia `basic` para rastrear esse campo do histórico.
- `#1031` O diagnóstico de SSH via USB aguarda em segundo plano por até 90 segundos a identificação do Dropbear e um endereço IPv4 de escopo global em `eth0` ou `wlan0` (via DHCP ou estático).
- `#1023` `#981` O Firmware Config avalia `if_config` no próprio processo e usa no máximo duas linhas de execução para leituras.
- O `stream-webrtc` inclui `"iceServers": []` nas ofertas para que o Fluidd `v1.39.0` encaminhe os candidatos ICE que chegam mais tarde.
- `#553` `#1029` Os guias cobrem os cinco pacotes independentes, incluindo o Syncthing `v2.2.0`. Explicam como a U1 grava vídeos em intervalos com a câmera interna e como o `fix_timelapse` pode recuperar quadros existentes.
- Todos os clientes de atualização preservam todas as seções `## Notice`. O cliente OTA antigo verifica a URL de origem do firmware antes de baixá-lo.
- O pacote independente do OctoEverywhere passa de `5.4.1` para `5.5.2`.
- `OpenRFID#36` O OpenRFID lê a segunda e a terceira cor das etiquetas TigerTag.
- `OpenRFID#42` O OpenRFID reconhece os 18 tipos de material originais da Snapmaker, incluindo `PEBA` e `TPE`.
- `#1034` Os testes do SpoolLink exigem uma busca estrita de componentes e verificam se uma nova leitura do cartão recarrega o carretel sem o componente `spoolman` do Moonraker.

## ForgeU1 1.1.0 {#forgeu1-110}

- O ForgeU1 incorpora as alterações de `upstream/develop` até `cf0fc0d8`. Mantém o HelixScreen `1.1.6` e o assistente próprio no lugar de `#1026`.
- A Base `1.1.0` retoma a transmissão RTSP por cliente e inclui métricas do Prometheus para os quatro hotends, a ferramenta ativa e os canais dos alimentadores.
- O Firmware Config e o Filament Manager compartilham uma configuração de idioma do navegador. Os painéis web e o site oferecem suporte a 15 idiomas, incluindo hebraico. Os [guias offline](firmware_config.md) permanecem em inglês. As [traduções personalizadas da tela sensível ao toque](touchscreen_translations.md) seguem `#1032` upstream.
- O SpoolLink e o Filament Manager paginam resultados do Spoolman além de 1.000 bobinas. O OpenRFID lê a segunda cor de etiquetas Bambu de duas cores na ordem correta de bytes (`OpenRFID#50`).
- Uma troca de ferramenta malsucedida limpa o temporizador. [Purga inteligente na troca de ferramenta](u1_apis.md#smart-toolchange-prime) (`u1-klipper#21`), aumento da ventoinha do driver (`#932`) e resfriamento rápido do bico (`#903`) exigem ativação. Verifique o suporte da placa e o comportamento da impressão antes de usar.
- [Regras de dispositivos USB](data_persistence.md#usb-device-rules) exigem ativação separada e usam um formato restrito de regras (`#1046`, `#1047`). Redes Wi-Fi salvas persistem após reinicializações (`#592`). Diagnósticos ocultam valores de `psk`. A exposição da câmera interna é automática por padrão (`#862`).
- Instale a nova imagem Base para [HTTPS](https.md) (`#848`), [Syncthing](syncthing.md) (`#1042`) e Pushraker `0.4.9` (`#1048`). HTTPS e Syncthing vêm desativados. O Pushraker limita o uso de memória ao ler arquivos de impressão grandes.
- A exposição manual da câmera, a persistência das redes Wi-Fi e o Ask AI também exigem a imagem Base `1.1.0`. Em versões anteriores da Base, colete o diagnóstico pelo Firmware Config. A linha de comando ainda usa o filtro antigo.
- [Ask AI](assistant.md) é uma implementação separada e somente de leitura. Ela usa guias locais e um modelo opcional no navegador. Não executa modelos na impressora e não inclui código de `paxx12/ai-assistant`.
- O empacotador de recursos do host processa inteiros com bit alto e nomes de arquivos curtos. As verificações de pull request também compilam `extended-paxx12`.

## Pull requests upstream integrados {#integrated-upstream-pull-requests}

Estes pull requests upstream estão integrados ao fork `develop`. Todos os patches de Klipper, `fluidd.cfg` e Moonraker foram verificados com aplicação simulada contra as fontes originais `2.2.0`. Testes na impressora ainda são necessários antes do uso diário.

| PR | Título | Notas |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | Em [`scripts/create_firmware.sh`](../scripts/create_firmware.sh). |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | O OpenRFID tenta novamente sua inscrição no Moonraker na inicialização. |
| `#827` | `Remote screen: proxy /screen/stream` | Consulte [Acesso remoto à tela](remote_screen.md). |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | Compara nomes de host sem portas em `topbar.js`. |
| `#993` | `Run Firmware Config read commands in a small thread pool` | Com testes unitários. |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | Mantém confirmações de ações durante a atualização e limita o tempo de leituras paradas. |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | Estendido para `printer_v2.cfg` (`gd32h757`), com testes unitários. |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | Consulte [Integração Spoolman](spoolman.md). |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | Melhor tratamento de erros HTTP e recuperação de canal quando o Spoolman reconecta. |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | Substitui o local no carregamento; limpa apenas `<printer> T<n>` no descarregamento. |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | Apenas cherry-pick: códigos de subtipo OpenRFID 9–18 e alternativa para subtipo desconhecido, além de `2.2.0` `Gradient` (`19`). |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | Um `SKU` estável e diferente de zero, para que `print_task_config` não descarte trocas OpenSpool. |
| `#942` | `Add configurable RFID holder mapping` | Mapeamento de suportes, bloqueio da prévia de troca e relatório de falhas de reinicialização. |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`; mantém a velocidade sem escala durante trocas de ferramenta. |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | Movido para `11-patch-klipper` como `11_purifier_startup_detection.patch`; o `2.2.0` original ainda tem o erro. |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | Apenas patch do Moonraker, sem a alteração `toolchange_guard.cfg` do Klipper. |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | Também atualiza o patch de miniaturas `extended-afc`. |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | As chaves de `root` e a chave de host são armazenadas em `/oem/dropbear/` (migradas de `/oem/printer_data/dropbear/`); as chaves de `lava` continuam em `/oem/printer_data/dropbear/`. Consulte [Acesso SSH](ssh_access.md). |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | Reaplicado sobre o contexto `libv4l2-imposter.so`. |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen` (`libgui-screen-fix.so`), que também desativa a sondagem do conector DRM. |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | Consulte [Suporte a câmeras](camera_support.md). |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | Consulte [Compilação a partir do código-fonte](development.md). |
| `#1010` | `Update multiACE to v2.01` | Consulte [multiACE](multiace.md). |
| `#763` | `Park safely when pausing a print-by-object job` | Adaptado novamente para `2.2.0` `fluidd.cfg` original: `INNER_PAUSE` passa acima de objetos finalizados mais altos e `INNER_RESUME` move `XY` primeiro. |
| `#1043` | `Add a skew correction guide for extended/klipper/` | Consulte [Correção de inclinação](skew_correction.md). |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`. As três configurações ficam bloqueadas durante uma impressão. Consulte [Etapas no início da impressão](tweaks.md#print-start-steps). |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | Novo overlay `43-feature-switch-print-extruder`. O commit do PR que fixa o Pushraker foi deixado de fora (o fork já inclui o `0.4.10`). Consulte [Trocar de cabeça durante a impressão](switch_print_extruder.md). |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | Novo overlay `44-feature-backup-toolhead`, desativado por padrão. O fork ignora a pausa do `SWITCH_PRINT_EXTRUDER` e protege o arquivo de restauração. Consulte [Cabeça reserva](backup_toolhead.md). |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`, reaplicado sobre o patch de gradiente `05`. |

## Correções voltadas ao upstream (`wave-3`) {#upstream-targeted-fixes-wave-3}

Estas branches são baseadas diretamente em `upstream/develop` (`7a94b56a`) e integradas ao fork `develop`:

| Issue / Branch | Resumo | Notas de integração |
|---|---|---|
| `chore/helixscreen-1.1.4` | Atualiza o HelixScreen incluído de `1.1.3` para `1.1.4` | SHA-256 e estrutura do arquivo verificados em `69-app-helixscreen` `extended-pkg/helixscreen` (relacionado a `#1012`/`#1021`). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | Aumenta o limite de cgroup do OctoEverywhere para `128M` e supervisiona com `fake-service --retry 5` | Protege a rotação de logs, remove o filtro de correspondência `-u lava` com defeito em `S99cloud` e corrige o tratamento de `$DIR`/`$STATE_DIR` em `octoeverywhered`. |
| `#1028` (`fix/usb-enable-ssh-1028`) | Suporta acionamento USB por `enable-ssh.txt` e `enable-ssh.txt.txt` em `S49extended-config` | Reativa `[remote_access] ssh = true` antes do início de `S50dropbear` e documenta o comportamento de recuperação em [Configuração do firmware](firmware_config.md) e [Acesso SSH](ssh_access.md). |
| `#986` (`fix/spoollink-direct-assign-986`) | Adiciona `POST /server/spoollink/assign` (`server.spoollink.assign`) e Klipper `status: "clear"` | Contorna a fila de G-code do Filament Manager (recorre a `SET_SPOOL_ID` somente em `-32601`). Não executa `FLOW_RESET_K` ao limpar. |

Resolvido em `wave-4`: o SpoolLink agora aceita os valores sentinela `-` e `none` no campo `variant` do Spoolman para indicar um subtipo explicitamente vazio, preservando a alternativa Snapmaker `Basic` quando o formulário deixa `variant` vazio ou `'""'`.

## Proteções, correções e opções do Firmware Config da onda 4 {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **Firmware Config**: `extended-config.py` usa um parser tolerante, bloqueio de arquivos e gravações atômicas. O backend web adiciona verificações CSRF de mesma origem, uma ação por vez (`409`), proteção durante impressão ativa, entradas opcionais e backup e restauração da configuração como `.tar.gz`. As ações são executadas em seu próprio cgroup e continuam após a desconexão do cliente. `S49extended-config` não reinicia mais em loop com uma unidade USB somente de leitura, e arquivos de ajustes v1 são removidos em `gd32h757`.
- **Execução e diagnósticos**: `fake-service` reinicia serviços com espera exponencial e redefinição após 60 s de estabilidade. Ele supervisiona os serviços de VPN, nuvem, tela remota e exportador Prometheus. Adiciona o arquivo tar `extended-diag` com dados ocultados e um painel de estado de memória e cgroup, torna `extended-pkg` atômico com limites de tempo para downloads e recusa armazenamentos de chaves SSH que sejam links simbólicos.
- **Moonraker, OTA e câmera**: corrige a condição de corrida `notify_klippy_ready` / `_klippy_started` e buscas de miniaturas em subpastas (também para `extended-afc`), adiciona `fork-firmware-upgrade.py` (GitHub Releases com verificação SHA-256) e adiciona um modo de transmissão da câmera interna e links de controle da câmera.
- **SpoolLink e RFID**: limita cores a 5, passa `SKU` da etiqueta, serializa o espelhamento de localização por canal e o reaplica na reconexão, e não bloqueia mais a inicialização do Moonraker. Adiciona proteção contra UID duplicado (`#694`), cores com gradiente e alfa (`#818`), diagnósticos de descarte de ID de bobina (`#1003`), valores sentinela `variant` (`#897`) e preservação de `CARD_UID` (`#847`). Inclui o exportador de socket Unix do PR OpenRFID `#45`. O Filament Manager sanitiza argumentos de G-code e pausa consultas em abas ocultas.
- **Segurança do Klipper**: torna configurável a pausa segura de impressão por objeto, adiciona hooks de ciclo de vida com isolamento de erros (`print_hooks.py`), executa `_CANCEL_PRINT_` após `TURN_OFF_HEATERS` e remove configurações não usadas do driver TMC de `tmc_autotune.cfg`.
- **CI e compilação**: corrige correspondência de tags do changelog, notas de lançamento rolling e chaves de cache, resolve comentários de PR pelo SHA do commit, executa mais testes unitários em pull requests, fixa `AFC-Klipper-Add-On` e adiciona `scripts/check_patches.sh` e `upstream_sync_check.yaml`.

### Novas páginas e opções do Firmware Config {#new-firmware-config-pages-and-toggles}

| Seção | Chave / ID | Controle | Padrão |
|---|---|---|---|
| Web | `protect_active_print` | Proteger impressões em andamento (`true` / `false`) | `true` |
| Web | `config_restore` | Restaurar configuração estendida (`true` / `false`) | `true` |
| Recuperação (ação) | `export-extended-config` | Exportar backup da configuração estendida (`tarfile`) | — |
| Câmera | `camera-internal-stream-mode` | Modo de transmissão da câmera interna (`webrtc` / `h264` / `mjpeg`) | `webrtc` |
| Câmera (links) | `internal-camera-controls`, `usb-camera-controls` | `/webcam/control`, `/webcam2/control` | — |
| Serviços (ação) | `restart-cameras` | Reiniciar transmissões das câmeras | — |
| Integrações | `fork-firmware-upgrade` | Atualizações de firmware do fork (GitHub) (`none` / `stable` / `rolling`) | `none` |
| Atualizações (ações) | `fork-firmware-upgrade-check`, `fork-firmware-upgrade-install` | Verificar e instalar atualização de lançamento do GitHub | — |
| Integrações | `spoolman_mirror_location` | Espelhar localização do Spoolman (agora visível, `PRINTER_NAME` opcional) | `disabled` |
| Integrações | `spoolman_duplicate_uid_guard` | Proteção contra UIDs duplicados (`#694`) | `true` |
| Integrações | `spoolman_extended_colors` | Metadados estendidos de cor (`#818`) | `true` |
| Integrações | `spoolman_drop_logging` | Diagnóstico de perda do ID do carretel (`#1003`) | `false` |
| Componentes da Snapmaker | `openrfid_transport` | Transporte entre OpenRFID e Moonraker (`socket` / `http`) | `socket` |
| Preferências de impressão | `pbo_safe_pause` | Pausa segura na impressão por objeto (`enabled_2mm` / `enabled_5mm` / `disabled`) | `enabled_2mm` |
| Ajustes | `klipper_hooks` | Ganchos do ciclo de vida do Klipper (`enabled` / `disabled`) | `enabled` |
| Ajustes | `wlan_powersave_disable` | Desativar economia de energia do Wi-Fi (`true` / `false`) | `true` |
| Monitoramento e depuração | `service_supervisor` | Supervisor de reinício automático dos serviços (`true` / `false`) | `true` |
| Monitoramento e depuração | `memory_status` | Painel estendido de uso da memória (`true` / `false`) | `true` |
| Estado | `memory` | Painel de memória e cgroups (`ext/*`, `oom_kill`, `memory.peak`) | — |
| Solução de problemas (ação) | `collect-extended-diag` | Coletar diagnóstico estendido (arquivo tar com dados ocultados) | — |

## Contratos `u1control` da onda 7, independência da tela de IA e APIs modulares {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

Consulte [APIs e contratos ForgeU1](u1_apis.md) para esquemas de solicitações e respostas e objetos de estado do Klipper. Todas as adições da onda 7 ficam em caminhos `04-modular-updates` (`U1_layer_*.tar.gz`).

- **Contratos**: nginx `auth_request` com `X-Api-Key`, JWT, cookie ou token de uso único; `block_while_printing: true` em cada configuração e ação que reinicia o Klipper ou a impressora; estado da exaustão do purificador; estado do SpoolLink; e `GET /firmware-config/api/capabilities`.
- **APIs**: RFID com leituras NTAG213 somente de leitura, agendador de impressão, resumo e artefatos de calibração, telemetria de saúde, controles de câmera e verificação prévia da impressão.
- **Objetos e ajustes do Klipper**: `CHAMBER_SOAK`, `u1_pause_at_layer`, `U1_QUIET_MODE`, `u1_toolchange_stats` e os opcionais `phase_stepping_unlocked` e `adaptive_pa_coil`.
- **Detecção de defeitos por IA**: funciona com qualquer uma das telas (`25-ai-detection-guard.sh`, `17_defect_detection_webhooks_reply.patch`).

## Correções adaptadas do Snapmaker `u1-klipper` e `u1-moonraker` {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| PR upstream | Patch | Resumo |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | Altera `max(1.0, duty + 0.05)` para `min(1.0, duty + 0.05)` para que novas tentativas de carregamento na fase 3 aumentem `0.85` gradualmente até `1.0` em vez de saltar para `1.0`–`1.20`. |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | Mantém a temperatura de bico validada do arquivo G-code em `FLOW_CALIBRATE` mesmo que outro campo de velocidade seja rejeitado. |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | Informa `max_z_velocity` e `max_z_accel` no estado de `toolhead` quando definidos em `self.kin`. |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | Eleva em Z antes do primeiro deslocamento XY após sair de um objeto ignorado (sobre `#24`). |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | Mantém o fator de fluxo medido quando o mesmo filamento é realimentado durante uma pausa por falta de filamento. |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | Copia `result.get("print_stats", {})` com `dict(...)` para que eventos de pausa e cancelamento ocorram sem cliente WebSocket conectado. |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | Adiciona os cinco stubs ausentes do parser `BaseSlicer` U1 para que fatiadores diferentes do Orca (como Cura) não gerem `AttributeError`. |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | Adiciona `X-Request-Id` a `Access-Control-Allow-Headers` nas respostas CORS do Moonraker. |

Ignorados do upstream Snapmaker: `u1-fluidd` (`1.36.2`, anterior ao `v1.39.0` do ForgeU1), `u1-moonraker#12` (conflita com `extended-afc`; `01_fix_unescaped_quotes.patch` já remove as aspas), `u1-moonraker#11` (já presente no `2.2.0` original), `u1-klipper#19` e `u1-moonraker#16` (marcados apenas para revisão), `u1-klipper#26` (PR em massa com 198 arquivos) e `u1-klipper#16` (nova tentativa de estacionamento não testada com referência XY novamente).

As páginas estáticas do Filament Manager não têm nginx `auth_request`, pois carregamentos de página não enviam um token Bearer e retornariam `401` com `force_logins`. Seus dados ainda usam o WebSocket autenticado do Moonraker.

## Atualizações de aplicativos e preparação para lançamento da onda 5 {#wave-5-application-updates-and-release-readiness}

| Componente | Anterior | Atualizado | Notas |
|---|---|---|---|
| Fluidd (`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` aceita a nova navegação exclusiva da raiz `allowlist`. |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | Pré-lançamento de correção do commit `ce7017c`. |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | Define `GOTOOLCHAIN=auto`, pois `go.mod` precisa de `go 1.25`. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | Compatível com `v1.0.3` e `v1.0.4`. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | PR apenas de documentação `#992`. |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) é executado em tags de versionamento semântico ou por acionamento manual. Ele compila `extended`, `extended-afc` e `extended-multiace`, anexa as camadas modulares e o manifesto de aplicativos e escreve notas de lançamento a partir de [CHANGELOG.md](../CHANGELOG.md) com somas de verificação.
- `extended-config.py` mantém seus arquivos de bloqueio como arquivos com ponto inicial, ocultos no Fluidd.
- `extended-diag` também oculta chaves `auth` e credenciais dentro de URLs.
- `S99cloud` encerra o cgroup do OctoEverywhere se ele não terminar em 10 s.
- `01-check-ssh-config.patch` recusa diretórios `.ssh` que sejam links simbólicos.

Também tratados: `#981` (memória esgotada no Firmware Config: pool de leitura, limite de cgroup `64M` e `fake-service`), `#883` (`02-subscription-cache-exclusions.patch`), `#835` (códigos de subtipo `#999`) e `#792` (opção **RFID Reader Power (Slots 3 and 4)**).

## Incorporações upstream, correções e opções do Firmware Config da onda 6 {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **Compilação e documentação**: compila `rsync 3.2.7` a partir do código-fonte com OpenSSL 3 (`#970`, `#632`), adiciona verificações de shebang, finais de linha e ambiente de compilação e cache atômico de downloads (`#801`), e documenta AllMyPrinters (`#1011`), arquivos de recuperação (`#926`) e compatibilidade Wi-Fi (`#877`).
- **Klipper**: bloqueio de avanço de pressão por extrusora (`#745`), larguras de linha percentuais na calibração de fluxo e tarefas de impressão (`#824`), limite de tempo de inicialização do purificador (`#989`), bloqueio manual e velocidade mínima do exaustor (`#851`, `#895`), espera opcional de resfriamento do Panda Breath (`#708`, `#552`) e ajustes de `#842`, `#766`, `#735` e `#913`. `14_resonance_tester_debug_shapers.patch` corrige um `TEST_RESONANCES` `TypeError`. A calibração inteligente de fluxo (`#906`, `#556`) foi reformulada e compartilha `[save_variables]` com `multiACE`.
- **Moonraker, autenticação e câmera**: suporte a metadados `#824`, alias de nome de host mDNS (`#975`) e reinicialização e desligamento do host pelo Fluidd por meio da camada `sudo` de Desterly (`#783`), recusados com `409` durante uma impressão. O OctoEverywhere funciona com autenticação web (`#752`). Transmissões de câmera podem exigir login (`#653`); RTSP em `:8554` e `:8555` permanece aberto.
- **SpoolLink e RFID**: corrige a colisão `SET_SPOOL_ID` em `extended-afc` e remove espaços nas extremidades dos nomes de material e fornecedor (`#617`), atualiza cartões em cache do Spoolman (`#902`), mantém o subtipo da etiqueta (`#366`), pode atribuir a bobina selecionada no Fluidd (`#617`) e documenta `SPOOLMAN_CORS_ORIGIN` (`#703`). O OpenRFID recebe cores em gradiente OpenSpool (`#818`), materiais de suporte Bambu (`#762`) e limpeza opcional de uma bobina sem etiqueta (`#999`). Um gravador opcional trata etiquetas OpenSpool NTAG215 e NTAG216 (`#1030`).
- **Sistema**: nome de host do dispositivo (`#979`), ignorar gravações de MCU atualizadas (`#1024`), servidor de controle Tailscale personalizado como Headscale (`#517`) e log de diagnóstico SSH em USB (`#1031`).
- **Idiomas da tela sensível ao toque**: polonês, italiano e português europeu (`#1007`, `#917`), com o binário original `gui` inalterado.

### Novas configurações do Firmware Config da onda 6 {#new-wave-6-firmware-config-settings}

| Seção | Chave / ID | Controle | Padrão |
|---|---|---|---|
| Web | `host_power_actions` | Reiniciar e desligar o sistema pelo Fluidd (`true` / `false`) | `true` |
| Acesso remoto | `protect_cameras` | Proteger transmissões das câmeras (`true` / `false`) | `false` |
| Acesso remoto | `vpn_login_server` | URL opcional do servidor de controle do Tailscale (`LOGIN_SERVER`) | — |
| Rede | `hostname_mode` / `hostname` | Nome do host (`stock` / `auto` / `override`) | `stock` |
| Rede | `mdns_hostname_alias` | Alias mDNS do nome do host (`true` / `false`) | `true` |
| Detecção de filamento | `rfid_tag_writer` | Gravador de etiquetas RFID (`true` / `false`) | `false` |
| Detecção de filamento | `rfid_clear_stale` | Limpar carretel sem etiqueta (`true` / `false`) | `false` |
| Componentes da Snapmaker | `gui_language` | Idioma da tela sensível ao toque (`stock` / `pl-PL` / `it-IT` / `pt-PT`) | `stock` |
| Integrações | `skip_current_mcu_flash` | Pular gravação se o firmware da MCU estiver atualizado (`true` / `false`) | `false` |
| Integrações | `spoolman_cache_reconcile` | Limpeza do cache de cartões do Spoolman (`true` / `false`) | `true` |
| Integrações | `spoolman_keep_tag_subtype` | Manter subtipo da etiqueta (`true` / `false`) | `true` |
| Integrações | `spoolman_fluidd_assign` | Atribuir carretel selecionado no Fluidd (`true` / `false`) | `false` |
| Integrações | `panda_wait_cooldown` | Aguardar resfriamento do Panda Breath (`enabled` / `disabled`) | `enabled` |
| Preferências de impressão | `smart_flow_calibration` | Calibração inteligente de fluxo (`disabled` / `enabled`) | `disabled` |
| Preferências de impressão | `exhaust_manual_lock` | Bloqueio manual do exaustor (`disabled` / `enabled`) | `disabled` |
| Preferências de impressão | `exhaust_min_speed` | Velocidade mínima do exaustor (`0` / `10` / `20` / `30`) | `0` |
| Ajustes | `host_temperature_sensor` | Sensor de temperatura da placa principal (`disabled` / `enabled`) | `disabled` |
| Ajustes | `z_accel` | Aceleração do eixo Z (`stock` / `300` / `200` / `100`) | `stock` |
| Ajustes | `idle_timeout` | Tempo limite de inatividade (`stock` / `600` / `1200` / `1800` / `3600`) | `stock` |
| Ajustes | `gcode_arcs` | Resolução dos arcos (`stock` / `fine`) | `stock` |
| Ajustes | `shaper_graphs` | Gráficos do Input Shaper (`disabled` / `enabled`) | `disabled` |

### Refinamentos da onda 6.1 e verificação do `2.2.0.262` original {#wave-61-polish-and-stock-220262-verification}

- **Proteção de energia (`08-guard-power-during-print.patch`)**: `/machine/reboot` e `/machine/shutdown` retornam `409` enquanto `systemUpgrade.sh` ou `rk_ota` estiver em execução, inclusive com o Klipper inacessível ou `protect_active_print` desativado.
- **Alias mDNS (`07-mdns-hostname-alias.patch`)**: não registra `U1.local` no modo de nome de host `stock`, evitando colisões entre várias impressoras. Em outros modos, o `U1` original resolve para o nome de host do sistema. Valores `mdns_hostname` personalizados são sempre registrados.
- **Calibração inteligente de fluxo (`15_flow_calibrator_end_result.patch`)**: ignora a calibração somente quando a extrusora de destino tem um `current_k` e registra o valor aplicado.
- **Análise NDEF (`12-add-ntag-raw-tag-access.patch`)**: é estrita somente com `[components] rfid_tag_writer` ativado, mantendo etiquetas antigas e clonadas legíveis sem essa opção.
- **Verificado contra o rootfs original `2.2.0.262` (Docker, sem impressora)**: arquivos de nome de host, `matplotlib 3.8.2`, `systemUpgrade.sh`, `nginx -t` com os quatro locais de câmera protegidos, a compilação `rsync 3.2.7` sob o carregador original e os patches `41-feature-generic-purifier` em `printer.cfg` e `printer_v2.cfg`.

## Sincronização upstream (`5f58921a`) e atualizações dos aplicativos incluídos {#upstream-sync-5f58921a-and-bundled-app-updates}

- **`upstream/develop` mesclado (`5f58921a`)**: inclui `Update HelixScreen to v1.1.4 (#1035)`.
- **HelixScreen `1.1.6`** (após `1.1.5`): adiciona correções para falta de filamento da U1, seletor de ferramenta na tela inicial, malha de mesa longa e nova tentativa de reconexão.
- **`prometheus-klipper-exporter` `v0.18.0`** (`61658f12`): adiciona o módulo opcional `snapmaker_purifier` para métricas da tampa superior.
- **Mainsail `v2.20.0` (`#1039`)**: incorpora `1f26f66b` por cherry-pick.
- **DragonBreath `v1.1.22`**: restaura a curva de temperatura NTC original (corrigindo o desvio de ~2 °C) e filtra picos isolados do ADC PTC com uma mediana de 3 amostras.
- **Relatórios do gravador de etiquetas RFID (`#1030`)**: incorpora `01f49801` por cherry-pick. `FILAMENT_TAG_PEEK` informa ausência de etiqueta e falhas de leitura no console, sem gerar exceções na tela da U1, e `FILAMENT_TAG_WRITE` aguarda até `30 s` pelas verificações de etiqueta.
- **Suporte à leitura NTAG213 (`#1033`)**: `13-read-ntag213.patch` para na página 45, a menos que a etiqueta informe NTAG215 ou NTAG216. Consulte [Suporte a RFID](design/rfid.md).
- **Limpeza de etiqueta ausente no SpoolLink (`#1034`)**: **Clear Spool When Tag Missing** (`[spoolman] clear_missing_card`, padrão `true`).
- **Documentação de recuperação de gravação (`#1037`)**: incorpora `37437566` por cherry-pick no [Guia de instalação](install.md).
- **Chaves de host SSH (`30-feature-ssh`)**: recusa uma chave de host Ed25519 que seja link simbólico e impõe `root:root` e `0600`.
- **Atualizações de firmware exclusivas do fork**: as compilações e o hook de inicialização recusam espelhos upstream, e `fork_upgrade` usa `auto` por padrão. Consulte [Atualização de firmware](firmware_upgrade.md).
- **Atualizações modulares divididas de firmware (`04-modular-updates`)**: montagem de camadas somente de leitura em `BASE_VERSION` exato, substituições de aplicativos apenas de dados, reversão após 2 inicializações não confirmadas e limpeza de recuperação USB. Consulte [Atualizações modulares divididas de firmware](modular_updates.md).

## Interface Snapmaker U1 Studio, documentação de ajuda offline e temas Fluidd/Mainsail {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- [Configuração do firmware](firmware_config.md) redesenhada com a paleta U1 Studio Dark e Light, barra de navegação responsiva, paleta de comandos (`/` ou `Ctrl+K`/`⌘K`), cartões de telemetria (sistema, rede, desgaste do eMMC, memória), filtros por categoria e itens modificados, diagrama `T0–T3` de troca de suporte RFID e painel de execução com temporizador e log ao vivo.
- Adicionada documentação offline, agrupada por `scripts/build_docs_bundle.py` em `docs-bundle.json` (documentação do operador e índice completo) e `docs-reference.json` (documentação de desenvolvimento e projeto, carregada sob demanda). Um renderizador Markdown que usa apenas DOM e protege contra XSS a mostra em uma tela **Help & Docs** e em um painel de ajuda contextual.
- Adicionados temas U1 Studio para Fluidd e Mainsail (`[web] theme`: `u1-dark`, `u1-light` ou `stock`, padrão `u1-dark`). A parada de emergência permanece em vermelho de alto contraste, as substituições de usuário `.theme/` e `.fluidd-theme/` continuam válidas e ambos os aplicativos recebem o logotipo `u1.svg` de 4 cabeçotes.

## Problemas upstream conhecidos de `2.2.0` {#known-220-upstream-issues}

- **Perda de conexão do HelixScreen (`#1012`, `#1021`)**: Issues upstream abertas relatam perda de conexão do HelixScreen (`disconnected`) ou falhas ao conectar e atualizar em compilações rolling `2.2.0` (`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`). A onda 4 adiciona `03-fix-klippy-ready-state.patch` em `12-patch-moonraker` para corrigir a condição de corrida `notify_klippy_ready` / `_klippy_started` que expunha `startup` durante notificações de prontidão; verifique o HelixScreen em uma impressora antes de ativar `gui: helixscreen`.
- **Quedas intermitentes de rede (relatos de `#973`)**: Vários usuários relataram desconexões de Wi-Fi/rede a cada 2–3 minutos e picos de ping acima de `3000 ms` em compilações `2.2.0.262`, enquanto outros relataram conectividade normal. Verifique a estabilidade da conexão na impressora de destino antes de impressões longas.
- **Ajustes TMC e compensação de vibração do motor (não testado)**: `32-feature-klipper-tweaks` (`tmc_autotune.cfg` e `tmc_current.cfg`) substitui parâmetros dos drivers TMC2240/TMC2209 em placas principais equipadas com TMC (oculto em placas `gd32h757`; consulte [Ajustes do Klipper](tweaks.md) e [Versões da impressora](design/printer_versions.md)). A interação dessas substituições com a compensação de vibração do motor `2.2.0` não foi verificada no hardware.
- **Detecção de aglomeração com `[camera] internal: paxx12` (não testada)**: Quando `[camera] internal` é `paxx12`, `60-app-camera` inicia `lmd` com `libv4l2-imposter.so` (`1920x1080` NV12 por `/tmp/capture-mipi-raw.sock` e `/dev/video11`). A detecção de aglomeração original `2.2.0` não foi verificada com o serviço substituto de câmera `paxx12`.

## Lista de verificação de segurança da impressora {#printer-safety-verification-checklist}

Conclua estas verificações em uma impressora de teste antes de usar uma compilação do fork diariamente.

### Verificações pendentes da versão 1.2.0 {#pending-120-checks}

- Verifique a migração das chaves SSH e o acesso após reiniciar. Antes de voltar para a `1.1.0`, prepare outra forma de acesso porque essa versão procura as chaves no local antigo.
- Meça a taxa de quadros da câmera interna. Após salvar as configurações de Wi-Fi, confirme que só `root` consegue acessar `/oem/.hook-tmp` e que o Wi-Fi se reconecta após reiniciar.

### Verificações pendentes da versão 1.1.0 {#pending-110-checks}

Estas verificações exigem aprovação do operador e uma impressora física. Testes locais e emulação não podem confirmá-las.

- Verifique o login no Fluidd, câmeras protegidas, tela remota e Firmware Config com o Moonraker em execução e parado. Confirme a recuperação HTTPS e a autenticação de clientes.
- Instale uma atualização modular sobre uma Base antiga. Verifique confirmação, reversão após falha de inicialização, recuperação por USB, reconexão Wi-Fi e permissões de dispositivos USB.
- Compare o tempo de troca de ferramenta após uma troca malsucedida. Verifique purga inicial, temperatura para referência precisa de Z, limpeza, purga, calibração inteligente de fluxo e restauração da ventoinha após conclusão e cancelamento.
- Verifique o resfriamento do driver em placas compatíveis, exposição manual da câmera, detecção de aglomeração no bico, idiomas da tela sensível ao toque e reconexão do HelixScreen.
- Registre os picos de memória em repouso e durante a impressão ao transferir com Syncthing. Compare a memória da impressora com Ask AI ativado e desativado. Meça a memória do navegador separadamente.

### Gravação de firmware nas MCUs {#mcu-flashing}

- Confirme que o perfil de destino compila sem erros, sem fuzz ou rejeições de patch (`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin`, além de qualquer perfil de mod).
- Mantenha uma imagem original ou `.bin` anterior comprovadamente funcional em uma unidade USB FAT32 para recuperação.
- Após a atualização local por USB, verifique se `mcu0` e todas as MCUs dos cabeçotes conectados (`head0`–`head3`) informam as versões esperadas e se o Klipper chega a `ready` sem falhas `check-restore` na inicialização.

### Movimento {#motion}

- Verifique o homing `G28` e todas as transições de encaixe e desencaixe dos quatro cabeçotes, procurando falhas falsas do detector de estacionamento (`#938`).
- Execute um teste de pausa e retomada de objeto ignorado (`#869`) e um teste de espaço livre na pausa e retomada de impressão por objeto com um objeto alto já impresso (`#763`).
- Em placas TMC, se ativar `tmc_autotune.cfg` ou `tmc_current.cfg`, teste impressões curtas para verificar perda de passos, deslocamentos de camada, ruído anormal ou aquecimento do motor em relação à compensação de vibração `2.2.0`. Confirme que placas `gd32h757` não carregam configurações TMC.

### Temperatura e ventoinhas {#thermal-and-fans}

- Verifique se as temperaturas da mesa e do hotend são lidas corretamente em temperatura ambiente e no valor definido, e confirme que `Heated Bed Type` (`Stock` ou `R3men Graphite Bed`) corresponde ao hardware instalado.
- Verifique as transições de velocidade da ventoinha de resfriamento da peça e o tempo de `M106`/`M107` nas trocas de ferramenta (`#787`).
- Verifique `[fan_generic exhaust_fan]` e `[fan_generic circulation_fan]` (`#963`) e a detecção de presença da tampa superior após reinicializações do Klipper (`#989`).

### Verificações de início de impressão {#print-start-gating}

- Envie arquivos G-code em subdiretórios (incluindo arquivos com aspas nos metadados de filamento do fatiador e miniaturas UFP) e verifique se miniaturas e parâmetros de início de impressão são analisados corretamente (`#750`, `#960`, `#971`).
- Verifique as checagens de bicos diferentes (`#929`) e a permissão de PCTG `0.2 mm` (`#930`) em relação aos mapeamentos de ferramenta esperados.
- Confirme que `afc-lite` e o mod completo `afc` não podem ser ativados juntos (`#962`) e verifique se os [hooks de impressão do Klipper](klipper_hooks.md) são acionados em `PRINT_START`, `PRINT_END` e `CANCEL_PRINT`.

### Bloqueio de acesso SSH {#ssh-lockout}

- Verifique se o login SSH root existente funciona e se as chaves públicas são armazenadas de forma persistente antes de mudar para o modo `pubkey_only` (`#937`).
- Teste o login por chave em uma nova sessão de terminal antes de fechar uma sessão root ativa.
- Confirme que a [configuração do firmware](firmware_config.md) continua acessível por HTTP caso `Reset Extended to Defaults` seja necessário.

### Tela {#display}

- Deixe a tela sensível ao toque original entrar em repouso e despertar por vários ciclos para confirmar que o LCD físico se recupera sem erros DRM/IOMMU de tela preta (`#896`).
- Verifique se o [acesso remoto à tela](remote_screen.md) (`/screen/stream`, `#827`) exibe e atualiza quadros com a iluminação física ligada e desligada.
- Se testar o HelixScreen, monitore o estado das conexões Moonraker e Klipper durante reinicializações e períodos ociosos (`#1012`, `#1021`), e mantenha `[camera] internal` definido como `paxx12` ou `snapmaker` para que `lmd` inicie.

### Identidade do filamento {#filament-identity}

- Verifique se os quatro slots de alimentação detectam etiquetas originais Snapmaker e OpenRFID após a inicialização e a reinicialização do Klipper (`#1025`), e confira a ordem física dos suportes e o comportamento de troca (`#942`).
- Verifique a decodificação dos subtipos Snapmaker (códigos `#999` 9–18, `Gradient` = 19 e alternativa `Basic` para subtipo desconhecido).
- Se usar Spoolman, verifique a expiração do cache de cartões após 14 dias (`#1013`), a recuperação após reiniciar o Spoolman (`#748`) e o espelhamento de localização da bobina carregada (`#987`).
