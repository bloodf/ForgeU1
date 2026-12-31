---
title: "Ajustes do Klipper"
---

# Ajustes do Klipper {#klipper-tweaks}

Ajustes experimentais avançados para a configuração do Klipper e funcionalidades da impressora. Estas definições são configuradas através da interface Web [Configuração do firmware](firmware_config.md). **Tipo de mesa aquecida** encontra-se em **Definições → Componentes Snapmaker**, **Pausa segura na impressão por objeto** e **Processamento de objetos para malha adaptativa** em **Definições → Preferências de impressão**, e as restantes definições desta página em **Definições → Ajustes**. As definições que reiniciam o Klipper são bloqueadas enquanto uma impressão está ativa.

> **Aviso**: Estas funcionalidades experimentais podem modificar definições de baixo nível da impressora. Utilize com cuidado e monitorize atentamente a impressora após a ativação.

## Placas principais com o chip `gd32h757` {#mainboards-with-the-gd32h757-chip}

Algumas impressoras têm uma placa principal com o chip `gd32h757`. Carregam `printer_v2.cfg` em vez de `printer.cfg` e acionam os motores X, Y e Z sem controladores TMC. Para verificar, procure `Main MCU model:` no registo do sistema.

Nestas placas principais, **TMC AutoTune**, **Corrente reduzida TMC**, **Aumento da velocidade das ventoinhas dos controladores** e **Velocidade máxima** estão ocultos, pois foram feitos para a placa principal TMC. O AFC-Klipper-Add-On completo também está oculto. As outras definições e os seus ficheiros em `extended/klipper/` funcionam como habitual.

Os ficheiros em `extended/klipper/` não podem usar `[tmc2240 stepper_x]`, `[tmc2240 stepper_y]` ou `[tmc2209 stepper_z]`, caso contrário o Klipper não arranca. Se `tmc_autotune.cfg`, `tmc_current.cfg` ou `10_max_speed.cfg` aí estiverem de uma configuração anterior, elimine-os.

Consulte [Versões da impressora](design/printer_versions.md) para obter detalhes.

## TMC AutoTune {#tmc-autotune}

Ajusta os registos de chopper SpreadCycle e de atraso dos controladores de motores passo a passo X e Y TMC2240.

O firmware original `2.2.0` executa os controladores X e Y TMC2240 em modo SpreadCycle (os limiares StealthChop e CoolStep não estão ativados) e aplica `TOFF=5`, `TBL=1`, `HSTRT=7`, `HEND=8`, `TPFD=2` e `SLOPE_CONTROL=2` através de `SET_TMC_FIELDS` após a referenciação. Como os registos StealthChop (`driver_PWM_*`) e CoolStep (`driver_SE*`) não têm efeito no modo SpreadCycle original, `tmc_autotune.cfg` omite-os e mantém apenas os parâmetros SpreadCycle ativos (`driver_TOFF`, `driver_HSTRT`, `driver_HEND: 9`, `driver_TBL`, `driver_TPFD`, `driver_MULTISTEP_FILT`, `driver_IHOLDDELAY` e `driver_IRUNDELAY`).

**O que faz:**
- Aumenta `driver_HEND` do valor original `8` para `9` em `stepper_x` e `stepper_y` (também usado pela macro `SET_TMC_FIELDS` após a referenciação)
- Define `driver_MULTISTEP_FILT: True`, `driver_IHOLDDELAY: 12` e `driver_IRUNDELAY: 0`
- Mantém os valores originais `driver_TOFF: 5`, `driver_HSTRT: 7`, `driver_TBL: 1` e `driver_TPFD: 2`

**Riscos:**
- Pode alterar a ressonância dos motores ou fazê-los funcionar mais quentes
- Pode resultar em binário reduzido ou passos perdidos sob carga elevada
- Altera parâmetros de baixo nível dos controladores que substituem os valores predefinidos originais

**Recomendação:**
- Volte a executar a calibração da compensação de vibrações dos motores (input shaper / `SHAPER_CALIBRATE`) após ativar ou desativar este ajuste
- Monitorize as temperaturas dos motores durante a primeira utilização
- Teste com impressões simples antes de trabalhos de produção
- Volte a desativar se tiver problemas

**Configuração:** Configure em **Definições → Ajustes → TMC AutoTune** na interface Web Configuração do firmware. Bloqueado durante uma impressão ativa.

