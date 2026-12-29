---
title: "Suporte à câmera"
---

# Suporte à câmera {#camera-support}


O ForgeU1 inclui suporte a câmeras com aceleração por hardware e transmissão WebRTC.

## Recursos {#features}

- Sistema de câmera com aceleração por hardware (Rockchip MPP/VPU) e transmissão WebRTC
- Suporte à câmera interna MIPI CSI e a câmeras USB
- Transmissão WebRTC de baixa latência (melhor qualidade e desempenho)
- Detecção de câmeras USB conectadas em funcionamento
- Predefinições configuráveis de resolução e taxa de quadros (somente serviço `v4l2-mpp`)
- Controles de câmera pela web com persistência das configurações
- Suporte opcional a transmissão RTSP
- Compatível com detecção por IA e recursos Snapmaker Cloud

## Acessar câmeras {#accessing-cameras}

### Câmera interna {#internal-camera}

Acesse em: `http://<printer-ip>/webcam/`

A câmera interna é configurada e ativada automaticamente.

### Câmera USB {#usb-camera}

Acesse em: `http://<printer-ip>/webcam2/`

Câmeras USB precisam ser ativadas primeiro. Consulte [Configuração de câmera USB](#usb-camera-configuration) abaixo para instruções.

## Controles da câmera {#camera-controls}

**Nota: Os controles de câmera e a transmissão RTSP estão disponíveis somente com o serviço de câmera Aceleração por hardware (`v4l2-mpp`).**

O serviço de câmera `v4l2-mpp` inclui uma interface web para ajustar configurações da câmera em tempo real. Os controles disponíveis dependem dos recursos do hardware da câmera.

### Acessar controles da câmera {#accessing-camera-controls}

Os controles da câmera estão disponíveis em:
- Câmera interna: `http://<printer-ip>/webcam/control`
- Câmera USB: `http://<printer-ip>/webcam2/control`

Quando a câmera correspondente está definida como **Aceleração por hardware (`v4l2-mpp`)** (`paxx12` em `extended2.cfg`), o Firmware Config também oferece os atalhos **Controles da câmera interna** e **Controles da câmera USB** junto aos links de transmissão.

Para reiniciar os serviços de transmissão de câmera `v4l2-mpp` ativados (`S99v4l2-mpp-mipi` e `S99v4l2-mpp-usb`) sem reiniciar o sistema, execute **Reiniciar transmissões de câmera** em **Ações → Serviços** no Firmware Config.

### Persistência das configurações {#settings-persistence}

As configurações da câmera são salvas automaticamente entre reinicializações:
- Câmera interna: `/oem/printer_data/config/extended/camera/case.json`
- Câmera USB: `/oem/printer_data/config/extended/camera/usb.json`

Para restaurar as configurações padrão da câmera, exclua o arquivo JSON correspondente e reinicie a impressora.

## Configuração {#configuration}

### Seleção da câmera interna {#internal-camera-selection}

Por padrão, o ForgeU1 usa um serviço de câmera personalizado com aceleração por hardware (`paxx12` / `v4l2-mpp`).

#### Usando a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred}

Acesse a interface web [firmware-config](firmware_config.md), vá à seção Câmera e selecione o serviço de câmera interna desejado ou desative-o (alterações do driver e modo de transmissão da câmera são bloqueadas durante a impressão):
- **Aceleração por hardware (`v4l2-mpp`)** (valor INI `paxx12` para compatibilidade) interrompe `S90lmd`, reinicia `S99v4l2-mpp-mipi`, inicia `S90lmd` novamente para que `20-camera-selection.sh` pré-carregue `libv4l2-imposter.so` e mantenha a tela sensível ao toque ativa, e reinicia o Moonraker.
- **Snapmaker** (`snapmaker`) interrompe `S99v4l2-mpp-mipi`, reinicia `S90lmd` no caminho original da câmera e reinicia o Moonraker para que `/etc/hooks/moonraker.d/14-internal-camera.sh` limpe `[webcam case]` de `02_internal_camera.cfg` em vez de deixar uma entrada de webcam sem conexão.
- **Desativado** (`none`) solicita confirmação, grava `[camera] internal: none` em `extended2.cfg`, limpa `[webcam case]` de `02_internal_camera.cfg` e interrompe `S99v4l2-mpp-mipi` e `S90lmd`. Interromper `lmd` desliga a tela sensível ao toque (incluindo HelixScreen) e a detecção de defeitos por IA entre reinicializações até que a câmera interna seja reativada.

Quando `camera-internal` está definido como `paxx12` ou `paxx12-ai`, **Modo de transmissão da câmera interna** (`camera-internal-stream-mode`) também aparece na seção Câmera com as opções `WebRTC` (padrão), `H.264` e `MJPEG`. Alterá-lo salva `[camera] internal_stream_mode` em `extended2.cfg` e reinicia o Moonraker para que `/etc/hooks/moonraker.d/14-internal-camera.sh` atualize a única entrada `[webcam case]` em `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` no próprio lugar, sem criar webcams duplicadas.

#### Configuração manual (avançado) {#manual-setup-advanced}

**Etapa 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg`.

Para mudar para o serviço original de câmera da Snapmaker:
```ini
[camera]
internal: snapmaker
```

Para desativar totalmente a câmera interna (também desativa timelapses):
```ini
[camera]
internal: none
```

**Etapa 2:** (Opcional) Defina `internal_stream_mode` em `[camera]` de `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_stream_mode: webrtc
```

O hook Moonraker `/etc/hooks/moonraker.d/14-internal-camera.sh` regenera `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` na inicialização do Moonraker com uma única seção `[webcam case]`. Qualquer arquivo existente sem `# Managed by ` recebe um backup único em `02_internal_camera.cfg.bak`.

**Modos de transmissão disponíveis:**
- `webrtc` - transmissão WebRTC (`webrtc-camerastreamer`, `/webcam/webrtc`, padrão)
- `h264` - transmissão H264/MJPEG em iframe (`iframe`, `/webcam/player`)
- `mjpeg` - transmissão MJPEG (`mjpegstreamer-adaptive`, `/webcam/stream.mjpg`)

**Etapa 3:** Reinicie a impressora para aplicar as alterações.

Nota: Apenas um serviço de câmera e um modo de transmissão podem funcionar por vez para a câmera interna.

### Configuração de câmera USB {#usb-camera-configuration}

O suporte a câmera USB está desativado por padrão (somente serviço `v4l2-mpp`).

#### Usando a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred-1}

Acesse a interface web [firmware-config](firmware_config.md), vá à seção Câmera e ative o suporte a câmera USB. Isso configurará automaticamente o serviço de câmera e as configurações de transmissão do Moonraker.

#### Configuração manual (avançado) {#manual-setup-advanced-1}

**Etapa 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg` para ativar a câmera USB:
```ini
[camera]
usb: paxx12
```

**Etapa 2:** (Opcional) Defina `usb_stream_mode` em `[camera]` de `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
usb_stream_mode: webrtc
```

O hook Moonraker `/etc/hooks/moonraker.d/15-usb-camera.sh` regenera `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg` na inicialização do Moonraker com uma única seção `[webcam usb]`. Qualquer arquivo existente sem `# Managed by ` recebe um backup único em `03_usb_camera.cfg.bak`.

**Modos de transmissão disponíveis:**
- `webrtc` - transmissão WebRTC (`webrtc-camerastreamer`, `/webcam2/webrtc`, padrão)
- `h264` - transmissão H264/MJPEG em iframe (`iframe`, `/webcam2/player`)
- `mjpeg` - transmissão MJPEG (`mjpegstreamer-adaptive`, `/webcam2/stream.mjpg`)

<img src="images/usb_cam.png" alt="Fluidd USB camera settings" width="300"/>

**Etapa 3:** Reinicie a impressora para aplicar as alterações.

Para desativar a câmera USB, defina `usb: none` em extended2.cfg.

Quando ativadas, as câmeras USB ficam acessíveis em `http://<printer-ip>/webcam2/`, e `03_usb_camera.cfg` do Moonraker é sincronizado automaticamente por `/etc/hooks/moonraker.d/15-usb-camera.sh` a partir de `[camera] usb` e `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`), sempre reutilizando a única seção `[webcam usb]`. Quando `[camera] usb_stream_mode` não está definido, o hook migra qualquer entrada legada `h264` ou `mjpeg` de `03_usb_camera.cfg` e a persiste em `extended2.cfg`.

