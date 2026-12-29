---
title: "Suporte de câmara"
---

# Suporte de câmara {#camera-support}


O ForgeU1 inclui suporte de câmaras acelerado por hardware com transmissão WebRTC.

## Funcionalidades {#features}

- Sistema de câmaras acelerado por hardware (Rockchip MPP/VPU) com transmissão WebRTC
- Suporte de câmara interna MIPI CSI e câmara USB
- Transmissão WebRTC de baixa latência (melhor qualidade e desempenho)
- Deteção de ligação a quente de câmaras USB
- Predefinições configuráveis de resolução/frequência de imagem (apenas serviço `v4l2-mpp`)
- Controlos de câmara na web com persistência das definições
- Suporte opcional de transmissão RTSP
- Compatível com funcionalidades de deteção por IA e Snapmaker Cloud

## Aceder às câmaras {#accessing-cameras}

### Câmara interna {#internal-camera}

Aceda em: `http://<printer-ip>/webcam/`

A câmara interna é configurada e ativada automaticamente.

### Câmara USB {#usb-camera}

Aceda em: `http://<printer-ip>/webcam2/`

As câmaras USB têm primeiro de ser ativadas. Consulte [Configuração da câmara USB](#usb-camera-configuration) abaixo para instruções.

## Controlos da câmara {#camera-controls}

**Nota: os controlos da câmara e a transmissão RTSP só estão disponíveis com o serviço de câmara Hardware Accelerated (`v4l2-mpp`).**

O serviço de câmara `v4l2-mpp` inclui uma interface web para ajustar as definições da câmara em tempo real. Os controlos disponíveis dependem das capacidades do hardware da câmara.

### Aceder aos controlos da câmara {#accessing-camera-controls}

Os controlos da câmara estão disponíveis em:
- Câmara interna: `http://<printer-ip>/webcam/control`
- Câmara USB: `http://<printer-ip>/webcam2/control`

Quando a câmara correspondente está definida como **Hardware Accelerated (`v4l2-mpp`)** (`paxx12` em `extended2.cfg`), o Firmware Config também disponibiliza as ligações rápidas **Internal Camera Controls** e **USB Camera Controls** junto às ligações de transmissão das câmaras.

Para reiniciar os serviços de transmissão de câmaras `v4l2-mpp` ativos (`S99v4l2-mpp-mipi` e `S99v4l2-mpp-usb`) sem reiniciar a impressora, execute **Restart Camera Streams** em **Actions → Services** no Firmware Config.

### Persistência das definições {#settings-persistence}

As definições das câmaras são guardadas automaticamente entre reinícios:
- Câmara interna: `/oem/printer_data/config/extended/camera/case.json`
- Câmara USB: `/oem/printer_data/config/extended/camera/usb.json`

Para repor as predefinições da câmara, elimine o ficheiro JSON correspondente e reinicie a impressora.

## Configuração {#configuration}

### Seleção da câmara interna {#internal-camera-selection}

Por predefinição, o ForgeU1 usa um serviço de câmara personalizado acelerado por hardware (`paxx12` / `v4l2-mpp`).

#### Usar a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred}

Aceda à interface web [firmware-config](firmware_config.md), vá à secção Camera e selecione o serviço de câmara interna pretendido ou desative-o (alterações do controlador e modo de transmissão da câmara são bloqueadas durante a impressão):
- **Hardware Accelerated (`v4l2-mpp`)** (valor INI `paxx12` por compatibilidade) para `S90lmd`, reinicia `S99v4l2-mpp-mipi`, inicia novamente `S90lmd` para que `20-camera-selection.sh` pré-carregue `libv4l2-imposter.so` e mantenha o ecrã tátil ativo, e reinicia o Moonraker.
- **Snapmaker** (`snapmaker`) para `S99v4l2-mpp-mipi`, reinicia `S90lmd` no caminho original da câmara e reinicia o Moonraker para que `/etc/hooks/moonraker.d/14-internal-camera.sh` limpe `[webcam case]` de `02_internal_camera.cfg` em vez de deixar uma entrada de webcam sem ligação.
- **Disabled** (`none`) pede confirmação, escreve `[camera] internal: none` em `extended2.cfg`, limpa `[webcam case]` de `02_internal_camera.cfg` e para `S99v4l2-mpp-mipi` e `S90lmd`. Parar `lmd` desliga o ecrã tátil (incluindo HelixScreen) e a deteção de defeitos por IA entre reinícios até a câmara interna ser novamente ativada.

Quando `camera-internal` está definido como `paxx12` ou `paxx12-ai`, **Internal Camera Stream Mode** (`camera-internal-stream-mode`) também aparece na secção Camera com as opções `WebRTC` (predefinição), `H.264` e `MJPEG`. Alterá-lo guarda `[camera] internal_stream_mode` em `extended2.cfg` e reinicia o Moonraker para que `/etc/hooks/moonraker.d/14-internal-camera.sh` atualize a única entrada `[webcam case]` em `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` no local, sem criar webcams duplicadas.

#### Configuração manual (avançado) {#manual-setup-advanced}

**Passo 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg`.

Para mudar para o serviço de câmara original da Snapmaker:
```ini
[camera]
internal: snapmaker
```

Para desativar completamente a câmara interna (também desativa os timelapses):
```ini
[camera]
internal: none
```

**Passo 2:** (Opcional) Defina `internal_stream_mode` em `[camera]` de `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_stream_mode: webrtc
```

O hook Moonraker `/etc/hooks/moonraker.d/14-internal-camera.sh` regenera `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` no arranque do Moonraker com uma única secção `[webcam case]`. É feita uma cópia de segurança única de qualquer ficheiro preexistente sem `# Managed by ` em `02_internal_camera.cfg.bak`.

**Modos de transmissão disponíveis:**
- `webrtc` - Transmissão WebRTC (`webrtc-camerastreamer`, `/webcam/webrtc`, predefinição)
- `h264` - Transmissão iframe H264/MJPEG (`iframe`, `/webcam/player`)
- `mjpeg` - Transmissão MJPEG (`mjpegstreamer-adaptive`, `/webcam/stream.mjpg`)

**Passo 3:** Reinicie a impressora para aplicar as alterações.

Nota: Só pode estar operacional um serviço e um modo de transmissão de câmara de cada vez para a câmara interna.

### Configuração da câmara USB {#usb-camera-configuration}

O suporte de câmara USB está desativado por predefinição (apenas serviço `v4l2-mpp`).

#### Usar a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred-1}

Aceda à interface web [firmware-config](firmware_config.md), vá à secção Camera e ative o suporte de câmara USB. Isto configura automaticamente o serviço de câmara e as definições de transmissão do Moonraker.

#### Configuração manual (avançado) {#manual-setup-advanced-1}

**Passo 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg` para ativar a câmara USB:
```ini
[camera]
usb: paxx12
```

**Passo 2:** (Opcional) Defina `usb_stream_mode` em `[camera]` de `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
usb_stream_mode: webrtc
```

O hook Moonraker `/etc/hooks/moonraker.d/15-usb-camera.sh` regenera `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg` no arranque do Moonraker com uma única secção `[webcam usb]`. É feita uma cópia de segurança única de qualquer ficheiro preexistente sem `# Managed by ` em `03_usb_camera.cfg.bak`.

**Modos de transmissão disponíveis:**
- `webrtc` - Transmissão WebRTC (`webrtc-camerastreamer`, `/webcam2/webrtc`, predefinição)
- `h264` - Transmissão iframe H264/MJPEG (`iframe`, `/webcam2/player`)
- `mjpeg` - Transmissão MJPEG (`mjpegstreamer-adaptive`, `/webcam2/stream.mjpg`)

<img src="images/usb_cam.png" alt="Fluidd USB camera settings" width="300"/>

**Passo 3:** Reinicie a impressora para aplicar as alterações.

Para desativar a câmara USB, defina `usb: none` em extended2.cfg.

Quando ativas, as câmaras USB estão acessíveis em `http://<printer-ip>/webcam2/`, e `03_usb_camera.cfg` do Moonraker é sincronizado automaticamente por `/etc/hooks/moonraker.d/15-usb-camera.sh` a partir de `[camera] usb` e `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`), reutilizando sempre a única secção `[webcam usb]`. Quando `[camera] usb_stream_mode` não está definido, o hook migra qualquer entrada antiga `h264` ou `mjpeg` de `03_usb_camera.cfg` e guarda-a em `extended2.cfg`.