## Aumento da velocidade das ventoinhas dos controladores {#driver-fan-boost}

**Definições → Ajustes → Aumento da velocidade das ventoinhas dos controladores** está desativado por predefinição. Nas placas principais TMC2240, permite que as temperaturas dos controladores X e Y aumentem a velocidade da ventoinha da fonte de alimentação. O controlador mais quente define um mínimo de 40% aos 55 °C que sobe até 100% aos 75 °C. O mínimo deixa de se aplicar abaixo de 52 °C ou quando ambas as temperaturas dos controladores estão indisponíveis. As regras originais do bico continuam a poder pedir uma velocidade superior.

Execute `DRIVER_FAN_STATUS` na consola Klipper para ver ambas as temperaturas, o aumento e a velocidade da ventoinha da fonte de alimentação. A ventoinha pode fazer mais ruído enquanto os controladores estiverem quentes.

## Corrente reduzida TMC {#tmc-reduced-current}

Reduz a corrente de funcionamento dos motores passo a passo dos eixos X e Y de 1.2A para 1.0A.

**O que faz:**
- Reduz a corrente dos motores dos eixos X e Y para 1.0A
- Reduz o calor gerado pelos motores
- Resulta num funcionamento mais silencioso dos motores

**Riscos:**
- Pode causar passos perdidos sob carga elevada ou em movimentos rápidos
- Pode resultar em deslocações de camada em impressões exigentes
- Pode reduzir a precisão de posicionamento sob aceleração elevada

**Recomendação:**
- Volte a executar a calibração da compensação de vibrações dos motores (input shaper / `SHAPER_CALIBRATE`) após ativar ou desativar este ajuste
- Monitorize a qualidade de impressão após a ativação
- Esteja atento a deslocações de camada ou problemas de posicionamento
- Desative se tiver problemas de movimento

**Configuração:** Configure em **Definições → Ajustes → Corrente reduzida TMC** na interface Web Configuração do firmware. Bloqueado durante uma impressão ativa.

## Velocidade máxima {#max-speed}

Aumenta os limites de movimento XY e acelera as trocas de ferramenta. Apenas definições de movimento — nenhum registo dos controladores dos motores passo a passo é alterado, pelo que a referenciação sem sensor não é afetada.

Ambos os níveis fazem funcionar a impressora acima dos limites de movimento fornecidos pela Snapmaker — a coluna `Stock` abaixo é a configuração nominal e todos os valores à sua direita excedem as especificações da máquina. Estes valores foram testados pela comunidade, não validados pelo fabricante, e a velocidade adicional aumenta o desgaste.

