---
title: "Integração Spoolman"
---

# Integração Spoolman {#spoolman-integration}

Sincronização automática de metadados de filamento e acompanhamento de bobinas através do [Spoolman](https://github.com/Donkie/Spoolman).

> Está a configurar pela primeira vez? Consulte o
> [Guia de configuração de etiquetas NFC e Spoolman](nfc_spoolman_setup.md).

## Funcionalidades {#what-it-provides}

- Identifica uma bobina Spoolman pelo ID ou UID do cartão RFID e aplica os seus
  metadados (fabricante, material, variante, cor) ao canal do extrusor.
- Associa automaticamente os UID dos cartões RFID às bobinas, para que a leitura de um
  cartão conhecido carregue o respetivo filamento sem intervenção manual.
- Limpa uma bobina carregada a partir de um cartão quando uma leitura posterior desse canal
  não encontra nenhuma etiqueta, evitando que o ecrã e a bobina ativa mantenham uma bobina removida. Uma bobina atribuída com `SET_SPOOL_ID` enquanto não havia cartão no canal mantém-se, tal como uma bobina cuja etiqueta respondeu mas não pôde ser lida. Controlado por **Clear Spool When Tag Missing** (`clear_missing_card` em `[spoolman]` em `extended2.cfg`, ativo por predefinição).
- Acompanha a bobina ativa no Moonraker para que o Spoolman possa atualizar o peso
  de filamento restante durante a impressão.
- Regista o consumo em milímetros por ID de bobina no histórico de trabalhos do Moonraker (`spool_usage` em `auxiliary_data`). Ignora canais sem bobina atribuída. Este registo não volta a descontar filamento no Spoolman.

## Capturas de ecrã {#screenshots}

O **Filament Manager** (`/filament/`) concilia cada canal entre os dados da etiqueta oficial, filamento definido pelo utilizador, bobina Spoolman ativa e etiqueta RFID bruta:

![Gestor de filamento](screenshots/filament-manager.png)

## Ativar {#enabling}

Ative na interface web [firmware-config](firmware_config.md), em **Settings > Integrations > Spoolman Integration**, e introduza o URL do Spoolman com esquema e porta (por exemplo, `http://192.168.1.100:7912`). Defina a mesma opção como **Disabled** para desativar.

## Criar uma bobina {#creating-a-spool}

O separador **Create** da caixa **Spoolman** cria e atribui uma nova bobina para a etiqueta detetada. Está disponível em qualquer canal sem bobina atribuída cuja etiqueta comunique um UID — num canal que já tenha bobina, atribua antes uma bobina. O formulário é preenchido com o fabricante, material, cor e outros dados da etiqueta quando esta os contém; uma etiqueta vazia ou de terceiros começa com os valores predefinidos das paletas e é preenchida manualmente, sendo depois associada à nova bobina pelo UID. O nome e a densidade do filamento acompanham o material, subtipo e cor escolhidos até serem editados. O formulário usa as mesmas paletas de **User**, com diâmetro, densidade e temperaturas em **Advanced**.

![Separador Create, preenchido a partir da etiqueta detetada](screenshots/filament-manager-spoolman-create-spool.png)

A propriedade do UID é verificada novamente ao submeter: se a etiqueta já pertencer a uma bobina, essa bobina é atribuída em vez de ser criado um duplicado. Com [etiquetas nativas](#card-uid-storage), a etiqueta é associada à nova bobina logo após a criação; caso contrário, é guardada em `card_uids`.

## Atribuir uma bobina {#assigning-a-spool}

O separador **Assign**, aberto pelo botão **Spoolman** do cartão, lista os UID dos cartões guardados de cada bobina. A bobina já atribuída a esse extrusor surge primeiro, seguida das que têm o mesmo filamento da etiqueta detetada — mesmo fabricante, material, variante e cor — em **Suggested spools**. Use-o para guardar a segunda etiqueta de uma bobina ou associar uma etiqueta vazia a uma bobina existente. Ao passar o cursor sobre o indicador Spoolman do cartão, são listados os UID guardados da bobina.

![Separador Assign, com a bobina sugerida listada em primeiro lugar](screenshots/filament-manager-spoolman-suggested-spools.png)

## Armazenamento dos UID dos cartões {#card-uid-storage}

O SpoolLink regista a que bobina pertence cada cartão RFID num de dois locais, selecionado em **Spoolman Tag Storage** no firmware-config. A definição aparece quando Spoolman Integration está ativo. As etiquetas nativas são experimentais.

- **Card UIDs** (predefinição) - o campo adicional `card_uids` da bobina. Funciona com todas as
  versões do Spoolman e todas as aplicações listadas [abaixo](#apps).
- **Spoolman native tags** - etiquetas NFC/RFID nativas do Spoolman, apresentadas na secção
  **Tags** da bobina. Requer Spoolman v0.27.0 ou posterior e uma aplicação que suporte etiquetas nativas; as [aplicações não suportadas](#not-supported-apps) deixam de encontrar bobinas.

A mudança transfere todas as associações existentes para o novo armazenamento e remove-as do antigo, com o Moonraker parado durante a operação. Um cartão listado em mais de uma bobina, ou que não tenha sido possível transferir, permanece onde estava e é comunicado; corrija-o no Spoolman e execute **Retry Spoolman Tag Migration** em Troubleshooting no firmware-config. A transferência para etiquetas nativas elimina uma entrada `card_uids` de um cartão já associado a outra bobina, pois essa etiqueta é a associação mais recente. O Filament Manager usa o mesmo armazenamento.

A definição é guardada como `tag_store` (`card_uids` ou `native`) na secção `[spoolman]` de `extended2.cfg`. Editá-la manualmente muda o armazenamento sem transferir as associações.

## Cache de cartões {#card-cache}

O SpoolLink guarda a última bobina identificada de cada cartão lido em `/oem/printer_data/config/extended/spoollink/<UID>.json`. A cache só é usada quando não é possível contactar o Spoolman durante a leitura de um cartão.

As entradas expiram para que os cartões já não utilizados não permaneçam indefinidamente. Uma entrada é removida quando não é escrita durante 14 dias.

**A idade é medida pelo relógio do Spoolman, não pelo da impressora.** O relógio da impressora pode estar errado ou não sincronizado (NTP inacessível, sem relógio alimentado por bateria), o que removeria entradas demasiado cedo ou as manteria indefinidamente. Cada resposta do Spoolman contém a sua hora no cabeçalho `Date`, e o SpoolLink usa-a:

- cada leitura bem-sucedida substitui a entrada desse cartão e define a hora de
  modificação do ficheiro (`mtime`) para a hora do Spoolman nessa resposta. A escrita da entrada não depende disto; se a definição da hora falhar, a entrada continua a ser escrita
- a primeira resposta do Spoolman num novo dia (calendário do Spoolman, UTC) inicia uma
  operação de expiração que remove entradas com mais de 14 dias. Quando o Klippy fica pronto, o SpoolLink pede a hora ao Spoolman (`GET /api/v1/info`), para que a primeira operação não tenha de esperar por uma leitura. Depois disso, a primeira leitura que contactar o Spoolman após a meia-noite inicia a operação seguinte, pelo que uma impressora que permaneça ligada durante dias também é limpa
- uma operação não espera pelo Spoolman nem por uma leitura e não pode intercalar-se com
  a escrita de uma entrada da cache. Nada é removido enquanto o Spoolman estiver inacessível. Se o Spoolman não estiver ativo quando o Klippy ficar pronto, a primeira operação começa com a primeira leitura que o contacte
- a primeira operação após uma atualização apenas define o `mtime` das entradas existentes para
  a hora do Spoolman, pelo que os seus 14 dias começam então. O ficheiro marcador `.spoolman-time` no diretório da cache regista que isto aconteceu. Uma entrada cujo `mtime` não possa ser definido é ignorada com um aviso e não impede as restantes
- sem um cabeçalho `Date` utilizável nas respostas (por exemplo, atrás de um proxy
  que o remova), nenhuma entrada expira e a cache permanece inalterada

Com **Spoolman Card Cache Cleanup** ativo (predefinição), o SpoolLink também compara a cache com o Spoolman sempre que o Klipper fica pronto. As entradas cuja bobina mudou são reescritas. As entradas de cartões que já não pertencem a nenhuma bobina ativa são removidas, por exemplo após a bobina ser arquivada ou a etiqueta transferida, para que esse cartão não identifique uma bobina antiga enquanto o Spoolman estiver inacessível. Um cartão presente em várias bobinas permanece inalterado. Nada é alterado quando o Spoolman não pode ser lido ou devolve 1000 bobinas ou mais. A definição é `cache_reconcile` na secção `[spoolman]` de `extended2.cfg`.

Um cartão que não tenha sido lido durante 14 dias deixa de estar na cache. Se o Spoolman estiver inacessível na próxima leitura, não será possível identificá-lo sem ligação.

## Dados do filamento {#filament-data}

O SpoolLink aplica o fabricante, material, variante e cores do filamento Spoolman ao canal do extrusor.

### Variante {#variant}

O campo adicional `variant` do filamento define o subtipo. Quando está vazio, o subtipo é `Basic` para filamentos Snapmaker e fica vazio para todos os outros fabricantes. Introduza `-` ou `none` para deixar também vazio o subtipo de um filamento Snapmaker.

Com **Keep Tag Subtype** ativo (predefinição), um `variant` vazio usa o subtipo guardado na etiqueta lida, se existir. `variant`, `-` e `none` continuam a ter prioridade. A definição é `keep_tag_subtype` na secção `[spoolman]` de `extended2.cfg`.

### Cores {#colors}

A impressora guarda até 5 cores. As cores adicionais de um filamento Spoolman são omitidas.

Com **Spoolman Transparency and Gradients** ativo (predefinição), são aplicados mais dois valores:

- **Transparência.** O Spoolman guarda uma cor como `RRGGBB` ou `RRGGBBAA`, com
  o alfa nos últimos dois dígitos. É aplicado como `ALPHA`. Uma cor de 6 dígitos é opaca (`0xFF`). A impressora tem um valor alfa por filamento, pelo que um filamento multicolor usa o alfa da primeira cor.
- **Direção multicolor.** O `multi_color_direction` do Spoolman define
  `MULTI_MODE`: `1` (gradiente) para `coaxial`, `0` (segmento) para `longitudinal` ou quando não está definido.

Quando desativado, `ALPHA` é `0xFF` e `MULTI_MODE` é `0`. A definição é `extended_colors` na secção `[spoolman]` de `extended2.cfg`.

## Proteção contra etiquetas duplicadas {#duplicate-tag-guard}

Um leitor RFID pode detetar a etiqueta da bobina na posição adjacente. Com **Spoolman Duplicate Tag Guard** ativo (predefinição), o SpoolLink ignora uma etiqueta que já esteja noutra cabeça de ferramenta e regista um aviso, para que a bobina da primeira não seja atribuída duas vezes. Após mover uma bobina, a etiqueta é identificada quando a cabeça antiga for limpa. A atribuição manual de uma bobina nunca é bloqueada.

A proteção abrange o que o SpoolLink atribui. Os dados de filamento guardados na própria etiqueta são aplicados pelo Klipper e não são filtrados.

Desative-a para atribuir uma bobina a várias cabeças de ferramenta pela mesma etiqueta. A definição é `duplicate_uid_guard` na secção `[spoolman]` de `extended2.cfg`.

## Selecionar uma bobina no Fluidd {#selecting-a-spool-in-fluidd}

Selecionar uma bobina no painel Spoolman do Fluidd ou Mainsail define a bobina ativa do Moonraker. Por predefinição, o SpoolLink volta a defini-la como a bobina da cabeça de ferramenta ativa.

Com **Assign Spool Selected in Fluidd** ativo (desativado por predefinição), a bobina selecionada é atribuída à cabeça de ferramenta ativa, tal como com `SET_SPOOL_ID`: os dados do filamento são aplicados e a etiqueta dessa cabeça é associada à bobina.

- Uma bobina que já esteja numa cabeça de ferramenta não é atribuída a outra
- Limpar a bobina ativa não limpa a cabeça de ferramenta. Use
  `SET_SPOOL_ID SPOOL_ID=0` ou o Filament Manager
- Se não for possível atribuir a bobina, a bobina ativa regressa à da
  cabeça de ferramenta e o erro fica em `moonraker.log`

A definição é `fluidd_assign` na secção `[spoolman]` de `extended2.cfg`.

## Sincronização da localização {#location-mirroring}

Quando **Mirror Spoolman Location** está ativo (em **Settings > Integrations**, desativado por predefinição), o SpoolLink mantém a localização de cada bobina no Spoolman de acordo com a cabeça de ferramenta em que está carregada:

- Carregar uma bobina no extrusor `T<n>` define a respetiva localização no Spoolman como
  `<printer> T<n>` (substituindo qualquer localização anterior, incluindo uma definida manualmente), pelo que a coluna de localização no Spoolman — e qualquer aplicação Spoolman — mostra onde a bobina se encontra fisicamente, mesmo com o OrcaSlicer fechado e uma etiqueta lida diretamente na impressora.
- Descarregar uma bobina limpa a sua localização, mas apenas quando esta ainda
  identifica essa cabeça (`<printer> T<n>`). As localizações definidas manualmente (como «Gaveta», uma prateleira ou a posição de outra impressora) são preservadas ao descarregar.
- `print_task_config.filament_spool_id` continua a ser a fonte de referência para
  saber que bobina está em cada cabeça; esta funcionalidade apenas escreve a coluna de localização do Spoolman. Todas as escritas no Spoolman são feitas sem garantia: as falhas são registadas e nunca interrompem uma associação.
- Quando a ligação ao Spoolman é restabelecida, as localizações das bobinas carregadas
  são novamente escritas. Uma bobina descarregada entretanto mantém a localização antiga.

O nome da impressora é, por predefinição, o respetivo nome de anfitrião. Introduza outro ao ativar a definição ou deixe vazio para voltar ao nome de anfitrião. É guardado como `printer_name` em `[spoolman]` de `extended2.cfg`. Como isto é executado no Moonraker da impressora, abrange leituras RFID, `SET_SPOOL_ID` e associações do OrcaSlicer — o plugin u1control do OrcaSlicer oferece a mesma opção ([bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)), mas só atua enquanto o OrcaSlicer está aberto.

## Aplicações {#apps}

Para plugins do OrcaSlicer e hardware complementar que funcionam com ForgeU1 e Spoolman (`u1control`, `spooler`, `orca_print_calculator`, `spoolancer`), consulte [Plugins e ferramentas complementares](plugins.md).

Aplicações da comunidade que suportam SpoolLink, para que a leitura de uma etiqueta identifique automaticamente a bobina ao carregar o filamento. As aplicações sem etiquetas nativas Spoolman estão listadas separadamente como [não suportadas](#not-supported-apps).

| Aplicação | Autor | Plataforma | Lê | Suporte SpoolLink | Bobinas antigas | Etiquetas Spoolman | Código-fonte | Apoiar o autor |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android ([versões](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest); ou compilar a partir do código-fonte) | OpenSpool; qualquer etiqueta por UID (NTAG, Mifare Classic) | Implementação de referência — associa etiquetas a bobinas por UID, preenche a partir de etiquetas OpenSpool | ✅ (ver notas) | ✅ (ver notas) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS ([versões](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) IPA — instalação externa pelo AltStore ou semelhante; a compilação a partir do código-fonte exige uma conta Apple Developer paga para a permissão NFC) | OpenSpool; qualquer etiqueta por UID (apenas NTAG — sem Mifare Classic no iOS) | Implementação de referência — associa etiquetas a bobinas por UID, preenche a partir de etiquetas OpenSpool | ✅ (ver notas) | ✅ (ver notas) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool; Bambu Lab, Snapmaker, QIDI, Anycubic, Elegoo, Creality (descodificação do fabricante e preenchimento; Bambu Lab e Creality precisam de uma chave por marca); qualquer etiqueta por UID para associação | Associa etiquetas a bobinas; criação e associação de bobinas, associação de várias etiquetas e etiquetas de fabricantes | ✅ (ver notas) | ✅ (ver notas) | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Código de recomendação Snapmaker: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([versão beta TestFlight](https://testflight.apple.com/join/Y4BmejQk); ou compilar a partir do código-fonte) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE; qualquer outra etiqueta por UID (incluindo Mifare Classic) | Associa UID de etiquetas a bobinas, incluindo associação apenas por UID para Mifare Classic e outras etiquetas que não consegue ler de outra forma | – | ✅ (ver notas) | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0, ver notas) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android ([versões](https://github.com/GeorgHo/SpoolStudio/releases/latest)) | OpenSpool; Bambu Lab (com chave fornecida pelo utilizador); etiquetas antigas Spool Studio (para conversão); qualquer etiqueta por UID | Associa etiquetas a bobinas pelo UID do cartão NFC; escreve etiquetas OpenSpool compatíveis com Paxx12 e mostra o estado da cabeça de ferramenta comunicado pela impressora | ✅ (ver notas) | ✅ (ver notas) | [GitHub](https://github.com/GeorgHo/SpoolStudio) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | Associa etiquetas a bobinas por UID na escrita e na leitura, em `card_uids` e, no Spoolman 0.27.0+, como etiquetas nativas Spoolman; escreve etiquetas OpenSpool compatíveis com Paxx12; várias etiquetas por bobina; reutilizar uma etiqueta noutra bobina transfere o UID | ✅ (ver notas) | ✅ segundo o autor (ver notas) | Código fechado | — |

### Aplicações não suportadas {#not-supported-apps}

Estas aplicações não suportam etiquetas nativas Spoolman e guardam associações apenas em `card_uids`. Só funcionam enquanto [Armazenamento dos UID dos cartões](#card-uid-storage) estiver definido como **Card UIDs** (predefinição) e deixam de encontrar bobinas quando se muda para **Spoolman native tags**.

| Aplicação | Autor | Plataforma | Lê | Suporte SpoolLink | Bobinas antigas | Etiquetas Spoolman | Código-fonte | Apoiar o autor |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows, Linux (computador, leitor USB NFC ACR122U; [versões](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)) | OpenSpool (NTAG); Mifare Classic apenas por UID | Associa etiquetas a bobinas (até 2 etiquetas por bobina) | ✅ (ver notas) | **Não suportado** — apenas `card_uids` | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | Alojamento próprio (Windows; [versões](https://github.com/MKloberg/3dmrp/releases/latest)), telemóvel via Chrome no Android | Qualquer etiqueta por UID (seleção por leitura Web NFC; sem interpretação do conteúdo) | Gestor de parque de impressoras — associa etiquetas a bobinas, seleção por leitura NFC; também controlo de vias AFC e espelhamento do ecrã tátil U1 | – (ver notas) | **Não suportado** — apenas `card_uids` | [GitHub](https://github.com/MKloberg/3dmrp) (código-fonte, sem licença) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### Notas sobre as aplicações {#app-notes}

- **Legacy Spools** significa que a aplicação converte uma etiqueta antiga numa associação
  SpoolLink, para que bobinas etiquetadas antes do SpoolLink continuem a ser identificadas:
  - **Aplicações SpoolLink** (Android e iOS) — uma etiqueta lida que contenha um
    `spool_id` OpenSpool é automaticamente associada a essa bobina.
  - **SpoolPainter** — uma etiqueta lida com um `spool_id` OpenSpool
    identifica a respetiva bobina e oferece a opção de a associar novamente.
  - **SpoolTagger** — migra toda a biblioteca Spoolman de uma só vez no
    arranque.
  - **FilaSpool** — lê etiquetas OpenSpool, OpenPrintTag e OpenTag3D; uma
    etiqueta lida com um `spool_id` que pertença a uma das suas
    bobinas associadas ao Spoolman tem o UID registado nessa bobina, pelo que as etiquetas
    escritas anteriormente não precisam de ser reescritas. As etiquetas sem `spool_id`
    (incluindo OpenTag3D) são lidas para obter dados do filamento, mas não são associadas.
  - **3DMRP** — escreve segundo a convenção atual desde a v0.8.1; associações anteriores
    são atualizadas na próxima leitura.
  - **Spool Studio** — a v3 converte etiquetas escritas no seu próprio formato antigo
    de ID de bobina (anterior ao SpoolLink) após confirmação; a v2 estável continua
    disponível para firmware mais antigo, anterior ao SpoolLink.
- **Spoolman tags** significa que a aplicação lê e escreve etiquetas NFC/RFID nativas do
  Spoolman (Spoolman v0.27.0 ou posterior), pelo que continua a funcionar quando [Armazenamento dos UID dos cartões](#card-uid-storage) está definido como **Spoolman native tags**. Salvo indicação em contrário, defina a aplicação para o mesmo armazenamento que a impressora: esta lê apenas um.
  - **Aplicações SpoolLink** (Android e iOS) — desde a v0.2.0, **Settings → Tag
    Storage** permite escolher **Card UIDs** (predefinição) ou **Spoolman native tags**;
    apenas o armazenamento selecionado é lido e escrito.
  - **SpoolPainter** — desde a v2.5.0, **Settings → Spoolman tag storage** permite escolher
    **Card UIDs** (predefinição) ou **Spoolman native tags**; apenas o armazenamento
    selecionado é lido e escrito. A mudança copia as associações para o novo armazenamento e
    mantém as antigas.
  - **SpoolKid** — desde a v0.24, com opções separadas para os dois armazenamentos; uma
    etiqueta nativa tem prioridade na leitura, e Settings permite copiar associações entre ambos. Desde
    a v0.37 ativa o armazenamento que a impressora lê e copia as associações para lá.
  - **Spool Studio** — desde a v3.1.0. Desde a v3.1.3, uma definição por servidor seleciona
    ambos os armazenamentos (predefinição, em que a etiqueta nativa tem prioridade na leitura), apenas
    `card_uids` ou apenas etiquetas nativas. Settings também permite copiar associações `card_uids`
    para etiquetas nativas.
  - **FilaSpool** — no Spoolman v0.27.0 ou posterior, escreve em ambos os armazenamentos, pelo que
    funciona com qualquer definição da impressora. Esta é uma afirmação do seu autor;
    a aplicação é de código fechado, pelo que não foi possível confirmá-la.
- **Código-fonte**: exceto FilaSpool, a versão mais recente de cada aplicação tem
  código-fonte público.
  - **SpoolKid** — código aberto sob MIT até à v0.9, depois desenvolvido em privado.
    O código voltou a ser público desde a v0.34 (novembro de 2026), agora sob AGPL-3.0.
  - **3DMRP** — o repositório é público, mas não tem ficheiro de licença.
- O suporte Android do 3DMRP é o seu cliente NFC móvel baseado no Chrome (API
  Web NFC); o próprio servidor do parque de impressoras funciona apenas em Windows.
- As aplicações que escrevem dados do filamento (material, cor, temperaturas) em etiquetas
  estão listadas em [Formato RFID e conceção do leitor](design/rfid.md#apps).

## Leitores externos {#external-readers}

Leitores de hardware da comunidade enviam etiquetas detetadas para o mesmo webhook `filament_detect/set` usado pelos leitores integrados da impressora. Para que uma etiqueta identifique uma bobina Spoolman por UID, o leitor tem de comunicar o UID de todas as etiquetas detetadas — mesmo as que não consegue ler de outra forma — tal como o [OpenRFID](design/rfid.md#enabling-openrfid) recorre a uma comunicação apenas do UID quando não consegue interpretar uma etiqueta. Uma chamada sem `info` mantém o cartão já presente na posição. Para limpar a posição, envie `info` e `"clear": 1` vazios; consulte [Semântica de definição](design/filament_detect.md#set-semantics).

| Projeto | Autor | Suporte SpoolLink | Código-fonte | Apoiar o autor |
|---------|--------|--------------------|--------|---------------------|
| Externo - wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Parcial — só comunica uma etiqueta quando o conteúdo é validado como JSON OpenSpool; etiquetas ilegíveis, vazias ou em formato de fabricante nunca são comunicadas, pelo que essas bobinas não podem ser identificadas por UID | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) (MIT) | — |
| Externo - baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Completo — comunica por predefinição o UID de todas as etiquetas detetadas (modo «apenas UID»); pode opcionalmente mudar para um modo de leitura completa que também envia metadados OpenSpool, mas nesse caso ignora etiquetas que não sejam OpenSpool válido | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) (CC BY-NC 4.0) | — |

Os detalhes de hardware e configuração de ambos os leitores estão em [Formato RFID e conceção do leitor](design/rfid.md#readers).

## Comandos GCode {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

Atribua uma bobina Spoolman a um canal do extrusor. Lê o UID do cartão RFID do canal, associa-o à bobina (para que uma leitura posterior a identifique automaticamente) e aplica os metadados do filamento ao canal:

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| Parâmetro | Predefinição | Descrição |
|-----------|---------|-------------|
| `LANE` | — | Nome da via (por exemplo, `E0`); resolvido através do [AFC-Lite](afc-lite.md) quando ativo, caso contrário a partir do próprio nome |
| `CHANNEL` | — | Índice do canal do extrusor (`0`-`3`), usado em vez de `LANE` |
| `SPOOL_ID` | `0` | ID da bobina Spoolman; `0` limpa a atribuição e desassocia do Spoolman o cartão do canal, pelo que a próxima leitura não volta a atribuí-lo |

A macro é fornecida pela própria integração Spoolman, pelo que está disponível sempre que o Spoolman está ativo, com ou sem AFC-Lite. É omitida quando o AFC-Klipper-Add-On está instalado (`AFC_utils.py` em `extras` do Klipper), que tem o seu próprio `SET_SPOOL_ID`.

Como G-code, espera pelos comandos ainda em execução, como o carregamento de filamento. O [endpoint de atribuição](#assign-endpoint) não espera.

## Endpoint de atribuição {#assign-endpoint}

`POST /server/spoollink/assign` (JSON-RPC `server.spoollink.assign`) faz o mesmo que `SET_SPOOL_ID` sem G-code, pelo que também funciona enquanto um extrusor está a carregar. O Filament Manager usa-o.

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| Parâmetro | Predefinição | Descrição |
|-----------|---------|-------------|
| `channel` | — | Índice do canal do extrusor (`0`-`3`) |
| `spool_id` | — | ID da bobina Spoolman; `0` limpa a atribuição e desassocia o cartão |
| `card_uid` | `""` | UID do cartão RFID em hexadecimal; quando vazio, usa o cartão presente no canal |

Responde com `channel`, `spool_id` e o `card_uid` usado após aplicar a bobina, ou com um erro. Ao contrário de `SET_SPOOL_ID SPOOL_ID=0`, limpar não repõe a calibração do fluxo do extrusor.

A bobina tem de existir: quando o Spoolman não devolve a bobina pedida, nada é aplicado, mesmo que o cartão esteja associado a outra bobina.

## Registo de perda de bobina {#spool-drop-log}

Para descobrir por que motivo uma cabeça de ferramenta perde a bobina, ative **Log Spoolman Spool Drops** (`log_spool_drops` na secção `[spoolman]` de `extended2.cfg`, desativado por predefinição). Sempre que o ID da bobina de uma cabeça muda para `0`, incluindo entre reinícios do Klipper, é escrita uma linha em `moonraker.log`:

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch` é o canal (`0`-`3`) e `spool_id` a bobina que tinha. Os outros valores são os registados no momento da perda.

## Resolução de problemas {#troubleshooting}

### As atualizações em tempo real do Spoolman não funcionam no Fluidd {#live-updates-from-spoolman-do-not-work-in-fluidd}

O Fluidd comunica «Live updates from Spoolman aren't working» e o Spoolman regista `Refused a websocket handshake from an untrusted origin`. O navegador liga-se diretamente ao Spoolman para estas atualizações, e o Spoolman recusa páginas servidas a partir de outro endereço.

Defina `SPOOLMAN_CORS_ORIGIN` no ambiente do Spoolman para o endereço com que abre o Fluidd ou Mainsail, incluindo `http://`, e reinicie o Spoolman. Separe vários endereços por vírgulas:

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*` permite todos os endereços, deixando qualquer site que visitar ler e alterar os seus dados Spoolman. Use-o apenas numa rede de confiança. Consulte [#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703).

## Conflitos conhecidos {#known-conflicts}

- **Macros Spoolman remanescentes anteriores ao SpoolLink.** Se o Spoolman tiver sido anteriormente
  configurado à mão (por exemplo, uma inclusão Klipper da comunidade do tipo `spoolman_multi_tool` com `CHANGE_SPOOL` e macros relacionadas) antes da mudança para SpoolLink, esse ficheiro entra em conflito com a integração e pode impedir o arranque do Klipper com um erro como:

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  Mude o nome ou remova a inclusão antiga (por exemplo, adicione o sufixo `.bak`) antes de ativar o Spoolman aqui. Consulte [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479) para um caso comunicado e uma solução alternativa.

## Limitações {#limitations}

- O Spoolman tem de estar acessível a partir da impressora por HTTP.
- A criação e atribuição RFID requerem a API v1 atual do Spoolman.
- As verificações de propriedade do UID usam o mesmo limite de 1000 bobinas candidatas que o SpoolLink.
- Um cartão lido que não esteja associado a uma bobina é registado apenas em
  `moonraker.log`, não na consola do Klipper.

Para o formato de comunicação, campos personalizados e fluxo dos componentes, consulte as [notas de conceção](design/spoolman.md). Para o estado das vias AFC que apresenta `spool_id`, consulte [AFC-Lite](afc-lite.md).
