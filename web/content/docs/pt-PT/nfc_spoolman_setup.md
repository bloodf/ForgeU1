---
title: "Guia de configuração de etiquetas NFC e Spoolman"
---

# Guia de configuração de etiquetas NFC e Spoolman {#nfc-tags--spoolman-setup-guide}

<sub>por [ni4223](https://github.com/ni4223)</sub>

Coloque uma etiqueta NFC numa bobina e a impressora reconhece-a assim que a carrega, preenchendo a marca, o material e a cor, enquanto o [Spoolman](https://github.com/Donkie/Spoolman) acompanha o filamento restante.

**Só quer que a impressora reconheça as suas bobinas?** Não precisa do Spoolman. Siga a secção 1 e, na secção 3, defina Filament Detection como OpenRFID e deixe Spoolman Integration desativado. Depois passe diretamente à [secção 5](#5-writing-tags-without-spoolman).

## Conteúdo {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. Ativar o Spoolman e a deteção de filamento](#3-enable-spoolman-and-filament-detection)
- [4. Escrever etiquetas com a aplicação](#4-writing-tags-with-the-app)
- [5. Escrever etiquetas sem Spoolman](#5-writing-tags-without-spoolman)
- [6. Gestor de filamento](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

Obtenha o firmware na [página de versões do ForgeU1](https://github.com/bloodf/ForgeU1/releases). Abra **Assets** e descarregue o ficheiro terminado em `_upgrade.bin`, com cerca de 260 MB. Ignore os ficheiros de código-fonte.

Para a integração do OrcaSlicer com perfis RFID e Spoolman, consulte [Plugins e ferramentas complementares](plugins.md) (`u1control`, `spooler`, `spoolancer`).

***Para este guia precisa do ForgeU1 (ou upstream v1.6.0 ou posterior).***

![Ficheiros da versão no GitHub](screenshots/github-releases.png)

### Instalar o firmware {#installing-the-firmware}

Consulte o [Guia de instalação](install.md).

Junto da impressora, ative o modo avançado. Está desativado por predefinição e será necessário mais tarde para a página de definições. No ecrã tátil, aceda a **Settings** e abra **Maintenance**:

![Settings, com Maintenance destacado](screenshots/advanced-mode-1-maintenance.png)

Depois abra **Advanced Mode**, ative-o e reinicie a impressora:

![Maintenance, com Advanced Mode destacado](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

Ignore esta secção se apenas quiser que a impressora reconheça as bobinas; consulte a nota no início.

O Spoolman é uma base de dados do seu filamento. Não faz parte do firmware: tem de o executar. Eu executo-o num Raspberry Pi, mas qualquer dispositivo serve: um NAS, um portátil antigo, um mini PC ou o computador de secretária. A única exigência é que esteja ligado durante a impressão; caso contrário, a impressora não terá onde procurar.

Configure-o agora, antes de continuar, seguindo o [guia de instalação do Spoolman](https://github.com/Donkie/Spoolman/wiki/Installation). No fim terá uma página web em `http://<server-ip>:7912`. Conclua essa configuração e volte aqui.

A impressora comunica com o Spoolman pela rede, pelo que tem de ser acessível a partir da impressora, não apenas do portátil. Atribua também um IP fixo a essa máquina, ou uma reserva no router, pois se o endereço mudar a impressora deixa de encontrar as bobinas sem avisar.

## 3. Ativar o Spoolman e a deteção de filamento {#3-enable-spoolman-and-filament-detection}

Abra `http://<printer-ip>/firmware-config/` num navegador. O IP da impressora encontra-se nas definições de rede do ecrã tátil, e será semelhante a `192.168.1.50`. Se a página não carregar, o modo avançado ainda não está ativo; volte à secção 1.

![Encontrar o endereço IP da impressora](screenshots/printer-ip.png)

No Firmware-config, aceda a **Settings** > **Integrations**.

![Definições do Firmware Config](screenshots/snapmaker-components.png)

**Filament Detection.** Defina como **OpenRFID**. Lê muito mais formatos de etiquetas do que o leitor original, incluindo etiquetas de fábrica da Bambu, Elegoo, Creality e outras. Saiba mais em [Formato RFID e conceção do leitor](design/rfid.md).

**AFC Lite via Fluidd/Mainsail.** Defina como **Enabled**. É isto que disponibiliza as quatro vias no Fluidd ou Mainsail, mostrando onde cada bobina está carregada. Consulte [AFC-Lite](afc-lite.md).

**Spoolman Integration.** Defina como **Enabled** e introduza o endereço Spoolman da secção 2, com `http://` e a porta:

```
http://192.168.1.100:7912
```

A impressora verifica se consegue contactar o Spoolman antes de guardar. Se receber um erro, o endereço está incorreto ou o Spoolman não está a funcionar. Quando a operação é concluída, o Klipper e o Moonraker reiniciam e ficam disponíveis em poucos segundos. Não é necessário reiniciar a impressora.

## 4. Escrever etiquetas com a aplicação {#4-writing-tags-with-the-app}

Compre etiquetas **NTAG215** ou **NTAG216**.

***A bobina SnapSpeed fornecida com a U1 já tem uma etiqueta Snapmaker, pelo que pode testar o processo de leitura e associação antes de receber as suas.***

Os passos seguintes usam a minha aplicação [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app).

Outras aplicações da comunidade fazem algo semelhante; estão listadas na [página de aplicações da comunidade](spoolman.md#apps).

### Ligar a aplicação ao Spoolman {#point-the-app-at-spoolman}

Abra **Settings**, cole o endereço do Spoolman e prima **Save**.

### Etiquetar uma bobina nova {#tag-a-new-spool}

1. Preencha a **marca**, o **material** e a **cor**.
2. Encoste uma etiqueta vazia ao telemóvel.

A bobina é criada no Spoolman e a etiqueta é escrita numa única operação.

### Etiquetar uma bobina que já existe no Spoolman {#tag-a-spool-thats-already-in-spoolman}

1. Abra o seletor de bobinas e escreva na caixa de pesquisa. Material, marca e cor
   são aceites.
2. Selecione a bobina e encoste a etiqueta ao telemóvel.

| Definições | Nova bobina | Pesquisa |
|---|---|---|
| ![Definições do SpoolPainter, URL do Spoolman](screenshots/spoolpainter-settings.png) | ![Ecrã principal do SpoolPainter](screenshots/spoolpainter-main.png) | ![Pesquisa no seletor de bobinas](screenshots/spoolpainter-search.png) |

### Colocar uma etiqueta de cada lado {#put-a-tag-on-each-side}

O leitor fica dentro da estrutura da impressora, pelo que uma etiqueta só é lida se estiver virada para ele. Após a primeira escrita, a aplicação permite associar outra.

*As etiquetas podem ser reutilizadas sem remover primeiro qualquer associação. Se a etiqueta já pertencer a outra bobina, a aplicação pergunta durante a escrita e transfere-a.*

### Etiquetas dos fabricantes {#vendor-tags}

As etiquetas Bambu, Snapmaker, QIDI, Anycubic, Elegoo e Creality são lidas e preenchem o formulário. A associação é feita por UID, sem escrever nada no chip.

Bambu e Creality precisam primeiro de uma configuração única por marca em **Settings**.

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="A vendor tag read into the form">

## 5. Escrever etiquetas sem Spoolman {#5-writing-tags-without-spoolman}

Não precisa do Spoolman para reconhecer bobinas. Deixe o endereço do Spoolman vazio em **Settings** e os seletores de bobina e filamento desaparecem, restando apenas os campos do filamento.

Preencha-os, prima **Write to NFC** e encoste uma etiqueta ao telemóvel. A impressora lê os detalhes do filamento diretamente da etiqueta. Perde as funcionalidades do Spoolman: o inventário e o acompanhamento do peso restante.

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="SpoolPainter with no Spoolman configured">

## 6. Gestor de filamentos {#6-filament-manager}

Abra `http://<printer-ip>/filament/` para ver o que a impressora considera carregado. Há um cartão por extrusor com a marca, o material e a cor detetados, e um indicador da origem: a própria etiqueta, o Spoolman ou dados introduzidos manualmente.

![Gestor de filamento](screenshots/filament-manager.png)

**Read spool tags** volta a ler os quatro canais, o que é útil após trocar uma bobina para verificar se a etiqueta foi aceite. Se o Spoolman estiver ligado, cada cartão também tem um botão **⊕ Spool** para selecionar uma manualmente.
