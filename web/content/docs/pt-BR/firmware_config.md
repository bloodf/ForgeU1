---
title: "Configuração de firmware"
---

# Configuração de firmware {#firmware-configuration}


> Se você ainda usa `extended.cfg`, migre suas configurações para `extended2.cfg` ou use o Firmware Config. Atualizações a partir do ForgeU1 1.0.5 mantêm o `extended2.cfg` existente.

Você pode configurar o ForgeU1 de duas maneiras.

1. **Interface web Firmware Config** - Ferramenta web para gerenciar configurações, atualizações de firmware e diagnóstico
2. **extended2.cfg** - Arquivo de configuração para personalizar o comportamento do firmware

## Interface web Firmware Config {#firmware-config-web-interface}

Acesse a ferramenta Firmware Config em `http://<printer-ip>/firmware-config/` ou pelo botão **Firmware Config** na barra superior do Fluidd e do Mainsail. O botão abre uma nova aba. O Fluidd o exibe quando a conexão Moonraker selecionada usa o mesmo nome de host desta página, independentemente da porta, e o oculta quando outro nome de host está selecionado.

A interface está organizada em cinco visualizações (**Visão geral**, **Configurações**, **Ações**, **Atualizações e backup** e **Ajuda e documentação**) em uma barra de navegação responsiva (barra inferior em telas pequenas), com pesquisa unificada da paleta de comandos (`/` ou `Ctrl+K`/`⌘K`), filtros de categoria, opção **Apenas modificados** que mostra configurações diferentes dos padrões, marcadores `Idle only` nos controles bloqueados durante impressões, painel lateral contextual de ajuda (`?` em linhas, caixas de diálogo e cabeçalho) e seletor de tema `Auto` / `Dark` / `Light`. Configurações com duas opções usam seletores de opção segmentados; aquelas com três ou mais usam listas suspensas. Todos os recursos e toda a documentação são carregados localmente, sem fontes externas, CDNs ou scripts.

