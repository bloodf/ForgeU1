---
title: "Traduções do ecrã tátil"
---

# Traduções do ecrã tátil {#touchscreen-translations}

Escolha uma tradução incluída ou carregue os seus próprios textos e mensagens de erro para o ecrã tátil. A impressora usa os idiomas originais por predefinição.

| Opção | Idioma |
|---|---|
| `stock` | Idiomas do firmware original (predefinição) |
| `pl-PL` | Polski (polaco) |
| `it-IT` | Italiano (italiano) |
| `pt-PT` | Português (Portugal) |

## Selecionar um idioma {#selecting-a-language}

1. Abra [U1 Studio](firmware_config.md).
2. Em Snapmaker Components, escolha o idioma em **Touchscreen Language**.
   A interface do ecrã tátil reinicia.
3. No ecrã tátil, selecione inglês. Passa a apresentar o idioma escolhido.

Ou configure manualmente por [SSH](ssh_access.md), em `extended/extended2.cfg`, e reinicie:

```ini
[components]
gui_language: pl-PL
```

## Carregar um idioma {#uploading-a-language}

1. Comece pelos ficheiros de inglês originais em `/home/lava/resource/locales/en-GB.json`
   e `/home/lava/resource/text/exception_en-GB.json`. Selecione **Use stock languages** antes de copiar os ficheiros para obter o texto original em inglês.
2. Dê aos ficheiros os nomes `<code>.json` e `exception_<code>.json`, usando a mesma
   etiqueta de idioma em ambos. Exemplos: `cs-CZ` e `sr-Latn-RS`. O inglês (`en-GB`) e as traduções incluídas não podem ser substituídos. Defina `language_name` no ficheiro do ecrã tátil para o nome apresentado no U1 Studio.
3. Abra **Touchscreen language files** nas definições do U1 Studio. Escolha ambos os
   ficheiros, selecione **Upload language files** e depois **Enable** no idioma guardado. O ecrã tátil reinicia. Selecione inglês no ecrã tátil.

Use JSON UTF-8 com chaves únicas, os tipos de valores originais e o mesmo número de marcadores `#` e `%` em cada cadeia. Cada ficheiro pode ter até 256 KiB. Forneça pelo menos metade das entradas de texto originais em cada ficheiro. As entradas em falta usam o texto inglês original atual. Pode guardar até 32 idiomas carregados.

Selecione outro idioma ou **Use stock languages** antes de substituir um carregamento ativo. Eliminar um carregamento ativo muda primeiro para os idiomas originais. A definição **Protect Active Prints** bloqueia alterações e eliminações de idiomas durante uma impressão ou pausa.

Se não conseguir abrir o U1 Studio, use o procedimento USB `extended-recover.txt` ou `full-recover.txt` no [guia de instalação](install.md). A recuperação repõe a seleção de idioma original. Os ficheiros carregados permanecem no disco e podem voltar a ser selecionados mais tarde.

## Limites {#limits}

- O idioma selecionado substitui apenas o inglês. Os outros idiomas originais permanecem
  inalterados, pelo que deve selecionar inglês no ecrã tátil para o ver.
- Apenas a interface original Snapmaker é traduzida, não
  o [HelixScreen](helixscreen.md), as interfaces web ou outras aplicações. Nada é alterado enquanto o HelixScreen for a interface selecionada.
- As [notificações push](notifications.md) obtêm as mensagens de erro do mesmo
  ficheiro inglês, pelo que também são enviadas no idioma selecionado.
- A maioria dos carregamentos usa as fontes originais Roboto. As etiquetas `ar-SA` e `ro-RO` usam
  fontes incluídas para árabe e romeno. Texto com outros caracteres não suportados pode ser apresentado incorretamente.

## Adicionar um idioma {#adding-a-language}

As traduções são bem-vindas como pull requests. O funcionamento da funcionalidade e a forma de adicionar ou atualizar um idioma estão no [README da overlay](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md).

## Créditos {#credits}

O mecanismo e a tradução polaca são de xtronets ([#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)). As traduções italiana e portuguesa são de u1lab ([#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)). A funcionalidade de carregamento e as fontes adicionais baseiam-se em [#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032) upstream.
