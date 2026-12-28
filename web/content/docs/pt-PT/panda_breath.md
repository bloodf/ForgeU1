---
title: "Aquecedor de câmara DragonBreath e Panda Breath"
---

# Aquecedor da câmara {#chamber-heater}

A Snapmaker U1 pode controlar um aquecedor de câmara externo através do Klipper, usando a placa [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) com um de dois firmwares:

- **[DragonBreath](#dragonbreath) — recomendado.** Firmware aberto da comunidade instalado
  na placa Panda Breath. É mantido ativamente, tem um modelo de segurança no próprio dispositivo e é a opção adotada por este firmware.
- **[Panda Breath](#panda-breath).** Firmware original da BIQU, controlado através da sua
  API WebSocket.

Ambos são aquecedores de câmara PTC de 300 W com filtragem de ar HEPA/carvão, e ambos são apresentados ao Klipper como um `heater_generic` padrão, pelo que os comandos de temperatura da câmara do slicer (`M141`/`M191`) funcionam sem configuração adicional. **Só pode estar um ativo de cada vez.**

Se já tiver um Panda Breath, existe uma [migração](#migrating-from-panda-breath-no-usb) sem USB que o converte para DragonBreath através de Wi-Fi.

## Riscos e garantia {#risks-and-warranty}

> Estes aplicam-se a **ambos** os aquecedores de câmara — são consequência do funcionamento de uma
> câmara quente na U1, não de um dispositivo específico.

### Garantia {#warranty}

A instalação e utilização de um aquecedor de câmara aumentam significativamente as temperaturas de funcionamento sustentadas no interior da caixa. Isto acelera o desgaste da eletrónica, dos motores e de outros componentes para além das condições nominais. É pouco provável que danos atribuíveis ao esforço térmico elevado estejam cobertos pela garantia. **Utilize por sua conta e risco.**

### Sobreaquecimento da placa principal {#motherboard-overheating}

A placa principal da U1 não tem margem térmica suficiente para temperaturas de câmara elevadas e sustentadas. Existem casos documentados de sobreaquecimento da placa principal que causam falhas a meio da impressão. O processador principal RK3562 começa a reduzir a frequência por temperatura aos 85 °C, degradando o desempenho em tempo real do Klipper e causando erros de movimento ou comunicação.

**É necessário arrefecimento ativo adicional na placa principal antes de utilizar um aquecedor de câmara.**

Soluções de arrefecimento imprimíveis disponíveis no MakerWorld:

- [Snapmaker U1 MCU Mainboard Cooler Fan Holder](https://makerworld.com/pl/models/2396929-snapmaker-u1-mcu-mainboard-cooler-fanholder) — cobre toda a placa principal, incluindo o processador principal RK3562 (**recomendado**).
- [Cooling of drivers on Snapmaker U1 (6015)](https://makerworld.com/pl/models/2464667-cooling-of-drivers-on-snapmaker-u1-6015) — arrefece apenas os controladores dos motores de passo; **não** cobre o processador principal RK3562 e não é suficiente por si só.

Consulte também: [Quick overview on fan mods applied for Snapmaker U1](https://www.reddit.com/r/SnapmakerU1/comments/1tlk27r/quick_overview_on_fan_mods_applied_for_snapmaker/) — discussão da comunidade sobre outras modificações de ventoinhas (por avaliar).

---

# DragonBreath {#dragonbreath}

[DragonBreath](https://github.com/plastikman/DragonBreath) é firmware aberto da comunidade para a placa Panda Breath. Controla o mesmo aquecedor PTC e a mesma ventoinha de filtragem, acrescenta um modelo de segurança no dispositivo (verificação de sensores, limite do valor pretendido, redução da potência do elemento, paragem por temperatura excessiva, fluxo de ar de arrefecimento e watchdog de comunicação) e integra-se com o Klipper como `heater_generic`.

> ⚠️ **Segurança.** O DragonBreath controla um aquecedor **alimentado pela rede elétrica** e é fornecido **sem
> garantia**. Uma falha pode causar sobreaquecimento, incêndio ou danos. Utilize por sua conta e risco
> e **nunca o deixe a funcionar sem vigilância.** É necessário arrefecimento adicional da placa principal — consulte
> [Riscos e garantia](#risks-and-warranty).

## Pré-requisitos {#prerequisites}

1. **Instale arrefecimento da placa principal** — consulte [Riscos e garantia](#risks-and-warranty).
2. Uma placa Panda Breath **com firmware DragonBreath instalado e configurada** na
   sua rede — consulte [Configuração do dispositivo](#device-setup), ou [migre](#migrating-from-panda-breath-no-usb) um Panda Breath existente.
3. Uma **reserva DHCP estática** para o dispositivo DragonBreath — o Klipper liga-se-lhe pelo endereço IP
   em cada impressão, pelo que o IP não pode mudar.

## Ativar {#enabling}

Na interface web Firmware Config em `http://<printer-ip>/firmware-config/`, abra **Integrations → PandaBreath / DragonBreath Chamber Heater** e escolha **DragonBreath (Recommended)**.

Ser-lhe-á pedido que:

- leia e aceite o aviso escrevendo **`I UNDERSTAND`**, e
- introduza o **endereço IP** do dispositivo DragonBreath.

A ativação escreve a configuração do Klipper e reinicia-o. **Não** altera o dispositivo: o DragonBreath mantém a sua própria ligação à impressora (consulte [Utilização](#usage)), pelo que o dispositivo já tem de ter o firmware instalado e estar configurado.

> Se um Panda Breath estiver ativo, os dois são mutuamente exclusivos — defina primeiro
> a opção como **Disabled**, ou use
> [Migrar para DragonBreath](#migrating-from-panda-breath-no-usb).

![Definição do aquecedor de câmara DragonBreath](screenshots/dragonbreath-setting.png)

## Migrar de Panda Breath (sem USB) {#migrating-from-panda-breath-no-usb}

Se já estiver configurado um Panda Breath, o Firmware Config disponibiliza a ação **Migrate to DragonBreath**, que o converte por Wi-Fi — sem USB nem instalação manual:

1. Instala o firmware DragonBreath incluído na partição OTA **inativa** da placa
   e reinicia nessa partição. O firmware original permanece na outra partição, pelo que a alteração é **reversível**.
2. As definições de Wi-Fi e Moonraker são **mantidas** da configuração original no
   primeiro arranque, pelo que o dispositivo volta a ligar-se à rede sem nova configuração.
3. A associação Panda é removida e a configuração DragonBreath do Klipper é escrita
   no seu lugar.

![Migrar para DragonBreath](screenshots/dragonbreath-migrate.png)

Para reverter, reinicie o dispositivo na partição original: **Settings → Maintenance → Boot inactive slot** no dispositivo (funciona até à próxima atualização do firmware DragonBreath substituir essa partição).

## Configuração do dispositivo {#device-setup}

Se não estiver a migrar, configure o dispositivo diretamente:

1. **Instale o DragonBreath.** Na interface web **original** do Panda Breath, abra **Firmware
   Update** e carregue `dragonbreath-<version>.bin` a partir das [versões DragonBreath](https://github.com/plastikman/DragonBreath/releases). O firmware original escreve-o na partição inativa e reinicia nessa partição.
2. **Wi-Fi.** O DragonBreath mantém as credenciais Wi-Fi da configuração original
   no primeiro arranque. Se não conseguir estabelecer ligação (por exemplo, se a rede tiver mudado), inicia um ponto de acesso **`DragonBreath_XXXX`** (palavra-passe **`987654321`**); ligue-se ao mesmo e a página de configuração abre automaticamente, ou aceda a `http://192.168.4.1`.
3. **Fonte de controlo.** Na página **`/setup`** do dispositivo (também no portal do ponto de acesso), defina
   **Control source** como **Klipper / Moonraker** (a predefinição) e introduza o anfitrião Moonraker da impressora. É uma escolha única — as outras fontes (Bambu, Home Assistant, Klipper-MQTT) são mutuamente exclusivas.
4. **DHCP estático.** Reserve o IP do dispositivo; o Klipper liga-se-lhe pelo IP em cada
   impressão.

Para a documentação completa do dispositivo, consulte o [repositório DragonBreath](https://github.com/plastikman/DragonBreath).

## Ficheiro de configuração {#configuration-file}

A ativação escreve uma configuração de ligação que pode gerir:

```
/home/lava/printer_data/config/extended/klipper/dragonbreath.cfg
```

Edite-a no Fluidd/Mainsail ou por SSH para alterar o IP ou a porta e reinicie o Klipper:

```ini
[dragonbreath]
host: 192.168.1.100
#port: 80
#token: web
```

- `token` só é necessário se definir um **token de controlo** no dispositivo (guardado na
  NVS do dispositivo); o Klipper envia-o como cabeçalho `X-DragonBreath-Auth`. Deixe-o comentado se não tiver configurado um.
- O aquecedor propriamente dito é definido num **ficheiro gerido pelo firmware**
  (`dragonbreath_heater.cfg`) incluído automaticamente. **Não o edite** — é substituído nas atualizações do firmware. Limita a temperatura pretendida da câmara a **70 °C**, um limite rígido imposto pelo firmware DragonBreath.

## Utilização {#usage}

O DragonBreath aparece no Fluidd/Mainsail como aquecedor de câmara (`heater_generic dragonbreath`) e uma opção de filtragem. Use G-code padrão:

| Comando | Efeito |
|---------|--------|
| `M141 S45` | Define a temperatura pretendida da câmara para 45 °C |
| `M191 S45` | Define a temperatura pretendida da câmara para 45 °C e espera até ser atingida |
| `M141 S0` | Desliga o aquecimento da câmara |

No slicer, defina a temperatura da câmara no perfil do filamento como habitualmente — os comandos `M141`/`M191` no G-code inicial são tratados automaticamente. Para exemplos de macros de início, ordem da mesa e da câmara e o problema da ordem dos comandos no OrcaSlicer, consulte [Utilizar o aquecedor de câmara](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md).

**Ventoinha de filtragem.** A ventoinha é uma saída simples de ligar/desligar (`output_pin dragonbreath_filter`) — controle-a com `SET_PIN PIN=dragonbreath_filter VALUE=1` (ligar) / `VALUE=0` (desligar). Por segurança, o dispositivo recusa **ligá-la** durante o aquecimento ou arrefecimento; **desligá-la** é sempre permitido.

**Como funciona o controlo.** Não existe um modo automático/manual separado. O Klipper envia a temperatura pretendida e mantém uma concessão de sinal de presença com o dispositivo; o DragonBreath mantém essa temperatura autonomamente no seu controlador e **bloqueia o aquecedor desligado se o Klipper parar ou falhar** (o seu watchdog de comunicação). A câmara segue os comandos do slicer/macros, e o dispositivo fornece a proteção de segurança.

### Comando nativo {#native-command}

| Comando | Descrição |
|---------|-------------|
| `DRAGONBREATH_RESET` | Limpa uma falha bloqueada no dispositivo DragonBreath |

## Desativar {#disabling}

Selecione **Integrations → PandaBreath / DragonBreath Chamber Heater → Disabled**. A configuração do Klipper é removida e o Klipper reinicia. Isto não reverte o firmware do dispositivo — consulte [Migrar de Panda Breath](#migrating-from-panda-breath-no-usb) para saber como arrancar a placa com o firmware original.

## Resolução de problemas {#troubleshooting}

**O Klipper apresenta um erro do aquecedor / falha de `verify_heater`.** O DragonBreath é um aquecedor lento com indicação em incrementos de 1 °C; a configuração gerida já usa janelas `verify_heater` mais permissivas. Se continuar a disparar, verifique o Wi-Fi entre a impressora e o dispositivo.

**Dispositivo inacessível.** Defina uma reserva DHCP estática e use o endereço IP em `dragonbreath.cfg`; o mDNS pode não ser fiável.

**Aquecedor bloqueado desligado durante a impressão.** O dispositivo desliga o aquecedor se a ligação ao Klipper deixar de responder (watchdog de comunicação). Verifique a estabilidade do Wi-Fi e depois limpe a falha bloqueada com `DRAGONBREATH_RESET`.

**Sem acesso / rede perdida.** No dispositivo, mantenha premido **Power + Auto durante 5 s** para apagar a rede e a configuração e regressar ao ponto de acesso de configuração. O firmware não é alterado e o aquecedor é desligado.

**A impressão falha ou a impressora reinicia durante impressões longas a alta temperatura.** Isto é um sintoma de sobreaquecimento da placa principal. Consulte [Sobreaquecimento da placa principal](#motherboard-overheating).

---

# Panda Breath {#panda-breath}

Integra o [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) com o seu firmware **original**. Este firmware usa engenharia inversa da API WebSocket do Panda Breath e expõe o dispositivo como um `heater_generic` padrão do Klipper, pelo que os comandos de temperatura da câmara do slicer (`M141`/`M191`) funcionam sem configuração adicional.

> Se estiver a configurar um dispositivo novo ou pretender a opção mantida, use
> [DragonBreath](#dragonbreath).

## Pré-requisitos {#prerequisites-1}

1. **Instale arrefecimento da placa principal** — consulte [Riscos e garantia](#risks-and-warranty).
2. Dispositivo Panda Breath com firmware **v1.0.3 ou v1.0.4**. (A v1.0.4 apenas acrescenta uma
   interface MQTT opcional para Home Assistant; o controlo WebSocket usado por esta integração mantém-se inalterado, pelo que ambas as versões funcionam da mesma forma aqui.)
3. **Reservas DHCP estáticas** para a impressora e para o dispositivo Panda Breath no
   router. O IP da impressora é integrado no dispositivo Panda Breath durante a configuração e não pode mudar ao reiniciar. O Klipper liga-se ao Panda Breath pelo endereço IP em cada impressão.
4. Desligue e volte a ligar a alimentação do Panda Breath e aguarde pelo menos 5 segundos antes de o ativar.

## Ativar {#enabling-1}

Ative através da interface web Firmware Config em **Integrations → PandaBreath / DragonBreath Chamber Heater → Panda Breath**.

Durante a configuração, a interface web pede o endereço IP do Panda Breath e associa automaticamente o dispositivo à impressora.

O modo Panda Auto aquece a câmara até à temperatura pretendida sob controlo do Klipper e depois entrega a manutenção e o arrefecimento ao modo automático nativo do Panda (requer firmware v1.0.3 ou v1.0.4). Também existe um **modo manual** antigo baseado apenas em `heater_generic`, mas está oculto — é menos seguro se o dispositivo ou a rede falhar durante a impressão e não é recomendado.

## Ficheiro de configuração {#configuration-file-1}

Após a ativação, é colocado um ficheiro de configuração em:

```
/home/lava/printer_data/config/extended/klipper/panda_breath.cfg
```

Para alterar o endereço IP ou a porta, edite esse ficheiro diretamente no Fluidd/Mainsail ou por SSH:

```ini
[panda_breath]
host: 192.168.1.100
port: 80
```

Reinicie o Klipper depois de guardar.

## Utilização {#usage-1}

Depois de ativado, o Panda Breath aparece como aquecedor de câmara no Fluidd/Mainsail. Use comandos G-code padrão para o controlar:

| Comando | Efeito |
|---------|--------|
| `M141 S45` | Define a temperatura pretendida da câmara para 45 °C |
| `M191 S45` | Define a temperatura pretendida da câmara para 45 °C e espera até ser atingida |
| `M141 S0` | Desliga o aquecimento da câmara |

No slicer, defina a temperatura da câmara para o perfil do filamento como habitualmente — os comandos `M141`/`M191` no G-code inicial são tratados automaticamente.

### Aquecer a mesa e a câmara em simultâneo {#heating-the-bed-and-chamber-together}

Para usar a mesa enquanto a câmara aquece, inicie primeiro a mesa no G-code inicial da máquina e depois defina a temperatura pretendida da câmara com `M141`, que não espera:

```gcode
M140 S{bed_temperature_initial_layer_single}
M141 S{overall_chamber_temperature}
```

`overall_chamber_temperature` é o marcador do OrcaSlicer para a temperatura da câmara. `M191` espera, pelo que nada do que se segue é executado até a câmara estar quente. Se o G-code tiver um `M191` antes destas linhas, foi adicionado pelo slicer: desative a opção de controlo da temperatura da câmara no perfil do filamento, caso contrário a mesa fica desligada até a câmara estar quente.

### Aguardar pelo arrefecimento {#waiting-for-cool-down}

Se a câmara estiver mais quente do que a temperatura pretendida quando uma impressão começa, `M191` aguarda até arrefecer. Para começar imediatamente, defina **Integrations → Panda Breath Cool-Down Wait** como **Disabled** no Firmware Config. A definição aparece quando o Panda Breath está ativo. A espera pelo aquecimento da câmara não muda.

Materiais como PLA podem amolecer e obstruir numa câmara quente, pelo que deve manter a espera ativa se os imprimir após uma impressão aquecida.

### Comandos nativos {#native-commands}

Estão disponíveis comandos adicionais para controlo direto do dispositivo:

| Comando | Parâmetros | Descrição |
|---------|-----------|-------------|
| `PANDA_BREATH_AUTO` | `ENABLE=1/0 TARGET=<°C>` | Ativa/desativa o modo automático nativo do Panda |
| `PANDA_BREATH_DRY_RUN` | `TARGET=<°C> DURATION=<min>` | Inicia o ciclo nativo de secagem de filamento |
| `PANDA_BREATH_DRY_STOP` | — | Para o ciclo de secagem ativo |

## Desativar {#disabling-1}

Desative através de **Integrations → PandaBreath / DragonBreath Chamber Heater → Disabled**. O dispositivo é automaticamente desassociado da impressora e o ficheiro de configuração é removido.

## Resolução de problemas {#troubleshooting-1}

**O Klipper apresenta um erro do aquecedor / falha de verify_heater**

O Panda Breath é um aquecedor externo lento com indicação de temperatura em incrementos de 1 °C. A configuração predefinida `verify_heater` usa janelas alargadas de verificação do ganho e do erro para evitar falsos positivos. Se os erros persistirem, verifique a ligação Wi-Fi entre a impressora e o Panda Breath.

**Dispositivo inacessível em `PandaBreath.local`**

A resolução mDNS pode não ser fiável. Defina uma reserva DHCP estática e use o endereço IP diretamente em `panda_breath.cfg`.

**A impressão falha ou a impressora reinicia durante impressões longas a alta temperatura**

Isto é um sintoma de sobreaquecimento da placa principal. Consulte [Sobreaquecimento da placa principal](#motherboard-overheating) para soluções de arrefecimento.

---

## Documentação relacionada {#related-documentation}

- [Configuração do firmware](firmware_config.md) — ative o aquecedor de câmara na interface web em Integrations
- [Inclusões personalizadas do Klipper e Moonraker](klipper_includes.md) — personalize ainda mais os ficheiros `dragonbreath.cfg` / `panda_breath.cfg` gerados
- [DragonBreath](https://github.com/plastikman/DragonBreath) — firmware do dispositivo, modelo de segurança e configuração
- [Utilizar o aquecedor de câmara](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md) — fluxos de controlo e orientações para o G-code inicial do slicer