O Firmware Config e o Gerenciador de filamentos seguem o idioma do navegador por padrão. Use o seletor de idioma para substituí-lo. Ambas as páginas compartilham a preferência (`u1-locale`) neste navegador e na mesma origem. O hebraico usa layout da direita para a esquerda. Traduções ausentes e guias offline usam inglês. Leia guias traduzidos no [site do ForgeU1](https://forgeu1.vercel.app).

| Fluidd | Mainsail |
| --- | --- |
| ![Firmware Config na barra superior do Fluidd](screenshots/firmware-config-topbar.png) | ![Firmware Config na barra superior do Mainsail](screenshots/firmware-config-topbar-mainsail.png) |

**Observação:** A interface Firmware Config só fica disponível quando o modo avançado está ativado. Na tela sensível ao toque da impressora, acesse **Settings > Maintenance > Advanced Mode**, ative-o e reinicie a impressora.

![Visão geral do Firmware Config](screenshots/firmware-config.png)

### Estado {#status}

Exibe informações do sistema, incluindo:
- Versão do firmware base
- Versão e perfil da compilação
- Slot de firmware ativo (A/B)
- Nome do dispositivo

### Links rápidos {#quick-links}

Links dinâmicos conforme as configurações atuais:
- **Interface web** - Abre Fluidd/Mainsail
- **Câmera interna** - Transmissão da câmera (quando o serviço `v4l2-mpp` com aceleração de hardware está ativado)
- **Câmera USB** - Transmissão da câmera USB (quando ativada)
- **Tela remota** - Acesso remoto à tela (quando ativado)
- **Notificações push** - Configurações de notificação ([Notificações push](notifications.md))

### Configurações {#settings}

Após salvar, a caixa de diálogo aguarda as configurações atualizadas. Se a gravação funcionou, mas a página não conseguiu recarregá-las, feche a caixa e escolha **Atualizar** em vez de repetir a alteração. Solicitações de atualização expiram após 30 segundos. As ações ficam disponíveis conforme cada lista é carregada com seus pedidos de confirmação.

Altere configurações diretamente pela interface web:

| Configuração | Opções | Descrição |
|---------|---------|-------------|
| Interface | Fluidd, Mainsail | Alterna entre interfaces web |
| Tema web | Snapmaker U1 Dark, Snapmaker U1 Light, Original | Escolhe o tema Snapmaker U1 Studio para Fluidd e Mainsail (`[web] theme`, padrão `u1-dark`). Recarregue o Fluidd ou Mainsail após mudar; **Original** restaura as preferências nativas do aplicativo |
| Exigir login (somente Fluidd) | Ativado, Desativado | Exige login para acesso à API Moonraker |
| Regras de dispositivos USB | Desativado, Ativado | Aplica [permissões seriais USB ou configurações de energia de hub](data_persistence.md#usb-device-rules) na inicialização sem ativar o modo de depuração da tela sensível ao toque |
| Certificado HTTPS | Desativado, Autoassinado, Manual, ACME | Configura [HTTPS e certificados de cliente opcionais](https.md) |
| Syncthing | Desativado, Ativado | [Sincroniza pastas selecionadas](syncthing.md) com dispositivos pareados |
| Perguntar à IA | Desativado, Ativado | Mostra o [assistente do navegador somente leitura](assistant.md) |
| Exposição da câmera interna | Automático, Manual | Seleciona o controle de exposição da câmera interna com aceleração de hardware |
| Câmera interna | Aceleração de hardware (v4l2-mpp), Snapmaker, Desativado | Seleciona o serviço de câmera (valor INI `paxx12` mantido para compatibilidade) |
| Resolução da câmera interna | 1080p30, 1080p25, 1080p15, 1080p5 | Taxa de quadros da câmera interna (somente serviço `v4l2-mpp`; resolução fixa em 1080p para detecção por IA) |
| Transmissão RTSP da câmera | Ativado, Desativado | Ativa transmissão RTSP |
| Câmera USB | Ativado, Desativado | Ativa suporte à câmera USB |
| Resolução da câmera USB | 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5 | Resolução e taxa de quadros da câmera USB (somente serviço `v4l2-mpp`) |
| Tela remota | Ativado, Desativado | Ativa acesso remoto à tela |
| Proteger impressões ativas | Ativado, Desativado | Recusa alterações no Firmware Config e solicitações de reinicialização ou desligamento do host pelo Fluidd/Mainsail que interromperiam uma impressão ativa ([detalhes](#protect-active-prints)) |
| Restauração da configuração estendida | Ativado, Desativado | Mostra a seção de backup e restauração ([detalhes](#backup-and-restore)) |
| Reinicialização e desligamento do host pelo Fluidd | Ativado, Desativado | Permite os botões de reinicialização e desligamento do host no Fluidd e no Mainsail pelo auxiliar `sudo` autorizado |
| Proteger transmissões de câmera | Ativado, Desativado | Exige login no Moonraker para `/webcam/` até `/webcam4/` (somente Fluidd; RTSP `:8554`/`:8555` contorna nginx) |
| Exportador de métricas do Klipper | Ativado, Desativado | Ativa métricas Prometheus |
| Provedor de VPN | Nenhum, Tailscale | Ativa acesso remoto por VPN (experimental), com URL opcional de servidor de controle personalizado (Headscale) |
| Nuvem | Nenhum, OctoEverywhere | Ativa acesso remoto pela nuvem (experimental); funciona junto com autenticação web |
| Rede | Nome do host, Alias mDNS do nome do host | Configura nome de host DHCP/sistema ([nome do host](hostname.md)) e anúncio `<mdns_hostname>.local` |
| Componentes Snapmaker | Detecção de filamento, Gravador de tags RFID, Limpar carretel sem tag, Tipo de mesa aquecida, Alimentadores de filamento, Interface da tela sensível ao toque (experimental), Idioma da tela sensível ao toque | Seleciona hardware e componentes de interface integrados da Snapmaker ([traduções](touchscreen_translations.md)) |
| Integrações | Atualização de firmware, Ignorar gravação de MCUs atualizados, AFC Lite pelo Fluidd/Mainsail, Integração Spoolman, Armazenamento de tags do Spoolman, Limpeza do cache de cartões do Spoolman, Manter subtipo da tag, Atribuir carretel selecionado no Fluidd, Aquecedor de câmara PandaBreath / DragonBreath (mais opção de espera de resfriamento) | Integrações opcionais de acessórios e serviços |
| Preferências de impressão | Forçar calibração da malha da mesa, Processamento de objetos para malha adaptativa, Forçar timelapse, Pausa segura na impressão por objeto, Calibração inteligente de fluxo, Bloqueio manual do exaustor, Velocidade mínima do exaustor | Preferências de comportamento de impressão ([ajustes](tweaks.md)) |
| Ajustes | Velocidade máxima, TMC AutoTune, Corrente reduzida do TMC, Potência do leitor RFID (slots 3 e 4), Sensor de temperatura da placa principal, Aceleração de Z, Tempo limite de inatividade, Resolução de arco, Gráficos do Input Shaper, Hooks do ciclo de vida do Klipper, Desativar economia de energia do Wi-Fi | Ajustes experimentais do Klipper ([ajustes](tweaks.md)) |
| Diagnóstico | Desvio de cabeça de impressão com defeito | Desvio temporário de termistor para que as demais cabeças de impressão continuem utilizáveis ([faulty_toolhead](faulty_toolhead.md)) |

![Configurações do Firmware Config](screenshots/firmware-config-settings.png)

As alterações são aplicadas imediatamente e os serviços relevantes são reiniciados.

O Firmware Config executa uma alteração por vez. Uma alteração iniciada enquanto outra está em andamento é recusada com `Another operation is already in progress`. Uma alteração iniciada segue até o fim, mesmo se você fechar a página.

### Proteger impressões ativas {#protect-active-prints}

Enquanto uma impressão está em andamento ou pausada, o Firmware Config e o Moonraker recusam:

- Atualizações de firmware por URL ou arquivo
- Restauração de backup da configuração estendida
- **Reiniciar Klipper** e **Reiniciar sistema**
- Solicitações de reinicialização e desligamento do host pelo Fluidd e Mainsail (o Moonraker retorna HTTP `409`)
- **Redefinir configurações estendidas**, **Redefinir configurações e voltar ao firmware de backup** e **Mudar para firmware de backup**
- Outras configurações e ações marcadas com `block_while_printing: true` em seu arquivo YAML

Configurações sem essa marca ainda reiniciam serviços durante uma impressão. O Firmware Config consulta o estado da impressão no Moonraker. Se o Moonraker não responder em 2 segundos, a alteração é permitida para que você ainda possa reparar uma impressora com configuração danificada.

Para fazer essas alterações mesmo durante uma impressão, defina **Proteger impressões ativas** como **Desativado**.

### Potência do leitor RFID (slots 3 e 4) {#rfid-reader-power-slots-3-and-4}

Mantenha **Original** se todas as suas tags forem lidas corretamente. Os slots 3 e 4 compartilham um leitor, e com um carretel com tag no slot 4, o slot 3 pode não ser lido ou mostrar o filamento do slot 4. Nesse caso, escolha **Reduzida**, que reduz a potência do leitor dos slots 3 e 4 para cerca de um quarto. Ambos mudam juntos porque reduzir apenas o slot 3 fez o slot 4 parar de ler para um usuário. Os slots 1 e 2 nunca são alterados.

Se um slot parar de ler sua própria tag, volte para **Original** e verifique a posição da tag.

Para verificar uma alteração:

1. Carregue um carretel com tag nos slots 3 e 4.
2. Abra a página Filamento e pressione **Ler tags dos carretéis** algumas vezes. Alterar a configuração reinicia os leitores, portanto as tags precisam ser lidas novamente.
3. Repita com apenas o carretel do slot 3 e depois com apenas o do slot 4.

Cada slot deve mostrar seu próprio filamento todas as vezes. Detalhes: [Potência do leitor RFID](design/rfid.md#rfid-reader-power).

### Diagnóstico {#troubleshooting}

Ações disponíveis:
- **Mostrar versões dos MCUs** - Exibe versões de firmware dos microcontroladores
- **Coletar registros do sistema** - Gera e baixa registros do sistema para depuração
- **Exportar backup da configuração estendida** - Baixa a configuração estendida ([detalhes](#backup-and-restore))
- **Reiniciar Klipper** - Reinicia o serviço Klipper
- **Reiniciar Moonraker** - Reinicia o serviço Moonraker
- **Reiniciar sistema** - Reinicia a impressora
- **Reverter alterações** - Remove alterações de configuração e desativa a persistência de dados
- **Recuperar para firmware de backup** - Restaura a versão anterior do firmware

### Atalhos de teclado {#keyboard-shortcuts}

Quando o foco está fora de campos de texto, seletores e composição IME:

| Atalho | Ação |
| --- | --- |
| `/` ou `Ctrl+K` / `⌘K` | Abre pesquisa unificada em configurações, ações e documentação |
| `?` | Abre painel de ajuda contextual para a página atual |
| `ArrowUp` / `ArrowDown` | Move pelos resultados da pesquisa na paleta de comandos |
| `Home` / `End` | Vai ao primeiro ou último resultado da pesquisa |
| `Enter` | Abre o resultado de pesquisa selecionado |
| `Escape` | Fecha o painel, modal ou paleta de comandos no topo |

### Backup e restauração {#backup-and-restore}

**Exportar** baixa `extended-config-backup.tar.gz`, uma cópia da pasta `extended` com `extended2.cfg` e os arquivos em `klipper/` e `moonraker/`. Ela contém senhas e tokens armazenados nesses arquivos, portanto não a compartilhe publicamente. Ajustes que são links para arquivos no firmware são armazenados como cópias. Após uma restauração, eles permanecem como estavam no backup, e atualizações de firmware não os atualizam mais. Para vincular novamente um desses ajustes, desative-o e ative-o. O backup deixa de fora links simbólicos para qualquer coisa que não sejam arquivos em `extended/` ou `/usr/local/share/`, e links físicos para arquivos que pertencem a outro usuário.

Para restaurar um backup:

1. Selecione o arquivo `.tar.gz` e pressione **Restaurar**
2. A pasta `extended` atual é renomeada para `extended.backup.N`, e o backup ocupa seu lugar
3. Reinicie a impressora

O arquivo pode ter até 10 MB, e até 10 MB descompactado, com no máximo 500 entradas e 2 MB por arquivo. Arquivos compactados com links, arquivos de dispositivo ou caminhos fora da pasta são recusados, e a configuração atual permanece como está.

Defina **Restauração da configuração estendida** como **Desativado** para ocultar a seção e recusar envios de restauração.

### Atualização de firmware {#firmware-upgrade}

Atualize o firmware usando um dos dois métodos:

**Baixar por URL:**
1. Insira uma URL de firmware
2. Clique em "Baixar e atualizar"
3. O sistema baixa e instala o firmware

**Enviar arquivo:**
1. Selecione ou arraste e solte um arquivo de firmware
2. Clique em "Enviar e atualizar"
3. O arquivo é enviado e instalado

O sistema reinicia automaticamente após uma atualização bem-sucedida.

## Arquivo de configuração (extended2.cfg) {#configuration-file-extended2cfg}

Para configuração avançada, edite o arquivo de configuração diretamente.

### Localização do arquivo {#file-location}

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### Editar o arquivo de configuração {#editing-the-configuration-file}

O arquivo `extended2.cfg` é criado automaticamente pelo firmware.

Algumas opções do Firmware Config, como ajustes e auxiliares de diagnóstico, instalam arquivos em `extended/klipper/` ou `extended/moonraker/` em vez de gravar em `extended2.cfg`.

#### Pelo Fluidd/Mainsail {#via-fluiddmainsail}

1. Na impressora, acesse **Settings > Maintenance > Advanced Mode** e ative-o
2. Abra o Fluidd ou Mainsail no navegador (`http://<printer-ip>`)
3. Acesse a aba **Configuration**
4. Navegue até o diretório `extended` e abra `extended2.cfg`
5. Adicione ou altere suas opções de configuração (veja abaixo)
6. Salve o arquivo
7. Reinicie a impressora

#### Por SSH {#via-ssh}

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

Após salvar, reinicie a impressora.

### Opções de configuração {#configuration-options}

#### [web] {#web}

**frontend** - Seleção da interface web (apenas uma pode estar ativa)
- `fluidd` (padrão) - Interface web Fluidd
- `mainsail` - Interface web Mainsail

**firmware_config** - Ativa ou desativa a interface web Firmware Config
- `true` (padrão) - Firmware Config disponível em `/firmware-config/` quando o modo avançado está ativado
- `false` - Firmware Config desativado mesmo quando o modo avançado está ativado

**remote_screen** - Ativa o acesso remoto à tela em `http://<printer-ip>/screen/`
- `true` - Ativa visualização e controle por toque da tela remota no navegador
- `false` (padrão) - Acesso remoto à tela desativado

Observação: a tela remota requer configuração adicional do Moonraker. Consulte [Acesso remoto à tela](remote_screen.md) para a configuração completa.

**protect_active_print** - Recusa alterações do Firmware Config que interromperiam uma impressão ativa
- `true` (padrão) - Consulte [Proteger impressões ativas](#protect-active-prints)
- `false` - Permite essas alterações

**config_restore** - Restaura um backup da configuração estendida no Firmware Config
- `true` (padrão) - Consulte [Backup e restauração](#backup-and-restore)
- `false` - Oculta a seção e recusa envios de restauração

**host_power_actions** - Permite ações de reinicialização e desligamento do host pelo Fluidd e Mainsail
- `true` (padrão) - Cria `/run/host-power-actions.enabled` para que `/usr/bin/sudo` permita `reboot`, `poweroff` e `halt` autorizados
- `false` - Remove o arquivo de controle para que o auxiliar recuse comandos de energia do host

**protect_cameras** - Exige login no Moonraker para `/webcam/` até `/webcam4/`
- `true` - Exige `auth_request /webcam_auth_check;` nos locais de webcam do site nginx ativo (somente Fluidd; RTSP em `:8554` e `:8555` contorna nginx)
- `false` (padrão) - Mantém endpoints HTTP de webcam acessíveis sem login

#### [camera] {#camera}

**internal** - Seleção do serviço de câmera interna (apenas um pode estar ativo)
- `paxx12` (padrão) - Serviço de câmera v4l2-mpp com aceleração de hardware, WebRTC e timelapse
- `snapmaker` - Serviço nativo de câmera Snapmaker
- `none` - Desativa a câmera interna

**internal_resolution** - Taxa de quadros da câmera interna (somente serviço `v4l2-mpp`; resolução fixa em 1080p para detecção por IA)
- `1080p30`, `1080p25` (padrão), `1080p15`, `1080p5`

**usb** - Seleção do serviço de câmera USB
- `paxx12` - Ativa câmera USB com serviço `v4l2-mpp` acelerado por hardware em `http://<printer-ip>/webcam2/`
- `none` (padrão) - Câmera USB desativada

**usb_resolution** - Resolução e taxa de quadros da câmera USB (somente serviço `v4l2-mpp`)
- `1080p30`, `1080p25` (padrão), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`

**rtsp** - Ativa suporte à transmissão RTSP (somente serviço `v4l2-mpp`)
- `true` - Ativa transmissão RTSP em `rtsp://<printer-ip>:8554/stream` (interna) e `rtsp://<printer-ip>:8555/stream` (USB)
- `false` (padrão) - Transmissão RTSP desativada

**logs** - Destino dos registros do serviço de câmera
- `syslog` - Ativa registro em `/var/log/messages`

#### [components] {#components}

**rfid** - Sistema de detecção de tags de filamento
- `snapmaker` (padrão) - Leitor RFID integrado da Snapmaker
- `external` - Desativa leitores integrados (útil para leitores externos)
- `openrfid` - Detecção alternativa com suporte estendido a carretéis e tags
- `openrfid-generic` - Igual ao openrfid, identifica todos os fabricantes de carretéis como genéricos

Consulte [Detecção alternativa de filamento](design/rfid.md#enabling-openrfid) para instruções de configuração.

**rfid_tag_writer** - Ativa comandos de gravação de tags OpenSpool NTAG215/216 (`FILAMENT_TAG_PEEK`, `FILAMENT_TAG_WRITE`, `FILAMENT_TAG_CANCEL`)
- `true` - Carrega `filament_tag_writer` no Klipper
- `false` (padrão) - Mantém o gravador de tags desativado

**rfid_clear_stale** - Limpa informações de carretel armazenadas quando nenhuma tag responde ao carregar ou iniciar o Klipper
- `true` - Trata `FM175XX_CARD_ACTIVATE_ERR` no carregamento/inicialização como limpeza (edições manuais ainda são mantidas)
- `false` (padrão) - Mantém as informações de carretel armazenadas anteriormente

**skip_current_mcu_flash** - Ignora a gravação de MCUs que já executam a versão de firmware desejada durante `upgrade_all`
- `true` - Ignora gravações dos MCUs principal e das cabeças de impressão quando `get_mcu_version` corresponde a `MCU_DESC` (consulte [Canais de atualização de firmware](firmware_upgrade.md))
- `false` (padrão) - Grava todos os MCUs como o firmware original

**gui_language** - Idioma da interface original da tela sensível ao toque
- `stock` (padrão) - Idiomas do firmware original
- `pl-PL`, `it-IT`, `pt-PT` - Tradução incluída exibida no lugar do inglês; consulte [Traduções da tela sensível ao toque](touchscreen_translations.md)

Você também pode [enviar um idioma personalizado para a tela sensível ao toque](touchscreen_translations.md#uploading-a-language). O idioma da tela é independente da preferência do navegador.

#### [backup_toolhead] {#backup_toolhead}

**mode** - [Cabeça reserva](backup_toolhead.md) quando um carretel travar ou acabar
- `none` - Comportamento original (padrão)
- `auto` - Troca para uma cabeça com filamento compatível
- `screen` - Também permite escolher uma reserva na tela sensível ao toque

#### [rfid_power] {#rfid_power}

**slot34** - Potência do leitor RFID dos slots 3 e 4
- `stock` (padrão) - Potência da configuração original (`medium` para o slot 3 em algumas placas; caso contrário, potência total)
- `reduced` - Cerca de 25% da potência original para os slots 3 e 4

Consulte [Potência do leitor RFID](design/rfid.md#rfid-reader-power).

#### [remote_access] {#remote_access}

**ssh** - Ativa acesso remoto SSH por dropbear
- `true` - Ativa acesso SSH (login por senha e chave pública)
- `pubkey_only` - Ativa acesso SSH, somente login por chave pública (login por senha desativado)
- `false` (padrão) - SSH desativado

Consulte [Acesso SSH](ssh_access.md) para detalhes sobre chaves autorizadas e chaves do host.

**vpn** - Provedor de VPN para acesso remoto (apenas um pode estar ativo)
- `none` (padrão) - VPN desativada
- `tailscale` - Conecta à sua Tailnet pelo [Tailscale](https://tailscale.com)

**vpn_login_server** - URL opcional de servidor de controle Tailscale personalizado (por exemplo, Headscale), passada como `--login-server` para `tailscale up`

Consulte [Acesso remoto por VPN](vpn.md) para instruções de configuração.

**cloud**
- `none` (padrão) - Nenhum provedor de nuvem ativado.
- `octoeverywhere` - Acesso remoto [OctoEverywhere.com](https://octoeverywhere.com) (lê a chave de API do Moonraker por `moonraker.sock` quando a autenticação web está ativada)

Consulte [Nuvens para impressão 3D](cloud.md) para instruções de configuração.

#### [network] {#network}

**wlan_powersave_disable** - Desativa economia de energia do Wi-Fi
- `true` (padrão) - Desativa economia de energia do Wi-Fi
- `false` - Mantém o comportamento original de economia de energia do Wi-Fi

**hostname_mode** - Modo de nome do host DHCP e do sistema (consulte [Nome do host da impressora](hostname.md))
- `stock` (padrão) - Mantém o nome de host original `U1` e não executa o observador de renomeação
- `auto` - Sincroniza o nome do host a partir do nome da impressora
- `custom` - Usa `[network] hostname`

**hostname** - Nome de host RFC 1123 personalizado (1–63 caracteres) usado quando `hostname_mode` é `custom`

**mdns_hostname_alias** - Também anuncia `<mdns_hostname>.local` como serviço mDNS `_http._tcp` junto ao registro mDNS do número de série
- `true` (padrão) - Anuncia o alias quando válido e diferente do nome baseado no número de série
- `false` - Anuncia apenas o registro original do número de série

#### [runtime] {#runtime}

**service_supervisor** - Reinicia serviços do ForgeU1 quando falham
- `true` (padrão) - Executa Firmware Config e outros serviços suportados sob `fake-service`
- `false` - Inicia-os diretamente

#### [monitoring] {#monitoring}

**klipper_exporter** - Ativa exportador de métricas Prometheus para Klipper
- `:9101` - Ativa métricas em `http://<printer-ip>:9101/metrics`
- Formato personalizado: `[host]:port` (por exemplo, `127.0.0.1:9101`, `:8080`)
- Não definido (padrão) - Exportador do Klipper desativado

Consulte [Monitoramento](monitoring.md) para integração com Grafana, Home Assistant ou DataDog.

#### [spoolman] {#spoolman}

Gerenciado pelo Firmware Config em **Configurações → Integrações**. Chaves opcionais incluem `duplicate_uid_guard`, `extended_colors`, `log_spool_drops`, `cache_reconcile`, `keep_tag_subtype` e `fluidd_assign`. Consulte [Integração Spoolman](spoolman.md) para detalhes.

### Exemplo de configuração {#example-configuration}

```ini
[web]
# Web interface frontend: fluidd, mainsail
frontend: fluidd
# Enable access at http://<printer-ip>/firmware-config/: true, false
firmware_config: true
# Enable access at http://<printer-ip>/screen/: true, false
remote_screen: false
# Refuse Firmware Config changes that would stop a print while one is active: true, false
# protect_active_print: true
# Allow restoring an extended config backup in Firmware Config: true, false
# config_restore: true

[camera]
# Internal (Case) camera options: paxx12, snapmaker, none
internal: paxx12
# Internal (Case) camera resolution/framerate preset, resolution is always 1080p: 1080p30, 1080p25, 1080p15, 1080p5
# internal_resolution: 1080p25
# External (USB) camera options: paxx12, none
usb: none
# External (USB) camera resolution/framerate preset: 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5
# usb_resolution: 1080p25
# Enable RTSP streaming server: true, false
rtsp: false

[components]
# Filament tag detection system: external, snapmaker, openrfid, openrfid-generic
rfid: snapmaker

[remote_access]
# Enable SSH access: true, pubkey_only, false
ssh: false
# VPN provider for remote access: none, tailscale
# Must SSH and run "tailscale up" to complete login flow
vpn: none
# Cloud: none, octoeverywhere
# - none - No cloud services enabled.
# - octoeverywhere - OctoEverywhere.com remote access
cloud: none

[monitoring]
# Enable Klipper Prometheus exporter on specified address
# klipper_exporter: :9101
```

### Identificar configurações personalizadas {#identifying-customized-settings}

Quando você modifica um arquivo de configuração, o sistema cria automaticamente um arquivo `.default` ao lado dele contendo os valores padrão originais. Por exemplo, se você personalizar `extended2.cfg`, encontrará `extended2.cfg.default` no mesmo diretório.

Isso facilita:
- Ver quais arquivos você personalizou
- Comparar suas alterações com os padrões
- Restaurar valores padrão quando necessário

Os arquivos `.default` são atualizados a cada inicialização para refletir os padrões do firmware atual.

## Observações importantes {#important-notes}

- Após alterar `extended2.cfg`, reinicie a impressora para que as alterações entrem em vigor
- O arquivo usa formato INI com seções como `[camera]` e `[web]`
- Linhas iniciadas por `#` são comentários e ignoradas
- Se `extended2.cfg` tiver uma linha que não possa ser interpretada, os serviços usarão suas configurações padrão até que seja corrigida
- Apenas um serviço de câmera pode estar ativo por vez para a câmera interna
- Apenas uma interface web pode estar ativa por vez
- Muitas configurações do Firmware Config atualizam `extended2.cfg`, mas algumas opções também
  gerenciam arquivos em `extended/klipper/` ou `extended/moonraker/`

## Recuperação e redefinição {#recovery--reset}

### Redefinir configuração padrão {#reset-to-default-configuration}

Para restaurar a configuração estendida padrão, remova ou renomeie a pasta `extended` na aba Configuration do Fluidd/Mainsail e reinicie.

### Recuperação de senha {#password-recovery}

Se você esquecer a senha de administrador do Moonraker quando Exigir login/senha (somente Fluidd) estiver ativado:

1. Crie um arquivo vazio chamado `extended-recover.txt` em uma unidade USB
2. Insira a unidade USB na impressora
3. Reinicie a impressora
4. Será feito backup da configuração estendida (incluindo configurações de autenticação), que será redefinida
5. Remova a unidade USB
6. Reative Exigir login/senha (somente Fluidd) no Firmware Config para gerar uma nova senha de administrador

**Importante:** O método `extended-recover.txt` redefine TODA a configuração estendida, não apenas a autenticação. Suas outras configurações (câmera, VPN etc.) também serão redefinidas para os padrões.

### Recuperação de problemas de configuração {#recovery-from-configuration-issues}

Se uma configuração inválida danificar o Moonraker (a impressora não se conecta ao Wi-Fi):

1. Crie um arquivo vazio chamado `extended-recover.txt` em uma unidade USB
2. Insira a unidade USB na impressora
3. Reinicie a impressora
4. Será feito backup da configuração estendida em `extended.backup.N` e ela será redefinida para os padrões
5. Remova a unidade USB (o arquivo de recuperação será excluído automaticamente)

No Windows com "Ocultar as extensões dos tipos de arquivo conhecidos" ativado, o arquivo pode ser salvo como `extended-recover.txt.txt`. Ambos os nomes são reconhecidos.

A impressora precisa conseguir excluir `extended-recover.txt` e `full-recover.txt`. Se a unidade USB estiver protegida contra gravação, a recuperação será ignorada, pois se repetiria a cada inicialização.

**Importante:** Tanto `extended-recover.txt` quanto `full-recover.txt` redefinem `[remote_access]` `ssh` para `false`. Se a configuração inicial não puder terminar, o SSH ficará inacessível a menos que você também coloque `enable-ssh.txt` na unidade USB (consulte [Reativar SSH por USB](#re-enabling-ssh-via-usb)).

### Recuperação completa {#full-recovery}

Se a redefinição estendida acima não for suficiente — por exemplo, uma alteração persistida ou sinalizador `/oem/.debug` mantém um estado danificado entre reinicializações — use a recuperação completa. Além de redefinir a configuração estendida, ela remove `/oem/.printer_data` e `/oem/.debug` e reinicia para que a sobreposição (`S01aoverlayfs`) e os dados da impressora (`S48setup-lava-env`) sejam reconstruídos a partir dos padrões na próxima inicialização.

1. Crie um arquivo vazio chamado `full-recover.txt` em uma unidade USB
   (`full-recover.txt.txt` também é reconhecido)
2. Insira a unidade USB na impressora
3. Reinicie a impressora
4. A impressora remove o arquivo de recuperação, limpa os sinalizadores de persistência e depuração,
   marca a configuração estendida para redefinição e reinicia
5. Remova a unidade USB

**Importante:** A recuperação completa redefine TODA a configuração estendida (incluindo `[remote_access]` `ssh` de volta para `false`) e limpa alterações persistidas e dados da impressora. Use somente quando uma redefinição normal `extended-recover.txt` não resolver o problema.

### Reativar SSH por USB {#re-enabling-ssh-via-usb}

Tanto `extended-recover.txt` quanto `full-recover.txt` redefinem `[remote_access]` `ssh` em `extended2.cfg` para `false`, bloqueando o SSH se a configuração inicial não puder terminar. Para ativar o SSH na inicialização sem a tela sensível ao toque ou a interface web:

1. Crie um arquivo vazio chamado `enable-ssh.txt` em uma unidade USB FAT32
   (`enable-ssh.txt.txt` também é reconhecido no Windows com extensões de arquivo ocultas)
2. Insira a unidade USB na impressora
3. Reinicie a impressora
4. Durante a inicialização, `S49extended-config` define `[remote_access]` `ssh` como `true` em
   `extended2.cfg`, grava `/mnt/udisk/enable-ssh-log.txt` com o resultado e os endereços IPv4 atuais e exclui o arquivo de acionamento somente se a atualização for bem-sucedida e a leitura de `[remote_access]` `ssh` retornar `true`; caso contrário, `enable-ssh.txt` permanece na unidade USB e o registro informa o erro e sugere `extended-recover.txt`.
5. A impressora aguarda em segundo plano por até 90 segundos pela resposta do Dropbear e pela atribuição de um endereço IPv4. No registro, `dropbear` indica se o serviço responde e `ssh_enable` indica se a configuração foi aplicada. Espere 2 minutos completos antes de remover a unidade USB.

Você pode colocar `enable-ssh.txt` junto a `extended-recover.txt` (ou `full-recover.txt`) na mesma unidade USB para redefinir a configuração e manter o SSH ativado após a recuperação.

### Extensões personalizadas instaladas por SSH {#custom-extensions-installed-via-ssh}

Os métodos de recuperação acima redefinem apenas alterações feitas pela configuração estendida suportada. Instalar extensões ou modificações de terceiros por SSH (por exemplo, [helixscreen](https://github.com/prestonbrown/helixscreen)) grava arquivos fora desse mecanismo, portanto nem `extended-recover.txt` nem `full-recover.txt` garantem desfazê-las. Essas alterações podem danificar o sistema e, em alguns casos, dificultar muito a recuperação.

Instale extensões personalizadas por SSH somente se entender os riscos e souber como restaurar a impressora. Se algo falhar, tente a recuperação nesta ordem:

1. `extended-recover.txt` — redefine somente a configuração estendida
2. `full-recover.txt` — também limpa alterações persistidas, dados da impressora e o sinalizador de
   depuração e reinicia
3. Grave novamente o firmware original ou o ForgeU1 (consulte o [guia de instalação](install.md)) se
   nenhum dos métodos de recuperação corrigir o problema

## Documentação relacionada {#related-documentation}

- [Suporte à câmera](camera_support.md) - Recursos de câmera e transmissão WebRTC
- [Inclusões personalizadas do Klipper e Moonraker](klipper_includes.md) - Adicione arquivos de configuração personalizados
- [Hooks de impressão do Klipper](klipper_hooks.md) - Reaja a eventos do ciclo de vida da impressão por macros de hook
- [Persistência de dados](data_persistence.md) - Entenda o armazenamento persistente
- [Acesso remoto por VPN](vpn.md) - Acesso remoto seguro pelo Tailscale
- [Aquecedor de câmara Panda Breath](panda_breath.md) - Integração BIQU Panda Breath com Klipper
