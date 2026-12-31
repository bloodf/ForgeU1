---
title: "Ajustes do Klipper"
---

# Ajustes do Klipper {#klipper-tweaks}

Ajustes experimentais avançados para configuração do Klipper e recursos da impressora. Essas opções são configuradas pela interface web [Configuração de firmware](firmware_config.md). **Tipo de mesa aquecida** fica em **Configurações → Componentes Snapmaker**, **Pausa segura na impressão por objeto** e **Processamento de objetos para malha adaptativa** ficam em **Configurações → Preferências de impressão**, e as demais opções desta página ficam em **Configurações → Ajustes**. Configurações que reiniciam o Klipper são bloqueadas enquanto uma impressão está ativa.

> **Aviso**: Estes são recursos experimentais que podem modificar configurações de baixo nível da impressora. Use com cuidado e monitore a impressora atentamente após ativar.

## Placas principais com chip `gd32h757` {#mainboards-with-the-gd32h757-chip}

Algumas impressoras têm placa principal com chip `gd32h757`. Elas carregam `printer_v2.cfg` em vez de `printer.cfg` e controlam os motores X, Y e Z sem drivers TMC. Para verificar, procure `Main MCU model:` no registro do sistema.

Nessas placas, **TMC AutoTune**, **Corrente reduzida do TMC**, **Aumento do ventilador dos drivers** e **Velocidade máxima** ficam ocultos porque foram feitos para a placa TMC. O AFC-Klipper-Add-On completo também fica oculto. Outras configurações e seus arquivos em `extended/klipper/` funcionam normalmente.

Arquivos em `extended/klipper/` não devem usar `[tmc2240 stepper_x]`, `[tmc2240 stepper_y]` ou `[tmc2209 stepper_z]`, ou o Klipper não iniciará. Se `tmc_autotune.cfg`, `tmc_current.cfg` ou `10_max_speed.cfg` já estiver ali, exclua-o.

Consulte [Versões da impressora](design/printer_versions.md) para detalhes.

## TMC AutoTune {#tmc-autotune}

Ajusta registradores de chopper SpreadCycle e atraso dos drivers de motor de passo TMC2240 dos eixos X e Y.

O firmware original `2.2.0` executa os drivers TMC2240 de X e Y no modo SpreadCycle (limiares StealthChop e CoolStep não estão ativados) e aplica `TOFF=5`, `TBL=1`, `HSTRT=7`, `HEND=8`, `TPFD=2` e `SLOPE_CONTROL=2` por `SET_TMC_FIELDS` após o homing. Como os registradores StealthChop (`driver_PWM_*`) e CoolStep (`driver_SE*`) não têm efeito no modo SpreadCycle original, `tmc_autotune.cfg` os omite e mantém apenas os parâmetros SpreadCycle ativos (`driver_TOFF`, `driver_HSTRT`, `driver_HEND: 9`, `driver_TBL`, `driver_TPFD`, `driver_MULTISTEP_FILT`, `driver_IHOLDDELAY` e `driver_IRUNDELAY`).

**O que faz:**
- Aumenta `driver_HEND` do valor original `8` para `9` em `stepper_x` e `stepper_y` (também usado pela macro `SET_TMC_FIELDS` após o homing)
- Define `driver_MULTISTEP_FILT: True`, `driver_IHOLDDELAY: 12` e `driver_IRUNDELAY: 0`
- Mantém `driver_TOFF: 5`, `driver_HSTRT: 7`, `driver_TBL: 1` e `driver_TPFD: 2` originais

**Riscos:**
- Pode alterar a ressonância dos motores ou fazê-los funcionar mais quentes
- Pode resultar em torque reduzido ou passos perdidos sob carga alta
- Altera parâmetros de baixo nível dos drivers que substituem os padrões originais

**Recomendação:**
- Execute novamente a calibração de compensação de vibração dos motores (input shaper / `SHAPER_CALIBRATE`) após ativar ou desativar este ajuste
- Monitore as temperaturas dos motores no primeiro uso
- Teste com impressões simples antes de trabalhos de produção
- Volte para desativado se tiver problemas

**Configuração:** Configure em **Configurações → Ajustes → TMC AutoTune** na interface web Configuração de firmware. Bloqueado enquanto há impressão ativa.

## Aumento do ventilador dos drivers {#driver-fan-boost}

