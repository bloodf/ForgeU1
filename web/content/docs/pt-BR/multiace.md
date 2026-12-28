---
title: "Anycubic ACE via multiACE"
---

# Anycubic ACE via multiACE {#anycubic-ace-via-multiace}

Esta integração experimental está no perfil ForgeU1 `extended-multiace` (incluído nas versões ForgeU1 e nas compilações `rolling`). O pacote do provedor multiACE é baixado somente quando selecionado no Firmware Config; ele não está incluído na imagem do firmware.

Esta integração empacota o [multiACE](https://github.com/decay71/multiACE), implementação upstream do Anycubic ACE criada por [Decay (@decay71)](https://github.com/decay71) e desenvolvida com seus colaboradores. O empacotamento original para U1 foi criado por `@paxx12`; a implementação ACE upstream é trabalho dos autores do multiACE.

Esta integração fixa uma versão publicada do multiACE para validação de hardware na imagem `extended-multiace`. Testes iniciais na impressora confirmaram que um ACE 2 Pro pode atingir o estado pronto após corrigir um problema de permissão do dispositivo serial; operações de filamento e comportamento de reconexão ainda estão em teste. A integração continua experimental, embora a versão do provedor seja uma versão regular.

O multiACE segue o mesmo modelo geral usado por outros aplicativos opcionais de terceiros no ForgeU1: a versão do provedor é fixada no código-fonte do firmware, baixada sob demanda e verificada com uma soma SHA256.

## Ativar {#enable-it}

1. Instale a imagem `extended-multiace` de [Versões do ForgeU1](https://github.com/bloodf/ForgeU1/releases).
2. Abra **Firmware Config** e depois **Integrações**.
3. Defina **Integração multiACE** como **Ativado**.
4. Confirme a ação e permita que a impressora reinicie.

Os canais ForgeU1 `stable` e `rolling` incluem uma imagem `extended-multiace` correspondente.

Remova qualquer cópia do multiACE instalada separadamente ou iniciada manualmente antes de ativar esta opção. Duas cópias não devem ficar ativas ao mesmo tempo: ambas podem tentar fornecer os mesmos módulos Klipper ou a mesma porta web.

Para o adaptador testado com o ACE 2 Pro (ID USB `1a86:7523`), adicione `v2_extra_usb_ids: 1a86:7523` à seção `[ace]` existente em `/home/lava/printer_data/config/extended/ace.cfg`. Por padrão, nem todo adaptador serial genérico é aceito como ACE, intencionalmente. O ForgeU1 instala uma regra udev persistente para esse ID USB exato, permitindo que a conta `lava` abra o dispositivo serial após a inicialização e a reconexão USB. A mesma regra também cobre o adaptador CH9104 de quatro portas (ID USB `1a86:55d5`) usado em conexões em cadeia. Verifique esse comportamento após gravar esta alteração; a impressora de teste precisou anteriormente de uma correção manual de permissão, feita uma vez, antes de o ACE atingir o estado pronto.

Ao ativar o multiACE, o ForgeU1 verifica se o pacote instalado difere da versão revisada fixada no firmware e o atualiza quando necessário. Se o multiACE já estiver ativado, a ação rápida **Atualizar pacote multiACE fixado** executa a mesma atualização e reinicia em seguida.

A primeira instalação também instala as dependências web com versões restritas do provedor no pacote MultiACE versionado. Isso pode demorar mais que inicializações posteriores e requer que a impressora consiga baixar o pacote e as dependências. Assim, as dependências persistem após reiniciar sem exigir o modo de persistência de depuração do firmware.

## O que o ForgeU1 gerencia {#what-forgeu1-manages}

O firmware controla o limite da integração, enquanto o provedor controla seu comportamento ACE:

- A URL exata da versão do provedor e a soma SHA256 são fixadas na
  definição do pacote do firmware.
- A versão é instalada em `/oem/apps/multiace/` com um link `latest`.
- Os módulos Klipper do provedor são montados somente para leitura sobre seus caminhos originais apenas
  quando `components ace: multiace` está selecionado.
- Os arquivos originais não são sobrescritos. Desativar o componente remove as
  montagens e restaura os caminhos originais na próxima inicialização do Klipper.
- A configuração persistente é mantida em
  `/home/lava/printer_data/config/extended/multiace/`.
- A configuração do provedor é vinculada ao diretório normal de inclusões
  estendidas do Klipper somente enquanto a integração gerenciada está ativada.
- A interface web é servida pela origem autenticada do Fluidd ou Mainsail em
  `/multiace/`; seu backend escuta apenas em localhost.
- O pacote gerenciado do provedor desativa instalação e desinstalação independentes,
  atualização própria e troca de modo por cópia de arquivos. Alterações do modo multiACE para ferramenta em tempo de execução continuam disponíveis. O ForgeU1 gerencia atualizações do pacote por meio da versão e soma de verificação revisadas e fixadas.
- O ForgeU1 mantém uma limpeza idempotente de macros antigas que envolviam atualizações em
  configurações persistentes criadas pelo arquivo de teste anterior; ele não passa a variável de ambiente legada para desativar atualizações. O pacote gerenciado do provedor é fornecido sem esses invólucros e impõe o modo gerenciado por si próprio.

A integração usa o marcador independente de plataforma `.multiace-managed` em seu diretório de estado persistente. O PR de pacote gerenciado de Decay define este contrato do provedor:

- `MULTIACE_MANAGED=1`
- `MULTIACE_MANAGED_MARKER`
- `MULTIACE_APP_DIR`
- `MULTIACE_CONFIG_DIR` (o diretório que contém `printer.cfg`,
  `/home/lava/printer_data/config` na U1)
- `MULTIACE_PRINTER_DATA`

O marcador e os caminhos permitem que o multiACE diferencie uma instalação gerenciada pela plataforma de sua instalação independente sem vincular o código do provedor a caminhos ou nomes específicos do firmware. O ForgeU1 passa o contrato de cinco variáveis ao serviço web gerenciado e preserva os caminhos U1 padrão do provedor para o Klipper.

## Desativar ou remover {#disable-or-remove-it}

No Firmware Config, defina **Integração multiACE** como **Desativado** e confirme a reinicialização. O serviço ForgeU1 interrompe a interface web, remove as montagens do provedor e remove o pacote baixado. A configuração ACE persistente é mantida intencionalmente para inspeção ou reutilização caso a integração seja ativada novamente.

Se um pacote estiver presente, mas não puder ser ativado, o hook de ativação falha em estado seguro: desmonta quaisquer montagens parciais do provedor e deixa os caminhos originais do Klipper disponíveis. Um arquivo conflitante ou uma porta web do provedor já ocupada é tratado como erro em vez de substituir silenciosamente outra instalação.

## Versão fixada e escopo atual {#current-pin-and-scope}

O ForgeU1 fixa a versão `2.01.1` do multiACE da [pré-versão `v2.01.1`](https://github.com/decay71/multiACE/releases/tag/v2.01.1) (correção de `release1.99`), compilada a partir do commit de origem [`ce7017c`](https://github.com/decay71/multiACE/commit/ce7017c39d386ab10eaf2862741d4ef58f736cf5). A URL exata do arquivo gerenciado e o SHA256 são fixados na definição do pacote; o instalador não acompanha uma versão `latest` variável nem uma branch não verificada. Esta versão inclui o túnel Gen 1, o auxiliar de pré-verificação web e os módulos Klipper separados (`ace_drivers.py`, `ace_unit.py`, `ace_swap.py` e outros) como arquivos necessários do pacote gerenciado. O ForgeU1 monta cada um deles na árvore `extras` do Klipper por bind mount.

Enquanto o multiACE estiver ativado, `filament_feed_ace.py` e `extruder_ace.py` substituem `filament_feed.py` e `extruder.py`, portanto estes patches do ForgeU1 ficam inativos:

- `09_park_detector_settle`
- `12_per_extruder_pa_lockout`
- `09_fan_gcode_sync` (somente o trecho `extruder.py`)
- `18_filament_feed_phase3_duty_ramp`
- o limite `preload_length` mais alto de `39-feature-filament-feeders`

O arquivo gerenciado `v2.01.1` inclui `tools/merge_ace_cfg.py`, portanto o ForgeU1 chama o auxiliar do provedor durante a atualização do pacote para mesclar novas opções do modelo em um `ace.cfg` de usuário existente.

Esta é uma integração preliminar para testes de hardware. Foram verificados a estrutura do pacote, a verificação da soma, a sintaxe de shell e os testes do limite gerenciado no lado do provedor; carregamento, descarregamento, trocas de ferramenta, recuperação e comportamento em impressões longas do ACE ainda precisam de teste em uma impressora conectada.

Relate problemas de protocolo ACE, detecção de dispositivo e comportamento da interface multiACE no rastreador de issues do multiACE em https://github.com/decay71/multiACE/issues. Relate problemas de empacotamento do firmware, seleção de componentes, permissões de dispositivos e ativação no rastreador de issues do ForgeU1 em https://github.com/bloodf/ForgeU1/issues.

A imagem `extended-multiace` é separada do perfil AFC; nenhuma imagem combina os dois.
