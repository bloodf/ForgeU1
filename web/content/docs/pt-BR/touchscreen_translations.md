---
title: "Traduções da tela sensível ao toque"
---

# Traduções da tela sensível ao toque {#touchscreen-translations}

Escolha uma tradução incluída ou envie seus próprios textos e mensagens de erro da tela sensível ao toque. A impressora usa seus idiomas originais por padrão.

| Opção | Idioma |
|---|---|
| `stock` | Idiomas do firmware original (padrão) |
| `pl-PL` | Polski (polonês) |
| `it-IT` | Italiano (italiano) |
| `pt-PT` | Português (português de Portugal) |

## Selecionar um idioma {#selecting-a-language}

1. Abra [U1 Studio](firmware_config.md).
2. Em Componentes Snapmaker, escolha o idioma em **Idioma da tela sensível ao toque**.
   A interface da tela sensível ao toque reinicia.
3. Na tela sensível ao toque, selecione inglês. Ela passa a exibir o idioma selecionado.

Ou configure manualmente via [SSH](ssh_access.md), em `extended/extended2.cfg`, e reinicie:

```ini
[components]
gui_language: pl-PL
```

## Enviar um idioma {#uploading-a-language}

1. Comece com os arquivos originais em inglês em `/home/lava/resource/locales/en-GB.json`
   e `/home/lava/resource/text/exception_en-GB.json`. Selecione **Usar idiomas originais** antes de copiar os arquivos para obter o texto original em inglês.
2. Nomeie seus arquivos `<code>.json` e `exception_<code>.json`, usando a mesma
   etiqueta de idioma em ambos. Exemplos incluem `cs-CZ` e `sr-Latn-RS`. O inglês (`en-GB`) e as traduções incluídas não podem ser sobrescritos. Defina `language_name` no arquivo da tela sensível ao toque com o nome exibido no U1 Studio.
3. Abra **Arquivos de idioma da tela sensível ao toque** nas configurações do U1 Studio. Escolha os dois
   arquivos, selecione **Enviar arquivos de idioma** e depois **Ativar** o idioma salvo. A tela sensível ao toque reinicia. Selecione inglês na tela.

Use JSON UTF-8 com chaves únicas, os tipos de valor originais e a mesma quantidade de marcadores `#` e `%` em cada string. Cada arquivo pode ter até 256 KiB. Forneça pelo menos metade das entradas de texto originais em cada arquivo. Entradas ausentes usam o texto atual em inglês do firmware original. Você pode armazenar até 32 idiomas enviados.

Selecione outro idioma ou **Usar idiomas originais** antes de substituir um idioma enviado que esteja ativo. Excluir um idioma enviado ativo primeiro muda para os idiomas originais. A configuração **Proteger impressões ativas** bloqueia alterações e exclusões de idioma durante uma impressão ou pausa.

Se não conseguir abrir o U1 Studio, use o procedimento USB `extended-recover.txt` ou `full-recover.txt` do [guia de instalação](install.md). A recuperação redefine a seleção de idioma para o padrão original. Os arquivos enviados permanecem no disco e podem ser selecionados novamente mais tarde.

## Limites {#limits}

- O idioma selecionado substitui apenas o inglês. Os outros idiomas originais permanecem
  inalterados, portanto selecione inglês na tela para vê-lo.
- Somente a interface original da Snapmaker é traduzida, não o
  [HelixScreen](helixscreen.md), as interfaces web ou outros aplicativos. Nada muda enquanto o HelixScreen é a interface selecionada.
- As [notificações push](notifications.md) obtêm mensagens de erro do mesmo
  arquivo em inglês, portanto também são enviadas no idioma selecionado.
- A maioria dos idiomas enviados usa as fontes Roboto originais. As etiquetas `ar-SA` e `ro-RO` usam
  fontes incluídas para árabe e romeno. Texto com outros caracteres não suportados pode ser exibido incorretamente.

## Adicionar um idioma {#adding-a-language}

Traduções são bem-vindas como pull requests. O funcionamento do recurso e como adicionar ou atualizar um idioma estão no [README da overlay](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md).

## Créditos {#credits}

O mecanismo e a tradução para polonês são de xtronets ([#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)). As traduções para italiano e português são de u1lab ([#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)). O recurso de envio e as fontes adicionais usam trabalho do upstream [#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032).
