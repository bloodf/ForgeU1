---
title: "Aquecedor de câmara DragonBreath e Panda Breath"
---

# Aquecedor da câmara {#chamber-heater}

A Snapmaker U1 pode controlar um aquecedor de câmara externo pelo Klipper, usando a placa [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) com um de dois firmwares:

- **[DragonBreath](#dragonbreath) — recomendado.** Firmware aberto da comunidade instalado
  na placa Panda Breath. Mantido ativamente, com modelo de segurança no dispositivo, e a opção adotada como padrão por este firmware.
- **[Panda Breath](#panda-breath).** Firmware original da BIQU, controlado por sua
  API WebSocket.

Ambos usam um aquecedor de câmara PTC de 300 W com filtragem de ar HEPA/carvão e ambos são apresentados ao Klipper como um `heater_generic` padrão, portanto os comandos de temperatura da câmara do fatiador (`M141`/`M191`) funcionam sem configuração adicional. **Somente um pode ser ativado por vez.**

Se você já tem um Panda Breath, há uma [migração](#migrating-from-panda-breath-no-usb) sem USB que o converte para DragonBreath por Wi-Fi.

## Riscos e garantia {#risks-and-warranty}

> Estes riscos se aplicam a **ambos** os aquecedores de câmara: são consequência do uso de uma
> câmara aquecida na U1, não de um dispositivo específico.

### Garantia {#warranty}

Instalar e operar um aquecedor de câmara aumenta significativamente as temperaturas sustentadas dentro do gabinete. Isso acelera o desgaste de componentes eletrônicos, motores e outros componentes além de suas condições nominais. É improvável que danos atribuíveis ao estresse térmico elevado sejam cobertos pela garantia. **Use por sua conta e risco.**

### Superaquecimento da placa-mãe {#motherboard-overheating}

A placa-mãe da U1 não tem margem térmica suficiente para temperaturas elevadas e sustentadas na câmara. Há casos documentados de superaquecimento da placa-mãe causando falhas durante a impressão. O processador principal RK3562 começa a reduzir seu desempenho por temperatura aos 85 °C, prejudicando o desempenho em tempo real do Klipper e causando erros de movimento ou comunicação.

**É necessário resfriamento ativo adicional na placa-mãe antes de usar um aquecedor de câmara.**

Soluções de resfriamento imprimíveis disponíveis no MakerWorld:

- [Snapmaker U1 MCU Mainboard Cooler Fan Holder](https://makerworld.com/pl/models/2396929-snapmaker-u1-mcu-mainboard-cooler-fanholder) — cobre toda a placa-mãe, incluindo o processador principal RK3562 (**recomendado**).
- [Cooling of drivers on Snapmaker U1 (6015)](https://makerworld.com/pl/models/2464667-cooling-of-drivers-on-snapmaker-u1-6015) — resfria somente os drivers dos motores de passo; **não** cobre o processador principal RK3562 e não é suficiente por si só.

Veja também: [Quick overview on fan mods applied for Snapmaker U1](https://www.reddit.com/r/SnapmakerU1/comments/1tlk27r/quick_overview_on_fan_mods_applied_for_snapmaker/) — discussão da comunidade sobre outras modificações de ventilação (a avaliar).

---

# DragonBreath {#dragonbreath}

[DragonBreath](https://github.com/plastikman/DragonBreath) é um firmware aberto da comunidade para a placa Panda Breath. Ele controla o mesmo aquecedor PTC e soprador de filtragem, adiciona um modelo de segurança no dispositivo (verificações de sensor, limite da temperatura alvo, redução de potência do elemento, desligamento por temperatura excessiva, fluxo de ar para resfriamento e watchdog de comunicação) e integra-se ao Klipper como `heater_generic`.

> ⚠️ **Segurança.** O DragonBreath controla um aquecedor **alimentado pela rede elétrica** e é fornecido **sem
> garantia**. Uma falha pode causar superaquecimento, incêndio ou danos. Use por sua conta e risco
> e **nunca o deixe funcionando sem supervisão.** É necessário resfriamento adicional da placa-mãe — consulte
> [Riscos e garantia](#risks-and-warranty).

## Pré-requisitos {#prerequisites}

1. **Instale resfriamento na placa-mãe** — consulte [Riscos e garantia](#risks-and-warranty).
2. Uma placa Panda Breath **com o firmware DragonBreath instalado e configurada** na
   sua rede — consulte [Configuração do dispositivo](#device-setup) ou [migre](#migrating-from-panda-breath-no-usb) um Panda Breath existente.
3. Uma **reserva DHCP estática** para o dispositivo DragonBreath — o Klipper se conecta a ele pelo endereço IP
   em toda impressão, portanto esse IP não deve mudar.

## Ativação {#enabling}

Na interface web Firmware Config em `http://<printer-ip>/firmware-config/`, abra **Integrações → Aquecedor de câmara PandaBreath / DragonBreath** e escolha **DragonBreath (Recomendado)**.

Será solicitado que você:

- leia e aceite o aviso digitando **`I UNDERSTAND`**, e
- informe o **endereço IP** do dispositivo DragonBreath.

A ativação grava a configuração do Klipper e reinicia o Klipper. Ela **não** altera o dispositivo: o DragonBreath mantém sua própria conexão com a impressora (consulte [Uso](#usage)), portanto o dispositivo já deve ter o firmware instalado e estar configurado.

> Se um Panda Breath estiver ativo, os dois são mutuamente exclusivos — primeiro defina a
> configuração como **Desativado** ou use
> [Migrar para DragonBreath](#migrating-from-panda-breath-no-usb).

![Configuração do aquecedor de câmara DragonBreath](screenshots/dragonbreath-setting.png)

## Migrar do Panda Breath (sem USB) {#migrating-from-panda-breath-no-usb}

Se um Panda Breath já estiver configurado, o Firmware Config oferece a ação **Migrar para DragonBreath**, que o converte por Wi-Fi — sem USB e sem gravação manual:

1. Ela grava o firmware DragonBreath incluído no slot OTA **inativo** da placa
   e reinicia nesse slot. O firmware original permanece no outro slot, portanto a alteração é **reversível**.
2. As configurações de Wi-Fi e Moonraker são **transferidas** da configuração original na
   primeira inicialização, para que o dispositivo volte à rede sem nova configuração.
3. A associação do Panda é removida e a configuração do Klipper para DragonBreath é gravada
   em seu lugar.

![Migrar para DragonBreath](screenshots/dragonbreath-migrate.png)

Para reverter, inicialize o dispositivo novamente no slot original: **Configurações → Manutenção → Inicializar slot inativo** no dispositivo (funciona até a próxima atualização do firmware DragonBreath sobrescrever esse slot).

## Configuração do dispositivo {#device-setup}

Se não estiver migrando, configure o dispositivo diretamente:

1. **Instale o DragonBreath.** Na interface web **original** do Panda Breath, abra **Firmware
   Update** e envie `dragonbreath-<version>.bin` das [versões do DragonBreath](https://github.com/plastikman/DragonBreath/releases). O firmware original grava no slot inativo e reinicia nele.
2. **Wi-Fi.** O DragonBreath transfere as credenciais Wi-Fi da configuração original na
   primeira inicialização. Se não conseguir conectar (por exemplo, se a rede mudou), ele inicia um ponto de acesso **`DragonBreath_XXXX`** (senha **`987654321`**); conecte-se a ele e a página de configuração abrirá automaticamente, ou acesse `http://192.168.4.1`.
3. **Fonte de controle.** Na página **`/setup`** do dispositivo (também no portal do ponto de acesso), defina
   **Control source** como **Klipper / Moonraker** (padrão) e informe o host Moonraker da impressora. Essa é uma escolha única — as outras fontes (Bambu, Home Assistant, Klipper-MQTT) são mutuamente exclusivas.
4. **DHCP estático.** Reserve o IP do dispositivo; o Klipper se conecta a ele pelo IP em cada
   impressão.

Para a documentação completa do dispositivo, consulte o [repositório DragonBreath](https://github.com/plastikman/DragonBreath).

## Arquivo de configuração {#configuration-file}

A ativação grava uma configuração de conexão sob seu controle:

```
/home/lava/printer_data/config/extended/klipper/dragonbreath.cfg
```

Edite-a no Fluidd/Mainsail ou via SSH para alterar o IP ou a porta e reinicie o Klipper:

```ini
[dragonbreath]
host: 192.168.1.100
#port: 80
#token: web
```

- `token` só é necessário se você definir um **token de controle** no dispositivo (armazenado na
  NVS do dispositivo); o Klipper o envia como cabeçalho `X-DragonBreath-Auth`. Deixe-o comentado, a menos que tenha configurado um token.
- O aquecedor é definido em um arquivo **gerenciado pelo firmware**
  (`dragonbreath_heater.cfg`), incluído automaticamente. **Não o edite** — ele é sobrescrito nas atualizações de firmware. Ele limita a temperatura alvo configurável da câmara a **70 °C**, um limite rígido imposto pelo firmware DragonBreath.

## Uso {#usage}

O DragonBreath aparece no Fluidd/Mainsail como aquecedor de câmara (`heater_generic dragonbreath`) e uma opção de filtragem. Use G-code padrão:

| Comando | Efeito |
|---------|--------|
| `M141 S45` | Define a temperatura alvo da câmara em 45 °C |
| `M191 S45` | Define a temperatura alvo da câmara em 45 °C e aguarda até atingi-la |
| `M141 S0` | Desliga o aquecimento da câmara |

No fatiador, defina a temperatura da câmara no perfil do filamento como de costume — os comandos `M141`/`M191` no G-code inicial são tratados automaticamente. Para exemplos de macro inicial, ordem de aquecimento da mesa e câmara e a armadilha da ordem de comandos no OrcaSlicer, consulte [Usar o aquecedor de câmara](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md).

**Soprador de filtragem.** O soprador é uma saída simples de ligar/desligar (`output_pin dragonbreath_filter`) — controle-o com `SET_PIN PIN=dragonbreath_filter VALUE=1` (ligar) / `VALUE=0` (desligar). Por segurança, o dispositivo recusa **ligá-lo** durante o aquecimento ou resfriamento; **desligá-lo** é sempre permitido.

**Como funciona o controle.** Não há modo automático/manual separado. O Klipper envia a temperatura alvo e mantém uma concessão de comunicação periódica com o dispositivo; o DragonBreath mantém essa temperatura autonomamente em seu próprio controlador e **bloqueia o aquecedor desligado se o Klipper parar ou falhar** (seu watchdog de comunicação). A câmara segue os comandos do fatiador ou das macros, com o dispositivo fornecendo a proteção de segurança.

### Comando nativo {#native-command}

| Comando | Descrição |
|---------|-------------|
| `DRAGONBREATH_RESET` | Limpa uma falha bloqueada no dispositivo DragonBreath |

## Desativação {#disabling}

Defina **Integrações → Aquecedor de câmara PandaBreath / DragonBreath → Desativado**. A configuração do Klipper é removida e o Klipper reinicia. Isso não reverte o firmware do dispositivo — consulte [Migrar do Panda Breath](#migrating-from-panda-breath-no-usb) para saber como inicializar a placa novamente com o firmware original.

## Diagnóstico {#troubleshooting}

**O Klipper mostra um erro do aquecedor / falha de `verify_heater`.** O DragonBreath é um aquecedor lento com leitura em incrementos de 1 °C; a configuração gerenciada já usa janelas `verify_heater` mais tolerantes. Se ainda ocorrer falha, verifique o Wi-Fi entre a impressora e o dispositivo.

**Dispositivo inacessível.** Configure uma reserva DHCP estática e use o endereço IP em `dragonbreath.cfg`; o mDNS pode não ser confiável.

**Aquecedor bloqueado desligado durante a impressão.** O dispositivo desliga o aquecedor se a conexão com o Klipper parar de responder (watchdog de comunicação). Verifique a estabilidade do Wi-Fi e limpe a falha bloqueada com `DRAGONBREATH_RESET`.

**Acesso bloqueado / rede perdida.** No dispositivo, mantenha **Power + Auto por 5 s** para apagar a rede e a configuração e retornar ao ponto de acesso de configuração. O firmware não é alterado e o aquecedor é desligado.

**A impressão falha ou a impressora reinicia durante impressões longas em alta temperatura.** Isso é um sintoma de superaquecimento da placa-mãe. Consulte [Superaquecimento da placa-mãe](#motherboard-overheating).

---

# Panda Breath {#panda-breath}

Integra o [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) com seu firmware **original**. Este firmware faz engenharia reversa da API WebSocket do Panda Breath e expõe o dispositivo como um `heater_generic` padrão do Klipper, para que os comandos de temperatura da câmara do fatiador (`M141`/`M191`) funcionem sem configuração adicional.

> Se estiver configurando um dispositivo novo ou quiser a opção mantida ativamente, use
> [DragonBreath](#dragonbreath).

## Pré-requisitos {#prerequisites-1}

1. **Instale resfriamento na placa-mãe** — consulte [Riscos e garantia](#risks-and-warranty).
2. Dispositivo Panda Breath com firmware **v1.0.3 ou v1.0.4**. (A v1.0.4 adiciona apenas uma
   interface MQTT opcional para Home Assistant; o controle WebSocket usado por esta integração não mudou, portanto ambas as versões funcionam da mesma forma aqui.)
3. **Reservas DHCP estáticas** para a impressora e para o dispositivo Panda Breath no
   roteador. O IP da impressora é gravado no dispositivo Panda Breath durante a configuração e não deve mudar após a reinicialização. O Klipper se conecta ao Panda Breath pelo endereço IP em cada impressão.
4. Desligue e ligue o Panda Breath e aguarde pelo menos 5 segundos antes de ativar.

## Ativação {#enabling-1}

Ative pela interface web Firmware Config em **Integrações → Aquecedor de câmara PandaBreath / DragonBreath → Panda Breath**.

Durante a configuração, a interface web solicitará o endereço IP do Panda Breath e associará automaticamente o dispositivo à impressora.

O modo automático do Panda aquece a câmara até a temperatura alvo sob controle do Klipper e depois transfere a manutenção e o resfriamento para o modo automático nativo do Panda (requer firmware v1.0.3 ou v1.0.4 no dispositivo). Também existe um **modo manual** legado baseado apenas em `heater_generic`, mas ele está oculto — é menos seguro se o dispositivo ou a rede falhar durante a impressão e não é recomendado.

## Arquivo de configuração {#configuration-file-1}

Após a ativação, um arquivo de configuração é colocado em:

```
/home/lava/printer_data/config/extended/klipper/panda_breath.cfg
```

Para alterar o endereço IP ou a porta, edite esse arquivo diretamente no Fluidd/Mainsail ou via SSH:

```ini
[panda_breath]
host: 192.168.1.100
port: 80
```

Reinicie o Klipper após salvar.

## Uso {#usage-1}

Após a ativação, o Panda Breath aparece como aquecedor de câmara no Fluidd/Mainsail. Use comandos G-code padrão para controlá-lo:

| Comando | Efeito |
|---------|--------|
| `M141 S45` | Define a temperatura alvo da câmara em 45 °C |
| `M191 S45` | Define a temperatura alvo da câmara em 45 °C e aguarda até atingi-la |
| `M141 S0` | Desliga o aquecimento da câmara |

No fatiador, defina a temperatura da câmara no perfil do filamento como de costume — os comandos `M141`/`M191` no G-code inicial são tratados automaticamente.

### Aquecer a mesa e a câmara juntas {#heating-the-bed-and-chamber-together}

Para usar a mesa enquanto a câmara aquece, inicie a mesa primeiro no G-code inicial da máquina e defina a temperatura alvo da câmara com `M141`, que não espera:

```gcode
M140 S{bed_temperature_initial_layer_single}
M141 S{overall_chamber_temperature}
```

`overall_chamber_temperature` é o marcador do OrcaSlicer para a temperatura da câmara. `M191` espera, portanto nada depois dele é executado até a câmara aquecer. Se seu G-code tiver um `M191` antes dessas linhas, o fatiador o adicionou: desative a opção de controle de temperatura da câmara no perfil do filamento, caso contrário a mesa permanece desligada até a câmara aquecer.

### Aguardar o resfriamento {#waiting-for-cool-down}

Se a câmara estiver mais quente que a temperatura alvo no início da impressão, `M191` espera até ela resfriar. Para começar imediatamente, defina **Integrações → Espera pelo resfriamento do Panda Breath** como **Desativado** no Firmware Config. A configuração aparece quando o Panda Breath está ativado. A espera pelo aquecimento da câmara não muda.

Materiais como PLA podem amolecer e entupir em uma câmara quente, portanto mantenha a espera ativada se imprimi-los após uma impressão aquecida.

### Comandos nativos {#native-commands}

Comandos adicionais estão disponíveis para controle direto do dispositivo:

| Comando | Parâmetros | Descrição |
|---------|-----------|-------------|
| `PANDA_BREATH_AUTO` | `ENABLE=1/0 TARGET=<°C>` | Ativa/desativa o modo automático nativo do Panda |
| `PANDA_BREATH_DRY_RUN` | `TARGET=<°C> DURATION=<min>` | Inicia o ciclo nativo de secagem de filamento |
| `PANDA_BREATH_DRY_STOP` | — | Interrompe o ciclo de secagem ativo |

## Desativação {#disabling-1}

Desative em **Integrações → Aquecedor de câmara PandaBreath / DragonBreath → Desativado**. O dispositivo é automaticamente desassociado da impressora e o arquivo de configuração é removido.

## Diagnóstico {#troubleshooting-1}

**O Klipper mostra erro do aquecedor / falha de verify_heater**

O Panda Breath é um aquecedor externo lento com leitura de temperatura em incrementos de 1 °C. A configuração padrão de `verify_heater` usa janelas de verificação de ganho e erro ampliadas para evitar falsos positivos. Se os erros persistirem, verifique a conexão Wi-Fi entre a impressora e o dispositivo Panda Breath.

**Dispositivo inacessível em `PandaBreath.local`**

A resolução mDNS pode não ser confiável. Configure uma reserva DHCP estática e use o endereço IP diretamente em `panda_breath.cfg`.

**A impressão falha ou a impressora reinicia durante impressões longas em alta temperatura**

Isso é um sintoma de superaquecimento da placa-mãe. Consulte [Superaquecimento da placa-mãe](#motherboard-overheating) para soluções de resfriamento.

---

## Documentação relacionada {#related-documentation}

- [Firmware Configuration](firmware_config.md) — ative o aquecedor de câmara pela interface web em Integrações
- [Inclusões personalizadas do Klipper e Moonraker](klipper_includes.md) — personalize ainda mais `dragonbreath.cfg` / `panda_breath.cfg` gerados
- [DragonBreath](https://github.com/plastikman/DragonBreath) — firmware do dispositivo, modelo de segurança e configuração
- [Usar o aquecedor de câmara](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md) — fluxos de controle e orientações para o G-code inicial do fatiador