As APIs JSON de controlo de câmara estão disponíveis em `/webcam/api/controls` (interna) e `/webcam2/api/controls` (USB), suportadas por `/server/camera_controls/*` (consulte [APIs e contratos U1 Extended](u1_apis.md)).

Nota: Só pode estar ativo um modo de transmissão por câmara.

### Resolução e frequência de imagem {#resolution--framerate}

Disponível apenas para o serviço de câmara Hardware Accelerated (`v4l2-mpp`).

A câmara interna está fixa em 1080p (necessário para deteção por IA); apenas a frequência de imagem pode ser reduzida. Na câmara USB podem reduzir-se a resolução e a frequência para diminuir o uso de largura de banda/CPU.

#### Usar a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred-2}

Aceda à interface web [firmware-config](firmware_config.md), vá à secção Camera e selecione **Internal Camera Resolution** e/ou **USB Camera Resolution**. **Internal Camera Resolution** aparece quando a câmara interna está definida como `paxx12` ou `paxx12-ai`; **USB Camera Resolution** aparece quando a câmara USB está definida como `paxx12`.

#### Configuração manual (avançado) {#manual-setup-advanced-2}

**Passo 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

Opções da câmara interna: `1080p30`, `1080p25` (predefinição), `1080p15`, `1080p5`.

