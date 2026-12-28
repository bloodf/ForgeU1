---
title: "Formato RFID e conceção do leitor"
---

# Formato RFID e conceção do leitor {#rfid-format--reader-design}

A Snapmaker U1 deteta automaticamente propriedades do filamento lendo etiquetas RFID nas bobinas. As etiquetas são lidas quando o filamento é carregado no alimentador e os dados são limpos quando é removido.

**Suporte do firmware:**
- **Original:** Mifare Classic 1K com formato proprietário Snapmaker
- **Alargado:** suporta etiquetas personalizadas através de OpenSpool, OpenRFID ou leitores externos

Para o formato e referência dos campos do conteúdo OpenSpool, consulte [Conceção do formato OpenSpool](openspool.md).

## Leitores {#readers}

O que cada sistema de deteção ou leitor de hardware consegue identificar.

| Leitor | Autor | Hardware | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | Apoio |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker (integrado, predefinição) | [Snapmaker](https://github.com/Snapmaker) | Interno | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | Interno | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| Externo - wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Externo — ESP32-C3 + PN532 | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| Externo - baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Externo — ESP32-C3 + PN532, instalação pelo navegador, [caixa imprimível](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1) | – | ✅ | – | – | - | – | – | – | – | – | ✅ | — |

**Notas:**

- **SpoolLink** significa que o leitor comunica o UID de uma etiqueta à impressora mesmo quando
  não consegue interpretar o seu conteúdo (formato desconhecido, encriptado ou vazio), para que a bobina ainda possa ser identificada pela associação por UID do [SpoolLink](../spoolman.md#apps).
- Bambu e Creality exigem o fornecimento de chaves de encriptação (consulte
  [Configuração de bobinas Bambu / Creality](#enabling-openrfid) abaixo).
- Os leitores externos ficam fora da impressora — por exemplo, numa caixa de secagem — e
  enviam etiquetas para a U1 pela rede. Para usar um, defina o sistema de deteção RFID como **External**. Licenças: wasikuss MIT, baze CC BY-NC 4.0.

## Aplicações {#apps}

Aplicações da comunidade que criam e escrevem etiquetas de filamento. A forma mais rápida de escrever uma etiqueta é o PrintTag-Web: abra-o no Chrome para Android, introduza os detalhes do filamento e encoste uma etiqueta NTAG215/216 ao telemóvel. Qualquer aplicação que escreva NDEF com JSON (tipo MIME `application/json`) também funciona.

| Aplicação | Autor | Plataforma | Lê | Escreve | Etiquetas de fabricantes | Código-fonte | Apoio |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android ([Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)) | OpenSpool | OpenSpool, incluindo todos os campos alargados U1 | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID) (código-fonte) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool | OpenSpool | Bambu, Snapmaker, QIDI, Anycubic, Elegoo, Creality | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Código de recomendação Snapmaker: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([versão beta TestFlight](https://testflight.apple.com/join/Y4BmejQk); compilar a partir do código-fonte) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE; apenas UID para Mifare Classic e etiquetas não reconhecidas | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE | ELEGOO, OpenTag3D, Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![Sponsor](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [Aplicação OpenSpool](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android, iOS | OpenSpool (campos básicos) | OpenSpool (campos básicos) | – | [GitHub](https://github.com/spuder/OpenSpoolMobile) (código-fonte) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android (Chrome, Web NFC) | OpenSpool, OpenPrintTag | OpenSpool, OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web) (código-fonte) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)), iOS ([App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)) | OpenPrintTag, OpenTag3D, OpenSpool, qualquer NDEF | OpenPrintTag, OpenTag3D, OpenSpool, qualquer NDEF | – | Código fechado | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows, macOS, Linux (computador, leitor USB NFC ACR122U recomendado) | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) (MIT) | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android ([Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)), iOS ([App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)) | TigerTag | TigerTag | – | Código fechado | — |
| [SpoolSense iOS App](https://spoolsense.org/) | SpoolSense | iOS ([App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | - | Código fechado | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS ([App Store](https://spoolflux.dingdongclick.de/)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | - | Código fechado | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | OpenSpool (incluindo `spool_id` e `subtype`) | – | Código fechado | — |

**Notas:**

- As etiquetas personalizadas só podem ser lidas pela U1 com ForgeU1 (ou firmware alargado upstream).
- O PrintTag-Web requer Chrome no Android (API Web NFC); não consegue ler nem
  escrever etiquetas em iOS, Chrome de computador ou outros navegadores.
- Use **NFC Tools** para inspecionar o tipo e os registos NDEF de uma etiqueta existente.
- As aplicações que também associam etiquetas a bobinas Spoolman estão listadas em
  [Integração Spoolman](../spoolman.md#apps).

## Ativar OpenRFID {#enabling-openrfid}

O sistema de deteção OpenRFID é uma alternativa à deteção integrada de etiquetas de filamento da Snapmaker, baseada no projeto [OpenRFID](https://github.com/suchmememanyskill/OpenRFID). Acrescenta suporte para bobinas etiquetadas de vários fabricantes.

Para o ativar, aceda à interface web [firmware-config](../firmware_config.md), vá a **Snapmaker Components > Filament Detection** e selecione **OpenRFID** ou **OpenRFID (force generic vendor)**.

- **OpenRFID** - O filamento é identificado por marca e tipo. As bobinas não reconhecidas pelo Snapmaker Orca ficam ocultas no Snapmaker Orca.
- **OpenRFID (force generic vendor)** - Igual ao OpenRFID, mas as bobinas são identificadas como Generic para aparecerem sempre no Snapmaker Orca.
- **External** - Desativa completamente os leitores integrados, útil para [leitores externos](#readers).

| Sistema | Ativo por predefinição | Observações |
|--------|-------------------|---------|
| Bambu | Não | Requer configuração adicional (ver abaixo) |
| Creality | Não | Requer configuração adicional (ver abaixo) |
| Anycubic | Sim | - |
| Snapmaker | Sim | - |
| Elegoo | Não | As bobinas Elegoo com RFID são lidas de forma pouco fiável |
| [OpenSpool](https://openspool.io/) | Sim | - |
| [OpenTag3D](https://opentag3d.info/) | Sim | - |
| TigerTag | Sim | Implementação totalmente offline |
| Qidi | Sim | - |
| [SpoolEase](https://spoolease.io/) | Não | Etiquetas NTAG NDEF; ative o processador para usar |

**Configuração de bobinas Bambu / Creality**

As bobinas etiquetadas Bambu e Creality exigem chaves de autenticação. Adicione-as ao ficheiro de configuração de utilizador do OpenRFID:

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

Para bobinas **Bambu**:
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

As bobinas Bambu «Support» são carregadas com o material base indicado na etiqueta (`PETG`, `ABS`, `PA` ou `PLA`) e o subtipo `Support`. Sem nome, é `PLA`.

Para bobinas **Creality**:
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

Após editar, reinicie a impressora.

**Ativar sistemas de etiquetas desativados por predefinição**

Alguns formatos de etiquetas estão desativados por predefinição, por exemplo por não serem lidos de forma fiável. Ative-os em `/oem/printer_data/config/extended/openrfid_user.cfg` removendo o prefixo `#` do processador de etiquetas:

```
# [elegoo_tag_processor]
```

As etiquetas [SpoolEase](https://spoolease.io/) (NTAG NDEF) também são suportadas, mas não estão ativas por predefinição. Adicione o processador ao mesmo ficheiro para as usar:

```ini
[spoolease_tag_processor]
```

## Mapeamento dos suportes RFID {#rfid-holder-mapping}

Em **Filament Detection**, os quatro blocos mostram os suportes físicos das bobinas vistos de frente (lado do ecrã tátil) e as cabeças de ferramenta atribuídas. Selecione dois suportes para pré-visualizar as novas atribuições e escolha **Apply swap**. Cada cabeça de ferramenta é atribuída a exatamente um suporte. Os controlos permanecem desativados até a página voltar a ler o mapa. Se o registo indicar que a definição foi guardada mas um serviço não reiniciou, atualize a página e reinicie a impressora antes de imprimir. Repetir a troca desfaria a alteração.

O mapa é guardado em `extended2.cfg` e é independente do fornecedor de deteção selecionado e do modo multiACE.

- **Snapmaker:** um pedido para uma cabeça de ferramenta lê o suporte físico associado, e
  o resultado é guardado nessa cabeça.
- **OpenRFID:** as definições geradas das posições do leitor encaminham a antena
  física selecionada para a cabeça de ferramenta associada. São carregadas após `openrfid_user.cfg`, pelo que a associação do Firmware Config tem prioridade sobre as secções personalizadas `slot_0_reader` a `slot_3_reader` aí existentes. Outras opções do OpenRFID, como as chaves dos processadores de etiquetas, não são afetadas.
- **External:** a opção **External Reader Channels** só aparece quando a deteção
  externa está selecionada. Os leitores externos enviam normalmente a cabeça de ferramenta de destino no campo `channel` da API, pelo que a predefinição mantém esse comportamento. Selecione **Physical holder (apply mapping)** apenas se o leitor externo enviar o índice do suporte.

Alterar uma associação guarda-a e reinicia o Klipper; o OpenRFID também reinicia quando está ativo. Aplique alterações apenas quando não estiver nenhuma impressão em curso.

## Potência do leitor RFID {#rfid-reader-power}

Para escolher a definição, consulte as [orientações](../firmware_config.md#rfid-reader-power-slots-3-and-4).

As posições 3 e 4 partilham um chip leitor (tal como as posições 1 e 2). Apenas a seleção da bobina difere, pelo que, com a posição 3 selecionada, a bobina da posição 4 ainda pode ativar a etiqueta da posição 4, que então colide com a etiqueta correta ou responde em seu lugar. Em [#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792), a posição 3 foi afetada por uma bobina etiquetada na posição 4, com etiquetas NTAG, Mifare Classic (Bambu Lab) e Snapmaker. O inverso não foi observado com a etiqueta no lado do cubo da bobina, mas com uma bobina Snapmaker na posição 3, reduzir apenas a posição 3 fez com que a posição 4 deixasse de ler, pelo que ambas são reduzidas em conjunto. Apenas foram comunicadas as posições 3 e 4.

`reduced` define a opção original `rf_power` das posições 3 e 4 como `low` (cerca de um quarto da potência máxima: CWGsP 0x10, CWGsN 0x4, os valores comunicados como funcionais no hardware); `stock` não altera nada. Aplica-se às deteções Snapmaker e OpenRFID e é guardado em `extended2.cfg`:

```ini
[rfid_power]
slot34: reduced
```

Valores não definidos ou inválidos significam `stock` (é registado um aviso). Sempre que o Klipper arranca, `extended/klipper/rfid_slot34_reduced.cfg` é associado à configuração guardada de potência reduzida (apenas deteção Snapmaker) ou removido. Quando a potência é reduzida, o OpenRFID aplica as definições de potência às cabeças de ferramenta atribuídas aos suportes físicos 3 e 4, mesmo após uma troca entre lados. Carrega estas definições antes de `openrfid_user.cfg` para que valores de potência personalizados continuem a ter prioridade.

Desde o firmware 2.2.0, `[fm175xx_reader]` do Klipper tem opções `rf_power` por canal (`max`, `high`, `medium`, `low`). `reduced` define `soc_ch_2_rf_power` (posição 3) e `soc_ch_1_rf_power` (posição 4) como `low`. As configurações originais definem todos os canais como `max`, exceto `printer_v2.cfg`, que define a posição 3 como `medium`. Assim, nessas placas, `stock` significa `medium` para a posição 3 com deteção Snapmaker. O leitor OpenRFID não lê estas opções e usa potência máxima para `stock`.

Avançado: para deteção Snapmaker, um ficheiro próprio em `extended/klipper/` cujo nome seja ordenado após `rfid_slot34_reduced.cfg` pode substituir valores individuais, por exemplo `soc_ch_2_rf_power: medium` em `[fm175xx_reader]`. Para OpenRFID, defina `cw_gsp` / `cw_gsn` em `[gpio_enabled_rfid_reader slot_N_reader]` de `openrfid_user.cfg`.

## Comandos manuais {#manual-commands}

- Ler etiqueta: `FILAMENT_DT_UPDATE CHANNEL=<n>`
- Limpar dados da etiqueta: `FILAMENT_DT_CLEAR CHANNEL=<n>`
- Verificar etiqueta atual: `FILAMENT_DT_QUERY CHANNEL=<n>`
- Identificar ou escrever uma etiqueta: consulte [Escrever etiquetas](#writing-tags)

## Limpar uma bobina sem etiqueta {#clearing-a-spool-without-a-tag}

Quando o filamento é carregado e não é encontrada nenhuma etiqueta, a posição mantém a bobina que tinha de uma etiqueta anterior ou do Spoolman. Defina **Clear Spool Without Tag** como **Enabled** em **Snapmaker Components > Filament Detection** para esvaziar a posição. A definição é `rfid_clear_stale` em `[components]` de `extended2.cfg`, desativada por predefinição.

- Aplica-se à deteção Snapmaker, quando o filamento é carregado e em cada arranque
  do Klipper. Uma bobina sem etiqueta atribuída através do Spoolman é, por isso, removida em cada arranque do Klipper
- Uma etiqueta que responde mas não pode ser lida não esvazia a posição
- O filamento definido pelo utilizador é mantido

## Escrever etiquetas {#writing-tags}

Os comandos abaixo estão desativados por predefinição. Defina **RFID Tag Writer** como **Enabled** no [firmware-config](../firmware_config.md), em **Snapmaker Components > Filament Detection**; o Klipper reinicia. A definição é `rfid_tag_writer` em `[components]` de `extended2.cfg`.

Com deteção Snapmaker, a impressora escreve etiquetas OpenSpool em NTAG215 e NTAG216 através do seu próprio leitor. Não está disponível com deteção OpenRFID ou External, em que o leitor Klipper está desativado; os comandos respondem então `built-in RFID reader is disabled`. `CHANNEL` é `0` a `3`, o mesmo canal que `FILAMENT_DT_UPDATE`.

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>` comunica o `UID` da etiqueta, o seu tipo, o seu
  conteúdo (`empty`, `OpenSpool <brand> <type> <subtype> #<colour>` ou `other data`) e se pode ser escrita. O leitor interrompe a operação após 60 s. Sem etiqueta no canal, responde `channel <n>: no tag`. A ausência de etiqueta, uma leitura falhada e o limite de tempo são comunicados na consola, não como erros de comando, pois um erro de comando provoca uma exceção da máquina no ecrã U1. Apenas um comando recusado, como quando o leitor está ocupado ou há uma impressão em curso, constitui um erro de comando
- `FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>` escreve
  um registo OpenSpool. Opcionais: `BRAND` (predefinição `Generic`), `SUBTYPE`, `MIN_TEMP`, `MAX_TEMP`, `BED_MIN_TEMP`, `BED_MAX_TEMP`, `ALPHA` (0 a 255), `WEIGHT` (g), `DIAMETER` (mm), `ADDITIONAL_COLORS` (até 4 valores `RRGGBB` separados por vírgulas), `OVERWRITE=1`. `UID` e as cores aceitam apenas dígitos hexadecimais, as cores com um `#` opcional, `UID` com separadores `:` opcionais. O comando devolve o controlo quando as verificações da etiqueta passam e começam as escritas das páginas, com `writing tag <UID> (<n> pages)`, ou com a recusa. O seu único resultado é apresentado na consola quando termina. Se as verificações demorarem mais de 30 s, devolve `checking tag <UID>` e o resultado surge da mesma forma. O leitor interrompe uma escrita no passo seguinte após 120 s e esta falha; uma escrita cuja última página já tenha sido escrita termina ainda como escrita. Uma inspeção ou escrita interrompida pelo limite de tempo termina com `state` `failed`
- `FILAMENT_TAG_CANCEL` interrompe uma escrita em curso antes da página seguinte. Uma inspeção
  não pode ser cancelada: mantém a fila de G-code ocupada até terminar

Um novo comando é recusado até o leitor terminar o trabalho anterior, mesmo após um tempo limite.

O progresso está no objeto de impressora `filament_tag_writer`: `state` (`idle`, `peek`, `writing`, `done`, `failed`, `cancelled`), `channel`, `uid`, `progress`, `total` e `message`.

A etiqueta escrita não é carregada na posição de filamento. Execute `FILAMENT_DT_UPDATE CHANNEL=<n>` para a ler como etiqueta normal.

Regras:

- Os comandos são recusados salvo se `print_stats` comunicar `standby`, `complete`,
  `cancelled` ou `error`. O estado, o limite de tempo e `FILAMENT_TAG_CANCEL` são verificados quando o comando é executado, antes de cada seleção da etiqueta e cada leitura da inspeção, e imediatamente antes de cada escrita de página. Isto é feito sem garantia absoluta; não existe bloqueio do início de impressão: uma impressão iniciada durante a escrita de uma página é detetada antes da página seguinte, pelo que uma escrita de página, incluindo a última escrita da página 4, pode sobrepor-se ao início de uma impressão
- `UID` tem de ser o valor comunicado por `FILAMENT_TAG_PEEK`. Apenas uma ativação que termine
  no temporizador do chip leitor sem resposta nem erro conta como ausência de etiqueta. Uma colisão, incluindo uma assinalada juntamente com o temporizador, uma ativação que termine no limite de tempo do próprio anfitrião, um tempo limite após uma etiqueta responder à ativação ou qualquer outro erro termina o trabalho sem nova tentativa
- Uma escrita de página ou a sua releitura é novamente tentada após um NAK, ausência de resposta ou
  dados relidos incorretos. Uma colisão ou qualquer outro erro nesse ponto termina o trabalho sem nova tentativa, com a etiqueta no estado descrito abaixo
- Os canais `0` e `1` partilham um chip leitor, tal como `2` e `3`. O outro
  canal do par não pode responder ou tem de devolver o `UID` de outra etiqueta; a mesma etiqueta, uma colisão ou um erro nesse canal são recusados
- Só são escritas NTAG215 e NTAG216: `GET_VERSION` tem de ser
  `0004040201001103` ou `0004040201001303`, e o contentor de capacidades `E1 10 3E 00` ou `E1 10 6D 00`. São recusadas NTAG213, outras etiquetas semelhantes a NTAG, MIFARE Classic, etiquetas com bits de bloqueio definidos, proteção por palavra-passe que comece dentro da área de dados do contentor de capacidades (abaixo da página 128 em NTAG215, abaixo da página 222 em NTAG216), espelhamento de UID ou contador ativo, páginas de configuração ilegíveis ou um `UID` iniciado por `E1`
- Quando uma escrita é novamente tentada, a etiqueta é selecionada de novo, o outro canal é
  novamente verificado e `GET_VERSION`, páginas 0 a 3, páginas de bloqueio e de configuração têm de corresponder à primeira inspeção. A área de dados tem de conter os dados inspecionados com as páginas já escritas, e a página em nova tentativa os dados antigos ou novos; qualquer outro caso é outra etiqueta
- Apenas são escritas as páginas 4 a 127, o que limita o registo a 496 bytes em ambos os
  tipos. As páginas 0 a 3, os bytes de bloqueio e as páginas de configuração e palavra-passe nunca são escritos
- Uma etiqueta que já contenha dados é recusada sem `OVERWRITE=1`. Vazia significa
  que os TLV até ao terminador são apenas TLV NULL, TLV de controlo de bloqueio e memória com comprimento de 1 byte igual a 3, e TLV de mensagem NDEF vazia, e que a etiqueta não é interpretada como OpenSpool. A inspeção lê toda a área de dados indicada no contentor de capacidades, 496 bytes em NTAG215 e 872 em NTAG216, embora apenas sejam escritas as páginas 4 a 127
- Antes da primeira escrita, o novo registo é interpretado juntamente com as
  páginas 0 a 3 da etiqueta e os dados seguintes. A página 4 é limpa primeiro, depois são escritas as páginas a partir da 5 e, por fim, a página 4. Para cada escrita de página desse plano, cada combinação dos bytes antigos e novos da página é interpretada como numa leitura normal da etiqueta (páginas 0 a 134) e tem de produzir o conteúdo antigo, nada ou o novo registo. A página 4 é limpa com `03 00 FE 00`, senão `FE 00 00 00`, senão `FE FE FE FE`, ou fica como está até ao fim, usando o primeiro que passe. Se o novo registo não for interpretado ou nenhuma limpeza passar, o trabalho termina com a etiqueta inalterada
- Cada página é relida após a escrita e todo o registo é relido
  e interpretado no fim. Uma escrita que pare a meio, incluindo com uma página parcialmente escrita, deixa uma etiqueta que é lida como antes, como vazia ou como o novo registo. `filament_protocol_ndef` lê o contentor de capacidades na página 3 de uma imagem completa da etiqueta, pelo que bytes `UID` que se lhe assemelhem são ignorados. Para num tipo TLV reservado, ou num TLV de controlo de bloqueio ou memória cujo comprimento não seja 3, e recusa uma mensagem NDEF que ultrapasse a área de dados indicada no contentor de capacidades. Uma mensagem NDEF dentro dessa área mas para além dos dados lidos, acima de 520 bytes numa NTAG216 numa leitura normal, devolve os seus registos completos
- Uma trama WRITE espera 25 ms pela resposta da etiqueta, mais do que os 10 ms que uma escrita
  EEPROM de NTAG pode demorar
- O acesso à etiqueta decorre na thread do leitor entre leituras normais. Não
  altera a posição do filamento nem `CARD_EVENT_TIME`

## Resolução de problemas {#troubleshooting}

**Etiqueta não detetada:**
- Certifique-se de que a etiqueta é NTAG213/215/216 ou Mifare Classic 1K — etiquetas ISO15693
  (OpenPrintTag) não são suportadas pelo hardware da U1
- Coloque a etiqueta a 1–3 cm da antena do leitor
- Certifique-se de que coloca a etiqueta no lado junto à estrutura da U1, que depende do lado da impressora em que carrega a bobina
- Se existir uma etiqueta do fabricante, por exemplo numa bobina Bambu Lab, esta normalmente interfere com a leitura de uma etiqueta fornecida pelo utilizador (pode cobrir a etiqueta do fabricante com fita de alumínio)
- Leia a etiqueta manualmente: `FILAMENT_DT_UPDATE CHANNEL=<n>` e depois `FILAMENT_DT_QUERY CHANNEL=<n>`
- Para problemas com OpenRFID, abra **Logs** no Fluidd e obtenha `openrfid.log`

**Etiquetas NTAG não são lidas:**
- O suporte NTAG213/215/216 requer ForgeU1; o firmware original apenas
  suporta Mifare Classic 1K com o formato proprietário Snapmaker
- Uma NTAG213 tem uma área de dados de 144 bytes. Se não contiver um registo que a impressora
  leia, a etiqueta continua a comunicar o seu `CARD_UID`