**Configurações → Ajustes → Aumento do ventilador dos drivers** fica desativado por padrão. Em placas TMC2240, permite que as temperaturas dos drivers X e Y aumentem a velocidade do ventilador da fonte. O driver mais quente define um mínimo de 40% a 55 °C, que sobe até 100% a 75 °C. O mínimo deixa de se aplicar abaixo de 52 °C ou quando ambas as temperaturas dos drivers estão indisponíveis. As regras originais do bico ainda podem solicitar velocidade maior.

Execute `DRIVER_FAN_STATUS` no console do Klipper para ver ambas as temperaturas, o aumento e a velocidade do ventilador da fonte. O ventilador pode fazer mais ruído enquanto os drivers estão quentes.

## Corrente reduzida do TMC {#tmc-reduced-current}

Reduz a corrente de funcionamento dos motores de passo de 1,2A para 1,0A nos eixos X e Y.

**O que faz:**
- Reduz a corrente dos motores dos eixos X e Y para 1,0A
- Reduz a geração de calor dos motores
- Torna os motores mais silenciosos

**Riscos:**
- Pode causar passos perdidos sob carga alta ou movimentos rápidos
- Pode resultar em deslocamento de camadas em impressões exigentes
- Pode reduzir a precisão de posicionamento sob alta aceleração

**Recomendação:**
- Execute novamente a calibração de compensação de vibração dos motores (input shaper / `SHAPER_CALIBRATE`) após ativar ou desativar este ajuste
- Monitore a qualidade de impressão após ativar
- Observe deslocamentos de camadas ou problemas de posicionamento
- Desative se tiver problemas de movimento

**Configuração:** Configure em **Configurações → Ajustes → Corrente reduzida do TMC** na interface web Configuração de firmware. Bloqueado enquanto há impressão ativa.

## Velocidade máxima {#max-speed}

Aumenta os limites de movimento XY e acelera as trocas de ferramenta. Apenas configurações de movimento — nenhum registrador de driver de motor de passo é alterado, portanto o homing sem sensor não é afetado.

Ambos os níveis operam a impressora acima dos limites de movimento fornecidos pela Snapmaker — a coluna `Stock` abaixo é a configuração nominal, e cada valor à direita está além das especificações da máquina. Esses números foram testados pela comunidade, não validados pelo fabricante, e a velocidade extra aumenta o desgaste.