APIs JSON de controle de câmera estão disponíveis em `/webcam/api/controls` (interna) e `/webcam2/api/controls` (USB), implementadas por `/server/camera_controls/*` (consulte [APIs e contratos do U1 Extended](u1_apis.md)).

Nota: Apenas um modo de transmissão pode estar ativo por câmera.

### Resolução e taxa de quadros {#resolution--framerate}

Disponível somente para o serviço de câmera Aceleração por hardware (`v4l2-mpp`).

A câmera interna é fixada em 1080p (necessário para detecção por IA); somente a taxa de quadros pode ser reduzida. A câmera USB pode ter resolução e taxa de quadros reduzidas para diminuir o uso de banda/CPU.

#### Usando a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred-2}

Acesse a interface web [firmware-config](firmware_config.md), vá à seção Câmera e selecione **Resolução da câmera interna** e/ou **Resolução da câmera USB**. **Resolução da câmera interna** aparece quando a câmera interna está definida como `paxx12` ou `paxx12-ai`; **Resolução da câmera USB** aparece quando a câmera USB está definida como `paxx12`.

#### Configuração manual (avançado) {#manual-setup-advanced-2}

**Etapa 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

Opções da câmera interna: `1080p30`, `1080p25` (padrão), `1080p15`, `1080p5`.