Opções da câmara USB: `1080p30`, `1080p25` (predefinição), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`.

**Passo 2:** Reinicie o serviço de câmara relevante (`S99v4l2-mpp-mipi` ou `S99v4l2-mpp-usb`) ou reinicie a impressora para aplicar as alterações.

### Exposição da câmara interna {#internal-camera-exposure}

A exposição manual requer a imagem Base do ForgeU1 `1.1.0`. A câmara interna `paxx12` usa exposição automática por predefinição. Selecione **Internal Camera Exposure** no firmware-config para manter `exposure` e `analogue_gain` dos controlos da câmara, ou defina `internal_exposure: manual` em `[camera]` de `extended2.cfg`. Reinicie para aplicar a definição. A exposição manual também afeta a imagem usada para deteção por IA e timelapse. Ajuste a exposição às condições de iluminação.

A definição não se aplica a `snapmaker` nem `paxx12-ai`. Quando `manual` está selecionado, alterar o modo da câmara interna no firmware-config reinicia a impressora para aplicar o ajuste correto. Se alterar o modo editando o ficheiro de configuração, reinicie depois.

### Transmissão RTSP {#rtsp-streaming}

A transmissão RTSP está desativada por predefinição (apenas serviço `v4l2-mpp`).

Na Base `1.1.0`, cada cliente RTSP tem a sua própria fila. Se a fila ficar cheia, esse cliente retoma a transmissão no próximo fotograma-chave H.264 (IDR) com SPS e PPS. A transmissão HTTP mantém-se inalterada.

#### Usar a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred-3}

Aceda à interface web [firmware-config](firmware_config.md), vá à secção Camera e ative a transmissão RTSP.

#### Configuração manual (avançado) {#manual-setup-advanced-3}

**Passo 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg` para ativar RTSP:
```ini
[camera]
rtsp: true
```

**Passo 2:** Reinicie a impressora para aplicar as alterações.

As transmissões RTSP estarão disponíveis em:
- Câmara interna: `rtsp://<printer-ip>:8554/stream`
- Câmara USB: `rtsp://<printer-ip>:8555/stream`

### Modificações da câmara no Fluidd {#fluidd-camera-mods}

Adições opcionais às vistas de câmara do Fluidd, desativadas por predefinição:
- **Zoom** - desloque a roda para ampliar a câmara até 8x, arraste para deslocar e faça duplo clique para repor
- **Zoom + Overlay** - zoom, mais um painel de estado na câmara: estado da impressão, ficheiro, progresso, tempo restante e hora estimada de conclusão (estimativa do slicer combinada com o progresso), temperaturas do bico/mesa/câmara, ferramentas com as cores do filamento e a ativa assinalada, interruptor da luz, FPS e botão de paragem

São exclusivas do Fluidd; o Mainsail não é alterado.

#### Usar a interface web firmware-config (preferencial) {#using-firmware-config-web-ui-preferred-4}

Aceda à interface web [firmware-config](firmware_config.md), vá à secção Web e selecione **Fluidd Camera Mods**. Recarregue o Fluidd (Ctrl+F5) para aplicar.

#### Configuração manual (avançado) {#manual-setup-advanced-4}

Edite `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[web]
camera_mods: overlay
```

Opções: `off` (predefinição), `zoom`, `overlay`. Recarregue o Fluidd para aplicar.

### Registo da câmara {#camera-logging}

**Passo 1:** Edite `/home/lava/printer_data/config/extended/extended2.cfg` para ativar o registo:
```ini
[camera]
logs: syslog
```

**Passo 2:** Reinicie a impressora para aplicar as alterações.

Os registos estão disponíveis em `/var/log/messages`.

## Suporte de timelapse {#timelapse-support}

Ative a captura de imagens sequenciais nas preferências de impressão da Snapmaker. O firmware original grava com a câmara interna. A transmissão em direto por USB não a substitui. Se o Fluidd mostrar um ecrã preto, verifique a transmissão em separado em `/webcam/`.

O módulo de compatibilidade do Moonraker apresenta a pasta da câmara como `timelapse` no Fluidd e no Mainsail. Devolve sempre `enabled: false` e não guarda definições. Verifique o G-code do slicer em [Ajustes de impressão](tweaks.md).

Se não conseguir reproduzir um MP4, experimente `fix_timelapse broken.mp4 recovered.mp4` por SSH. Só pode recuperar fotogramas existentes.
