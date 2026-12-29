---
title: "Integração Spoolman"
---

# Integração Spoolman {#spoolman-integration}

Sincronização automática de metadados de filamento e acompanhamento de carretéis pelo [Spoolman](https://github.com/Donkie/Spoolman).

> Está configurando pela primeira vez? Consulte o
> [Guia de configuração de etiquetas NFC e Spoolman](nfc_spoolman_setup.md).

## O que oferece {#what-it-provides}

- Localiza um carretel do Spoolman pelo ID ou UID do cartão RFID e aplica seus
  metadados (fabricante, material, variante, cor) ao canal da extrusora.
- Associa automaticamente UIDs de cartões RFID a carretéis, para que a leitura de um
  cartão conhecido carregue seu filamento sem etapa manual.
- Remove um carretel carregado a partir de um cartão quando uma leitura posterior do canal
  não encontra etiqueta, para que a tela e o carretel ativo não mantenham um carretel ausente. Um carretel atribuído com `SET_SPOOL_ID` enquanto não havia cartão no canal permanece, assim como um carretel cuja etiqueta respondeu, mas não pôde ser lida. Controlado por **Limpar carretel quando a etiqueta estiver ausente** (`clear_missing_card` em `[spoolman]` de `extended2.cfg`, ativado por padrão).
- Acompanha o carretel ativo no Moonraker para que o Spoolman atualize o peso
  restante do filamento durante a impressão.
- Registra o consumo em milímetros por ID de carretel no histórico de trabalhos do Moonraker (`spool_usage` em `auxiliary_data`). Ignora canais sem carretel atribuído. Esse registro não desconta filamento do Spoolman duas vezes.

## Capturas de tela {#screenshots}

O **Gerenciador de filamentos** (`/filament/`) concilia cada canal entre dados da etiqueta oficial, filamento definido pelo usuário, carretel ativo do Spoolman e etiqueta RFID bruta:

![Gerenciador de filamentos](screenshots/filament-manager.png)

## Ativação {#enabling}

Ative na interface web [firmware-config](firmware_config.md), em **Configurações > Integrações > Integração com Spoolman**, e informe a URL do Spoolman incluindo esquema e porta (por exemplo, `http://192.168.1.100:7912`). Defina a mesma opção como **Desativado** para desligar.

## Criar um carretel {#creating-a-spool}

A aba **Criar** da janela **Spoolman** cria e atribui um novo carretel à etiqueta detectada. Ela fica disponível em qualquer canal sem carretel atribuído cuja etiqueta informe um UID — em um canal que já tem carretel, atribua um carretel. O formulário é preenchido com fabricante, material, cor e outros dados da etiqueta quando disponíveis; uma etiqueta vazia ou de terceiros começa com os padrões da paleta e é preenchida manualmente, depois associada ao novo carretel pelo UID. O nome e a densidade do filamento seguem o material, subtipo e cor escolhidos até serem editados. O formulário usa as mesmas paletas de **Usuário**, com diâmetro, densidade e temperaturas em **Avançado**.

![Aba Criar preenchida com dados da etiqueta detectada](screenshots/filament-manager-spoolman-create-spool.png)

A associação do UID é verificada novamente ao enviar: se a etiqueta já pertencer a um carretel, esse carretel será atribuído em vez de criar uma duplicata. Com [etiquetas nativas](#card-uid-storage), a etiqueta é associada ao novo carretel logo após sua criação; caso contrário, é armazenada em `card_uids`.

## Atribuir um carretel {#assigning-a-spool}

A aba **Atribuir**, aberta pelo botão **Spoolman** do cartão, lista os UIDs de cartão armazenados em cada carretel. O carretel já atribuído à extrusora aparece primeiro, seguido dos que têm o mesmo filamento da etiqueta detectada — mesmo fabricante, material, variante e cor — em **Carretéis sugeridos**. Use-a para armazenar a segunda etiqueta de um carretel ou associar uma etiqueta vazia a um carretel existente. Passe o cursor sobre o indicador Spoolman do cartão para listar os UIDs armazenados do carretel.

![Aba Atribuir, com o carretel sugerido listado primeiro](screenshots/filament-manager-spoolman-suggested-spools.png)

## Armazenamento de UIDs de cartão {#card-uid-storage}

O SpoolLink registra qual cartão RFID pertence a cada carretel em um de dois locais, selecionado em **Armazenamento de etiquetas do Spoolman** no firmware-config. A configuração aparece quando a integração com Spoolman é ativada. Etiquetas nativas são experimentais.

- **UIDs de cartão** (padrão) - o campo extra `card_uids` do carretel. Funciona com todas as
  versões do Spoolman e todos os aplicativos listados [abaixo](#apps).
- **Etiquetas nativas do Spoolman** - etiquetas NFC/RFID do Spoolman, exibidas na seção
  **Etiquetas** do carretel. Requer Spoolman v0.27.0 ou posterior e um aplicativo que ofereça suporte a etiquetas nativas; os [aplicativos sem suporte](#not-supported-apps) deixam de encontrar carretéis.

A troca move todas as associações existentes para o novo local e as remove do antigo, enquanto o Moonraker fica parado. Um cartão listado em mais de um carretel, ou que não pôde ser movido, permanece onde estava e é informado; corrija-o no Spoolman e execute **Tentar novamente a migração de etiquetas do Spoolman** em Solução de problemas no firmware-config. A migração para etiquetas nativas remove uma entrada `card_uids` de um cartão já associado a outro carretel, pois essa etiqueta é a associação mais recente. O Gerenciador de filamentos usa o mesmo local.

A configuração é armazenada como `tag_store` (`card_uids` ou `native`) na seção `[spoolman]` de `extended2.cfg`. Editá-la manualmente troca o local sem mover as associações.

## Cache de cartões {#card-cache}

O SpoolLink mantém o último carretel identificado de cada cartão lido em `/oem/printer_data/config/extended/spoollink/<UID>.json`. O cache só é usado quando o Spoolman está inacessível durante a leitura de um cartão.

As entradas expiram para que cartões que não são mais usados não permaneçam para sempre. Uma entrada é removida quando não é gravada por 14 dias.

**A idade é medida pelo relógio do Spoolman, não pelo da impressora.** O relógio da impressora pode estar incorreto ou sem sincronização (NTP inacessível, sem relógio com bateria), o que removeria entradas cedo demais ou as manteria para sempre. Cada resposta do Spoolman traz seu horário no cabeçalho `Date`, e o SpoolLink usa esse horário:

- cada leitura bem-sucedida sobrescreve a entrada daquele cartão e define seu horário de
  modificação (`mtime`) para o horário do Spoolman nessa resposta. A gravação da entrada não depende disso; se a definição do horário falhar, a entrada ainda é gravada
- a primeira resposta do Spoolman em um novo dia (calendário do Spoolman, UTC) inicia uma
  execução de expiração, que remove entradas com mais de 14 dias. Quando o Klippy fica pronto, o SpoolLink solicita o horário ao Spoolman (`GET /api/v1/info`) para que a primeira execução não precise esperar uma leitura. Depois disso, a primeira leitura que alcançar o Spoolman após a meia-noite inicia a próxima execução, para que uma impressora ligada por dias também seja limpa
- uma execução não espera pelo Spoolman nem por uma leitura e não pode se intercalar com
  a gravação de uma entrada de cache. Nada é removido enquanto o Spoolman estiver inacessível. Se o Spoolman não estiver disponível quando o Klippy ficar pronto, a primeira execução começa na primeira leitura que o alcançar
- a primeira execução após uma atualização apenas define o `mtime` das entradas existentes para o
  horário do Spoolman, de modo que seus 14 dias comecem então. O arquivo marcador `.spoolman-time` no diretório de cache registra que isso ocorreu. Uma entrada cujo `mtime` não possa ser definido é ignorada com um aviso e não interrompe as demais
- sem um cabeçalho `Date` utilizável nas respostas (por exemplo, atrás de um proxy
  que o remove), nenhuma entrada expira e o cache permanece como está

Com **Limpeza do cache de cartões do Spoolman** ativada (padrão), o SpoolLink também compara o cache com o Spoolman sempre que o Klipper fica pronto. Entradas cujo carretel mudou são regravadas. Entradas de cartões que nenhum carretel ativo possui mais são removidas, por exemplo após o arquivamento do carretel ou a transferência da etiqueta, para que esse cartão não identifique um carretel antigo enquanto o Spoolman estiver inacessível. Um cartão presente em vários carretéis permanece como está. Nada é alterado quando o Spoolman não pode ser lido ou retorna 1000 carretéis ou mais. A configuração é `cache_reconcile` na seção `[spoolman]` de `extended2.cfg`.

Um cartão que não foi lido por 14 dias não está mais no cache. Se o Spoolman estiver inacessível na próxima leitura, ele não poderá ser identificado offline.

## Dados do filamento {#filament-data}

O SpoolLink aplica fabricante, material, variante e cores do filamento do Spoolman ao canal da extrusora.

### Variante {#variant}

O campo extra `variant` do filamento define o subtipo. Quando está vazio, o subtipo é `Basic` para filamentos Snapmaker e vazio para todos os outros fabricantes. Informe `-` ou `none` para deixar o subtipo vazio também para um filamento Snapmaker.

Com **Manter subtipo da etiqueta** ativado (padrão), um `variant` vazio usa o subtipo armazenado na etiqueta lida, se houver. `variant`, `-` e `none` ainda têm prioridade. A configuração é `keep_tag_subtype` na seção `[spoolman]` de `extended2.cfg`.

### Cores {#colors}

A impressora armazena até 5 cores. Cores adicionais de um filamento do Spoolman são ignoradas.

Com **Transparência e gradientes do Spoolman** ativado (padrão), mais dois valores são aplicados:

- **Transparência.** O Spoolman armazena uma cor como `RRGGBB` ou `RRGGBBAA`, com
  alfa nos dois últimos dígitos. Ela é aplicada como `ALPHA`. Uma cor de 6 dígitos é opaca (`0xFF`). A impressora tem um valor alfa por filamento, portanto um filamento multicolorido usa o alfa da primeira cor.
- **Direção multicolorida.** O `multi_color_direction` do Spoolman define
  `MULTI_MODE`: `1` (gradiente) para `coaxial`, `0` (segmento) para `longitudinal` ou quando não definido.

Quando desativado, `ALPHA` é `0xFF` e `MULTI_MODE` é `0`. A configuração é `extended_colors` na seção `[spoolman]` de `extended2.cfg`.

## Proteção contra etiquetas duplicadas {#duplicate-tag-guard}

Um leitor RFID pode captar a etiqueta do carretel no compartimento vizinho. Com **Proteção contra etiquetas duplicadas do Spoolman** ativada (padrão), o SpoolLink ignora uma etiqueta que já está em outra ferramenta e registra um aviso, para que o carretel da primeira não seja atribuído duas vezes. Após mover um carretel, sua etiqueta é identificada quando a ferramenta anterior é limpa. A atribuição manual de um carretel nunca é bloqueada.

A proteção cobre o que o SpoolLink atribui. Os dados de filamento armazenados na própria etiqueta são aplicados pelo Klipper e não são filtrados.

Desative-a para atribuir um carretel a várias ferramentas pela mesma etiqueta. A configuração é `duplicate_uid_guard` na seção `[spoolman]` de `extended2.cfg`.

## Selecionar um carretel no Fluidd {#selecting-a-spool-in-fluidd}

Selecionar um carretel no painel Spoolman do Fluidd ou Mainsail define o carretel ativo do Moonraker. Por padrão, o SpoolLink o redefine para o carretel da ferramenta ativa.

Com **Atribuir carretel selecionado no Fluidd** ativado (desativado por padrão), o carretel selecionado é atribuído à ferramenta ativa, como em `SET_SPOOL_ID`: os dados de filamento são aplicados e a etiqueta dessa ferramenta é associada ao carretel.

- Um carretel que já está em uma ferramenta não é atribuído a outra
- Limpar o carretel ativo não limpa a ferramenta. Use
  `SET_SPOOL_ID SPOOL_ID=0` ou o Gerenciador de filamentos
- Se o carretel não puder ser atribuído, o carretel ativo volta a ser o da
  ferramenta e o erro fica em `moonraker.log`

A configuração é `fluidd_assign` na seção `[spoolman]` de `extended2.cfg`.

## Espelhamento de localização {#location-mirroring}

Quando **Espelhar localização do Spoolman** está ativado (em **Configurações > Integrações**, desativado por padrão), o SpoolLink mantém a localização de cada carretel no Spoolman de acordo com a ferramenta em que está carregado:

- Carregar um carretel na extrusora `T<n>` define sua localização no Spoolman como
  `<printer> T<n>` (substituindo qualquer localização anterior, inclusive uma definida manualmente), para que a coluna de localização no Spoolman — e em qualquer aplicativo Spoolman — mostre onde o carretel está fisicamente, mesmo com o OrcaSlicer fechado e uma etiqueta lida diretamente na impressora.
- Descarregar um carretel limpa sua localização, mas somente quando ela ainda
  indica essa ferramenta (`<printer> T<n>`). Localizações definidas manualmente (como "Gaveta", uma prateleira ou o compartimento de outra impressora) são preservadas ao descarregar.
- `print_task_config.filament_spool_id` continua sendo a fonte de referência para
  saber qual carretel está em cada ferramenta; isso apenas grava a coluna de localização do Spoolman. Todas as gravações no Spoolman são feitas em melhor esforço: falhas são registradas e nunca interrompem uma associação.
- Quando a conexão com o Spoolman retorna, as localizações dos carretéis carregados
  são gravadas novamente. Um carretel descarregado nesse intervalo mantém sua localização antiga.

O nome padrão da impressora é seu nome de host. Informe outro ao ativar a configuração ou deixe vazio para voltar ao nome de host. Ele é armazenado como `printer_name` em `[spoolman]` de `extended2.cfg`. Como isso é executado no Moonraker da impressora, cobre leituras RFID, `SET_SPOOL_ID` e associações do OrcaSlicer — o plugin u1control para OrcaSlicer oferece a mesma opção ([bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)), mas só atua enquanto o OrcaSlicer está aberto.

## Aplicativos {#apps}

Para plugins do OrcaSlicer e hardware complementar compatíveis com ForgeU1 e Spoolman (`u1control`, `spooler`, `orca_print_calculator`, `spoolancer`), consulte [Plugins e ferramentas complementares](plugins.md).

Aplicativos da comunidade com suporte ao SpoolLink, para que a leitura de uma etiqueta identifique automaticamente seu carretel quando o filamento for carregado. Aplicativos sem etiquetas nativas do Spoolman estão listados separadamente como [sem suporte](#not-supported-apps).

| Aplicativo | Autor | Plataforma | Lê | Suporte ao SpoolLink | Carretéis legados | Etiquetas Spoolman | Código-fonte | Apoie o autor |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android ([versões](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest); ou compile pelo código-fonte) | OpenSpool; qualquer etiqueta por UID (NTAG, Mifare Classic) | Implementação de referência — associa etiquetas a carretéis pelo UID e preenche dados de etiquetas OpenSpool | ✅ (veja as notas) | ✅ (veja as notas) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS ([versões](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) IPA — instalação via AltStore ou similar; compilar pelo código-fonte requer uma conta paga Apple Developer para a autorização NFC) | OpenSpool; qualquer etiqueta por UID (somente NTAG — sem Mifare Classic no iOS) | Implementação de referência — associa etiquetas a carretéis pelo UID e preenche dados de etiquetas OpenSpool | ✅ (veja as notas) | ✅ (veja as notas) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool; Bambu Lab, Snapmaker, QIDI, Anycubic, Elegoo, Creality (decodificação e preenchimento de dados do fabricante; Bambu Lab e Creality exigem uma chave por marca); qualquer etiqueta por UID para associação | Associa etiquetas a carretéis; cria e associa carretéis, vincula várias etiquetas e associa etiquetas de fabricantes | ✅ (veja as notas) | ✅ (veja as notas) | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![US](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Global](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Código de indicação Snapmaker: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([beta no TestFlight](https://testflight.apple.com/join/Y4BmejQk); ou compile pelo código-fonte) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE; qualquer outra etiqueta por UID (incluindo Mifare Classic) | Associa UIDs de etiquetas a carretéis, incluindo associação apenas por UID para Mifare Classic e outras etiquetas que não consegue ler de outra forma | – | ✅ (veja as notas) | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0, veja as notas) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android ([versões](https://github.com/GeorgHo/SpoolStudio/releases/latest)) | OpenSpool; Bambu Lab (com chave fornecida pelo usuário); etiquetas legadas do Spool Studio (para conversão); qualquer etiqueta por UID | Associa etiquetas a carretéis pelo UID do cartão NFC; grava etiquetas OpenSpool compatíveis com Paxx12 e mostra o estado da ferramenta informado pela impressora | ✅ (veja as notas) | ✅ (veja as notas) | [GitHub](https://github.com/GeorgHo/SpoolStudio) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | Associa etiquetas a carretéis por UID na gravação e na leitura, em `card_uids` e, no Spoolman 0.27.0+, como etiquetas nativas do Spoolman; grava etiquetas OpenSpool compatíveis com Paxx12; várias etiquetas por carretel; reutilizar uma etiqueta em outro carretel move seu UID | ✅ (veja as notas) | ✅ segundo seu autor (veja as notas) | Código fechado | — |

### Aplicativos sem suporte {#not-supported-apps}

Esses aplicativos não têm suporte a etiquetas nativas do Spoolman e armazenam associações somente em `card_uids`. Eles funcionam apenas enquanto [Armazenamento de UIDs de cartão](#card-uid-storage) está definido como **UIDs de cartão** (padrão) e deixam de encontrar carretéis quando alterado para **Etiquetas nativas do Spoolman**.

| Aplicativo | Autor | Plataforma | Lê | Suporte ao SpoolLink | Carretéis legados | Etiquetas Spoolman | Código-fonte | Apoie o autor |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows, Linux (desktop, leitor NFC USB ACR122U; [versões](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)) | OpenSpool (NTAG); Mifare Classic apenas por UID | Associa etiquetas a carretéis (até 2 etiquetas por carretel) | ✅ (veja as notas) | **Sem suporte** — apenas `card_uids` | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | Hospedagem própria (Windows; [versões](https://github.com/MKloberg/3dmrp/releases/latest)), telefone via Chrome no Android | Qualquer etiqueta por UID (leitura Web NFC para selecionar; sem análise do conteúdo) | Gerenciador de fazenda de impressão — associa etiquetas a carretéis, leitura NFC para selecionar; também controla vias AFC e espelha a tela sensível ao toque da U1 | – (veja as notas) | **Sem suporte** — apenas `card_uids` | [GitHub](https://github.com/MKloberg/3dmrp) (código-fonte, sem licença) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### Notas sobre aplicativos {#app-notes}

- **Carretéis legados** significa que o aplicativo converte uma etiqueta antiga em uma
  associação SpoolLink, para que carretéis etiquetados antes do SpoolLink continuem sendo identificados:
  - **Aplicativos SpoolLink** (Android e iOS) — uma etiqueta lida que contém um
    `spool_id` OpenSpool é associada automaticamente a esse carretel.
  - **SpoolPainter** — uma etiqueta lida que contém um `spool_id` OpenSpool
    identifica seu carretel e oferece associá-la novamente.
  - **SpoolTagger** — migra toda a biblioteca do Spoolman de uma vez na
    inicialização.
  - **FilaSpool** — lê etiquetas OpenSpool, OpenPrintTag e OpenTag3D; uma
    etiqueta lida com `spool_id` pertencente a um de seus
    carretéis associados ao Spoolman tem seu UID registrado nesse carretel, para que etiquetas
    gravadas anteriormente não precisem ser regravadas. Etiquetas sem `spool_id`
    (incluindo OpenTag3D) são lidas para obter dados de filamento, mas não são associadas.
  - **3DMRP** — grava a convenção atual desde a v0.8.1; associações anteriores
    são atualizadas na próxima leitura.
  - **Spool Studio** — a v3 converte etiquetas gravadas por seu próprio formato antigo
    de ID de carretel (anterior ao SpoolLink) após confirmação; a v2 estável permanece
    disponível para firmware anterior ao SpoolLink.
- **Etiquetas Spoolman** significa que o aplicativo lê e grava etiquetas NFC/RFID nativas
  do Spoolman (Spoolman v0.27.0 ou posterior), para que continue funcionando quando [Armazenamento de UIDs de cartão](#card-uid-storage) estiver definido como **Etiquetas nativas do Spoolman**. Salvo indicação em contrário, configure o aplicativo para o mesmo local da impressora: ela lê apenas um.
  - **Aplicativos SpoolLink** (Android e iOS) — a partir da v0.2.0, **Settings → Tag
    Storage** seleciona **Card UIDs** (padrão) ou **Spoolman native tags**;
    somente o local selecionado é lido e gravado.
  - **SpoolPainter** — a partir da v2.5.0, **Settings → Spoolman tag storage** seleciona
    **Card UIDs** (padrão) ou **Spoolman native tags**; somente o local selecionado
    é lido e gravado. A troca copia as associações para o novo local e
    mantém as antigas.
  - **SpoolKid** — a partir da v0.24, com opções separadas para os dois locais; uma
    etiqueta nativa tem prioridade na leitura e Settings pode copiar associações entre eles. A partir da
    v0.37, ativa o local lido pela impressora e copia as associações para ele.
  - **Spool Studio** — a partir da v3.1.0. A partir da v3.1.3, uma configuração por servidor seleciona
    ambos os locais (padrão, com prioridade da etiqueta nativa na leitura), somente
    `card_uids` ou somente etiquetas nativas. Settings também pode copiar associações `card_uids`
    para etiquetas nativas.
  - **FilaSpool** — no Spoolman v0.27.0 ou posterior, grava nos dois locais, portanto
    funciona com qualquer configuração da impressora. Essa é a afirmação de seu autor;
    o aplicativo é de código fechado, portanto não foi possível verificá-la.
- **Código-fonte**: exceto pelo FilaSpool, a versão mais recente de cada aplicativo tem
  código-fonte público.
  - **SpoolKid** — código aberto sob MIT até a v0.9, depois desenvolvido em privado.
    O código voltou a ser público desde a v0.34 (novembro de 2026), agora sob AGPL-3.0.
  - **3DMRP** — o repositório é público, mas não tem arquivo de licença.
- O suporte Android do 3DMRP é seu cliente NFC móvel baseado no Chrome (API
  Web NFC); o servidor da fazenda de impressão funciona apenas no Windows.
- Aplicativos que gravam dados de filamento (material, cor, temperaturas) em etiquetas
  estão listados em [Formato RFID e projeto do leitor](design/rfid.md#apps).

## Leitores externos {#external-readers}

Leitores de hardware da comunidade enviam etiquetas detectadas ao mesmo webhook `filament_detect/set` usado pelos leitores integrados da impressora. Para que uma etiqueta identifique um carretel do Spoolman pelo UID, o leitor deve informar o UID de toda etiqueta detectada — mesmo uma que não consiga ler de outra forma — assim como o [OpenRFID](design/rfid.md#enabling-openrfid) recorre a um relatório somente de UID quando não consegue analisar uma etiqueta. Uma chamada sem `info` mantém o cartão que o compartimento já contém. Para limpar o compartimento, envie `info` e `"clear": 1` vazios; consulte [Semântica de definição](design/filament_detect.md#set-semantics).

| Projeto | Autor | Suporte ao SpoolLink | Código-fonte | Apoie o autor |
|---------|--------|--------------------|--------|---------------------|
| Externo - wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Parcial — informa uma etiqueta apenas quando seu conteúdo é validado como JSON OpenSpool; etiquetas ilegíveis, vazias ou em formato de fabricante nunca são informadas, portanto esses carretéis não podem ser identificados pelo UID | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) (MIT) | — |
| Externo - baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Completo — informa o UID de toda etiqueta detectada por padrão (modo "somente UID"); pode alternar para um modo de leitura completa que também envia metadados OpenSpool, mas nesse caso ignora etiquetas que não são OpenSpool válido | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) (CC BY-NC 4.0) | — |

Detalhes de hardware e configuração dos dois leitores estão em [Formato RFID e projeto do leitor](design/rfid.md#readers).

## Comandos G-code {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

Atribua um carretel do Spoolman a um canal de extrusora. Lê o UID do cartão RFID do canal, associa-o ao carretel (para que uma leitura posterior o identifique automaticamente) e aplica os metadados de filamento ao canal:

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| Parâmetro | Padrão | Descrição |
|-----------|---------|-------------|
| `LANE` | — | Nome da via (por exemplo, `E0`); resolvido pelo [AFC-Lite](afc-lite.md) quando ativado, caso contrário pelo próprio nome |
| `CHANNEL` | — | Índice do canal da extrusora (`0`-`3`), usado em vez de `LANE` |
| `SPOOL_ID` | `0` | ID do carretel no Spoolman; `0` limpa a atribuição e desassocia o cartão do canal no Spoolman, para que a próxima leitura não o atribua novamente |

A macro é fornecida pela própria integração com Spoolman, portanto está disponível sempre que o Spoolman está ativado, com ou sem AFC-Lite. Ela é omitida quando o AFC-Klipper-Add-On está instalado (`AFC_utils.py` no `extras` do Klipper), pois ele tem seu próprio `SET_SPOOL_ID`.

Como G-code, ela espera os comandos ainda em execução, como um carregamento de filamento. O [endpoint de atribuição](#assign-endpoint) não espera.

## Endpoint de atribuição {#assign-endpoint}

`POST /server/spoollink/assign` (JSON-RPC `server.spoollink.assign`) faz o mesmo que `SET_SPOOL_ID` sem G-code, portanto também funciona enquanto uma extrusora está carregando. O Gerenciador de filamentos o utiliza.

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| Parâmetro | Padrão | Descrição |
|-----------|---------|-------------|
| `channel` | — | Índice do canal da extrusora (`0`-`3`) |
| `spool_id` | — | ID do carretel no Spoolman; `0` limpa a atribuição e desassocia o cartão |
| `card_uid` | `""` | UID do cartão RFID em hexadecimal; quando vazio, usa o cartão no canal |

Ele responde com `channel`, `spool_id` e o `card_uid` usado após aplicar o carretel, ou com um erro. Diferente de `SET_SPOOL_ID SPOOL_ID=0`, limpar não redefine a calibração de fluxo da extrusora.

O carretel deve existir: quando o Spoolman não retorna o carretel solicitado, nada é aplicado, mesmo se o cartão estiver associado a outro carretel.

## Registro de perda de carretel {#spool-drop-log}

Para descobrir por que uma ferramenta perde seu carretel, ative **Registrar perdas de carretel do Spoolman** (`log_spool_drops` na seção `[spoolman]` de `extended2.cfg`, desativado por padrão). Sempre que o ID do carretel de uma ferramenta muda para `0`, inclusive após reiniciar o Klipper, uma linha é gravada em `moonraker.log`:

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch` é o canal (`0`-`3`) e `spool_id` é o carretel que ele tinha. Os outros valores são os do momento da perda.

## Diagnóstico {#troubleshooting}

### Atualizações ao vivo do Spoolman não funcionam no Fluidd {#live-updates-from-spoolman-do-not-work-in-fluidd}

O Fluidd informa "Live updates from Spoolman aren't working", e o Spoolman registra `Refused a websocket handshake from an untrusted origin`. O navegador se conecta diretamente ao Spoolman para essas atualizações, e o Spoolman recusa páginas servidas de outro endereço.

Defina `SPOOLMAN_CORS_ORIGIN` no ambiente do Spoolman com o endereço usado para abrir o Fluidd ou Mainsail, incluindo `http://`, e reinicie o Spoolman. Separe vários endereços com vírgulas:

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*` permite todos os endereços, o que permite que qualquer site visitado leia e altere seus dados do Spoolman. Use-o somente em uma rede confiável. Consulte [#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703).

## Conflitos conhecidos {#known-conflicts}

- **Macros Spoolman anteriores ao SpoolLink deixadas para trás.** Se o Spoolman foi
  configurado manualmente antes da mudança para SpoolLink (por exemplo, uma inclusão Klipper da comunidade no estilo `spoolman_multi_tool` com `CHANGE_SPOOL` e macros relacionadas), esse arquivo entra em conflito com a integração e pode impedir o Klipper de iniciar com um erro como:

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  Renomeie ou remova a inclusão antiga (por exemplo, adicione o sufixo `.bak`) antes de ativar o Spoolman aqui. Consulte [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479) para um caso relatado e solução alternativa.

## Limitações {#limitations}

- O Spoolman deve estar acessível pela impressora via HTTP.
- A criação e a atribuição RFID requerem a API v1 atual do Spoolman.
- As verificações de associação de UID usam o mesmo limite de 1000 carretéis candidatos do SpoolLink.
- Um cartão lido que não está associado a um carretel é registrado apenas em
  `moonraker.log`, não no console do Klipper.

Para o formato de comunicação, campos personalizados e fluxo dos componentes, consulte as [notas de projeto](design/spoolman.md). Para o estado da via AFC que apresenta `spool_id`, consulte [AFC-Lite](afc-lite.md).
