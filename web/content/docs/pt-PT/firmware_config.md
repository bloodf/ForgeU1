---
title: "Configuração do firmware"
---

# Configuração do firmware {#firmware-configuration}


> Se ainda usa `extended.cfg`, migre as definições para `extended2.cfg` ou use o Firmware Config. As atualizações a partir do ForgeU1 1.0.5 mantêm o `extended2.cfg` existente.

Pode configurar o ForgeU1 de duas formas.

1. **Interface Web Firmware Config** - Ferramenta Web para gerir definições, atualizações de firmware e resolução de problemas
2. **extended2.cfg** - Ficheiro de configuração para personalizar o comportamento do firmware

## Interface Web Firmware Config {#firmware-config-web-interface}

Aceda à ferramenta Firmware Config em `http://<printer-ip>/firmware-config/` ou através de **Firmware Config** na barra superior do Fluidd e do Mainsail. O botão abre num novo separador. O Fluidd apresenta-o quando a ligação Moonraker selecionada usa o mesmo nome de anfitrião desta página, independentemente da porta, e oculta-o quando está selecionado outro nome de anfitrião.

A interface está organizada em cinco vistas (**Visão geral**, **Definições**, **Ações**, **Atualizações e cópia de segurança** e **Ajuda e documentação**) numa barra de navegação adaptável (barra inferior em ecrãs pequenos), com pesquisa unificada na paleta de comandos (`/` ou `Ctrl+K`/`⌘K`), filtros de categoria, opção **Apenas modificadas** para mostrar definições diferentes das predefinidas, marcadores `Idle only` nos controlos bloqueados durante impressões, painel de ajuda contextual deslizante (`?` em linhas, caixas de diálogo e cabeçalho) e seletor de tema `Auto` / `Dark` / `Light`. As definições com duas opções usam botões de seleção segmentados; as que têm três ou mais opções usam listas pendentes. Todos os recursos e documentação são carregados localmente, sem tipos de letra externos, CDN ou scripts.