Valores obtidos de [@JNP-1](https://github.com/JNP-1/Snapmaker-U1-Config).

**Dois níveis:**

| | Original | Equilibrado | Agressivo |
|---|---|---|---|
| Velocidade máxima XY | 500 mm/s | 600 mm/s | 750 mm/s |
| Aceleração máxima | 20000 mm/s² | 22000 mm/s² | 25000 mm/s² |
| Velocidade de troca de ferramenta | 400 mm/s | 550 mm/s | 700 mm/s |
| Velocidade lenta de entrada na doca | 60 mm/s | 40 mm/s | 60 mm/s |
| Velocidade de captura na doca | 10 mm/s | 30 mm/s | 50 mm/s |
| Aceleração de troca de ferramenta | 5000 mm/s² | 12000 mm/s² | 25000 mm/s² |

**Qual escolher:** comece com `Balanced` e passe para `Aggressive` somente quando as trocas de ferramenta forem confiáveis. A velocidade de entrada na doca de `Balanced` é intencionalmente inferior à original — esse movimento é curto, portanto uma aproximação um pouco mais lenta é esperada, não uma regressão.

**Requisitos:**
- Posições das docas calibradas corretamente
- Tensão correta das correias
- Input shaper calibrado para sua impressora (execute `SHAPER_CALIBRATE`)
- Trocas de ferramenta já confiáveis com a configuração original

**Riscos:**
- Desgaste acelerado por operar a impressora acima dos limites previstos
- Colisões com as docas de ferramentas se as posições estiverem incorretas
- Deslocamento de camadas e passos perdidos sob carga alta
- Temperaturas mais altas de drivers e motores
- Ringing e outros defeitos de qualidade se o input shaper não estiver calibrado

**Recomendação:**
- Calibre a impressora completamente antes de ativar
- Comece com `Balanced` e uma pequena impressão de teste e observe as primeiras trocas de ferramenta
- Desative se observar problemas de alinhamento das docas ou deslocamento de camadas

**Observação:** Este ajuste não pode ser combinado com [Corrente reduzida do TMC](#tmc-reduced-current) — operar os motores X/Y a 1,0A com esses limites de velocidade aumentados não foi testado. O Firmware Config recusa essa combinação e informa qual ajuste desativar primeiro. [TMC AutoTune](#tmc-autotune) pode ser usado junto com Velocidade máxima; os dois não alteram mais nenhuma configuração em comum.

**Configuração:** Este recurso **só** pode ser configurado pela interface web Configuração de firmware. A configuração manual não é suportada.

## Tipo de mesa aquecida {#heated-bed-type}

Seleciona a configuração da mesa aquecida instalada. O padrão é `Stock`; selecione `R3men Graphite Bed` somente se essa mesa estiver instalada.

**O que faz:**
- Aplica a definição de termistor R3men e as configurações do aquecedor da mesa, incluindo temperatura máxima de 120°C
- Define o fim de curso e a posição máxima do eixo Z como 265 mm e limita movimentos de estacionamento a 260,5 mm
- Reinicia o Klipper após alterar a seleção

**Nota sobre o termistor:** Tanto a mesa original quanto a R3men usam um termistor NTC padrão de 100K. A configuração R3men usa um valor beta diferente (`4157.62`) para introduzir um desvio intencional na medição, fazendo a mesa aquecer mais do que a temperatura exibida. A R3men adicionou esse desvio para ajudar os cantos da mesa a atingir a temperatura desejada e publica o valor nas [instruções de instalação](https://www.r3men.com/products/graphite-heated-bed-for-snapmaker-u1). Calculado com base na tabela do sensor original:

| Exibida | Real |
|-------|--------|
| 50°C | 51.5°C |
| 60°C | 62.2°C |
| 80°C | 82.9°C |
| 100°C | 103.7°C |
| 120°C (limite) | 123.9°C |

A R3men especifica a mesa para até 130°C. A seleção da configuração R3men é opcional, mas seleciona `sensor_type: R3men_bed`, que requer a definição do termistor R3men. A opção R3men também altera as configurações do aquecedor e do eixo Z descritas acima.

Para remover o desvio do valor beta e manter as outras configurações R3men:
1. Selecione `R3men Graphite Bed` em Firmware Configuration
2. Abra `extended/klipper/r3men_bed.cfg` no Fluidd ou Mainsail
3. Substitua `sensor_type: R3men_bed` por `sensor_type: Generic 3950`
4. Salve o arquivo e reinicie o Klipper

`Generic 3950` é um tipo de termistor integrado ao Klipper e não requer uma definição personalizada. O Firmware Configuration não permite selecionar o termistor separadamente: selecionar `R3men Graphite Bed` novamente sobrescreve o arquivo e restaura `sensor_type: R3men_bed`, portanto repita a edição se necessário.

**Riscos:**
- Selecionar a configuração R3men para outra mesa altera as configurações do aquecedor e do eixo Z para um hardware incorreto
- Configurações incorretas do aquecedor ou do eixo Z podem causar aquecimento ou movimento inseguro

**Recomendação:**
- Defina **Altura imprimível** como 260.5 mm nas configurações da impressora no fatiador. A mesa R3men é mais espessa e deixa menos curso no eixo Z
- Confirme que a mesa aquecida de grafite R3men está instalada antes de selecioná-la
- Monitore a impressora com atenção ao aquecer a mesa e mover o eixo Z pela primeira vez
- Ao reinstalar a mesa original, selecione `Stock` antes de aquecer ou executar o homing. Até então, o limite de 120°C, o desvio de temperatura e a altura Z de 265 mm permanecem ativos

**Configuração:** Selecione a mesa instalada em **Configurações → Componentes Snapmaker → Tipo de mesa aquecida** na interface web Firmware Configuration. Confirme o aviso. O Klipper reinicia para aplicar a seleção.

## Pausa segura na impressão por objeto {#print-by-object-safe-pause}

Impede que a ferramenta colida com objetos concluídos mais altos ao pausar ou retomar uma impressão por objeto.

**O que faz:**
- Redefine `INNER_PAUSE.max_printed_z` para `0.0` em `PRINT_START`
- Atualiza `max_printed_z` de forma monotônica em `SET_PRINT_STATS_INFO` sempre que o Z atual ultrapassa o valor armazenado, para que fatiadores que redefinem `CURRENT_LAYER` por objeto não apaguem a altura registrada
- Na pausa, abaixa a mesa pelo maior valor entre a descida original de 5 mm e a distância necessária para ultrapassar `max_printed_z` mais a folga configurada (`2.0` mm por padrão ou `5.0` mm), limitada a `move_z_max_heigh`
- Ao retomar, passa `XY_FIRST=1` para `RESUME_BASE` para que a ferramenta se mova horizontalmente sobre o objeto ativo antes de elevar a mesa
- Quando definido como `Disabled`, ignora tanto a folga Z adicional em `INNER_PAUSE` quanto `XY_FIRST=1` em `INNER_RESUME` para restaurar o comportamento original de pausa e retomada

**Opções:**
- `Enabled — 2 mm clearance` (padrão): ultrapassa o objeto impresso mais alto em 2 mm
- `Enabled — 5 mm clearance`: ultrapassa o objeto impresso mais alto em 5 mm
- `Disabled`: usa a descida original na pausa e o movimento diagonal na retomada

**Configuração:** Configure em **Configurações → Preferências de impressão → Pausa segura para impressão por objeto** na interface web Firmware Configuration. Bloqueado durante uma impressão.

## Hooks do ciclo de vida do Klipper {#klipper-lifecycle-hooks}

Executa hooks personalizados de `gcode_macro` registrados com os prefixos `_PRINT_START_`, `_PRINT_END_` e `_CANCEL_PRINT_` por meio do extra Klipper `print_hooks` (`RUN_PRINT_HOOKS`). Consulte [Hooks de impressão do Klipper](klipper_hooks.md) para exemplos de macros.

**O que faz:**
- Executa os hooks correspondentes em ordem alfabética pelo nome da macro
- Isola cada hook em seu próprio manipulador de erros: se um hook falhar, o erro é registrado e exibido no console enquanto os demais hooks e a macro que os chamou continuam
- Executa os hooks `_CANCEL_PRINT_` após `TURN_OFF_HEATERS` em `CANCEL_PRINT` para que os aquecedores sejam desligados antes da execução de qualquer hook de cancelamento
- Protege as chamadas de hooks em `fluidd.cfg` com `{% if 'print_hooks' in printer %}` para que a ausência da configuração nunca cause um erro de comando desconhecido

**Opções:**
- `Enabled (Error-Isolated)` (padrão): define `enabled: True` em `extended/klipper/01_print_hooks.cfg`
- `Disabled`: define `enabled: False` em `extended/klipper/01_print_hooks.cfg` para ignorar todos os hooks de ciclo de vida

**Configuração:** Configure em **Configurações → Ajustes → Hooks de ciclo de vida do Klipper** na interface web Firmware Configuration. Bloqueado durante uma impressão.

## Processamento de objetos para malha adaptativa {#object-processing-for-adaptive-mesh}

Ativa o processamento de objetos no gerenciador de arquivos do Moonraker para oferecer suporte a recursos de malha adaptativa.

**O que faz:**
- Processa arquivos G-code para extrair informações dos objetos
- Gera limites para o nivelamento por malha adaptativa
- Permite configurações e controles de impressão por objeto

**Riscos:**
- Pode causar tempos de processamento muito longos em arquivos G-code grandes (> 100MB)
- Pode causar atrasos prolongados no envio de arquivos
- O Snapmaker Orca pode permanecer em 100% por muito tempo ao enviar impressões
- Alto uso de memória durante o processamento de arquivos
- Pode atrasar o início das impressões

**Importante:**
- Ativar esta configuração não basta para usar malha adaptativa
- Você também precisa atualizar o G-code inicial do fatiador para usar: `BED_MESH_CALIBRATE ADAPTIVE=1`
- Isso instrui o Klipper a criar a malha somente na área onde os objetos serão impressos

**Recomendação:**
- **Abordagem preferida:** Ative `Exclude Object` nas configurações do fatiador em vez desta opção
- As etiquetas de objeto geradas pelo fatiador são mais confiáveis e não exigem processamento no servidor
- Ative o processamento de objetos do Moonraker somente se o fatiador não oferecer suporte à exclusão de objetos
- Desative se você imprime arquivos G-code grandes com frequência
- Monitore o tempo de envio de arquivos após ativar
- Considere dividir modelos grandes em impressões menores se o processamento for lento demais

**Configuração:** Este recurso **só** pode ser configurado pela interface web Configuração de firmware. A configuração manual não é suportada.

## Forçar nivelamento automático da mesa {#force-auto-bed-leveling}

Substitui a preferência de calibração da malha da mesa da impressora para executar uma malha antes de cada impressão.

- **Forçar malha completa**: executa uma malha completa da mesa antes de cada impressão (`extended/klipper/bed_leveling_force.cfg`).
- **Forçar malha adaptativa**: sonda somente a área ocupada pelos objetos impressos (`extended/klipper/bed_leveling_adaptive_force.cfg`). A malha adaptativa requer que **Excluir objeto** esteja ativado no fatiador para que o Klipper receba os limites dos objetos; caso contrário, usa uma malha completa.
- **Desativado** (padrão): segue a preferência normal de impressão da Snapmaker.

Configure em **Configurações → Preferências de impressão → Forçar calibração da malha da mesa**. Bloqueado durante uma impressão.

## Forçar timelapse {#force-timelapse}

Permite que `TIMELAPSE_START` ignore a preferência de timelapse da Snapmaker e grave um timelapse sempre que o fatiador chamar as macros de timelapse (`extended/klipper/timelapse_force.cfg`).

Se o fatiador oferecer os dois métodos, o tradicional captura um quadro a cada troca de camada. O suave estaciona o cabeçote antes da captura. Forçar a gravação não escolhe o método nem adiciona as macros que faltam.

O G-code do fatiador deve chamar `TIMELAPSE_START`, `TIMELAPSE_TAKE_FRAME` e `TIMELAPSE_STOP`.

Configure em **Configurações → Preferências de impressão → Forçar timelapse** (`disabled` por padrão). Bloqueado durante uma impressão.

## Calibração inteligente de fluxo {#smart-flow-calibration}

Ignora a calibração de fluxo antes da impressão para ferramentas cujo filamento carregado não foi descarregado, removido, editado ou reatribuído desde a última calibração de fluxo bem-sucedida.

**O que faz:**
- Acompanha o estado da via e a assinatura do filamento (incluindo `filament_spool_id` quando definido em `print_task_config`, para que atribuições diretas do SpoolLink invalidem a via)
- Executa a validação da via tanto em `_PRINT_START_SMART_FLOW` quanto nos invólucros de calibração e pré-aquecimento, para funcionar mesmo quando os hooks de ciclo de vida do Klipper estão desativados
- Registra uma via como válida somente quando a calibração de fluxo é bem-sucedida (`SUCCESS=1` de `flow_calibrator.py`), impedindo que valores padrão alternativos sejam armazenados em cache
- Usa um link simbólico `smart_flow_save_variables.cfg` separado, gerenciado por `klipper.d/20-smart-flow-vars.sh`, que deixa de adicionar `[save_variables]` quando outra configuração ativa (por exemplo `multiACE`) já define um
- Fornece as macros `SMART_FLOW_RESET` e `SMART_FLOW_MARK_VALID`, cada uma aceitando um parâmetro opcional `EXTRUDER=0..3`

**Configuração:** Configure em **Configurações → Preferências de impressão → Calibração inteligente de fluxo** (`disabled` por padrão). Bloqueado durante uma impressão.

## Resfriamento rápido do bico {#fast-nozzle-cooldown}

Assistência experimental do ventilador de peça para o resfriamento final do bico antes do homing preciso de Z. Ative em **Configurações → Preferências de impressão → Resfriamento rápido do bico**. Está desativado por padrão e a configuração fica bloqueada durante uma impressão.

No G-code inicial do fatiador, encontre o `M109` final do bico ativo após `FINELY_CLEAN_NOZZLE_STAGE_2` e antes de `G28 Z` preciso. Substitua somente essa espera por `FAST_NOZZLE_COOLDOWN S=<temperature>`, mantendo a temperatura alvo do fatiador. Por exemplo, substitua `M109 S130` por `FAST_NOZZLE_COOLDOWN S=130`. Mantenha as duas etapas de limpeza do bico, os comandos do ventilador auxiliar e todas as etapas de homing e sondagem.

O comando executa a espera original `M109` na mesma temperatura. Com a configuração ativada, também aciona o ventilador de peça durante o resfriamento e restaura sua velocidade anterior cerca de 5 °C acima da temperatura alvo. A opção de configuração `settle_margin` de `[fast_nozzle_cooldown]` define essa margem em °C. Mantenha os outros comandos `M109`, incluindo as esperas de troca de ferramenta e calibração de fluxo.

## Controles do ventilador de exaustão {#exhaust-fan-controls}

Adiciona opções de bloqueio de controle manual e velocidade mínima de fluxo de ar para o ventilador de exaustão do purificador durante os modos de retenção de calor da câmara.

**O que faz:**
- **Bloqueio manual do ventilador de exaustão**: enquanto um modo de câmara está ativo, um comando manual de velocidade em `exhaust_fan` (incluindo `0%`) ou via `control/purifier` permanece até o modo retornar ao estado ocioso, a impressão parar ou você executar `SET_PURIFIER EXHAUST_LOCK=0`. Se a câmara atingir temperatura crítica, o ventilador ainda acelera até a velocidade máxima e o alarme de temperatura crítica pausa a impressão
- **Velocidade mínima do ventilador de exaustão**: mantém o ventilador de exaustão em `10%`, `20%` ou `30%` em vez de `0%` nos modos de pré-aquecimento e câmara quente quando o bloqueio manual não está ativo

**Configuração:** Configure em **Configurações → Preferências de impressão → Bloqueio manual do ventilador de exaustão** e **Velocidade mínima do ventilador de exaustão** (`disabled` e `0%` por padrão). Bloqueado durante uma impressão.

## Etapas no início da impressão {#print-start-steps}

Os perfis da U1 no OrcaSlicer chamam três comandos do firmware original no início de uma impressão. Eles atuam nos cabeçotes que a impressão usa. A impressora lê quais são no arquivo, então os comandos funcionam da mesma forma se você iniciar a impressão pelo OrcaSlicer, Fluidd, Mainsail, Snapmaker Orca ou pela tela sensível ao toque.

| Comando | O que faz |
|---|---|
| `SM_PRINT_CHECK_SWITCH_EXTRUDER` | Pega cada cabeçote uma vez, cerca de 5 segundos cada |
| `SM_PRINT_AUTO_FEED` | Carrega o filamento que está no alimentador, mas não no cabeçote |
| `SM_PRINT_PREEXTRUDE_FILAMENT` | Purga 20 mm de filamento no primeiro uso de um cabeçote, cerca de 15 segundos cada |

O perfil misto `0.4+0.6 nozzle` do OrcaSlicer não tem esses comandos. Para usá-los, copie o G-code de início e de troca de filamento do perfil de 0,4 mm.

Cada comando tem uma configuração em **Configurações → Preferências de impressão**, ativada por padrão. Bloqueado durante uma impressão.

| Configuração | Desativada |
|---|---|
| Verificação dos cabeçotes no início da impressão | Um cabeçote que não pode ser pego só aparece no primeiro uso dele na impressão |
| Carregar filamento no início da impressão | A impressão pausa no primeiro uso de um cabeçote sem filamento carregado. Retomar após o fim do filamento ainda carrega o carretel novo |
| Purga no primeiro uso | As primeiras linhas de cada cabeçote podem sair finas |

Com a purga desativada, o bico também não aquece até a temperatura de impressão nem esfria novamente para ela antes da impressão, o que leva cerca de um minuto. Um G-code de início que extruda antes do primeiro `G28 Z` não é alterado.

## Sensor de temperatura da placa principal {#mainboard-temperature-sensor}

Adiciona uma entrada `[temperature_sensor Mainboard]` usando o sensor `temperature_host` do Klipper para exibir a temperatura do processador principal no painel.

- Limites: `0` a `100` °C (o Klipper desliga acima de `100` °C)
- Configure em **Configurações → Ajustes → Sensor de temperatura da placa principal** (`disabled` por padrão). Bloqueado durante uma impressão.

## Aceleração de Z {#z-acceleration}

Substitui `[printer] max_z_accel` do valor original de `500` mm/s² por `300`, `200` ou `100` mm/s² para saltos Z mais silenciosos.

- Configure em **Configurações → Ajustes → Aceleração de Z** (`stock` por padrão). Bloqueado durante uma impressão.

## Tempo limite de inatividade {#idle-timeout}

Substitui `[idle_timeout] timeout` do valor original de `5` minutos (`300` s) por `10`, `20`, `30` ou `60` minutos (`600`, `1200`, `1800` ou `3600` s).

- Configure em **Configurações → Ajustes → Tempo limite de inatividade** (`stock` por padrão). Bloqueado durante uma impressão.

## Resolução de arco {#arc-resolution}

Substitui `[gcode_arcs] resolution` do valor original de `0.5` mm por `0.1` mm para segmentação mais fina de arcos (usa um pouco mais da CPU do host em movimentos com arcos densos).

- Configure em **Configurações → Ajustes → Resolução de arco** (`stock` por padrão). Bloqueado durante uma impressão.

## Gráficos do Input Shaper {#input-shaper-graphs}

Ativa `[resonance_tester] debug: 1` para que `SHAPER_CALIBRATE` e `TEST_RESONANCES` gravem resumos CSV do modelador e gráficos PNG se `matplotlib` estiver instalado no Python.

- Ativar a opção verifica `python3` em busca de `matplotlib` e informa se a saída PNG está disponível
- Inclui o patch Klipper `14_resonance_tester_debug_shapers.patch` para que `debug: 1` não provoque mais um desligamento `TypeError` durante `TEST_RESONANCES`
- Configure em **Configurações → Ajustes → Gráficos do modelador de entrada** (`disabled` por padrão). Bloqueado durante uma impressão.

## Como configurar {#how-to-configure}

1. Abra a interface web da impressora (Fluidd ou Mainsail)
2. Acesse **Firmware Config** no menu
3. Acesse **Configurações → Ajustes**
4. Selecione a opção desejada para cada ajuste
5. Confirme a caixa de aviso, se solicitada
6. O Klipper reiniciará automaticamente para aplicar as alterações

As alterações entram em vigor assim que o Klipper reinicia (não é necessário reiniciar o sistema).

## Detalhes técnicos {#technical-details}

Esses ajustes adicionam, atualizam ou removem arquivos de configuração em `/oem/printer_data/config/extended/`:
- `klipper/01_print_hooks.cfg` - configuração para ativar ou desativar hooks de ciclo de vida do Klipper (`[print_hooks]`)
- `klipper/pbo_safe_pause.cfg` - link simbólico de substituição da pausa segura para impressão por objeto (`[gcode_macro _PBO_SAFE_PAUSE_CONFIG]`, ausente no padrão de 2 mm)
- `klipper/smart_flow_calibration.cfg` e `klipper/smart_flow_save_variables.cfg` - macros de calibração inteligente de fluxo e link simbólico `[save_variables]` protegido
- `klipper/fast_nozzle_cooldown.cfg` - ativa a assistência do ventilador para `FAST_NOZZLE_COOLDOWN`
- `klipper/purifier_exhaust_manual_lock.cfg` e `klipper/purifier_exhaust_min_*.cfg` - substituições de bloqueio e velocidade mínima do ventilador de exaustão
- `klipper/host_temperature_sensor.cfg`, `klipper/z_accel_*.cfg`, `klipper/idle_timeout_*.cfg`, `klipper/gcode_arcs_fine.cfg`, `klipper/shaper_graphs.cfg` - ajustes opcionais do Klipper
- `klipper/tmc_autotune.cfg` - parâmetros SpreadCycle do TMC AutoTune
- `klipper/tmc_current.cfg` - configurações de corrente reduzida
- `klipper/10_max_speed.cfg` - limites de movimento e velocidades de troca de ferramenta do Max Speed (ambos os níveis são instalados neste mesmo arquivo)
- `klipper/r3men_bed.cfg` - configurações do aquecedor da mesa de grafite R3men e do eixo Z
- `moonraker/object_processing.cfg` - configurações de processamento de objetos do Moonraker
- `klipper/print_start_no_toolhead_check.cfg`, `print_start_no_load.cfg`, `print_start_no_purge.cfg` - etapas de início de impressão desativadas

Esses arquivos são incluídos automaticamente pela configuração principal da impressora quando presentes. Alterações manuais podem ser sobrescritas pela interface Firmware Configuration.

A definição do termistor R3men é fornecida separadamente pelo firmware e incluída na configuração do Klipper.
