---
title: "Anycubic ACE através do multiACE"
---

# Anycubic ACE através do multiACE {#anycubic-ace-via-multiace}

Esta integração experimental é fornecida no perfil ForgeU1 `extended-multiace` (incluído nas versões ForgeU1 e nas compilações `rolling`). O pacote do fornecedor multiACE é descarregado apenas quando selecionado no Firmware Config; não está incluído na imagem do firmware.

Esta integração inclui o [multiACE](https://github.com/decay71/multiACE), a implementação upstream Anycubic ACE criada por [Decay (@decay71)](https://github.com/decay71) e desenvolvida com os seus colaboradores. O empacotamento original para U1 foi criado por `@paxx12`; a implementação upstream ACE é trabalho dos autores do multiACE.

Esta integração fixa uma versão publicada do multiACE para validação de hardware na imagem `extended-multiace`. Os testes iniciais na impressora confirmaram que um ACE 2 Pro consegue atingir o estado pronto após corrigir um problema de permissões do dispositivo série; as operações de filamento e o comportamento de reconexão continuam em teste. A integração permanece experimental embora a versão do fornecedor seja uma versão normal.

O multiACE segue o mesmo modelo geral de outras aplicações opcionais de terceiros no ForgeU1: a versão do fornecedor é fixada no código-fonte do firmware, descarregada a pedido e verificada com uma soma SHA256.

## Ativar {#enable-it}

1. Instale a imagem `extended-multiace` a partir de [Versões ForgeU1](https://github.com/bloodf/ForgeU1/releases).
2. Abra **Firmware Config** e depois **Integrations**.
3. Defina **multiACE Integration** como **Enabled**.
4. Confirme a ação e permita que a impressora reinicie.

Ambos os canais ForgeU1 `stable` e `rolling` incluem uma imagem `extended-multiace` correspondente.

Remova qualquer cópia multiACE instalada separadamente ou iniciada manualmente antes de ativar esta opção. Não podem estar duas cópias ativas ao mesmo tempo: ambas podem tentar fornecer os mesmos módulos Klipper ou porta web.

Para o adaptador testado com o ACE 2 Pro (ID USB `1a86:7523`), adicione `v2_extra_usb_ids: 1a86:7523` na secção `[ace]` existente em `/home/lava/printer_data/config/extended/ace.cfg`. A predefinição intencionalmente não aceita todos os adaptadores série genéricos como ACE. O ForgeU1 instala uma regra udev persistente para este ID USB exato, para que a conta `lava` possa abrir o dispositivo série após o arranque e a reconexão USB. A mesma regra também abrange o adaptador CH9104 de quatro portas (ID USB `1a86:55d5`) usado em ligações em cadeia. Verifique esse comportamento após instalar esta alteração; a impressora de teste precisou anteriormente de uma correção manual única de permissões antes de o ACE ficar pronto.

Ao ativar o multiACE, o ForgeU1 verifica se o pacote instalado difere da versão revista fixada pelo firmware e atualiza-o se necessário. Se o multiACE já estiver ativo, a ação rápida **Upgrade pinned multiACE package** executa a mesma atualização e reinicia depois.

A primeira instalação também instala as dependências web com versões limitadas do fornecedor no pacote MultiACE versionado. Isto pode demorar mais do que os arranques seguintes e exige que a impressora possa descarregar o pacote e as dependências. As dependências persistem assim após reinício sem exigir o modo de persistência de depuração do firmware.

## O que o ForgeU1 gere {#what-forgeu1-manages}

O firmware gere a integração, enquanto o fornecedor gere o comportamento do ACE:

- O URL exato da versão do fornecedor e a soma SHA256 estão fixados na
  definição do pacote do firmware.
- A versão é instalada em `/oem/apps/multiace/` com uma ligação `latest`.
- Os módulos Klipper do fornecedor são montados em modo apenas de leitura sobre os caminhos originais apenas
  quando `components ace: multiace` está selecionado.
- Os ficheiros originais não são substituídos. Desativar o componente remove a
  montagens e restaura os caminhos originais no arranque seguinte do Klipper.
- A configuração persistente é mantida em
  `/home/lava/printer_data/config/extended/multiace/`.
- A configuração do fornecedor é associada ao diretório normal de inclusões
  do Klipper alargado apenas enquanto a integração gerida está ativa.
- A interface web é servida através da origem autenticada do Fluidd ou Mainsail em
  `/multiace/`; o backend escuta apenas em localhost.
- O pacote gerido do fornecedor desativa instalação e desinstalação autónomas,
  atualização automática e mudança de modo por cópia de ficheiros. As mudanças de modo multiACE para cabeça durante a execução continuam disponíveis. O ForgeU1 gere as atualizações do pacote através da versão revista e soma de verificação fixadas.
- O ForgeU1 mantém uma limpeza idempotente para macros obsoletas de atualização em
  configurações persistentes criadas pelo arquivo de teste antigo; não passa a variável de ambiente antiga de desativação de atualizações. O pacote gerido do fornecedor é fornecido sem essas macros e impõe o modo gerido.

A integração usa o marcador independente da plataforma `.multiace-managed` no seu diretório de estado persistente. O PR do pacote gerido de Decay define este contrato do fornecedor:

- `MULTIACE_MANAGED=1`
- `MULTIACE_MANAGED_MARKER`
- `MULTIACE_APP_DIR`
- `MULTIACE_CONFIG_DIR` (o diretório que contém `printer.cfg`,
  `/home/lava/printer_data/config` na U1)
- `MULTIACE_PRINTER_DATA`

O marcador e os caminhos permitem ao multiACE distinguir uma instalação gerida pela plataforma da sua instalação autónoma sem associar o código do fornecedor a caminhos ou nomes específicos do firmware. O ForgeU1 passa o contrato de cinco variáveis ao serviço web gerido e preserva os caminhos U1 predefinidos do fornecedor para o Klipper.

## Desativar ou remover {#disable-or-remove-it}

No Firmware Config, defina **multiACE Integration** como **Disabled** e confirme o reinício. O serviço ForgeU1 para a interface web, remove as montagens do fornecedor e remove o pacote descarregado. A configuração ACE persistente é deixada intencionalmente para poder ser inspecionada ou reutilizada se a integração for novamente ativada.

Se existir um pacote que não possa ser ativado, o hook de ativação falha em segurança: desmonta quaisquer montagens parciais do fornecedor e deixa disponíveis os caminhos originais do Klipper. Um ficheiro em conflito ou uma porta web do fornecedor já ocupada é tratado como erro em vez de substituir silenciosamente outra instalação.

## Versão fixada e âmbito atual {#current-pin-and-scope}

O ForgeU1 fixa a versão multiACE `2.01.1` da [pré-versão `v2.01.1`](https://github.com/decay71/multiACE/releases/tag/v2.01.1) (correção de `release1.99`), compilada a partir do commit [`ce7017c`](https://github.com/decay71/multiACE/commit/ce7017c39d386ab10eaf2862741d4ef58f736cf5). O URL exato do arquivo gerido e a soma SHA256 estão fixados na definição do pacote; o instalador não segue uma versão `latest` variável nem uma branch não verificada. Esta versão inclui o túnel Gen 1, o auxiliar de verificação prévia web e os módulos Klipper separados (`ace_drivers.py`, `ace_unit.py`, `ace_swap.py` e outros) como ficheiros obrigatórios do pacote gerido. O ForgeU1 monta cada um deles na árvore `extras` do Klipper.

Enquanto o multiACE está ativo, `filament_feed_ace.py` e `extruder_ace.py` substituem `filament_feed.py` e `extruder.py`, pelo que estas correções ForgeU1 ficam inativas:

- `09_park_detector_settle`
- `12_per_extruder_pa_lockout`
- `09_fan_gcode_sync` (apenas o bloco `extruder.py`)
- `18_filament_feed_phase3_duty_ramp`
- o limite superior `preload_length` de `39-feature-filament-feeders`

O arquivo gerido `v2.01.1` inclui `tools/merge_ace_cfg.py`, pelo que o ForgeU1 invoca o auxiliar do fornecedor durante a atualização do pacote para integrar novas opções do modelo num `ace.cfg` de utilizador existente.

Esta é uma integração preliminar para testes de hardware. Foram verificadas a estrutura do pacote, a soma de verificação, a sintaxe shell e os testes do fornecedor aos limites do modo gerido; carregamento, descarregamento, trocas de ferramenta, recuperação e comportamento em impressões longas do ACE ainda exigem testes numa impressora ligada.

Comunique problemas do protocolo ACE, deteção do dispositivo e comportamento da interface multiACE no registo de problemas do multiACE em https://github.com/decay71/multiACE/issues. Comunique problemas de empacotamento do firmware, seleção de componentes, permissões do dispositivo e ativação no registo de problemas do ForgeU1 em https://github.com/bloodf/ForgeU1/issues.

A imagem `extended-multiace` é separada do perfil AFC; nenhuma imagem combina ambos.
