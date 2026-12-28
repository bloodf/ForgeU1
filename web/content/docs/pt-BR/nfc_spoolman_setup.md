---
title: "Guia de configuração de etiquetas NFC e Spoolman"
---

# Guia de configuração de etiquetas NFC e Spoolman {#nfc-tags--spoolman-setup-guide}

<sub>por [ni4223](https://github.com/ni4223)</sub>

Coloque uma etiqueta NFC em um carretel e a impressora o reconhecerá assim que você o carregar, preenchendo marca, material e cor, enquanto o [Spoolman](https://github.com/Donkie/Spoolman) acompanha quanto filamento resta.

**Quer apenas que a impressora reconheça seus carretéis?** Você não precisa do Spoolman. Siga a seção 1 e, na seção 3, defina a detecção de filamento como OpenRFID e deixe a integração com Spoolman desativada. Depois vá direto para a [seção 5](#5-writing-tags-without-spoolman).

## Conteúdo {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. Ativar o Spoolman e a detecção de filamento](#3-enable-spoolman-and-filament-detection)
- [4. Gravar etiquetas com o aplicativo](#4-writing-tags-with-the-app)
- [5. Gravar etiquetas sem o Spoolman](#5-writing-tags-without-spoolman)
- [6. Gerenciador de filamentos](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

Baixe o firmware na [página de versões do ForgeU1](https://github.com/bloodf/ForgeU1/releases). Abra **Assets** e baixe o arquivo terminado em `_upgrade.bin`, com cerca de 260 MB. Ignore os arquivos de código-fonte.

Para integração do OrcaSlicer com perfis RFID e Spoolman, consulte [Plugins e ferramentas complementares](plugins.md) (`u1control`, `spooler`, `spoolancer`).

***Para este guia você precisará do ForgeU1 (ou upstream v1.6.0 ou posterior).***

![Arquivos da versão no GitHub](screenshots/github-releases.png)

### Instalar o firmware {#installing-the-firmware}

Consulte o [Guia de instalação](install.md).

Na impressora, ative o modo avançado. Ele está desativado por padrão e será necessário para a página de configurações mais tarde. Na tela sensível ao toque, acesse **Configurações** e abra **Manutenção**:

![Configurações, com Manutenção destacada](screenshots/advanced-mode-1-maintenance.png)

Em seguida, ative **Modo avançado** e reinicie a impressora:

![Manutenção, com Modo avançado destacado](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

Pule esta etapa se quiser apenas que a impressora reconheça seus carretéis; consulte a observação no início.

O Spoolman é um banco de dados dos seus filamentos. Ele não faz parte do firmware: você o executa por conta própria. Eu uso um Raspberry Pi, mas outras opções servem: um NAS, um notebook antigo, um mini PC ou seu computador. O único requisito essencial é que esteja ligado durante a impressão, caso contrário a impressora não terá onde consultar.

Configure-o agora, antes de continuar, usando o [guia de instalação do Spoolman](https://github.com/Donkie/Spoolman/wiki/Installation). Ao terminar, você terá uma página web em `http://<server-ip>:7912`. Conclua essa etapa e volte aqui.

A impressora se comunica com ele pela rede, então ele precisa estar acessível a partir da impressora, não apenas do seu notebook. Dê também um IP fixo a essa máquina ou faça uma reserva no roteador, pois, se o endereço mudar, a impressora deixará de encontrar seus carretéis sem avisar.

## 3. Ativar o Spoolman e a detecção de filamento {#3-enable-spoolman-and-filament-detection}

Abra `http://<printer-ip>/firmware-config/` em um navegador. O IP da impressora está nas configurações de rede da tela sensível ao toque, algo como `192.168.1.50`. Se a página não carregar, o modo avançado ainda não está ativado; volte à seção 1.

![Localizando o endereço IP da impressora](screenshots/printer-ip.png)

No Firmware-config, acesse **Configurações** > **Integrações**.

![Configurações do Firmware Config](screenshots/snapmaker-components.png)

**Detecção de filamento.** Defina como **OpenRFID**. Ele lê muito mais formatos de etiqueta que o leitor original, incluindo etiquetas de fábrica da Bambu, Elegoo, Creality e outras. Saiba mais em [Formato RFID e projeto do leitor](design/rfid.md).

**AFC Lite via Fluidd/Mainsail.** Defina como **Ativado**. Isso disponibiliza as quatro vias no Fluidd ou Mainsail, mostrando onde cada carretel está carregado. Consulte [AFC-Lite](afc-lite.md).

**Integração com Spoolman.** Defina como **Ativado** e digite o endereço do Spoolman da seção 2, incluindo `http://` e a porta:

```
http://192.168.1.100:7912
```

A impressora verifica se consegue acessar o Spoolman antes de salvar; se houver erro, o endereço está incorreto ou o Spoolman não está em execução. Após a confirmação, Klipper e Moonraker reiniciam e voltam em alguns segundos. Não é preciso reiniciar a impressora.

## 4. Gravar etiquetas com o aplicativo {#4-writing-tags-with-the-app}

Compre etiquetas **NTAG215** ou **NTAG216**.

***O carretel SnapSpeed que acompanha a U1 já tem uma etiqueta Snapmaker, então você pode verificar o fluxo de leitura e associação antes de suas etiquetas chegarem.***

As etapas abaixo usam meu aplicativo [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app).

Outros aplicativos da comunidade fazem algo semelhante e estão listados na [página de aplicativos da comunidade](spoolman.md#apps).

### Configure o endereço do Spoolman no aplicativo {#point-the-app-at-spoolman}

Abra **Settings**, cole o endereço do Spoolman e toque em **Save**.

### Etiquetar um novo carretel {#tag-a-new-spool}

1. Preencha **marca**, **material** e **cor**.
2. Encoste uma etiqueta em branco no telefone.

O carretel é criado no Spoolman e a etiqueta é gravada na mesma operação.

### Etiquetar um carretel que já está no Spoolman {#tag-a-spool-thats-already-in-spoolman}

1. Abra o seletor de carretéis e digite na caixa de busca. Material, marca e cor
   funcionam na busca.
2. Selecione o carretel e encoste a etiqueta no telefone.

| Configurações | Novo carretel | Busca |
|---|---|---|
| ![Configurações do SpoolPainter, URL do Spoolman](screenshots/spoolpainter-settings.png) | ![Tela principal do SpoolPainter](screenshots/spoolpainter-main.png) | ![Busca no seletor de carretéis](screenshots/spoolpainter-search.png) |

### Coloque uma etiqueta em cada lado {#put-a-tag-on-each-side}

O leitor fica dentro do gabinete da impressora, então uma etiqueta só é lida quando está voltada para ele. Após a primeira gravação, o aplicativo oferece associar outra.

*As etiquetas podem ser reutilizadas, sem desfazer associações primeiro. Se a etiqueta já pertencer a outro carretel, o aplicativo perguntará ao gravá-la e fará a transferência.*

### Etiquetas de fabricantes {#vendor-tags}

Etiquetas da Bambu, Snapmaker, QIDI, Anycubic, Elegoo e Creality são lidas e preenchem o formulário. A associação é feita pelo UID, sem gravar nada no chip.

Bambu e Creality exigem uma configuração inicial por marca em **Settings**.

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="A vendor tag read into the form">

## 5. Gravar etiquetas sem o Spoolman {#5-writing-tags-without-spoolman}

Você não precisa do Spoolman para reconhecer carretéis. Deixe o endereço do Spoolman em branco em **Settings** e os seletores de carretel e filamento desaparecem, restando apenas os campos de filamento.

Preencha-os, toque em **Write to NFC** e encoste uma etiqueta no telefone. A impressora lê os dados do filamento diretamente da etiqueta. Você perde os recursos do Spoolman: inventário e acompanhamento do peso restante.

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="SpoolPainter with no Spoolman configured">

## 6. Gerenciador de filamentos {#6-filament-manager}

Abra `http://<printer-ip>/filament/` para ver o que a impressora considera carregado. Há um cartão por extrusora com a marca, o material e a cor detectados, além de um indicador da origem: a própria etiqueta, o Spoolman ou dados digitados manualmente.

![Gerenciador de filamentos](screenshots/filament-manager.png)

**Ler etiquetas dos carretéis** lê novamente os quatro canais, útil após trocar um carretel para verificar se a etiqueta foi lida. Se o Spoolman estiver conectado, cada cartão também recebe um botão **⊕ Carretel** para selecionar um manualmente.