Valores derivados de [@JNP-1](https://github.com/JNP-1/Snapmaker-U1-Config).

**Dois níveis:**

| | Original | Equilibrado | Agressivo |
|---|---|---|---|
| Velocidade máxima XY | 500 mm/s | 600 mm/s | 750 mm/s |
| Aceleração máxima | 20000 mm/s² | 22000 mm/s² | 25000 mm/s² |
| Velocidade de troca de ferramenta | 400 mm/s | 550 mm/s | 700 mm/s |
| Velocidade lenta de entrada na estação | 60 mm/s | 40 mm/s | 60 mm/s |
| Velocidade de recolha na estação | 10 mm/s | 30 mm/s | 50 mm/s |
| Aceleração de troca de ferramenta | 5000 mm/s² | 12000 mm/s² | 25000 mm/s² |

**Qual escolher:** comece com `Balanced` e passe para `Aggressive` apenas quando as trocas de ferramenta forem fiáveis. A velocidade de entrada na estação de `Balanced` é deliberadamente inferior à original — esse movimento é curto, pelo que uma aproximação ligeiramente mais lenta é esperada e não constitui uma regressão.

**Requisitos:**
- As posições das estações estão corretamente calibradas
- A tensão das correias está correta
- O input shaper está calibrado para a impressora (execute `SHAPER_CALIBRATE`)
- As trocas de ferramenta já são fiáveis com a configuração original

**Riscos:**
- Desgaste acelerado por usar a impressora acima dos limites nominais
- Colisões com as estações de ferramentas se as respetivas posições estiverem incorretas
- Deslocações de camada e passos perdidos sob carga elevada
- Temperaturas superiores nos controladores e motores
- Oscilações e outros defeitos de qualidade se o input shaper não estiver calibrado

**Recomendação:**
- Calibre totalmente a impressora antes de ativar
- Comece com `Balanced` e uma pequena impressão de teste e observe as primeiras trocas de ferramenta
- Desative se detetar problemas de alinhamento das estações ou deslocações de camada

**Nota:** Este ajuste não pode ser combinado com [Corrente reduzida TMC](#tmc-reduced-current) — o funcionamento dos motores X/Y a 1.0A com estes limites de velocidade aumentados não foi testado. O Firmware Config recusa essa combinação e indica qual o ajuste a desativar primeiro. [TMC AutoTune](#tmc-autotune) pode ser usado com Velocidade máxima; os dois já não alteram nenhuma definição em comum.

**Configuração:** Esta funcionalidade **só** pode ser configurada através da interface Web Configuração do firmware. A configuração manual não é suportada.

## Tipo de mesa aquecida {#heated-bed-type}

Seleciona a configuração da mesa aquecida instalada. A predefinição é `Stock`; selecione `R3men Graphite Bed` apenas se essa mesa estiver instalada.

**O que faz:**
- Aplica a definição do termístor R3men e as definições do aquecedor da mesa, incluindo temperatura máxima de 120°C
- Define o fim de curso e a posição máxima do eixo Z como 265 mm e limita os movimentos de estacionamento a 260.5 mm
- Reinicia o Klipper após alterar a seleção

**Nota sobre o termístor:** Tanto a mesa original como a R3men usam um termístor NTC padrão de 100K. A configuração R3men usa um valor beta diferente (`4157.62`) para introduzir um desvio intencional na medição da temperatura, pelo que a mesa fica mais quente do que a temperatura apresentada. A R3men adicionou este desvio para ajudar os cantos da mesa a atingir a temperatura pretendida e publica o valor nas suas [instruções de instalação](https://www.r3men.com/products/graphite-heated-bed-for-snapmaker-u1). Calculado face à tabela do sensor original:

| Apresentada | Real |
|-------|--------|
| 50°C | 51.5°C |
| 60°C | 62.2°C |
| 80°C | 82.9°C |
| 100°C | 103.7°C |
| 120°C (limite) | 123.9°C |

A R3men especifica a mesa até 130°C. Selecionar a configuração R3men é opcional, mas seleciona `sensor_type: R3men_bed`, que requer a definição do termístor R3men. A opção R3men também altera as definições do aquecedor e do eixo Z descritas acima.

Para abdicar do desvio do valor beta mantendo as restantes definições R3men:
1. Selecione `R3men Graphite Bed` na Configuração do firmware
2. Abra `extended/klipper/r3men_bed.cfg` no Fluidd ou Mainsail
3. Substitua `sensor_type: R3men_bed` por `sensor_type: Generic 3950`
4. Guarde o ficheiro e reinicie o Klipper

`Generic 3950` é um tipo de termístor integrado no Klipper e não requer uma definição personalizada. A Configuração do firmware não permite selecionar o termístor separadamente: selecionar novamente `R3men Graphite Bed` substitui o ficheiro e repõe `sensor_type: R3men_bed`, pelo que deve repetir a edição se necessário.

**Riscos:**
- Selecionar a configuração R3men para outra mesa altera as definições do aquecedor e do eixo Z para hardware incorreto
- Definições incorretas do aquecedor ou do eixo Z podem causar aquecimento ou movimento inseguros

**Recomendação:**
- Defina **Altura imprimível** como 260.5 mm nas definições da impressora no slicer. A mesa R3men é mais espessa e deixa menos curso Z
- Confirme que a mesa aquecida de grafite R3men está instalada antes de a selecionar
- Monitorize atentamente a impressora ao aquecer a mesa e mover o eixo Z pela primeira vez
- Ao reinstalar a mesa original, selecione `Stock` antes de aquecer ou referenciar. Até então, o limite de 120°C, o desvio de temperatura e a altura Z de 265 mm mantêm-se ativos

**Configuração:** Selecione a mesa instalada em **Definições → Componentes Snapmaker → Tipo de mesa aquecida** na interface Web Configuração do firmware. Confirme o aviso. O Klipper reinicia para aplicar a seleção.

## Pausa segura na impressão por objeto {#print-by-object-safe-pause}

Evita que a cabeça de impressão colida com objetos concluídos mais altos ao pausar ou retomar um trabalho de impressão por objeto.

**O que faz:**
- Repõe `INNER_PAUSE.max_printed_z` para `0.0` em `PRINT_START`
- Atualiza `max_printed_z` monotonamente em `SET_PRINT_STATS_INFO` sempre que o Z atual excede o valor guardado, para que os slicers que repõem `CURRENT_LAYER` por objeto não apaguem a altura acompanhada
- Na pausa, baixa a mesa pelo maior valor entre a descida original de 5 mm e a distância necessária para ultrapassar `max_printed_z` mais a folga configurada (`2.0` mm predefinidos ou `5.0` mm), limitada a `move_z_max_heigh`
- Ao retomar, passa `XY_FIRST=1` a `RESUME_BASE` para que a cabeça de impressão se desloque horizontalmente sobre o objeto ativo antes de subir a mesa
- Quando definido como `Disabled`, ignora tanto a folga Z adicional em `INNER_PAUSE` como `XY_FIRST=1` em `INNER_RESUME` para restaurar o comportamento original de pausa e retoma

**Opções:**
- `Enabled — 2 mm clearance` (predefinição): ultrapassa o objeto impresso mais alto por 2 mm
- `Enabled — 5 mm clearance`: ultrapassa o objeto impresso mais alto por 5 mm
- `Disabled`: usa a descida original de pausa e o movimento diagonal de retoma

**Configuração:** Configure em **Definições → Preferências de impressão → Pausa segura na impressão por objeto** na interface Web Configuração do firmware. Bloqueado durante uma impressão ativa.

## Rotinas do ciclo de vida do Klipper {#klipper-lifecycle-hooks}

Executa rotinas `gcode_macro` personalizadas registadas com os prefixos `_PRINT_START_`, `_PRINT_END_` e `_CANCEL_PRINT_` através do extra Klipper `print_hooks` (`RUN_PRINT_HOOKS`). Consulte [Rotinas de impressão do Klipper](klipper_hooks.md) para exemplos de macros.

**O que faz:**
- Executa as rotinas correspondentes por ordem alfabética do nome da macro
- Isola cada rotina no próprio gestor de erros: se uma rotina falhar, o erro é registado e apresentado na consola enquanto as restantes rotinas e a macro chamadora continuam
- Executa rotinas `_CANCEL_PRINT_` após `TURN_OFF_HEATERS` em `CANCEL_PRINT` para que os aquecedores sejam desligados antes da execução de qualquer rotina de cancelamento
- Protege chamadas de rotinas em `fluidd.cfg` com `{% if 'print_hooks' in printer %}` para que uma configuração em falta nunca gere erro de comando desconhecido

**Opções:**
- `Enabled (Error-Isolated)` (predefinição): define `enabled: True` em `extended/klipper/01_print_hooks.cfg`
- `Disabled`: define `enabled: False` em `extended/klipper/01_print_hooks.cfg` para ignorar todas as rotinas do ciclo de vida

**Configuração:** Configure em **Definições → Ajustes → Rotinas do ciclo de vida do Klipper** na interface Web Configuração do firmware. Bloqueado durante uma impressão ativa.

## Processamento de objetos para malha adaptativa {#object-processing-for-adaptive-mesh}

Ativa o processamento de objetos no gestor de ficheiros do Moonraker para suportar funcionalidades de malha adaptativa.

**O que faz:**
- Processa ficheiros gcode para extrair informações dos objetos
- Gera limites para nivelamento de malha adaptativa
- Permite definições e controlos de impressão por objeto

**Riscos:**
- Pode causar tempos de processamento muito longos para ficheiros gcode grandes (> 100MB)
- Pode resultar em atrasos prolongados no carregamento de ficheiros
- O Snapmaker Orca pode permanecer nos 100% durante muito tempo ao enviar impressões
- Utilização elevada de memória durante o processamento de ficheiros
- Pode causar atrasos antes do início das impressões

**Importante:**
- Ativar apenas esta definição não é suficiente para usar a malha adaptativa
- Também tem de atualizar o gcode de início do slicer para usar: `BED_MESH_CALIBRATE ADAPTIVE=1`
- Isto indica ao Klipper que deve criar malha apenas na área onde os objetos serão impressos

**Recomendação:**
- **Abordagem preferida:** Ative `Exclude Object` nas definições do slicer em vez desta opção
- As etiquetas de objetos geradas pelo slicer são mais fiáveis e não requerem processamento no servidor
- Ative o processamento de objetos do Moonraker apenas se o slicer não suportar a exclusão de objetos
- Desative se imprimir frequentemente ficheiros gcode grandes
- Monitorize os tempos de carregamento de ficheiros após a ativação
- Considere dividir modelos grandes em impressões mais pequenas se o processamento for demasiado lento

**Configuração:** Esta funcionalidade **só** pode ser configurada através da interface Web Configuração do firmware. A configuração manual não é suportada.

## Forçar nivelamento automático da mesa {#force-auto-bed-leveling}

Substitui a preferência de calibração da malha da mesa da impressora para que cada impressão execute uma malha antes de começar.

- **Forçar malha completa**: executa uma malha completa da mesa antes de cada impressão (`extended/klipper/bed_leveling_force.cfg`).
- **Forçar malha adaptativa**: sonda apenas a área coberta pelos objetos impressos (`extended/klipper/bed_leveling_adaptive_force.cfg`). A malha adaptativa requer que **Exclude Object** esteja ativado no slicer para que o Klipper receba os limites dos objetos; caso contrário, recorre a uma malha completa.
- **Desativado** (predefinição): segue a preferência normal de impressão da Snapmaker.

Configure em **Definições → Preferências de impressão → Forçar calibração da malha da mesa**. Bloqueado durante uma impressão ativa.

## Forçar imagens sequenciais {#force-timelapse}

Permite que `TIMELAPSE_START` ignore a preferência de imagens sequenciais da Snapmaker e grave imagens sequenciais sempre que o slicer invocar as respetivas macros (`extended/klipper/timelapse_force.cfg`).

Se o slicer disponibilizar ambos os métodos, o tradicional captura uma imagem a cada mudança de camada. O suave estaciona primeiro a cabeça de impressão. Forçar a gravação não escolhe o método nem acrescenta as macros em falta.

O G-code do slicer tem de chamar `TIMELAPSE_START`, `TIMELAPSE_TAKE_FRAME` e `TIMELAPSE_STOP`.

Configure em **Definições → Preferências de impressão → Forçar imagens sequenciais** (`disabled` por predefinição). Bloqueado durante uma impressão ativa.

## Calibração inteligente de fluxo {#smart-flow-calibration}

Ignora a calibração de fluxo prévia à impressão para cabeças de impressão cujo filamento carregado não tenha sido descarregado, removido, editado ou reatribuído desde a última calibração de fluxo bem-sucedida.

**O que faz:**
- Acompanha o estado da via e a assinatura do filamento (incluindo `filament_spool_id` quando definido em `print_task_config`, para que atribuições diretas do SpoolLink invalidem a via)
- Executa a validação da via a partir de `_PRINT_START_SMART_FLOW` e dentro dos invólucros de calibração/pré-aquecimento para funcionar mesmo quando as rotinas do ciclo de vida do Klipper estão desativadas
- Só regista uma via como válida quando a calibração de fluxo é bem-sucedida (`SUCCESS=1` de `flow_calibrator.py`), evitando guardar valores predefinidos alternativos na cache
- Usa uma ligação simbólica `smart_flow_save_variables.cfg` separada gerida por `klipper.d/20-smart-flow-vars.sh`, que evita adicionar `[save_variables]` quando outra configuração ativa (por exemplo `multiACE`) já define uma
- Fornece macros `SMART_FLOW_RESET` e `SMART_FLOW_MARK_VALID`, cada uma aceitando um parâmetro opcional `EXTRUDER=0..3`

**Configuração:** Configure em **Definições → Preferências de impressão → Calibração inteligente de fluxo** (`disabled` por predefinição). Bloqueado durante uma impressão ativa.

## Arrefecimento rápido do bico {#fast-nozzle-cooldown}

Assistência experimental da ventoinha de arrefecimento da peça para o arrefecimento final do bico antes da referenciação precisa de Z. Ative em **Definições → Preferências de impressão → Arrefecimento rápido do bico**. Está desativado por predefinição e a definição é bloqueada durante uma impressão.

No G-code de início do slicer, encontre o `M109` final do bico ativo após `FINELY_CLEAN_NOZZLE_STAGE_2` e antes de `G28 Z` preciso. Substitua apenas essa espera por `FAST_NOZZLE_COOLDOWN S=<temperature>`, mantendo o valor pretendido pelo slicer. Por exemplo, substitua `M109 S130` por `FAST_NOZZLE_COOLDOWN S=130`. Mantenha ambas as fases de limpeza do bico, os comandos da ventoinha auxiliar e todos os passos de referenciação e sondagem.

O comando executa a espera original `M109` à mesma temperatura. Com a definição ativada, também aciona a ventoinha de arrefecimento da peça durante o arrefecimento e repõe a velocidade anterior cerca de 5 °C acima do valor pretendido. A opção de configuração `[fast_nozzle_cooldown]` `settle_margin` define essa margem em °C. Mantenha os restantes comandos `M109`, incluindo as esperas de troca de ferramenta e calibração de fluxo.

## Controlos da ventoinha de extração {#exhaust-fan-controls}

Adiciona controlos opcionais de bloqueio da substituição manual e de fluxo de ar mínimo para a ventoinha de extração do purificador nos modos de retenção de calor da câmara.

**O que faz:**
- **Bloqueio manual da ventoinha de extração**: enquanto um modo da câmara está ativo, um comando manual de velocidade em `exhaust_fan` (incluindo `0%`) ou através de `control/purifier` mantém-se até o modo regressar à inatividade, a impressão parar ou executar `SET_PURIFIER EXHAUST_LOCK=0`. Se a câmara atingir a temperatura crítica, a ventoinha continua a acelerar até à velocidade máxima e o alarme de temperatura crítica coloca a impressão em pausa
- **Velocidade mínima da ventoinha de extração**: mantém a ventoinha de extração a `10%`, `20%` ou `30%` em vez de `0%` nos modos de pré-aquecimento e câmara quente, quando o bloqueio manual não está ativo

**Configuração:** Configure em **Settings → Print Preferences → Exhaust Fan Manual Lock** e **Exhaust Fan Minimum Speed** (`disabled` e `0%` por predefinição). Bloqueado durante uma impressão.

## Passos no início da impressão {#print-start-steps}

Os perfis da U1 no OrcaSlicer chamam três comandos do firmware original no início de uma impressão. Atuam nas cabeças que a impressão utiliza. A impressora lê quais são no ficheiro, pelo que os comandos funcionam da mesma forma quer inicie a impressão no OrcaSlicer, Fluidd, Mainsail, Snapmaker Orca ou no ecrã tátil.

| Comando | O que faz |
|---|---|
| `SM_PRINT_CHECK_SWITCH_EXTRUDER` | Apanha cada cabeça uma vez, cerca de 5 segundos cada |
| `SM_PRINT_AUTO_FEED` | Carrega o filamento que está no alimentador mas não na cabeça |
| `SM_PRINT_PREEXTRUDE_FILAMENT` | Purga 20 mm de filamento na primeira utilização de uma cabeça, cerca de 15 segundos cada |

O perfil misto `0.4+0.6 nozzle` do OrcaSlicer não tem estes comandos. Para os utilizar, copie o G-code de início e de mudança de filamento do perfil de 0,4 mm.

Cada comando tem uma definição em **Settings → Print Preferences**, ativada por predefinição. Bloqueado durante uma impressão.

| Definição | Desativada |
|---|---|
| Toolhead Check at Print Start | Uma cabeça que não pode ser apanhada só se revela na primeira utilização na impressão |
| Load Filament at Print Start | A impressão entra em pausa na primeira utilização de uma cabeça sem filamento carregado. Retomar após o fim do filamento continua a carregar a nova bobina |
| Purge at First Use | As primeiras linhas de cada cabeça podem sair finas |

Com a purga desativada, o bico também não aquece até à temperatura de impressão nem volta a arrefecer para ela antes da impressão, o que demora cerca de um minuto. Um G-code de início que extrude antes do primeiro `G28 Z` não é alterado.

## Sensor de temperatura da placa principal {#mainboard-temperature-sensor}

Adiciona uma entrada `[temperature_sensor Mainboard]` que usa o sensor `temperature_host` do Klipper para apresentar a temperatura do processador principal no painel.

- Limites: `0` a `100` °C (o Klipper desliga acima de `100` °C)
- Configure em **Settings → Tweaks → Mainboard Temperature Sensor** (`disabled` por predefinição). Bloqueado durante uma impressão.

## Aceleração Z {#z-acceleration}

Substitui `[printer] max_z_accel` de `500` mm/s² originais por `300`, `200` ou `100` mm/s² para movimentos Z-hop mais silenciosos.

- Configure em **Settings → Tweaks → Z Acceleration** (`stock` por predefinição). Bloqueado durante uma impressão.

## Tempo limite de inatividade {#idle-timeout}

Substitui `[idle_timeout] timeout` de `5` minutos originais (`300` s) por `10`, `20`, `30` ou `60` minutos (`600`, `1200`, `1800` ou `3600` s).

- Configure em **Settings → Tweaks → Idle Timeout** (`stock` por predefinição). Bloqueado durante uma impressão.

## Resolução dos arcos {#arc-resolution}

Substitui `[gcode_arcs] resolution` de `0.5` mm originais por `0.1` mm para segmentação mais fina dos arcos (usa ligeiramente mais CPU do anfitrião em movimentos com muitos arcos).

- Configure em **Settings → Tweaks → Arc Resolution** (`stock` por predefinição). Bloqueado durante uma impressão.

## Gráficos do Input Shaper {#input-shaper-graphs}

Ativa `[resonance_tester] debug: 1` para que `SHAPER_CALIBRATE` e `TEST_RESONANCES` escrevam resumos CSV do modelador, bem como gráficos PNG se `matplotlib` estiver instalado no Python.

- Ao ativar a opção, verifica-se a presença de `matplotlib` em `python3` e indica-se se a saída PNG está disponível
- Inclui a correção Klipper `14_resonance_tester_debug_shapers.patch` para que `debug: 1` deixe de causar uma paragem `TypeError` durante `TEST_RESONANCES`
- Configure em **Settings → Tweaks → Input Shaper Graphs** (`disabled` por predefinição). Bloqueado durante uma impressão.

## Como configurar {#how-to-configure}

1. Abra a interface web da impressora (Fluidd ou Mainsail)
2. Aceda a **Firmware Config** no menu
3. Aceda a **Settings → Tweaks**
4. Selecione a opção pretendida para cada ajuste
5. Confirme a caixa de aviso, se aparecer
6. O Klipper reinicia automaticamente para aplicar as alterações

As alterações entram em vigor imediatamente após o reinício do Klipper (não é necessário reiniciar a impressora).

## Detalhes técnicos {#technical-details}

Estes ajustes funcionam através da adição, atualização ou remoção de ficheiros de configuração em `/oem/printer_data/config/extended/`:
- `klipper/01_print_hooks.cfg` - Os hooks do ciclo de vida do Klipper ativam ou desativam a definição (`[print_hooks]`)
- `klipper/pbo_safe_pause.cfg` - Ligação simbólica de substituição para pausa segura de impressão por objeto (`[gcode_macro _PBO_SAFE_PAUSE_CONFIG]`, ausente para a predefinição de 2 mm)
- `klipper/smart_flow_calibration.cfg` e `klipper/smart_flow_save_variables.cfg` - Macros de calibração Smart Flow e ligação simbólica `[save_variables]` protegida
- `klipper/fast_nozzle_cooldown.cfg` - ativa a assistência da ventoinha para `FAST_NOZZLE_COOLDOWN`
- `klipper/purifier_exhaust_manual_lock.cfg` e `klipper/purifier_exhaust_min_*.cfg` - Substituições do bloqueio e da velocidade mínima da ventoinha de extração
- `klipper/host_temperature_sensor.cfg`, `klipper/z_accel_*.cfg`, `klipper/idle_timeout_*.cfg`, `klipper/gcode_arcs_fine.cfg`, `klipper/shaper_graphs.cfg` - Ajustes opcionais do Klipper
- `klipper/tmc_autotune.cfg` - Parâmetros SpreadCycle do TMC AutoTune
- `klipper/tmc_current.cfg` - Definições de corrente reduzida
- `klipper/10_max_speed.cfg` - Limites de movimento Max Speed e velocidades de troca de ferramenta (ambos os níveis são instalados neste ficheiro)
- `klipper/r3men_bed.cfg` - Definições do aquecedor da mesa de grafite R3men e do eixo Z
- `moonraker/object_processing.cfg` - Definições de processamento de objetos do Moonraker
- `klipper/print_start_no_toolhead_check.cfg`, `print_start_no_load.cfg`, `print_start_no_purge.cfg` - passos de início de impressão desativados

Estes ficheiros são incluídos automaticamente na configuração principal da impressora, se existirem. As alterações manuais podem ser substituídas pela interface Firmware Configuration.

A definição do termístor R3men é fornecida separadamente pelo firmware e incluída na configuração do Klipper.
