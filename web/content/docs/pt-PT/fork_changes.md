---
title: "Alterações do fork"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Alterações do fork {#fork-changes}

O [ForgeU1](https://github.com/bloodf/ForgeU1) é um fork `GPL-3.0-or-later` de [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware). Combina o firmware original Snapmaker U1 `2.2.0.262` com patches da comunidade e adaptações de `Snapmaker/u1-klipper` e `Snapmaker/u1-moonraker`. O ForgeU1 não está associado à Snapmaker.

## Identidade do fork e configuração de compilação {#fork-identity-and-build-configuration}

- **Repositório**: `bloodf/ForgeU1` (anteriormente `bloodf/SnapmakerU1-Extended-Firmware`; avisos em [README.md](../README.md), [RELEASE.md](../RELEASE.md) e [RELEASE.dev.md](../RELEASE.dev.md)).
- **Base original**: `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`, configurado em [vars.mk](../vars.mk)).
- **Esquema de versões**: Os lançamentos seguem o versionamento semântico (`vMAJOR.MINOR.PATCH`, a partir de `v1.0.0`, predefinição em `FORGEU1_VERSION` em [vars.mk](../vars.mk)) através de [`scripts/next_version.sh`](../scripts/next_version.sh) e [`scripts/generate_changelog.py`](../scripts/generate_changelog.py), ignorando etiquetas upstream antigas `*-paxx12-*`. As pré-visualizações rolling manuais utilizam `v<next>-develop-<sha>` e os pull requests utilizam `v<next>-pr<num>`. `GET /firmware-config/api/capabilities` mantém `"fork": "bloodf"` e `"codename": "bloodf"` para compatibilidade com `u1control`.
- **Atualizações OTA**: Cada compilação incorpora `https://github.com/bloodf/ForgeU1` (`FORK_SOURCE_URL` em [vars.mk](../vars.mk)) em `/etc/FIRMWARE_SOURCE_URL` e recusa espelhos de atualização upstream `paxx12` durante a compilação e o arranque. As impressoras existentes com `bloodf/SnapmakerU1-Extended-Firmware` instalado continuam autorizadas a descarregar os ficheiros de lançamento de `bloodf/ForgeU1`. O **Canal de atualização do firmware** no Firmware Config usa `auto` por predefinição (`stable` em compilações de lançamento, `rolling` em compilações rolling), suporta `testing` e `none`, verifica o prefixo do repositório, o perfil de compilação, o tamanho e a soma de verificação SHA-256 antes de gravar o firmware e utiliza `/usr/local/bin/curl` apenas com redirecionamentos HTTPS. A atualização local por USB no [Guia de instalação](install.md) continua disponível.
- **Proteção Cloudflare Pages**: [`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) está limitado a `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware` para que os envios do fork não executem publicações da documentação upstream.
- **Modelo de sincronização upstream**: As alterações upstream são integradas através de `git merge upstream/develop`, mantendo os ficheiros de identidade do fork e os ramos de PR transportados em camadas sobre os commits upstream.

## ForgeU1 develop {#forgeu1-develop}

- Em `64-app-openrfid`, o OpenRFID reconhece o código de material Creality `01004` como Hyper Stardust PLA. Indica `0` na temperatura e no tempo de secagem porque o perfil não especifica dados de secagem.
- O HelixScreen foi atualizado de `1.1.6` para `1.1.7`. A nova versão inclui correções upstream nos ecrãs de input shaper e parafusos da mesa da U1 e impede mover a cabeça a partir do ecrã de movimento durante uma impressão. Se o HelixScreen já estiver instalado, execute **Atualizar o HelixScreen** no Firmware Config depois de atualizar o firmware. Não testado numa U1 física.
- O Pushraker `0.4.10` substitui a `0.4.9`, limita a memória dos modelos de notificação e envia as notificações de ficheiros G-code com tempo, peso ou nome fora do comum.

## ForgeU1 1.3.0 {#forgeu1-130}

Instale o ficheiro Base `.bin` completo do seu perfil para atualizar o leitor de manifestos do `extended-module`. Esta versão ainda não foi testada numa U1 física.

- O perfil experimental `extended-multiace` passa a usar o multiACE `2.02`. O Firmware Config e o instalador ignoram versões anteriores definidas localmente, como a `2.01.1`. Atualize o pacote em separado com a impressora em repouso. A impressora irá reiniciar.
- Em `64-app-openrfid`, o OpenRFID passa a reconhecer mais 72 ID de marcas TigerTag (210 no total) e o modelo `vendor` apresenta os nomes correspondentes. O `unique_id` muda para essas 72 marcas antes desconhecidas, o que é relevante para exportadores personalizados.
- O ID de material TigerTag 10222 (MABS) passa a ser reconhecido e indicado como `ABS`. Os restantes mapeamentos de materiais não se alteram. As temperaturas continuam a vir da etiqueta. MABS e ABS passam a ter valores de `unique_id` distintos.
- Em `64-app-openrfid`, `headers` em `[webhook_exporter]` de `openrfid_user.cfg` passa a aceitar um objeto JSON com nomes e valores de texto, como `headers = {"X-Source": "OpenRFID"}`. Sem cabeçalhos, omita a opção ou use `{}`. Uma opção vazia, `null` ou outro valor inválido impede apenas esse envio, e o serviço continua ativo. Os erros de envio são registados no log sem o URL.
- Em `64-app-openrfid`, o OpenRFID passa a preservar o modo de cor (`MULTI_MODE`) das etiquetas Snapmaker M1, para que os gradientes não sejam apresentados como cores segmentadas.
- Em `64-app-openrfid`, o OpenRFID passa a indicar um subtipo vazio para as etiquetas Snapmaker M1 com o código de subtipo 0, tal como o firmware original, em vez de `Reserved`. O `unique_id` não muda.
- No Firmware Config, uma definição guardada é confirmada assim que as definições são recarregadas, sem esperar por verificações mais lentas de estado ou de atualizações.

## ForgeU1 1.2.0 {#forgeu1-120}

Instale a imagem Base completa (`.bin`) do seu perfil para atualizar o SSH, os scripts de arranque, os binários da câmara, o exportador do Prometheus, as ferramentas de HTTPS e o `rsync`. Esta versão ainda não foi testada numa U1 física.

- `64-app-openrfid` inclui o `OpenRFID#40` (o formato OpenTag3D 2.004, para que as etiquetas 2.004 deixem de registar um aviso de versão mais recente) e o `OpenRFID#31` (uma atualização da base de dados TigerTag que acrescenta 17 materiais e 20 marcas).
- Os hooks de serviço executados como root (`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`) e a persistência de Wi-Fi (`49-feature-wifi-persistence`) preparam os ficheiros temporários em `/oem/.hook-tmp` (`0700`), acessível apenas ao root e fora dos diretórios pertencentes ao `lava`. Os hooks de câmara fixam uma configuração existente com um hard link antes de copiar as cópias de segurança `.bak`.
- `S49extended-config` e `S49modular-layer` sincronizam os ficheiros predefinidos com `sync-extended-config`, ignorando caminhos em que `printer_data`, `config`, `extended` ou uma subpasta sejam ligações simbólicas, e a recuperação ignora qualquer entrada `extended.backup.N` existente, incluindo ligações simbólicas. O restauro da configuração em `firmware-config.py` prepara os ficheiros em `/oem/.firmware-config-restore` (`0700`), acessível apenas ao root, usa `lchown` e recusa ligações simbólicas nos destinos de preparação ou de troca. Quando executado como root, `extended-config.py` recusa configurações que sejam ligações simbólicas e só chama `fchown` em ficheiros de bloqueio que cria em exclusivo. Também rejeita ficheiros não regulares, como FIFOs, ao ler ou bloquear. A CI de pull requests executa `test_extended_config_sync.py`.
- `67-app-monitoring` atualiza o `prometheus-klipper-exporter` para `v0.19.0`, que já inclui upstream os coletores da U1, e mantém a validação hexadecimal da cor do filamento do ForgeU1. Exporta as restantes leituras de um extrusor mesmo quando `temperature` está em falta ou é `null`, omite os campos em falta e mantém os zeros comunicados.
- `60-app-camera` descarta os fotogramas V4L2 excedentes antes da codificação, para que as transmissões da câmara interna mantenham a taxa de fotogramas pedida.
- Os scripts de init do ecrã remoto, OpenRFID, nuvem, VPN e exportador Prometheus indicam `FAIL` quando não é possível lançar o daemon, e o `extended-pkg` comunica uma falha quando não consegue remover um pacote.
- `30-feature-ssh` guarda `authorized_keys_root` e `dropbear_ed25519_host_key` em `/oem/dropbear/` (`0700`), acessível apenas ao root e fora de `/oem/printer_data/`, que pertence a `lava`. Os ficheiros existentes são migrados uma única vez e as ligações simbólicas antigas de `/root/.ssh/authorized_keys` são redirecionadas. `authorized_keys_lava` continua em `/oem/printer_data/dropbear/`. Os repositórios de chaves que não sejam ficheiros normais, como FIFOs ou diretórios, são recusados para que o `S50dropbear` não bloqueie no arranque. [Acesso SSH](ssh_access.md) explica como voltar a gerar uma chave de anfitrião migrada.
- Os hooks de serviço executados como root (`60-app-camera`, `38-feature-spoollink`, `46-feature-u1-apis` e `69-app-helixscreen`) verificam se existem ligações simbólicas nos caminhos de `printer_data` e escrevem os ficheiros de configuração de forma atómica através de ficheiros temporários, evitando a substituição por ligações simbólicas e que um `chown` recursivo saia da árvore.
- O `18_firmware_upgrade.yaml` antigo guarda o estado da atualização pendente em `/run/firmware-upgrade` (`0700`), acessível apenas ao root, em vez de `/tmp`. O `export-extended-config` cria as cópias de segurança com o `tarfile` do Python, omitindo ligações físicas entre proprietários diferentes e ligações simbólicas que apontem para fora de `extended/` e `/usr/local/share/`.
- A CI dos pedidos de integração executa `test_init_launch.py`, `test_dropbear_keys.py` (também com o `S50dropbear` original), `test_camera_hooks.py`, `test_fps_pacer.py`, `test_moonraker_hook.py`, `test_config_backup.py` e os conjuntos de testes `#941` de miniaturas do Moonraker em subdiretórios (`test_metadata_thumbnails_941.py` e `test_metadata_thumbnails_941_slic3rpe.py`).
- `64-app-openrfid` integra `OpenRFID#28`, a correção da temperatura da base de impressão de `OpenRFID#32` e as melhorias no tratamento de várias cores de `OpenRFID#37`. Quando `bed_temp` não está definido, o OpenTag3D usa `min_bed_temp` ou `max_bed_temp`. O TigerTag devolve a temperatura da base de impressão registada na etiqueta em vez de `0`. O OpenSpool ignora valores de `additional_color_hexes` que não sejam listas e inclui todas as cores descodificadas no cálculo do hash de `unique_id`.
- A CI dos pedidos de integração executa `spool_history_test.py`, `test_openrfid_wrapper.py`, `test_helixscreen_wifi_hook.py` e `test_multiace_config_sanitizer.sh`. O ciclo de testes do pacote OpenRFID instalado ignora o teste autónomo do wrapper.
- `48-feature-https` atualiza o `acme.sh` para `3.1.8` e o `dnspython` para `2.9.2`. O `forgeu1-https` pede chaves `ec-384` e utiliza a rotação faseada de chaves do `acme.sh` durante `--issue` para que as renovações agendadas migrem os certificados `ec-256` existentes sem `--force`.
- `01-system-utils` compila o `rsync` `3.2.9` (3.2 LTS) a partir do código-fonte com OpenSSL 3, incluindo as correções de segurança e integridade de dados de `3.2.8` e `3.2.9` enquanto mantém o protocolo 31.

- `octoeverywhered` lê a chave da API do Moonraker no próprio serviço. A chave não aparece nos argumentos JSON de arranque, nas variáveis de ambiente, nos registos de arranque nem no `syslog`. O serviço cria `octoeverywhere.conf` com permissões `0600` se o ficheiro não existir, recusa ligações simbólicas e interrompe o arranque se não conseguir gravar a configuração do serviço auxiliar. Se utilizava o OctoEverywhere com a autenticação do Moonraker ativa, renove a chave da API do Moonraker após a atualização.
- `15_settings_security.yaml` envia a nova palavra-passe da conta `admin` do Moonraker ao `curl` pela entrada padrão (`--data-binary @-`) em vez da linha de comandos. `extended-config.py` abre os ficheiros de bloqueio com `O_NOFOLLOW` e fecha o descritor em caso de erro. `S49extended-config` remove as ligações simbólicas inválidas antes de copiar os ficheiros predefinidos e repõe assim `extended2.cfg` antes da recuperação do acesso SSH por USB.
- `30-helixscreen.sh` verifica se `/oem/printer_data/gui/wpa_supplicant.conf` ou algum diretório superior é uma ligação simbólica antes de aceder ao ficheiro. Aplica permissões `0600` à configuração Wi-Fi guardada e não reinicia `wpa_supplicant` se `chmod` ou `chown` falhar.
- `S99openrfid` passa o caminho `/var/run/openrfid.cfg` ao script `openrfid.py`, que grava a configuração combinada com `O_NOFOLLOW` e define as permissões do ficheiro como `0600`. Abre o diretório de registos com `O_DIRECTORY | O_NOFOLLOW`, verifica `openrfid.log` com `fstat` e evita ligações simbólicas na rotação à meia-noite e na limpeza das cópias de segurança. Se a escrita no ficheiro for recusada, as mensagens continuam a ser enviadas para `syslog` e `stderr`.
- `OpenRFID#47` O OpenRFID repete a leitura quando o UID está vazio, até ao limite habitual. Os pedidos recebidos durante a leitura mantêm todas as tentativas.
- `#725` O SpoolLink regista o consumo em milímetros por bobina no histórico de trabalhos do Moonraker (`spool_usage`). O Moonraker usa a estratégia `basic` para acompanhar este campo do histórico.
- `#1031` O diagnóstico de SSH via USB aguarda em segundo plano até 90 segundos a identificação do Dropbear e um endereço IPv4 de âmbito global em `eth0` ou `wlan0` (por DHCP ou estático).
- `#1023` `#981` O Firmware Config avalia `if_config` no próprio processo e usa no máximo duas linhas de execução para leituras.
- O `stream-webrtc` inclui `"iceServers": []` nas ofertas para que o Fluidd `v1.39.0` encaminhe os candidatos ICE que chegam mais tarde.
- `#553` `#1029` Os guias cobrem os cinco pacotes independentes, incluindo o Syncthing `v2.2.0`. Explicam como a U1 grava vídeos a intervalos com a câmara interna e como o `fix_timelapse` pode recuperar fotogramas existentes.
- Todos os clientes de atualização preservam todas as secções `## Notice`. O cliente OTA antigo verifica o URL de origem do firmware antes de o transferir.
- O pacote independente do OctoEverywhere passa de `5.4.1` para `5.5.2`.
- `OpenRFID#36` O OpenRFID lê a segunda e a terceira cor das etiquetas TigerTag.
- `OpenRFID#42` O OpenRFID reconhece os 18 tipos de material originais da Snapmaker, incluindo `PEBA` e `TPE`.
- `#1034` Os testes do SpoolLink exigem uma pesquisa estrita de componentes e verificam se uma nova leitura do cartão recarrega a bobina sem o componente `spoolman` do Moonraker.

## ForgeU1 1.1.0 {#forgeu1-110}

- O ForgeU1 integra as alterações de `upstream/develop` até `cf0fc0d8`. Mantém o HelixScreen `1.1.6` e o assistente próprio em vez de `#1026`.
- A Base `1.1.0` permite retomar a transmissão RTSP por cliente e inclui métricas do Prometheus para os quatro hotends, a ferramenta ativa e os canais dos alimentadores.
- O Firmware Config e o Filament Manager partilham uma definição de idioma no navegador. Os painéis Web e o site suportam 15 idiomas, incluindo hebraico. Os [guias offline](firmware_config.md) permanecem em inglês. As [traduções personalizadas do ecrã tátil](touchscreen_translations.md) seguem `#1032` upstream.
- O SpoolLink e o Filament Manager percorrem resultados do Spoolman para além de 1.000 bobinas. O OpenRFID lê a segunda cor das etiquetas Bambu de duas cores pela ordem correta dos bytes (`OpenRFID#50`).
- Uma mudança de ferramenta falhada limpa o temporizador. O [avanço inteligente na mudança de ferramenta](u1_apis.md#smart-toolchange-prime) (`u1-klipper#21`), o reforço da ventoinha dos drivers (`#932`) e o arrefecimento rápido do bico (`#903`) são opcionais. Verifique o suporte da placa e o comportamento de impressão antes de utilizar.
- As [regras de dispositivos USB](data_persistence.md#usb-device-rules) utilizam uma ativação opcional separada e um formato de regras restrito (`#1046`, `#1047`). As redes Wi-Fi guardadas persistem após reinícios (`#592`). Os diagnósticos ocultam valores `psk`. A exposição da câmara interna é automática por predefinição (`#862`).
- Instale a nova imagem Base para [HTTPS](https.md) (`#848`), [Syncthing](syncthing.md) (`#1042`) e Pushraker `0.4.9` (`#1048`). O HTTPS e o Syncthing estão desativados por predefinição. O Pushraker limita a utilização de memória ao ler ficheiros de impressão grandes.
- A exposição manual da câmara, a persistência das redes Wi-Fi e o Ask AI também exigem a imagem Base `1.1.0`. Nas versões anteriores da Base, recolha os diagnósticos no Firmware Config. A linha de comandos ainda usa o filtro antigo.
- O [Ask AI](assistant.md) é uma implementação separada apenas de leitura. Utiliza guias locais e um modelo opcional no navegador. Não executa qualquer modelo na impressora e não inclui código de `paxx12/ai-assistant`.
- O empacotador de recursos do anfitrião trata números inteiros com o bit mais significativo definido e nomes de ficheiros curtos. As verificações de pull requests também compilam `extended-paxx12`.

## Pull requests upstream integrados {#integrated-upstream-pull-requests}

Estes pull requests upstream estão integrados no fork `develop`. Todos os patches do Klipper, `fluidd.cfg` e Moonraker foram verificados em execução simulada face às fontes originais `2.2.0`. Continua a ser necessário testar na impressora antes da utilização diária.

| PR | Título | Notas |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | Em [`scripts/create_firmware.sh`](../scripts/create_firmware.sh). |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | O OpenRFID volta a tentar a subscrição do Moonraker no arranque. |
| `#827` | `Remote screen: proxy /screen/stream` | Consulte [Acesso ao ecrã remoto](remote_screen.md). |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | Compara nomes de anfitrião sem portas em `topbar.js`. |
| `#993` | `Run Firmware Config read commands in a small thread pool` | Com testes unitários. |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | Mantém as confirmações de ações durante a atualização e limita o tempo de leituras bloqueadas. |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | Alargado a `printer_v2.cfg` (`gd32h757`), com testes unitários. |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | Consulte [Integração Spoolman](spoolman.md). |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | Melhor tratamento de erros HTTP e recuperação do canal quando o Spoolman volta a ligar. |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | Substitui a localização ao carregar; limpa apenas `<printer> T<n>` ao descarregar. |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | Apenas cherry-pick: códigos de subtipo OpenRFID 9–18 e alternativa para subtipo desconhecido, mais `2.2.0` `Gradient` (`19`). |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | Um `SKU` estável e diferente de zero, para que `print_task_config` não descarte trocas OpenSpool. |
| `#942` | `Add configurable RFID holder mapping` | Mapeamento de suportes, bloqueio da pré-visualização da troca e comunicação de falhas no reinício. |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`; mantém a velocidade sem escala entre mudanças de ferramenta. |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | Movido para `11-patch-klipper` como `11_purifier_startup_detection.patch`; o `2.2.0` original ainda tem o erro. |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | Apenas patch do Moonraker, sem a alteração `toolchange_guard.cfg` do Klipper. |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | Atualiza também o patch de miniaturas `extended-afc`. |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | As chaves de `root` e a chave de anfitrião são guardadas em `/oem/dropbear/` (migradas de `/oem/printer_data/dropbear/`); as chaves de `lava` continuam em `/oem/printer_data/dropbear/`. Consulte [Acesso SSH](ssh_access.md). |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | Rebaseado para o contexto de `libv4l2-imposter.so`. |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen` (`libgui-screen-fix.so`), que também desativa a consulta periódica do conector DRM. |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | Consulte [Suporte de câmaras](camera_support.md). |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | Consulte [Compilar a partir do código-fonte](development.md). |
| `#1010` | `Update multiACE to v2.01` | Consulte [multiACE](multiace.md). |
| `#763` | `Park safely when pausing a print-by-object job` | Adaptado novamente ao `2.2.0` `fluidd.cfg` original: `INNER_PAUSE` evita objetos concluídos mais altos e `INNER_RESUME` move primeiro `XY`. |
| `#1043` | `Add a skew correction guide for extended/klipper/` | Consulte [Correção de desvio](skew_correction.md). |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`. As três definições ficam bloqueadas durante uma impressão. Consulte [Passos no início da impressão](tweaks.md#print-start-steps). |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | Novo overlay `43-feature-switch-print-extruder`. O commit do PR que fixa o Pushraker ficou de fora (o fork já inclui o `0.4.10`). Consulte [Mudar de cabeça durante a impressão](switch_print_extruder.md). |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | Novo overlay `44-feature-backup-toolhead`, desativado por predefinição. O fork ignora a pausa do `SWITCH_PRINT_EXTRUDER` e protege o ficheiro de restauro. Consulte [Cabeça de reserva](backup_toolhead.md). |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`, rebaseado sobre o patch de gradiente `05`. |

## Correções destinadas ao upstream (`wave-3`) {#upstream-targeted-fixes-wave-3}

Estes ramos baseiam-se diretamente em `upstream/develop` (`7a94b56a`) e estão integrados no fork `develop`:

| Issue / ramo | Resumo | Notas de integração |
|---|---|---|
| `chore/helixscreen-1.1.4` | Atualizar o HelixScreen incluído de `1.1.3` para `1.1.4` | SHA-256 e estrutura do arquivo verificados em `69-app-helixscreen` `extended-pkg/helixscreen` (relacionado com `#1012`/`#1021`). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | Aumentar o limite cgroup do OctoEverywhere para `128M` e supervisionar com `fake-service --retry 5` | Protege a rotação de registos, elimina o filtro de correspondência `-u lava` avariado em `S99cloud` e corrige o tratamento de `$DIR`/`$STATE_DIR` em `octoeverywhered`. |
| `#1028` (`fix/usb-enable-ssh-1028`) | Suportar `enable-ssh.txt` e o acionador USB `enable-ssh.txt.txt` em `S49extended-config` | Reativa `[remote_access] ssh = true` antes de `S50dropbear` iniciar e documenta o comportamento de recuperação em [Configuração do firmware](firmware_config.md) e [Acesso SSH](ssh_access.md). |
| `#986` (`fix/spoollink-direct-assign-986`) | Adicionar `POST /server/spoollink/assign` (`server.spoollink.assign`) e Klipper `status: "clear"` | Contorna a fila G-code a partir do Filament Manager (recorre a `SET_SPOOL_ID` apenas em `-32601`). Não executa `FLOW_RESET_K` ao limpar. |

Resolvido em `wave-4`: o SpoolLink suporta agora os valores especiais `-` e `none` no campo `variant` do Spoolman para indicar um subtipo explicitamente vazio, preservando a alternativa Snapmaker `Basic` quando o formulário deixa `variant` vazio ou `'""'`.

## Reforço da segurança, correções e opções do Firmware Config da fase 4 {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **Firmware Config**: `extended-config.py` utiliza um analisador tolerante, bloqueio de ficheiros e escritas atómicas. O backend Web acrescenta verificações CSRF da mesma origem, uma ação de cada vez (`409`), proteção de impressões ativas, entradas opcionais e cópia de segurança e restauro da configuração como `.tar.gz`. As ações são executadas no seu próprio cgroup e continuam após a desconexão do cliente. `S49extended-config` deixou de reiniciar em ciclo com uma unidade USB apenas de leitura e os ficheiros de ajustes v1 são removidos em `gd32h757`.
- **Execução e diagnósticos**: `fake-service` reinicia serviços com espera exponencial e reposição após 60 s de estabilidade. Supervisiona os serviços VPN, cloud, ecrã remoto e exportador Prometheus. Adiciona o arquivo tar `extended-diag` com dados sensíveis ocultos e um painel de estado da memória e dos cgroups, torna `extended-pkg` atómico com limites de tempo de transferência e recusa repositórios de chaves SSH que sejam ligações simbólicas.
- **Moonraker, OTA e câmara**: corrige a condição de concorrência `notify_klippy_ready` / `_klippy_started` e a procura de miniaturas em subpastas (também para `extended-afc`), adiciona `fork-firmware-upgrade.py` (GitHub Releases com verificação SHA-256) e adiciona um modo de transmissão da câmara interna e ligações para controlo da câmara.
- **SpoolLink e RFID**: limita as cores a 5, transmite o `SKU` da etiqueta, serializa a replicação da localização por canal e repete-a na reconexão, deixando de bloquear o arranque do Moonraker. Adiciona proteção contra UID duplicado (`#694`), cores de gradiente e alfa (`#818`), diagnóstico de perda de ID de bobina (`#1003`), valores especiais `variant` (`#897`) e preservação de `CARD_UID` (`#847`). Inclui o exportador de socket Unix do PR OpenRFID `#45`. O Filament Manager sanitiza argumentos G-code e suspende as consultas em separadores ocultos.
- **Segurança do Klipper**: torna configurável a pausa segura de impressão por objeto, adiciona hooks de ciclo de vida com erros isolados (`print_hooks.py`), executa `_CANCEL_PRINT_` após `TURN_OFF_HEATERS` e remove definições de drivers TMC não utilizadas de `tmc_autotune.cfg`.
- **CI e compilação**: corrige a correspondência de etiquetas do changelog, notas de lançamento rolling e chaves de cache, resolve comentários de PR por SHA do commit, executa mais testes unitários em pull requests, fixa `AFC-Klipper-Add-On` e adiciona `scripts/check_patches.sh` e `upstream_sync_check.yaml`.

### Novas páginas e opções do Firmware Config {#new-firmware-config-pages-and-toggles}

| Secção | Chave / ID | Controlo | Predefinição |
|---|---|---|---|
| Web | `protect_active_print` | Proteger impressões ativas (`true` / `false`) | `true` |
| Web | `config_restore` | Restauro da configuração alargada (`true` / `false`) | `true` |
| Recuperação (ação) | `export-extended-config` | Exportar cópia da configuração alargada (`tarfile`) | — |
| Câmara | `camera-internal-stream-mode` | Modo de transmissão da câmara interna (`webrtc` / `h264` / `mjpeg`) | `webrtc` |
| Câmara (ligações) | `internal-camera-controls`, `usb-camera-controls` | `/webcam/control`, `/webcam2/control` | — |
| Serviços (ação) | `restart-cameras` | Reiniciar transmissões de câmara | — |
| Integrações | `fork-firmware-upgrade` | Atualizações de firmware do fork (GitHub) (`none` / `stable` / `rolling`) | `none` |
| Atualizações (ações) | `fork-firmware-upgrade-check`, `fork-firmware-upgrade-install` | Procurar e instalar atualização de lançamento GitHub | — |
| Integrações | `spoolman_mirror_location` | Replicar localização do Spoolman (agora visível, `PRINTER_NAME` opcional) | `disabled` |
| Integrações | `spoolman_duplicate_uid_guard` | Proteção contra UID duplicado (`#694`) | `true` |
| Integrações | `spoolman_extended_colors` | Metadados de cor alargados (`#818`) | `true` |
| Integrações | `spoolman_drop_logging` | Diagnóstico de perda de ID de bobina (`#1003`) | `false` |
| Componentes Snapmaker | `openrfid_transport` | Transporte Moonraker do OpenRFID (`socket` / `http`) | `socket` |
| Preferências de impressão | `pbo_safe_pause` | Pausa segura de impressão por objeto (`enabled_2mm` / `enabled_5mm` / `disabled`) | `enabled_2mm` |
| Ajustes | `klipper_hooks` | Hooks de ciclo de vida do Klipper (`enabled` / `disabled`) | `enabled` |
| Ajustes | `wlan_powersave_disable` | Desativar poupança de energia Wi-Fi (`true` / `false`) | `true` |
| Monitorização e depuração | `service_supervisor` | Supervisor de reinício automático de serviços (`true` / `false`) | `true` |
| Monitorização e depuração | `memory_status` | Painel de estado da memória alargado (`true` / `false`) | `true` |
| Estado | `memory` | Painel de memória e cgroups (`ext/*`, `oom_kill`, `memory.peak`) | — |
| Resolução de problemas (ação) | `collect-extended-diag` | Recolher diagnósticos alargados (arquivo tar com dados sensíveis ocultos) | — |

## Contratos `u1control` da fase 7, independência do ecrã de IA e APIs modulares {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

Consulte [APIs e contratos ForgeU1](u1_apis.md) para esquemas de pedidos e respostas e objetos de estado do Klipper. Todas as adições da fase 7 permanecem em caminhos `04-modular-updates` (`U1_layer_*.tar.gz`).

- **Contratos**: nginx `auth_request` com `X-Api-Key`, JWT, cookie ou token de utilização única; `block_while_printing: true` em cada definição e ação que reinicie o Klipper ou o sistema; estado da exaustão do purificador; estado do SpoolLink; e `GET /firmware-config/api/capabilities`.
- **APIs**: RFID com leituras NTAG213 apenas de consulta, agendador de impressão, resumo e artefactos de calibração, telemetria de saúde, controlos de câmara e verificação prévia de impressão.
- **Objetos e ajustes do Klipper**: `CHAMBER_SOAK`, `u1_pause_at_layer`, `U1_QUIET_MODE`, `u1_toolchange_stats` e os opcionais `phase_stepping_unlocked` e `adaptive_pa_coil`.
- **Deteção de defeitos por IA**: funciona com qualquer um dos ecrãs (`25-ai-detection-guard.sh`, `17_defect_detection_webhooks_reply.patch`).

## Correções adaptadas de Snapmaker `u1-klipper` e `u1-moonraker` {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| PR upstream | Patch | Resumo |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | Altera `max(1.0, duty + 0.05)` para `min(1.0, duty + 0.05)` para que as tentativas de carregamento da fase 3 aumentem `0.85` progressivamente até `1.0` em vez de saltar para `1.0`–`1.20`. |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | Mantém a temperatura do bico validada do ficheiro G-code em `FLOW_CALIBRATE` mesmo que outro campo de velocidade seja rejeitado. |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | Comunica `max_z_velocity` e `max_z_accel` no estado `toolhead` quando definidos em `self.kin`. |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | Eleva em Z antes do primeiro movimento XY após sair de um objeto ignorado (sobre `#24`). |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | Mantém o fator de fluxo medido quando o mesmo filamento volta a ser alimentado durante uma pausa por falta de filamento. |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | Copia `result.get("print_stats", {})` com `dict(...)` para que os eventos de pausa e cancelamento sejam acionados sem um cliente WebSocket ligado. |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | Adiciona as cinco implementações mínimas em falta do analisador `BaseSlicer` da U1 para que slicers diferentes do Orca (como o Cura) não gerem `AttributeError`. |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | Adiciona `X-Request-Id` a `Access-Control-Allow-Headers` nas respostas CORS do Moonraker. |

Ignorados do upstream Snapmaker: `u1-fluidd` (`1.36.2`, anterior a `v1.39.0` do ForgeU1), `u1-moonraker#12` (conflita com `extended-afc`; `01_fix_unescaped_quotes.patch` já remove as aspas), `u1-moonraker#11` (já presente no original `2.2.0`), `u1-klipper#19` e `u1-moonraker#16` (marcados apenas para revisão), `u1-klipper#26` (PR em massa de 198 ficheiros) e `u1-klipper#16` (nova tentativa de estacionamento não testada com reposicionamento XY).

As páginas estáticas do Filament Manager não têm nginx `auth_request`, pois o carregamento de páginas não envia um token Bearer e devolveria `401` com `force_logins`. Os respetivos dados continuam a utilizar o WebSocket autenticado do Moonraker.

## Atualizações de aplicações e preparação do lançamento da fase 5 {#wave-5-application-updates-and-release-readiness}

| Componente | Anterior | Atualizado | Notas |
|---|---|---|---|
| Fluidd (`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` aceita a nova navegação `allowlist` apenas para root. |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | Pré-lançamento de correção do commit `ce7017c`. |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | Define `GOTOOLCHAIN=auto`, porque `go.mod` requer `go 1.25`. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | Compatível com `v1.0.3` e `v1.0.4`. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | PR apenas de documentação `#992`. |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) é executado com etiquetas de versionamento semântico ou por acionamento manual. Compila `extended`, `extended-afc` e `extended-multiace`, anexa as camadas modulares e o manifesto de aplicações e cria notas de lançamento a partir de [CHANGELOG.md](../CHANGELOG.md) com somas de verificação.
- `extended-config.py` mantém os ficheiros de bloqueio como ficheiros ocultos no Fluidd.
- `extended-diag` também oculta chaves `auth` e credenciais em URLs.
- `S99cloud` termina o cgroup do OctoEverywhere se este não terminar em 10 s.
- `01-check-ssh-config.patch` recusa diretórios `.ssh` que sejam ligações simbólicas.

Também resolvidos: `#981` (memória esgotada no Firmware Config: pool de leitura, limite cgroup `64M` e `fake-service`), `#883` (`02-subscription-cache-exclusions.patch`), `#835` (códigos de subtipo `#999`) e `#792` (opção **Alimentação do leitor RFID (posições 3 e 4)**).

## Integrações upstream, correções e opções do Firmware Config da fase 6 {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **Compilação e documentação**: compila `rsync 3.2.7` a partir do código-fonte com OpenSSL 3 (`#970`, `#632`), adiciona verificações de shebang, finais de linha e ambiente de compilação e cache atómica de transferências (`#801`), e documenta AllMyPrinters (`#1011`), ficheiros de recuperação (`#926`) e compatibilidade Wi-Fi (`#877`).
- **Klipper**: bloqueio de avanço de pressão por extrusora (`#745`), larguras de linha em percentagem na calibração de fluxo e tarefas de impressão (`#824`), limite de tempo de arranque do purificador (`#989`), bloqueio manual e velocidade mínima da ventoinha de exaustão (`#851`, `#895`), espera opcional pelo arrefecimento Panda Breath (`#708`, `#552`) e ajustes de `#842`, `#766`, `#735` e `#913`. `14_resonance_tester_debug_shapers.patch` corrige um `TEST_RESONANCES` `TypeError`. A calibração inteligente de fluxo (`#906`, `#556`) foi reformulada e partilha `[save_variables]` com `multiACE`.
- **Moonraker, autenticação e câmara**: suporte de metadados `#824`, alias de nome de anfitrião mDNS (`#975`), e reinício e encerramento do anfitrião a partir do Fluidd através da camada `sudo` de Desterly (`#783`), recusados com `409` durante uma impressão. O OctoEverywhere funciona com autenticação Web (`#752`). As transmissões de câmara podem exigir autenticação (`#653`); RTSP em `:8554` e `:8555` permanece aberto.
- **SpoolLink e RFID**: corrige a colisão `SET_SPOOL_ID` em `extended-afc` e remove espaços dos nomes de materiais e fornecedores (`#617`), atualiza cartões em cache a partir do Spoolman (`#902`), mantém o subtipo da etiqueta (`#366`), pode atribuir a bobina selecionada no Fluidd (`#617`) e documenta `SPOOLMAN_CORS_ORIGIN` (`#703`). O OpenRFID ganha cores de gradiente OpenSpool (`#818`), materiais de suporte Bambu (`#762`) e limpeza opcional de uma bobina sem etiqueta (`#999`). Um gravador opcional trata etiquetas OpenSpool NTAG215 e NTAG216 (`#1030`).
- **Sistema**: nome de anfitrião do dispositivo (`#979`), exclusão da gravação de MCUs atualizados (`#1024`), servidor de controlo Tailscale personalizado como Headscale (`#517`) e registo de diagnóstico SSH em USB (`#1031`).
- **Idiomas do ecrã tátil**: polaco, italiano e português europeu (`#1007`, `#917`), sem alterar o binário original `gui`.

### Novas definições do Firmware Config da fase 6 {#new-wave-6-firmware-config-settings}

| Secção | Chave / ID | Controlo | Predefinição |
|---|---|---|---|
| Web | `host_power_actions` | Reinício e encerramento do anfitrião a partir do Fluidd (`true` / `false`) | `true` |
| Acesso remoto | `protect_cameras` | Proteger transmissões de câmara (`true` / `false`) | `false` |
| Acesso remoto | `vpn_login_server` | URL opcional do servidor de controlo Tailscale (`LOGIN_SERVER`) | — |
| Rede | `hostname_mode` / `hostname` | Nome de anfitrião (`stock` / `auto` / `override`) | `stock` |
| Rede | `mdns_hostname_alias` | Alias de nome de anfitrião mDNS (`true` / `false`) | `true` |
| Deteção de filamento | `rfid_tag_writer` | Gravador de etiquetas RFID (`true` / `false`) | `false` |
| Deteção de filamento | `rfid_clear_stale` | Limpar bobina sem etiqueta (`true` / `false`) | `false` |
| Componentes Snapmaker | `gui_language` | Idioma do ecrã tátil (`stock` / `pl-PL` / `it-IT` / `pt-PT`) | `stock` |
| Integrações | `skip_current_mcu_flash` | Ignorar gravação de MCU atualizado (`true` / `false`) | `false` |
| Integrações | `spoolman_cache_reconcile` | Limpeza da cache de cartões Spoolman (`true` / `false`) | `true` |
| Integrações | `spoolman_keep_tag_subtype` | Manter subtipo da etiqueta (`true` / `false`) | `true` |
| Integrações | `spoolman_fluidd_assign` | Atribuir bobina selecionada no Fluidd (`true` / `false`) | `false` |
| Integrações | `panda_wait_cooldown` | Espera pelo arrefecimento Panda Breath (`enabled` / `disabled`) | `enabled` |
| Preferências de impressão | `smart_flow_calibration` | Calibração inteligente de fluxo (`disabled` / `enabled`) | `disabled` |
| Preferências de impressão | `exhaust_manual_lock` | Bloqueio manual da ventoinha de exaustão (`disabled` / `enabled`) | `disabled` |
| Preferências de impressão | `exhaust_min_speed` | Velocidade mínima da ventoinha de exaustão (`0` / `10` / `20` / `30`) | `0` |
| Ajustes | `host_temperature_sensor` | Sensor de temperatura da placa principal (`disabled` / `enabled`) | `disabled` |
| Ajustes | `z_accel` | Aceleração Z (`stock` / `300` / `200` / `100`) | `stock` |
| Ajustes | `idle_timeout` | Tempo limite de inatividade (`stock` / `600` / `1200` / `1800` / `3600`) | `stock` |
| Ajustes | `gcode_arcs` | Resolução de arcos (`stock` / `fine`) | `stock` |
| Ajustes | `shaper_graphs` | Gráficos do Input Shaper (`disabled` / `enabled`) | `disabled` |

### Aperfeiçoamentos da fase 6.1 e verificação do original `2.2.0.262` {#wave-61-polish-and-stock-220262-verification}

- **Proteção de energia (`08-guard-power-during-print.patch`)**: `/machine/reboot` e `/machine/shutdown` devolvem `409` enquanto `systemUpgrade.sh` ou `rk_ota` estiver em execução, mesmo com o Klipper inacessível ou `protect_active_print` desativado.
- **Alias mDNS (`07-mdns-hostname-alias.patch`)**: não regista `U1.local` no modo de nome de anfitrião `stock`, para que várias impressoras não entrem em conflito. Noutros modos, o `U1` original é resolvido para o nome de anfitrião do sistema. Os valores `mdns_hostname` personalizados são sempre registados.
- **Calibração inteligente de fluxo (`15_flow_calibrator_end_result.patch`)**: ignora a calibração apenas quando a extrusora de destino tem um `current_k` e regista o valor aplicado.
- **Análise NDEF (`12-add-ntag-raw-tag-access.patch`)**: só é rigorosa com `[components] rfid_tag_writer` ativado, para que etiquetas antigas e clonadas continuem legíveis sem essa opção.
- **Verificado face ao rootfs original `2.2.0.262` (Docker, sem impressora)**: ficheiros de nome de anfitrião, `matplotlib 3.8.2`, `systemUpgrade.sh`, `nginx -t` com as quatro localizações de câmara protegidas, a compilação `rsync 3.2.7` sob o carregador original e os patches `41-feature-generic-purifier` em `printer.cfg` e `printer_v2.cfg`.

## Sincronização upstream (`5f58921a`) e atualizações das aplicações incluídas {#upstream-sync-5f58921a-and-bundled-app-updates}

- **Integrado `upstream/develop` (`5f58921a`)**: inclui `Update HelixScreen to v1.1.4 (#1035)`.
- **HelixScreen `1.1.6`** (após `1.1.5`): adiciona correções para falta de filamento na U1, seletor de ferramenta no ecrã inicial, malha de mesa longa e tentativas de reconexão.
- **`prometheus-klipper-exporter` `v0.18.0`** (`61658f12`): adiciona o módulo opcional `snapmaker_purifier` para métricas da tampa superior.
- **Mainsail `v2.20.0` (`#1039`)**: integra por cherry-pick `1f26f66b`.
- **DragonBreath `v1.1.22`**: repõe a curva de temperatura NTC original (corrigindo o desvio de ~2 °C) e filtra picos isolados do ADC PTC com uma mediana de 3 amostras.
- **Comunicação do gravador de etiquetas RFID (`#1030`)**: integra por cherry-pick `01f49801`. `FILAMENT_TAG_PEEK` comunica etiquetas ausentes e falhas de leitura na consola, não como exceções no ecrã da U1, e `FILAMENT_TAG_WRITE` espera até `30 s` pelas verificações de etiquetas.
- **Suporte de leitura NTAG213 (`#1033`)**: `13-read-ntag213.patch` para na página 45, exceto se a etiqueta indicar NTAG215 ou NTAG216. Consulte [Suporte RFID](design/rfid.md).
- **Limpeza de etiqueta ausente do SpoolLink (`#1034`)**: **Limpar bobina quando a etiqueta está ausente** (`[spoolman] clear_missing_card`, predefinição `true`).
- **Documentação de recuperação da gravação (`#1037`)**: integra por cherry-pick `37437566` no [Guia de instalação](install.md).
- **Chaves SSH do anfitrião (`30-feature-ssh`)**: recusa uma chave Ed25519 do anfitrião que seja ligação simbólica e impõe `root:root` e `0600`.
- **Atualizações de firmware apenas do fork**: as compilações e o hook de arranque recusam espelhos upstream, e `fork_upgrade` utiliza `auto` por predefinição. Consulte [Atualização do firmware](firmware_upgrade.md).
- **Atualizações de firmware modular dividido (`04-modular-updates`)**: montagem de camadas apenas de leitura num `BASE_VERSION` exato, substituições de aplicações apenas de dados, reversão após 2 arranques não confirmados e limpeza de recuperação USB. Consulte [Atualizações de firmware modular dividido](modular_updates.md).

## Interface Snapmaker U1 Studio, documentação de ajuda offline e temas Fluidd/Mainsail {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- [Configuração do firmware](firmware_config.md) redesenhada com a paleta U1 Studio Dark e Light, barra de navegação responsiva, paleta de comandos (`/` ou `Ctrl+K`/`⌘K`), cartões de telemetria (sistema, rede, desgaste eMMC, memória), filtros de modificados e de categoria, diagrama de troca de suportes RFID `T0–T3` e painel de execução com temporizador e registo em direto.
- Adicionada documentação offline, empacotada por `scripts/build_docs_bundle.py` em `docs-bundle.json` (documentação do operador e índice completo) e `docs-reference.json` (documentação de desenvolvimento e conceção, carregada a pedido). Um renderizador Markdown apenas DOM e seguro contra XSS apresenta-a numa vista **Ajuda e documentação** e num painel de ajuda contextual.
- Adicionados temas U1 Studio para Fluidd e Mainsail (`[web] theme`: `u1-dark`, `u1-light` ou `stock`, predefinição `u1-dark`). A paragem de emergência mantém o vermelho de alto contraste, as substituições de utilizador `.theme/` e `.fluidd-theme/` continuam a aplicar-se e ambas as aplicações recebem o logótipo `u1.svg` de 4 cabeças de ferramenta.

## Problemas upstream conhecidos de `2.2.0` {#known-220-upstream-issues}

- **Perda de ligação do HelixScreen (`#1012`, `#1021`)**: Issues upstream abertas relatam perdas de ligação do HelixScreen (`disconnected`) ou falhas de ligação e atualização em compilações rolling `2.2.0` (`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`). A fase 4 adiciona `03-fix-klippy-ready-state.patch` em `12-patch-moonraker` para corrigir a condição de concorrência `notify_klippy_ready` / `_klippy_started` que expunha `startup` durante notificações de pronto; verifique o HelixScreen numa impressora antes de ativar `gui: helixscreen`.
- **Falhas de rede intermitentes (relatos `#973`)**: Vários utilizadores relataram desconexões Wi-Fi/rede a cada 2–3 minutos e picos de ping superiores a `3000 ms` em compilações `2.2.0.262`, enquanto outros relataram conectividade normal. Verifique a estabilidade da ligação na impressora de destino antes de impressões longas.
- **Ajustes TMC e compensação de vibração dos motores (não testado)**: `32-feature-klipper-tweaks` (`tmc_autotune.cfg` e `tmc_current.cfg`) substitui parâmetros dos drivers TMC2240/TMC2209 em placas principais equipadas com TMC (oculto em placas `gd32h757`; consulte [Ajustes do Klipper](tweaks.md) e [Versões da impressora](design/printer_versions.md)). A interação entre essas substituições e a compensação de vibração dos motores `2.2.0` não foi verificada em hardware.
- **Deteção de aglomerados com `[camera] internal: paxx12` (não testado)**: Quando `[camera] internal` é `paxx12`, `60-app-camera` inicia `lmd` com `libv4l2-imposter.so` (`1920x1080` NV12 através de `/tmp/capture-mipi-raw.sock` e `/dev/video11`). A deteção de aglomerados original `2.2.0` não foi verificada com o serviço de emulação de câmara `paxx12`.

## Lista de verificação da segurança da impressora {#printer-safety-verification-checklist}

Complete estas verificações numa impressora de teste antes de usar uma compilação do fork diariamente.

### Verificações 1.2.0 pendentes {#pending-120-checks}

- Verifique a migração das chaves SSH e o acesso após o reinício. Antes de voltar à versão `1.1.0`, prepare outra forma de acesso porque essa versão procura as chaves no local antigo.
- Meça a taxa de fotogramas da câmara interna. Depois de guardar as definições de Wi-Fi, confirme que apenas `root` pode aceder a `/oem/.hook-tmp` e que a ligação Wi-Fi é restabelecida após o reinício.

### Verificações 1.1.0 pendentes {#pending-110-checks}

Estas verificações exigem aprovação do operador e uma impressora física. Testes locais e emulação não as podem confirmar.

- Verifique a autenticação do Fluidd, as câmaras protegidas, o ecrã remoto e o Firmware Config com o Moonraker em execução e parado. Confirme a recuperação HTTPS e a autenticação de cliente.
- Instale uma atualização modular sobre uma Base mais antiga. Verifique a confirmação, a reversão após falha de arranque, a recuperação USB, a reconexão Wi-Fi e as permissões dos dispositivos USB.
- Compare a duração da mudança de ferramenta após uma troca falhada. Verifique o avanço de filamento, a temperatura de posicionamento preciso em Z, a limpeza, a purga, a calibração inteligente de fluxo e o restauro da ventoinha após conclusão e cancelamento.
- Verifique o arrefecimento dos drivers em placas suportadas, a exposição manual da câmara, a deteção de aglomerados no bico, os idiomas do ecrã tátil e a reconexão do HelixScreen.
- Registe os picos de memória em repouso e durante a impressão enquanto decorrem transferências Syncthing. Compare a memória da impressora com o Ask AI ligado e desligado. Meça separadamente a memória do navegador.

### Gravação de firmware nos MCU {#mcu-flashing}

- Confirme que o perfil de destino compila sem fuzz ou rejeições de patches (`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin`, e qualquer perfil de mod).
- Mantenha uma imagem original ou anterior `.bin` comprovadamente funcional numa unidade USB FAT32 para recuperação.
- Após a atualização local por USB, verifique que `mcu0` e todos os MCU de cabeças de ferramenta ligados (`head0`–`head3`) comunicam as versões esperadas e que o Klipper atinge `ready` sem falhas `check-restore` no arranque.

### Movimento {#motion}

- Verifique o posicionamento inicial `G28` e as transições de encaixe e desencaixe das quatro cabeças de ferramenta, procurando falsos erros do detetor de estacionamento (`#938`).
- Execute um teste de pausa e retoma de objeto ignorado (`#869`) e um teste de distância de segurança na pausa e retoma da impressão por objeto com um objeto alto já impresso (`#763`).
- Em placas TMC, se ativar `tmc_autotune.cfg` ou `tmc_current.cfg`, teste impressões curtas para detetar perda de passos, deslocamentos de camadas e ruído ou aquecimento anormal dos motores em comparação com a compensação de vibração `2.2.0`. Confirme que as placas `gd32h757` não carregam configurações TMC.

### Temperatura e ventoinhas {#thermal-and-fans}

- Verifique que as temperaturas da mesa e do hotend são lidas corretamente à temperatura ambiente e no valor definido, e confirme que `Heated Bed Type` (`Stock` ou `R3men Graphite Bed`) corresponde ao hardware instalado.
- Verifique as transições de velocidade da ventoinha de arrefecimento da peça e os tempos de `M106`/`M107` durante as mudanças de ferramenta (`#787`).
- Verifique `[fan_generic exhaust_fan]` e `[fan_generic circulation_fan]` (`#963`) e a deteção da presença da tampa superior após reinícios do Klipper (`#989`).

### Verificações antes do início da impressão {#print-start-gating}

- Carregue ficheiros G-code em subdiretórios (incluindo ficheiros com aspas nos metadados de filamento do slicer e miniaturas UFP) e verifique que as miniaturas e os parâmetros de início de impressão são analisados corretamente (`#750`, `#960`, `#971`).
- Verifique as verificações de bicos diferentes (`#929`) e a autorização de PCTG `0.2 mm` (`#930`) face aos mapeamentos de ferramentas esperados.
- Confirme que `afc-lite` e o mod completo `afc` não podem ser ativados em conjunto (`#962`) e verifique que os [hooks de impressão do Klipper](klipper_hooks.md) são acionados em `PRINT_START`, `PRINT_END` e `CANCEL_PRINT`.

### Bloqueio de acesso SSH {#ssh-lockout}

- Verifique que a autenticação SSH root existente funciona e que as chaves públicas são guardadas de forma persistente antes de mudar para o modo `pubkey_only` (`#937`).
- Teste a autenticação por chave numa nova sessão de terminal antes de fechar uma sessão root ativa.
- Confirme que a [Configuração do firmware](firmware_config.md) continua acessível por HTTP caso `Reset Extended to Defaults` seja necessário.

### Ecrã {#display}

- Deixe o ecrã tátil original entrar em suspensão e reativar-se durante vários ciclos para confirmar que o LCD físico recupera sem erros DRM/IOMMU de ecrã preto (`#896`).
- Verifique que o [Acesso ao ecrã remoto](remote_screen.md) (`/screen/stream`, `#827`) apresenta e atualiza imagens com a retroiluminação física ligada e desligada.
- Se testar o HelixScreen, monitorize o estado da ligação ao Moonraker e ao Klipper durante reinícios e períodos de inatividade (`#1012`, `#1021`), e mantenha `[camera] internal` definido como `paxx12` ou `snapmaker` para que `lmd` inicie.

### Identificação do filamento {#filament-identity}

- Verifique que as quatro posições de alimentação detetam etiquetas Snapmaker originais e etiquetas OpenRFID após o arranque e o reinício do Klipper (`#1025`), e verifique a ordem física dos suportes e o comportamento de troca (`#942`).
- Verifique a descodificação de subtipos Snapmaker (códigos `#999` 9–18, `Gradient` = 19 e alternativa `Basic` para subtipo desconhecido).
- Se utilizar o Spoolman, verifique a expiração da cache de cartões ao fim de 14 dias (`#1013`), a recuperação após reiniciar o Spoolman (`#748`) e a replicação da localização da bobina carregada (`#987`).
