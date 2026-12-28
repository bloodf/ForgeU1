---
title: "Formato RFID e projeto do leitor"
---

# Formato RFID e projeto do leitor {#rfid-format--reader-design}

A Snapmaker U1 detecta automaticamente as propriedades do filamento lendo etiquetas RFID nos carretéis. As etiquetas são lidas quando o filamento é carregado no alimentador, e os dados são apagados quando o filamento é removido.

**Suporte do firmware:**
- **Original:** Mifare Classic 1K com formato proprietário da Snapmaker
- **Estendido:** oferece suporte a etiquetas personalizadas via OpenSpool, OpenRFID ou leitores externos

Para o formato do conteúdo OpenSpool e a referência dos campos, consulte [Projeto do formato OpenSpool](openspool.md).

## Leitores {#readers}

O que cada sistema de detecção ou leitor de hardware consegue identificar.

| Leitor | Autor | Hardware | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | Suporte |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker (integrado, padrão) | [Snapmaker](https://github.com/Snapmaker) | Interno | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | Interno | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| Externo - wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Externo — ESP32-C3 + PN532 | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| Externo - baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Externo — ESP32-C3 + PN532, gravável pelo navegador, [gabinete imprimível](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1) | – | ✅ | – | – | - | – | – | – | – | – | ✅ | — |

**Observações:**

- **SpoolLink** significa que o leitor informa o UID de uma etiqueta à impressora mesmo quando
  não consegue analisar seu conteúdo (formato desconhecido, criptografado ou vazio), para que o carretel ainda possa ser identificado pela associação de UID do [SpoolLink](../spoolman.md#apps).
- Bambu e Creality exigem o fornecimento de chaves de criptografia (consulte
  [Configuração de carretéis Bambu / Creality](#enabling-openrfid) abaixo).
- Leitores externos ficam fora da impressora — por exemplo, em uma caixa seca — e
  enviam etiquetas à U1 pela rede. Para usar um, defina o sistema de detecção RFID como **Externo**. Licenças: wasikuss MIT, baze CC BY-NC 4.0.

## Aplicativos {#apps}

Aplicativos da comunidade que criam e gravam etiquetas de filamento. A maneira mais rápida de gravar uma etiqueta é o PrintTag-Web: abra-o no Chrome no Android, informe os dados do filamento e encoste uma etiqueta NTAG215/216 no telefone. Qualquer aplicativo que grave NDEF com JSON (tipo MIME `application/json`) também funciona.

| Aplicativo | Autor | Plataforma | Lê | Grava | Etiquetas de fabricantes | Código-fonte | Suporte |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android ([Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)) | OpenSpool | OpenSpool, incluindo todos os campos estendidos da U1 | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID) (código-fonte) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool | OpenSpool | Bambu, Snapmaker, QIDI, Anycubic, Elegoo, Creality | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Código de indicação Snapmaker: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([beta no TestFlight](https://testflight.apple.com/join/Y4BmejQk); compile pelo código-fonte) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE; somente UID para Mifare Classic e etiquetas não reconhecidas | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE | ELEGOO, OpenTag3D, Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![Sponsor](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [OpenSpool app](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android, iOS | OpenSpool (campos básicos) | OpenSpool (campos básicos) | – | [GitHub](https://github.com/spuder/OpenSpoolMobile) (código-fonte) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android (Chrome, Web NFC) | OpenSpool, OpenPrintTag | OpenSpool, OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web) (código-fonte) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)), iOS ([App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)) | OpenPrintTag, OpenTag3D, OpenSpool, qualquer NDEF | OpenPrintTag, OpenTag3D, OpenSpool, qualquer NDEF | – | Código fechado | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows, macOS, Linux (desktop, leitor NFC USB ACR122U recomendado) | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) (MIT) | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android ([Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)), iOS ([App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)) | TigerTag | TigerTag | – | Código fechado | — |
| [SpoolSense iOS App](https://spoolsense.org/) | SpoolSense | iOS ([App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | - | Código fechado | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS ([App Store](https://spoolflux.dingdongclick.de/)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | - | Código fechado | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | OpenSpool (incluindo `spool_id` e `subtype`) | – | Código fechado | — |

**Observações:**

- Etiquetas personalizadas só podem ser lidas pela U1 com ForgeU1 (ou firmware estendido upstream).
- O PrintTag-Web requer Chrome no Android (API Web NFC); ele não pode ler nem
  gravar etiquetas no iOS, Chrome para desktop ou outros navegadores.
- Use **NFC Tools** para inspecionar o tipo e os registros NDEF de uma etiqueta existente.
- Aplicativos que também associam etiquetas a carretéis do Spoolman estão listados em
  [Integração com Spoolman](../spoolman.md#apps).

## Ativar OpenRFID {#enabling-openrfid}

O sistema de detecção OpenRFID é uma alternativa à detecção integrada de etiquetas de filamento da Snapmaker, baseada no projeto [OpenRFID](https://github.com/suchmememanyskill/OpenRFID). Ele adiciona suporte a carretéis etiquetados de vários fabricantes.

Para ativá-lo, acesse a interface web [firmware-config](../firmware_config.md), vá para **Componentes Snapmaker > Detecção de filamento** e selecione **OpenRFID** ou **OpenRFID (forçar fabricante genérico)**.

- **OpenRFID** - O filamento é identificado pela marca e pelo tipo. Carretéis não reconhecidos pelo Snapmaker Orca ficam ocultos no Snapmaker Orca.
- **OpenRFID (forçar fabricante genérico)** - Igual ao OpenRFID, mas os carretéis são identificados como Generic para sempre aparecerem no Snapmaker Orca.
- **Externo** - Desativa totalmente os leitores integrados, útil para [leitores externos](#readers).

| Sistema | Ativado por padrão | Observações |
|--------|-------------------|---------|
| Bambu | Não | Requer configuração adicional (veja abaixo) |
| Creality | Não | Requer configuração adicional (veja abaixo) |
| Anycubic | Sim | - |
| Snapmaker | Sim | - |
| Elegoo | Não | Carretéis Elegoo com RFID são lidos de forma não confiável |
| [OpenSpool](https://openspool.io/) | Sim | - |
| [OpenTag3D](https://opentag3d.info/) | Sim | - |
| TigerTag | Sim | Implementação totalmente offline |
| Qidi | Sim | - |
| [SpoolEase](https://spoolease.io/) | Não | Etiquetas NTAG NDEF; ative o processador para usá-las |

**Configuração de carretéis Bambu / Creality**

Carretéis etiquetados da Bambu e Creality exigem chaves de autenticação. Adicione-as ao arquivo de configuração de usuário do OpenRFID:

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

Para carretéis **Bambu**:
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

Carretéis Bambu "Support" são carregados com o material base indicado na etiqueta (`PETG`, `ABS`, `PA` ou `PLA`) e o subtipo `Support`. Sem nome, o material é `PLA`.

Para carretéis **Creality**:
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

Após editar, reinicie a impressora.

**Ativar sistemas de etiquetas desativados por padrão**

Alguns formatos de etiqueta são desativados por padrão, por exemplo porque sua leitura não é confiável. Ative-os em `/oem/printer_data/config/extended/openrfid_user.cfg` removendo o prefixo `#` do processador de etiquetas:

```
# [elegoo_tag_processor]
```

Etiquetas [SpoolEase](https://spoolease.io/) (NTAG NDEF) também são compatíveis, mas não estão ativadas por padrão. Adicione o processador ao mesmo arquivo para usá-las:

```ini
[spoolease_tag_processor]
```

## Mapeamento dos suportes RFID {#rfid-holder-mapping}

Em **Detecção de filamento**, os quatro blocos mostram os suportes físicos de carretel vistos de frente (lado da tela sensível ao toque) e suas ferramentas atribuídas. Selecione dois suportes para visualizar as novas atribuições e escolha **Aplicar troca**. Cada ferramenta é atribuída a exatamente um suporte. Os controles permanecem desativados até a página ler o mapa novamente. Se o registro informar que a configuração foi salva, mas um serviço não reiniciou, atualize a página e reinicie a impressora antes de imprimir. Repetir a troca a desfaria.

O mapa é armazenado em `extended2.cfg` e independe do provedor de detecção selecionado e do modo multiACE.

- **Snapmaker:** uma solicitação de ferramenta lê seu suporte físico mapeado, e
  o resultado é armazenado nessa ferramenta.
- **OpenRFID:** configurações geradas de compartimentos do leitor direcionam a antena física
  selecionada para a ferramenta mapeada. Elas são carregadas após `openrfid_user.cfg`, portanto o mapeamento do Firmware Config tem prioridade sobre as seções personalizadas `slot_0_reader` a `slot_3_reader` nesse arquivo. Outras opções do OpenRFID, como chaves dos processadores de etiquetas, não são afetadas.
- **Externo:** a opção **Canais do leitor externo** aparece somente quando a detecção
  externa está selecionada. Leitores externos normalmente enviam a ferramenta de destino no campo `channel` da API, portanto o padrão preserva esse comportamento. Selecione **Suporte físico (aplicar mapeamento)** somente se o leitor externo enviar o índice do suporte.

Alterar um mapeamento o salva e reinicia o Klipper; o OpenRFID também reinicia quando está ativo. Aplique alterações somente quando não houver impressão em andamento.

## Potência do leitor RFID {#rfid-reader-power}

Para escolher uma configuração, consulte as [orientações](../firmware_config.md#rfid-reader-power-slots-3-and-4).

Os compartimentos 3 e 4 compartilham um chip leitor (assim como os compartimentos 1 e 2). Apenas a seleção da bobina muda, portanto, com o compartimento 3 selecionado, a bobina do compartimento 4 ainda pode despertar a etiqueta do compartimento 4, que então colide com a etiqueta correta ou responde em seu lugar. Em [#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792), o compartimento 3 foi afetado por um carretel etiquetado no compartimento 4, com etiquetas NTAG, Mifare Classic (Bambu Lab) e Snapmaker. O inverso não foi observado com a etiqueta no lado do cubo do carretel, mas, com um carretel Snapmaker no compartimento 3, reduzir apenas o compartimento 3 fez o compartimento 4 parar de ler, então ambos são reduzidos juntos. Somente os compartimentos 3 e 4 foram relatados.

`reduced` define a opção original `rf_power` dos compartimentos 3 e 4 como `low` (aproximadamente um quarto da potência total: CWGsP 0x10, CWGsN 0x4, os valores relatados como funcionais no hardware); `stock` não altera nada. Aplica-se à detecção Snapmaker e OpenRFID e é armazenado em `extended2.cfg`:

```ini
[rfid_power]
slot34: reduced
```

Valores ausentes ou inválidos significam `stock` (um aviso é registrado). Sempre que o Klipper inicia, `extended/klipper/rfid_slot34_reduced.cfg` é associado à configuração de potência reduzida armazenada (somente detecção Snapmaker) ou removido. Quando a potência é reduzida, o OpenRFID aplica as configurações de potência às ferramentas atribuídas aos suportes físicos 3 e 4, mesmo após uma troca entre lados. Ele carrega essas configurações antes de `openrfid_user.cfg` para que valores de potência personalizados ainda tenham prioridade.

Desde o firmware 2.2.0, `[fm175xx_reader]` do Klipper tem opções `rf_power` por canal (`max`, `high`, `medium`, `low`). `reduced` define `soc_ch_2_rf_power` (compartimento 3) e `soc_ch_1_rf_power` (compartimento 4) como `low`. As configurações originais definem todos os canais como `max`, exceto `printer_v2.cfg`, que define o compartimento 3 como `medium`. Portanto, nessas placas, `stock` significa `medium` para o compartimento 3 com detecção Snapmaker. O leitor OpenRFID não lê essas opções e usa potência total para `stock`.

Avançado: para detecção Snapmaker, um arquivo próprio em `extended/klipper/` cujo nome seja ordenado após `rfid_slot34_reduced.cfg` pode substituir valores individuais, por exemplo `soc_ch_2_rf_power: medium` em `[fm175xx_reader]`. Para OpenRFID, defina `cw_gsp` / `cw_gsn` em `[gpio_enabled_rfid_reader slot_N_reader]` dentro de `openrfid_user.cfg`.

## Comandos manuais {#manual-commands}

- Ler etiqueta: `FILAMENT_DT_UPDATE CHANNEL=<n>`
- Limpar dados da etiqueta: `FILAMENT_DT_CLEAR CHANNEL=<n>`
- Verificar etiqueta atual: `FILAMENT_DT_QUERY CHANNEL=<n>`
- Identificar ou gravar uma etiqueta: consulte [Gravar etiquetas](#writing-tags)

## Limpar um carretel sem etiqueta {#clearing-a-spool-without-a-tag}

Quando o filamento é carregado e nenhuma etiqueta é encontrada, o compartimento mantém o carretel de uma etiqueta anterior ou do Spoolman. Defina **Limpar carretel sem etiqueta** como **Ativado** em **Componentes Snapmaker > Detecção de filamento** para esvaziar o compartimento. A configuração é `rfid_clear_stale` em `[components]` de `extended2.cfg`, desativada por padrão.

- Aplica-se à detecção Snapmaker, quando o filamento é carregado e em cada inicialização do Klipper.
  Um carretel sem etiqueta atribuído pelo Spoolman é, portanto, removido em cada inicialização do Klipper
- Uma etiqueta que responde, mas não pode ser lida, não esvazia o compartimento
- O filamento definido pelo usuário é mantido

## Gravar etiquetas {#writing-tags}

Os comandos abaixo estão desativados por padrão. Defina **Gravador de etiquetas RFID** como **Ativado** no [firmware-config](../firmware_config.md), em **Componentes Snapmaker > Detecção de filamento**; o Klipper reinicia. A configuração é `rfid_tag_writer` em `[components]` de `extended2.cfg`.

Com a detecção Snapmaker, a impressora grava etiquetas OpenSpool em NTAG215 e NTAG216 pelo próprio leitor. Isso não está disponível com detecção OpenRFID ou Externa, nas quais o leitor do Klipper está desativado; os comandos respondem `built-in RFID reader is disabled`. `CHANNEL` é de `0` a `3`, o mesmo canal que `FILAMENT_DT_UPDATE`.

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>` informa o `UID` da etiqueta, seu tipo, seu
  conteúdo (`empty`, `OpenSpool <brand> <type> <subtype> #<colour>` ou `other data`) e se pode ser gravada. O leitor a interrompe após 60 s. Sem etiqueta no canal, responde `channel <n>: no tag`. Ausência de etiqueta, falha de leitura e limite de tempo são informados no console, não como erros de comando, pois um erro de comando gera uma exceção de máquina na tela da U1. Apenas um comando recusado, como leitor ocupado ou impressão em andamento, é um erro de comando
- `FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>` grava
  um registro OpenSpool. Opcionais: `BRAND` (padrão `Generic`), `SUBTYPE`, `MIN_TEMP`, `MAX_TEMP`, `BED_MIN_TEMP`, `BED_MAX_TEMP`, `ALPHA` (0 a 255), `WEIGHT` (g), `DIAMETER` (mm), `ADDITIONAL_COLORS` (até 4, separados por vírgula `RRGGBB`), `OVERWRITE=1`. `UID` e cores aceitam apenas dígitos hexadecimais, cores com `#` opcional, `UID` com separadores `:` opcionais. O comando retorna quando as verificações da etiqueta passam e as gravações de página começam, com `writing tag <UID> (<n> pages)`, ou com a recusa. Seu único resultado é exibido no console ao terminar. Se as verificações demorarem mais de 30 s, ele retorna com `checking tag <UID>` e o resultado vem da mesma forma. O leitor interrompe uma gravação na próxima etapa após 120 s e ela falha; uma gravação cuja última página já foi gravada ainda termina como gravada. Uma inspeção ou gravação interrompida pelo limite de tempo termina com `state` `failed`
- `FILAMENT_TAG_CANCEL` interrompe uma gravação em andamento antes da próxima página. Uma inspeção
  não pode ser cancelada: ela mantém a fila G-code até terminar

Um novo comando é recusado até o leitor terminar o trabalho anterior, inclusive após um tempo limite.

O progresso está no objeto de impressora `filament_tag_writer`: `state` (`idle`, `peek`, `writing`, `done`, `failed`, `cancelled`), `channel`, `uid`, `progress`, `total` e `message`.

A etiqueta gravada não é carregada no compartimento de filamento. Execute `FILAMENT_DT_UPDATE CHANNEL=<n>` para lê-la como etiqueta normal.

Regras:

- Comandos são recusados a menos que `print_stats` informe `standby`, `complete`,
  `cancelled` ou `error`. O estado, o limite de tempo e `FILAMENT_TAG_CANCEL` são verificados quando o comando é executado, antes de cada seleção de etiqueta e cada leitura da inspeção e imediatamente antes de cada gravação de página. Isso é feito em melhor esforço, sem bloqueio de início de impressão: uma impressão iniciada durante a gravação de uma página é detectada antes da próxima, então uma gravação de página, inclusive a última gravação da página 4, pode coincidir com o início de uma impressão
- `UID` deve ser o informado por `FILAMENT_TAG_PEEK`. Somente uma ativação que termina
  no temporizador do chip leitor sem resposta ou erro conta como ausência de etiqueta. Uma colisão, inclusive sinalizada junto com o temporizador, uma ativação que termina no limite de tempo do próprio host, um tempo limite após a etiqueta responder à ativação ou qualquer outro erro encerra o trabalho sem nova tentativa
- Uma gravação de página ou sua leitura de verificação é repetida após NAK, ausência de resposta ou
  dados incorretos na releitura. Uma colisão ou qualquer outro erro nessa etapa encerra o trabalho sem nova tentativa, com a etiqueta conforme descrito abaixo
- Os canais `0` e `1` compartilham um chip leitor, assim como `2` e `3`. O outro
  canal do par não deve responder ou deve fornecer o `UID` de outra etiqueta; a mesma etiqueta, uma colisão ou um erro nesse canal é recusado
- Somente NTAG215 e NTAG216 são gravadas: `GET_VERSION` deve ser
  `0004040201001103` ou `0004040201001303`, e o contêiner de capacidade `E1 10 3E 00` ou `E1 10 6D 00`. NTAG213, outras etiquetas semelhantes a NTAG, MIFARE Classic, etiquetas com bits de bloqueio definidos, proteção por senha que começa dentro da área de dados do contêiner de capacidade (abaixo da página 128 em NTAG215, abaixo da página 222 em NTAG216), espelhamento de UID ou contador ativado, páginas de configuração ilegíveis ou um `UID` que começa com `E1` são recusados
- Quando uma gravação é repetida, a etiqueta é selecionada novamente, o outro canal é
  verificado novamente, e `GET_VERSION`, páginas 0 a 3, páginas de bloqueio e configuração devem corresponder à primeira inspeção. A área de dados deve conter os dados inspecionados com as páginas já gravadas, e a página repetida deve conter os dados antigos ou novos; qualquer outra coisa indica outra etiqueta
- Somente as páginas 4 a 127 são gravadas, limitando o registro a 496 bytes em ambos os
  tipos. Páginas 0 a 3, bytes de bloqueio, páginas de configuração e de senha nunca são gravados
- Uma etiqueta que já contém dados é recusada sem `OVERWRITE=1`. Vazia significa
  que os TLVs até o terminador são apenas TLVs NULL, TLVs de controle de bloqueio e memória com comprimento de 1 byte igual a 3, e TLVs de mensagem NDEF vazios, e que a etiqueta não é interpretada como OpenSpool. A inspeção lê toda a área de dados indicada no contêiner de capacidade, 496 bytes em NTAG215 e 872 em NTAG216, embora apenas as páginas 4 a 127 sejam gravadas
- Antes da primeira gravação, o novo registro é analisado junto com as
  páginas 0 a 3 da etiqueta e os dados posteriores. A página 4 é esvaziada primeiro, depois as páginas 5 em diante são gravadas e, por fim, a página 4. Para cada gravação de página desse plano, toda combinação de bytes antigos e novos da página é analisada como uma leitura normal da etiqueta (páginas 0 a 134) e deve resultar no conteúdo antigo, em nada ou no novo registro. A página 4 é esvaziada com `03 00 FE 00`, senão `FE 00 00 00`, senão `FE FE FE FE`, senão permanece como está até o final, usando a primeira opção que passar. Se o novo registro não puder ser interpretado ou nenhuma opção de esvaziamento passar, o trabalho para sem alterar a etiqueta
- Cada página é relida após ser gravada, e o registro inteiro é relido
  e analisado ao final. Uma gravação interrompida no meio, inclusive com uma página parcialmente gravada, deixa uma etiqueta que é lida como antes, como vazia ou como o novo registro. `filament_protocol_ndef` lê o contêiner de capacidade na página 3 de uma imagem completa da etiqueta, portanto bytes `UID` que se parecem com um contêiner são ignorados. Ele para em um tipo TLV reservado ou em um TLV de controle de bloqueio ou memória cujo comprimento não seja 3, e recusa uma mensagem NDEF que ultrapasse a área de dados indicada no contêiner de capacidade. Uma mensagem NDEF dentro dessa área, mas além dos dados lidos, acima de 520 bytes em uma NTAG216 em leitura normal, fornece seus registros completos
- Um quadro WRITE aguarda 25 ms pela resposta da etiqueta, mais que os 10 ms que uma gravação
  EEPROM de NTAG pode levar
- O acesso à etiqueta é executado na thread do leitor entre leituras normais. Ele não
  altera o compartimento de filamento nem `CARD_EVENT_TIME`

## Diagnóstico {#troubleshooting}

**Etiqueta não detectada:**
- Verifique se a etiqueta é NTAG213/215/216 ou Mifare Classic 1K — etiquetas ISO15693
  (OpenPrintTag) não são compatíveis com o hardware da U1
- Posicione a etiqueta a 1-3cm da antena do leitor
- Coloque a etiqueta no lado próximo ao gabinete da U1, que depende do lado da impressora em que você carrega o carretel
- Se houver uma etiqueta de fabricante, por exemplo etiquetas de filamento Bambu Lab, ela normalmente interfere na leitura de uma etiqueta fornecida pelo usuário (você pode cobrir a etiqueta do fabricante com fita metálica)
- Leia a etiqueta manualmente: `FILAMENT_DT_UPDATE CHANNEL=<n>` e depois `FILAMENT_DT_QUERY CHANNEL=<n>`
- Para problemas com OpenRFID, abra **Logs** no Fluidd e obtenha `openrfid.log`

**Etiquetas NTAG não são lidas:**
- O suporte a NTAG213/215/216 requer ForgeU1; o firmware original só
  oferece suporte a Mifare Classic 1K com o formato proprietário da Snapmaker
- Uma NTAG213 tem uma área de dados de 144 bytes. Se ela não contiver um registro que a impressora
  leia, a etiqueta ainda informa seu `CARD_UID`