Opções da câmera USB: `1080p30`, `1080p25` (padrão), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`.

**Etapa 2:** Reinicie o serviço de câmera correspondente (`S99v4l2-mpp-mipi` ou `S99v4l2-mpp-usb`) ou reinicie a impressora para aplicar as alterações.

### Exposição da câmera interna {#internal-camera-exposure}

A exposição manual requer a imagem Base do ForgeU1 `1.1.0`. A câmera interna `paxx12` usa exposição automática por padrão. Selecione **Exposição da câmera interna** no firmware-config para manter `exposure` e `analogue_gain` dos controles da câmera, ou defina `internal_exposure: manual` em `[camera]` de `extended2.cfg`. Reinicie para aplicar a configuração. A exposição manual também afeta a imagem usada para detecção por IA e timelapse. Ajuste a exposição às condições de iluminação.

A configuração não se aplica a `snapmaker` ou `paxx12-ai`. Quando `manual` está selecionado, alterar o modo da câmera interna no firmware-config reinicia a impressora para aplicar o ajuste correto. Se alterar o modo editando o arquivo de configuração, reinicie em seguida.

### Transmissão RTSP {#rtsp-streaming}

A transmissão RTSP está desativada por padrão (somente serviço `v4l2-mpp`).

Na Base `1.1.0`, cada cliente RTSP tem sua própria fila. Se a fila encher, esse cliente retoma a transmissão no próximo quadro-chave H.264 (IDR) com SPS e PPS. A transmissão HTTP continua igual.

#### Usando a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred-3}

Acesse a interface web [firmware-config](firmware_config.md), vá à seção Câmera e ative a transmissão RTSP.

#### Configuração manual (avançado) {#manual-setup-advanced-3}

**Etapa 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg` para ativar RTSP:
```ini
[camera]
rtsp: true
```

**Etapa 2:** Reinicie a impressora para aplicar as alterações.

As transmissões RTSP estarão disponíveis em:
- Câmera interna: `rtsp://<printer-ip>:8554/stream`
- Câmera USB: `rtsp://<printer-ip>:8555/stream`

### Modificações da câmera no Fluidd {#fluidd-camera-mods}

Adições opcionais às visualizações de câmera do Fluidd, desativadas por padrão:
- **Zoom** - role para ampliar a câmera até 8x, arraste para deslocar e clique duas vezes para redefinir
- **Zoom + Sobreposição** - zoom, mais um painel de estado na câmera: estado da impressão, arquivo, progresso, tempo restante e previsão de término (estimativa do fatiador combinada com o progresso), temperaturas do bico/mesa/câmara, ferramentas com suas cores de filamento e a ativa marcada, interruptor de luz, FPS e botão de parada

São exclusivos do Fluidd; o Mainsail não é alterado.

#### Usando a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred-4}

Acesse a interface web [firmware-config](firmware_config.md), vá à seção Web e selecione **Modificações de câmera do Fluidd**. Recarregue o Fluidd (Ctrl+F5) para aplicar.

#### Configuração manual (avançado) {#manual-setup-advanced-4}

Edite `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[web]
camera_mods: overlay
```

Opções: `off` (padrão), `zoom`, `overlay`. Recarregue o Fluidd para aplicar.

### Registro da câmera {#camera-logging}

**Etapa 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg` para ativar o registro:
```ini
[camera]
logs: syslog
```

**Etapa 2:** Reinicie a impressora para aplicar as alterações.

Os registros estão disponíveis em `/var/log/messages`.

## Suporte a timelapse {#timelapse-support}

Ative o timelapse nas preferências de impressão da Snapmaker. O firmware original grava com a câmera interna. A transmissão ao vivo por USB não a substitui. Se o Fluidd mostrar uma tela preta, confira a transmissão separadamente em `/webcam/`.

O módulo de compatibilidade do Moonraker mostra a pasta da câmera como `timelapse` no Fluidd e no Mainsail. Ele sempre retorna `enabled: false` e não salva configurações. Confira o G-code do fatiador em [Ajustes de impressão](tweaks.md).

Se um MP4 não abrir, tente `fix_timelapse broken.mp4 recovered.mp4` via SSH. Só é possível recuperar quadros existentes.