O Firmware Config e o Filament Manager seguem o idioma do navegador por predefinição. Use o seletor de idioma para o alterar. Ambas as páginas partilham a preferência (`u1-locale`) neste navegador e na mesma origem. O hebraico usa disposição da direita para a esquerda. As traduções em falta e os guias offline usam inglês. Leia os guias traduzidos no [site ForgeU1](https://forgeu1.vercel.app).

| Fluidd | Mainsail |
| --- | --- |
| ![Firmware Config na barra superior do Fluidd](screenshots/firmware-config-topbar.png) | ![Firmware Config na barra superior do Mainsail](screenshots/firmware-config-topbar-mainsail.png) |

**Nota:** A interface Firmware Config só está disponível quando o modo avançado está ativado. No ecrã tátil da impressora, aceda a **Settings > Maintenance > Advanced Mode**, ative-o e reinicie a impressora.

![Visão geral do Firmware Config](screenshots/firmware-config.png)

### Estado {#status}

Apresenta informações do sistema, incluindo:
- Versão do firmware base
- Versão e perfil da compilação
- Posição do firmware ativo (A/B)
- Nome do dispositivo

### Ligações rápidas {#quick-links}

Ligações dinâmicas com base nas definições atuais:
- **Interface Web** - Abre o Fluidd/Mainsail
- **Câmara interna** - Transmissão de câmara (quando o serviço `v4l2-mpp` com aceleração por hardware está ativado)
- **Câmara USB** - Transmissão de câmara USB (quando ativada)
- **Ecrã remoto** - Acesso ao ecrã remoto (quando ativado)
- **Notificações push** - Definições de notificações ([Notificações push](notifications.md))

### Definições {#settings}

Após guardar, a caixa de diálogo aguarda as definições atualizadas. Se a operação tiver sido bem-sucedida, mas a página não as conseguir recarregar, feche a caixa de diálogo e escolha **Atualizar** em vez de repetir a alteração. Os pedidos de atualização expiram após 30 segundos. As ações ficam disponíveis à medida que cada lista é carregada, com os respetivos pedidos de confirmação.

Altere definições diretamente na interface Web:

| Definição | Opções | Descrição |
|---------|---------|-------------|
| Interface | Fluidd, Mainsail | Alterne entre interfaces Web |
| Tema Web | Snapmaker U1 escuro, Snapmaker U1 claro, Original | Escolha o tema Snapmaker U1 Studio para Fluidd e Mainsail (`[web] theme`, predefinição `u1-dark`). Recarregue o Fluidd ou Mainsail após a mudança; **Original** repõe as preferências nativas da aplicação |
| Exigir início de sessão (apenas Fluidd) | Ativado, Desativado | Exija início de sessão para acesso à API Moonraker |
| Regras de dispositivos USB | Desativado, Ativado | Aplique [permissões série USB ou definições de energia de concentradores](data_persistence.md#usb-device-rules) no arranque sem ativar o modo de diagnóstico do ecrã tátil |
| Certificado HTTPS | Desativado, Autoassinado, Manual, ACME | Configure [HTTPS e certificados de cliente opcionais](https.md) |
| Syncthing | Desativado, Ativado | [Sincronize pastas selecionadas](syncthing.md) com dispositivos emparelhados |
| Perguntar à IA | Desativado, Ativado | Mostre o [assistente de navegador só de leitura](assistant.md) |
| Exposição da câmara interna | Automático, Manual | Selecione o controlo de exposição da câmara interna com aceleração por hardware |
| Câmara interna | Aceleração por hardware (v4l2-mpp), Snapmaker, Desativado | Selecione o serviço de câmara (valor INI `paxx12` mantido por compatibilidade) |
| Resolução da câmara interna | 1080p30, 1080p25, 1080p15, 1080p5 | Frequência de fotogramas da câmara interna (apenas serviço `v4l2-mpp`; resolução fixa em 1080p para deteção por IA) |
| Transmissão RTSP da câmara | Ativado, Desativado | Ative a transmissão RTSP |
| Câmara USB | Ativado, Desativado | Ative o suporte de câmara USB |
| Resolução da câmara USB | 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5 | Resolução e frequência de fotogramas da câmara USB (apenas serviço `v4l2-mpp`) |
| Ecrã remoto | Ativado, Desativado | Ative o acesso ao ecrã remoto |
| Proteger impressões ativas | Ativado, Desativado | Recuse alterações no Firmware Config e pedidos de reinício/encerramento do anfitrião pelo Fluidd/Mainsail que interrompam uma impressão ativa ([detalhes](#protect-active-prints)) |
| Restauro da configuração alargada | Ativado, Desativado | Mostre a secção de cópia de segurança e restauro ([detalhes](#backup-and-restore)) |
| Reinício e encerramento do anfitrião a partir do Fluidd | Ativado, Desativado | Permita os botões de reinício/encerramento do anfitrião do Fluidd e Mainsail através do auxiliar `sudo` autorizado |
| Proteger transmissões de câmara | Ativado, Desativado | Exija início de sessão no Moonraker para `/webcam/` a `/webcam4/` (apenas Fluidd; RTSP `:8554`/`:8555` contorna o nginx) |
| Exportador de métricas do Klipper | Ativado, Desativado | Ative métricas Prometheus |
| Fornecedor de VPN | Nenhum, Tailscale | Ative o acesso remoto por VPN (experimental), com URL opcional de servidor de controlo personalizado (Headscale) |
| Nuvem | Nenhum, OctoEverywhere | Ative o acesso remoto pela nuvem (experimental); funciona em conjunto com a autenticação Web |
| Rede | Nome do anfitrião, Nome alternativo de anfitrião mDNS | Configure o nome de anfitrião DHCP/sistema ([nome do anfitrião](hostname.md)) e o anúncio `<mdns_hostname>.local` |
| Componentes Snapmaker | Deteção de filamento, Escritor de etiquetas RFID, Limpar bobina sem etiqueta, Tipo de mesa aquecida, Alimentadores de filamento, Interface do ecrã tátil (experimental), Idioma do ecrã tátil | Selecione hardware Snapmaker integrado e componentes da interface ([traduções](touchscreen_translations.md)) |
| Integrações | Atualização de firmware, Ignorar instalação em MCU atualizados, AFC Lite através do Fluidd/Mainsail, Integração Spoolman, Armazenamento de etiquetas Spoolman, Limpeza da cache de cartões Spoolman, Manter subtipo da etiqueta, Atribuir bobina selecionada no Fluidd, Aquecedor da câmara PandaBreath / DragonBreath (mais opção de espera pelo arrefecimento) | Integrações opcionais de acessórios e serviços |
| Preferências de impressão | Forçar calibração da malha da mesa, Processamento de objetos para malha adaptativa, Forçar imagens sequenciais, Pausa segura na impressão por objeto, Calibração inteligente de fluxo, Bloqueio manual da ventoinha de extração, Velocidade mínima da ventoinha de extração | Preferências de comportamento de impressão ([ajustes](tweaks.md)) |
| Ajustes | Velocidade máxima, TMC AutoTune, Corrente reduzida TMC, Potência do leitor RFID (posições 3 e 4), Sensor de temperatura da placa principal, Aceleração Z, Tempo limite de inatividade, Resolução dos arcos, Gráficos do Input Shaper, Rotinas do ciclo de vida do Klipper, Desativar poupança de energia Wi-Fi | Ajustes experimentais do Klipper ([ajustes](tweaks.md)) |
| Resolução de problemas | Contornar cabeça de impressão avariada | Desvio temporário do termístor de uma cabeça de impressão para continuar a usar as restantes ([faulty_toolhead](faulty_toolhead.md)) |

![Definições do Firmware Config](screenshots/firmware-config-settings.png)

As alterações são aplicadas imediatamente e os serviços relevantes são reiniciados.

O Firmware Config executa uma alteração de cada vez. Uma alteração iniciada enquanto outra está em curso é recusada com `Another operation is already in progress`. Uma alteração iniciada é executada até ao fim, mesmo que feche a página.

### Proteger impressões ativas {#protect-active-prints}

Enquanto uma impressão está ativa ou em pausa, o Firmware Config e o Moonraker recusam:

- Atualizações de firmware a partir de um URL ou ficheiro
- Restauro de uma cópia de segurança da configuração alargada
- **Reiniciar Klipper** e **Reiniciar sistema**
- Pedidos de reinício e encerramento do anfitrião pelo Fluidd e Mainsail (o Moonraker devolve HTTP `409`)
- **Repor definições alargadas**, **Repor firmware alargado para firmware de cópia de segurança** e **Mudar para firmware de cópia de segurança**
- Outras definições e ações assinaladas com `block_while_printing: true` no respetivo ficheiro YAML

As definições sem essa marca continuam a reiniciar serviços durante uma impressão. O Firmware Config pede o estado da impressão ao Moonraker. Se o Moonraker não responder em 2 segundos, a alteração é permitida, para que possa continuar a reparar uma impressora com configuração danificada.

Para efetuar estas alterações durante uma impressão, defina **Proteger impressões ativas** como **Desativado**.

### Potência do leitor RFID (posições 3 e 4) {#rfid-reader-power-slots-3-and-4}

Mantenha **Original** se todas as etiquetas forem lidas corretamente. As posições 3 e 4 partilham um leitor e, com uma bobina etiquetada na posição 4, a posição 3 pode não ser lida ou pode mostrar o filamento da posição 4. Nesse caso, escolha **Reduzido**, que reduz a potência do leitor das posições 3 e 4 para cerca de um quarto. Ambas mudam em conjunto porque reduzir apenas a posição 3 fez com que a posição 4 deixasse de ler para um utilizador. As posições 1 e 2 nunca são alteradas.

Se uma posição deixar de ler a própria etiqueta, volte a **Original** e verifique a colocação da etiqueta.

Para verificar uma alteração:

1. Carregue uma bobina etiquetada nas posições 3 e 4.
2. Abra a página Filamento e prima **Ler etiquetas de bobinas** algumas vezes. Alterar a definição reinicia os leitores, pelo que as etiquetas têm de ser lidas novamente.
3. Repita apenas com a bobina da posição 3 e depois apenas com a bobina da posição 4.

Cada posição deve mostrar o respetivo filamento em todas as leituras. Detalhes: [Potência do leitor RFID](design/rfid.md#rfid-reader-power).

### Resolução de problemas {#troubleshooting}

Ações disponíveis:
- **Mostrar versão dos MCU** - Apresenta as versões de firmware dos microcontroladores
- **Recolher registos do sistema** - Gera e transfere registos do sistema para diagnóstico
- **Exportar cópia de segurança da configuração alargada** - Transfere a configuração alargada ([detalhes](#backup-and-restore))
- **Reiniciar Klipper** - Reinicia o serviço Klipper
- **Reiniciar Moonraker** - Reinicia o serviço Moonraker
- **Reiniciar sistema** - Reinicia a impressora
- **Reverter alterações** - Remove alterações de configuração e desativa a persistência de dados
- **Recuperar para firmware de cópia de segurança** - Restaura a versão anterior do firmware

### Atalhos de teclado {#keyboard-shortcuts}

Quando o foco está fora de campos de texto, seletores e composição IME:

| Atalho | Ação |
| --- | --- |
| `/` ou `Ctrl+K` / `⌘K` | Abrir pesquisa unificada em definições, ações e documentação |
| `?` | Abrir painel de ajuda contextual da página atual |
| `ArrowUp` / `ArrowDown` | Percorrer resultados da pesquisa na paleta de comandos |
| `Home` / `End` | Saltar para o primeiro ou último resultado da pesquisa |
| `Enter` | Abrir o resultado de pesquisa selecionado |
| `Escape` | Fechar o painel, janela modal ou paleta de comandos no topo |

### Cópia de segurança e restauro {#backup-and-restore}

**Exportar** transfere `extended-config-backup.tar.gz`, uma cópia da pasta `extended` com `extended2.cfg` e os ficheiros em `klipper/` e `moonraker/`. Contém quaisquer palavras-passe e tokens guardados nesses ficheiros, pelo que não deve ser partilhada publicamente. Os ajustes que são ligações a ficheiros no firmware são guardados como cópias. Após o restauro, mantêm-se como estavam na cópia de segurança e as atualizações de firmware deixam de os atualizar. Para voltar a associar um desses ajustes, desative-o e ative-o. A cópia de segurança exclui ligações simbólicas para algo que não sejam ficheiros em `extended/` ou `/usr/local/share/`, e ligações físicas para ficheiros que pertençam a outro utilizador.

Para restaurar uma cópia de segurança:

1. Selecione o ficheiro `.tar.gz` e prima **Restaurar**
2. A pasta `extended` atual é renomeada para `extended.backup.N` e a cópia de segurança ocupa o seu lugar
3. Reinicie a impressora

O ficheiro pode ter até 10 MB, e até 10 MB depois de descomprimido, com um máximo de 500 entradas e 2 MB por ficheiro. Arquivos com ligações, ficheiros de dispositivo ou caminhos fora da pasta são recusados e a configuração atual mantém-se.

Defina **Restauro da configuração alargada** como **Desativado** para ocultar a secção e recusar carregamentos para restauro.

### Atualização de firmware {#firmware-upgrade}

Atualize o firmware usando um de dois métodos:

**Transferir de URL:**
1. Introduza um URL de firmware
2. Clique em "Transferir e atualizar"
3. O sistema transfere e instala o firmware

**Carregar ficheiro:**
1. Selecione ou arraste e largue um ficheiro de firmware
2. Clique em "Carregar e atualizar"
3. O ficheiro é carregado e instalado

O sistema reinicia automaticamente após uma atualização bem-sucedida.

## Ficheiro de configuração (extended2.cfg) {#configuration-file-extended2cfg}

Para configuração avançada, edite diretamente o ficheiro de configuração.

### Localização do ficheiro {#file-location}

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### Editar o ficheiro de configuração {#editing-the-configuration-file}

O ficheiro `extended2.cfg` é criado automaticamente pelo firmware.

Algumas opções do Firmware Config, como ajustes e auxiliares de resolução de problemas, instalam ficheiros em `extended/klipper/` ou `extended/moonraker/` em vez de escreverem em `extended2.cfg`.

#### Através do Fluidd/Mainsail {#via-fluiddmainsail}

1. Na impressora, aceda a **Settings > Maintenance > Advanced Mode** e ative-o
2. Abra o Fluidd ou Mainsail no navegador Web (`http://<printer-ip>`)
3. Aceda ao separador **Configuration**
4. Navegue até ao diretório `extended` e abra `extended2.cfg`
5. Adicione ou modifique as opções de configuração (consulte abaixo)
6. Guarde o ficheiro
7. Reinicie a impressora

#### Através de SSH {#via-ssh}

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

Depois de guardar, reinicie a impressora.

### Opções de configuração {#configuration-options}

#### [web] {#web}

**frontend** - Seleção da interface Web (apenas uma pode estar ativa)
- `fluidd` (predefinição) - Interface Web Fluidd
- `mainsail` - Interface Web Mainsail

**firmware_config** - Ativar ou desativar a interface Web Firmware Config
- `true` (predefinição) - Firmware Config disponível em `/firmware-config/` quando o modo avançado está ativado
- `false` - Firmware Config desativado mesmo quando o modo avançado está ativado

**remote_screen** - Ativar acesso ao ecrã remoto em `http://<printer-ip>/screen/`
- `true` - Ativar visualização e controlo tátil do ecrã remoto no navegador Web
- `false` (predefinição) - Acesso ao ecrã remoto desativado

Nota: O ecrã remoto requer configuração adicional do Moonraker. Consulte [Acesso ao ecrã remoto](remote_screen.md) para a configuração completa.

**protect_active_print** - Recusar alterações no Firmware Config que interrompam uma impressão ativa
- `true` (predefinição) - Consulte [Proteger impressões ativas](#protect-active-prints)
- `false` - Permiti-las

**config_restore** - Restaurar uma cópia de segurança da configuração alargada no Firmware Config
- `true` (predefinição) - Consulte [Cópia de segurança e restauro](#backup-and-restore)
- `false` - Ocultar a secção e recusar carregamentos para restauro

**host_power_actions** - Permitir ações de reinício e encerramento do anfitrião pelo Fluidd e Mainsail
- `true` (predefinição) - Criar `/run/host-power-actions.enabled` para que `/usr/bin/sudo` permita `reboot`, `poweroff` e `halt` autorizados
- `false` - Remover o ficheiro de controlo para que o auxiliar recuse comandos de alimentação do anfitrião

**protect_cameras** - Exigir início de sessão no Moonraker para `/webcam/` a `/webcam4/`
- `true` - Impor `auth_request /webcam_auth_check;` nas localizações de webcam do site nginx ativo (apenas Fluidd; RTSP em `:8554` e `:8555` contorna o nginx)
- `false` (predefinição) - Manter os endpoints HTTP da webcam acessíveis sem início de sessão

#### [camera] {#camera}

**internal** - Seleção do serviço de câmara interna (apenas um pode estar ativo)
- `paxx12` (predefinição) - Serviço de câmara v4l2-mpp com aceleração por hardware, WebRTC e imagens sequenciais
- `snapmaker` - Serviço de câmara nativo da Snapmaker
- `none` - Desativar câmara interna

**internal_resolution** - Frequência de fotogramas da câmara interna (apenas serviço `v4l2-mpp`; resolução fixa em 1080p para deteção por IA)
- `1080p30`, `1080p25` (predefinição), `1080p15`, `1080p5`

**usb** - Seleção do serviço de câmara USB
- `paxx12` - Ativar câmara USB com serviço `v4l2-mpp` com aceleração por hardware em `http://<printer-ip>/webcam2/`
- `none` (predefinição) - Câmara USB desativada

**usb_resolution** - Resolução e frequência de fotogramas da câmara USB (apenas serviço `v4l2-mpp`)
- `1080p30`, `1080p25` (predefinição), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`

**rtsp** - Ativar suporte de transmissão RTSP (apenas serviço `v4l2-mpp`)
- `true` - Ativar transmissão RTSP em `rtsp://<printer-ip>:8554/stream` (interna) e `rtsp://<printer-ip>:8555/stream` (USB)
- `false` (predefinição) - Transmissão RTSP desativada

**logs** - Destino dos registos do serviço de câmara
- `syslog` - Ativar registos em `/var/log/messages`

#### [components] {#components}

**rfid** - Sistema de deteção de etiquetas de filamento
- `snapmaker` (predefinição) - Leitor RFID integrado da Snapmaker
- `external` - Desativar leitores integrados (útil para leitores externos)
- `openrfid` - Deteção alternativa com suporte alargado de bobinas e etiquetas
- `openrfid-generic` - Igual a openrfid, identifica todos os fabricantes de bobinas como genéricos

Consulte [Deteção alternativa de filamento](design/rfid.md#enabling-openrfid) para obter instruções de configuração.

**rfid_tag_writer** - Ativar comandos de escrita de etiquetas OpenSpool NTAG215/216 (`FILAMENT_TAG_PEEK`, `FILAMENT_TAG_WRITE`, `FILAMENT_TAG_CANCEL`)
- `true` - Carregar `filament_tag_writer` no Klipper
- `false` (predefinição) - Manter o escritor de etiquetas desativado

**rfid_clear_stale** - Limpar informações de bobina guardadas quando nenhuma etiqueta responde no carregamento ou arranque do Klipper
- `true` - Tratar `FM175XX_CARD_ACTIVATE_ERR` no carregamento/arranque como limpeza (as edições manuais continuam a ser mantidas)
- `false` (predefinição) - Manter as informações de bobina guardadas anteriormente

**skip_current_mcu_flash** - Ignorar a instalação em MCU que já executam a versão de firmware pretendida durante `upgrade_all`
- `true` - Ignorar a instalação nos MCU principal e das cabeças de impressão quando `get_mcu_version` corresponde a `MCU_DESC` (consulte [Canais de atualização de firmware](firmware_upgrade.md))
- `false` (predefinição) - Instalar em todos os MCU como o firmware original

**gui_language** - Idioma da interface original do ecrã tátil
- `stock` (predefinição) - Idiomas do firmware original
- `pl-PL`, `it-IT`, `pt-PT` - Tradução incluída apresentada em vez de inglês; consulte [Traduções do ecrã tátil](touchscreen_translations.md)

Também pode [carregar um idioma personalizado para o ecrã tátil](touchscreen_translations.md#uploading-a-language). O idioma do ecrã tátil é independente da preferência do navegador.

#### [backup_toolhead] {#backup_toolhead}

**mode** - [Cabeça de reserva](backup_toolhead.md) quando uma bobina encravar ou acabar
- `none` - Comportamento original (predefinição)
- `auto` - Muda para uma cabeça com filamento compatível
- `screen` - Também permite escolher uma reserva no ecrã tátil

#### [rfid_power] {#rfid_power}

**slot34** - Potência do leitor RFID das posições 3 e 4
- `stock` (predefinição) - Potência da configuração original (`medium` para a posição 3 em algumas placas, caso contrário total)
- `reduced` - Cerca de 25% da potência original para as posições 3 e 4

Consulte [Potência do leitor RFID](design/rfid.md#rfid-reader-power).

#### [remote_access] {#remote_access}

**ssh** - Ativar acesso remoto SSH através do dropbear
- `true` - Ativar acesso SSH (início de sessão por palavra-passe e chave pública)
- `pubkey_only` - Ativar acesso SSH, apenas com chave pública (início de sessão por palavra-passe desativado)
- `false` (predefinição) - SSH desativado

Consulte [Acesso SSH](ssh_access.md) para detalhes sobre chaves autorizadas e chaves de anfitrião.

**vpn** - Fornecedor VPN para acesso remoto (apenas um pode estar ativo)
- `none` (predefinição) - VPN desativada
- `tailscale` - Ligue-se à Tailnet através de [Tailscale](https://tailscale.com)

**vpn_login_server** - URL opcional de servidor de controlo Tailscale personalizado (por exemplo, Headscale), transmitido como `--login-server` a `tailscale up`

Consulte [Acesso remoto por VPN](vpn.md) para obter instruções de configuração.

**cloud**
- `none` (predefinição) - Nenhum fornecedor de nuvem ativado.
- `octoeverywhere` - Acesso remoto [OctoEverywhere.com](https://octoeverywhere.com) (lê a chave API do Moonraker através de `moonraker.sock` quando a autenticação Web está ativada)

Consulte [Nuvens de impressão 3D](cloud.md) para obter instruções de configuração.

#### [network] {#network}

**wlan_powersave_disable** - Desativar poupança de energia Wi-Fi
- `true` (predefinição) - Desativar poupança de energia Wi-Fi
- `false` - Manter o comportamento original de poupança de energia Wi-Fi

**hostname_mode** - Modo de nome de anfitrião DHCP e do sistema (consulte [Nome de anfitrião da impressora](hostname.md))
- `stock` (predefinição) - Manter o nome de anfitrião original `U1` e não executar o monitor de mudança de nome
- `auto` - Sincronizar o nome de anfitrião a partir do nome da impressora
- `custom` - Usar `[network] hostname`

**hostname** - Nome de anfitrião RFC 1123 personalizado (1–63 caracteres), usado quando `hostname_mode` é `custom`

**mdns_hostname_alias** - Anunciar também `<mdns_hostname>.local` como serviço mDNS `_http._tcp` a par do registo mDNS do número de série
- `true` (predefinição) - Anunciar o nome alternativo quando válido e diferente do nome do número de série
- `false` - Anunciar apenas o registo original do número de série

#### [runtime] {#runtime}

**service_supervisor** - Reiniciar serviços ForgeU1 quando falham
- `true` (predefinição) - Executar o Firmware Config e outros serviços suportados sob `fake-service`
- `false` - Iniciá-los diretamente

#### [monitoring] {#monitoring}

**klipper_exporter** - Ativar o exportador de métricas Prometheus para Klipper
- `:9101` - Ativar métricas em `http://<printer-ip>:9101/metrics`
- Formato personalizado: `[host]:port` (por exemplo, `127.0.0.1:9101`, `:8080`)
- Não definido (predefinição) - Exportador Klipper desativado

Consulte [Monitorização](monitoring.md) para integração com Grafana, Home Assistant ou DataDog.

#### [spoolman] {#spoolman}

Gerido pelo Firmware Config em **Definições → Integrações**. As chaves opcionais incluem `duplicate_uid_guard`, `extended_colors`, `log_spool_drops`, `cache_reconcile`, `keep_tag_subtype` e `fluidd_assign`. Consulte [Integração Spoolman](spoolman.md) para obter detalhes.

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

### Identificar definições personalizadas {#identifying-customized-settings}

Quando modifica um ficheiro de configuração, o sistema cria automaticamente um ficheiro `.default` ao lado, com os valores predefinidos originais. Por exemplo, se personalizar `extended2.cfg`, encontrará `extended2.cfg.default` no mesmo diretório.

Isto facilita:
- Ver os ficheiros que personalizou
- Comparar as alterações com os valores predefinidos
- Restaurar valores predefinidos, se necessário

Os ficheiros `.default` são atualizados em cada arranque para refletir os valores predefinidos do firmware atual.

## Notas importantes {#important-notes}

- Depois de alterar `extended2.cfg`, reinicie a impressora para que as alterações entrem em vigor
- O ficheiro usa o formato INI com secções como `[camera]` e `[web]`
- As linhas começadas por `#` são comentários e são ignoradas
- Se `extended2.cfg` tiver uma linha que não possa ser interpretada, os serviços usam as respetivas definições predefinidas até ser corrigida
- Apenas um serviço de câmara pode estar ativo de cada vez para a câmara interna
- Apenas uma interface Web pode estar ativa de cada vez
- Muitas definições do Firmware Config atualizam `extended2.cfg`, mas algumas opções também
  gerem ficheiros em `extended/klipper/` ou `extended/moonraker/`

## Recuperação e reposição {#recovery--reset}

### Repor a configuração predefinida {#reset-to-default-configuration}

Para restaurar a configuração alargada predefinida, remova ou renomeie a pasta `extended` no separador Configuration do Fluidd/Mainsail e reinicie.

### Recuperação de palavra-passe {#password-recovery}

Se esquecer a palavra-passe de administrador do Moonraker quando Exigir início de sessão/palavra-passe (apenas Fluidd) estiver ativado:

1. Crie um ficheiro vazio chamado `extended-recover.txt` numa unidade USB
2. Insira a unidade USB na impressora
3. Reinicie a impressora
4. Será criada uma cópia de segurança da configuração alargada (incluindo as definições de autenticação), que será depois reposta
5. Retire a unidade USB
6. Volte a ativar Exigir início de sessão/palavra-passe (apenas Fluidd) no Firmware Config para gerar uma nova palavra-passe de administrador

**Importante:** O método `extended-recover.txt` repõe TODA a configuração alargada, não apenas a autenticação. As restantes definições (câmara, VPN, etc.) também serão repostas nos valores predefinidos.

### Recuperação de problemas de configuração {#recovery-from-configuration-issues}

Se uma configuração inválida impedir o funcionamento do Moonraker (a impressora não se liga ao Wi-Fi):

1. Crie um ficheiro vazio chamado `extended-recover.txt` numa unidade USB
2. Insira a unidade USB na impressora
3. Reinicie a impressora
4. Será criada uma cópia de segurança da configuração alargada em `extended.backup.N` e os valores predefinidos serão repostos
5. Retire a unidade USB (o ficheiro de recuperação será eliminado automaticamente)

No Windows, com "Ocultar extensões de tipos de ficheiro conhecidos" ativado, o ficheiro pode ser guardado como `extended-recover.txt.txt`. Ambos os nomes são reconhecidos.

A impressora tem de poder eliminar `extended-recover.txt` e `full-recover.txt`. Se a unidade USB estiver protegida contra escrita, a recuperação é ignorada, pois seria repetida em cada arranque.

**Importante:** Tanto `extended-recover.txt` como `full-recover.txt` repõem `[remote_access]` `ssh` em `false`. Se a configuração inicial não puder terminar, o acesso SSH fica bloqueado, a menos que coloque também `enable-ssh.txt` na unidade USB (consulte [Voltar a ativar SSH por USB](#re-enabling-ssh-via-usb)).

### Recuperação completa {#full-recovery}

Se a reposição alargada acima não for suficiente — por exemplo, uma alteração persistente ou indicador `/oem/.debug` mantém um estado danificado após reinícios — use a recuperação completa. Além de repor a configuração alargada, remove `/oem/.printer_data` e `/oem/.debug` e reinicia para que a sobreposição (`S01aoverlayfs`) e os dados da impressora (`S48setup-lava-env`) sejam reconstruídos com valores predefinidos no arranque seguinte.

1. Crie um ficheiro vazio chamado `full-recover.txt` numa unidade USB
   (`full-recover.txt.txt` também é reconhecido)
2. Insira a unidade USB na impressora
3. Reinicie a impressora
4. A impressora remove o ficheiro de recuperação, limpa os indicadores de persistência e diagnóstico,
   marca a configuração alargada para reposição e reinicia
5. Retire a unidade USB

**Importante:** A recuperação completa repõe TODA a configuração alargada (incluindo `[remote_access]` `ssh` para `false`) e limpa alterações persistentes e dados da impressora. Use apenas quando uma reposição normal `extended-recover.txt` não resolver o problema.

### Voltar a ativar SSH por USB {#re-enabling-ssh-via-usb}

Tanto `extended-recover.txt` como `full-recover.txt` repõem `[remote_access]` `ssh` em `extended2.cfg` para `false`, bloqueando o SSH se a configuração inicial não puder terminar. Para ativar SSH no arranque sem o ecrã tátil nem a interface Web:

1. Crie um ficheiro vazio chamado `enable-ssh.txt` numa unidade USB FAT32
   (`enable-ssh.txt.txt` também é reconhecido no Windows com extensões de ficheiro ocultas)
2. Insira a unidade USB na impressora
3. Reinicie a impressora
4. Durante o arranque, `S49extended-config` define `[remote_access]` `ssh` como `true` em
   `extended2.cfg`, escreve `/mnt/udisk/enable-ssh-log.txt` com o resultado e os endereços IPv4 atuais e elimina o ficheiro de ativação apenas se a atualização for bem-sucedida e `[remote_access]` `ssh` for lido de volta como `true`; caso contrário, `enable-ssh.txt` permanece na unidade USB e o registo contém o erro e sugere `extended-recover.txt`.
5. A impressora aguarda em segundo plano até 90 segundos pela resposta do Dropbear e pela atribuição de um endereço IPv4. No registo, `dropbear` indica se o serviço responde e `ssh_enable` indica se a definição foi aplicada. Aguarde 2 minutos completos antes de retirar a unidade USB.

Pode colocar `enable-ssh.txt` juntamente com `extended-recover.txt` (ou `full-recover.txt`) na mesma unidade USB para repor a configuração e manter o SSH ativado após a recuperação.

### Extensões personalizadas instaladas por SSH {#custom-extensions-installed-via-ssh}

Os métodos de recuperação acima apenas repõem alterações feitas através da configuração alargada suportada. Instalar extensões ou modificações de terceiros por SSH (por exemplo, [helixscreen](https://github.com/prestonbrown/helixscreen)) escreve ficheiros fora desse mecanismo, pelo que nem `extended-recover.txt` nem `full-recover.txt` garantem a sua anulação. Estas alterações podem danificar o sistema e, em alguns casos, tornar a recuperação muito difícil.

Instale extensões personalizadas por SSH apenas se compreender os riscos e souber restaurar a impressora. Se algo falhar, tente a recuperação por esta ordem:

1. `extended-recover.txt` — repõe apenas a configuração alargada
2. `full-recover.txt` — também limpa alterações persistentes, dados da impressora e o indicador
   de diagnóstico e reinicia
3. Volte a instalar o firmware original ou ForgeU1 (consulte o [Guia de instalação](install.md)) se
   nenhum dos métodos de recuperação resolver o problema

## Documentação relacionada {#related-documentation}

- [Suporte de câmara](camera_support.md) - Funcionalidades da câmara e transmissão WebRTC
- [Inclusões personalizadas do Klipper e Moonraker](klipper_includes.md) - Adicionar ficheiros de configuração personalizados
- [Rotinas de impressão do Klipper](klipper_hooks.md) - Responder a eventos do ciclo de vida da impressão através de macros
- [Persistência de dados](data_persistence.md) - Compreender o armazenamento persistente
- [Acesso remoto por VPN](vpn.md) - Acesso remoto seguro através do Tailscale
- [Aquecedor da câmara Panda Breath](panda_breath.md) - Integração BIQU Panda Breath com Klipper
