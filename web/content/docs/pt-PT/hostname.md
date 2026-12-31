---
title: "Nome de anfitrião da impressora"
---

# Nome de anfitrião da impressora {#printer-hostname}

A impressora pode enviar ao router o nome de anfitrião original (`U1`), o nome da impressora configurado ou um nome personalizado ao pedir um endereço IP (DHCP). A maioria dos routers domésticos adiciona esse nome ao DNS local, permitindo aceder à impressora num endereço como `http://workshop-u1.home.lan` em vez do endereço IP.

Por predefinição, o ForgeU1 usa **Stock (U1)** para que o comportamento corresponda ao firmware original até ativar nomes automáticos ou personalizados no Firmware Config.

## Modos {#modes}

Configure o modo em [Firmware Config](firmware_config.md), em **Settings > Network > Hostname**, ou em `extended/extended2.cfg`, em `[network]`:

```ini
[network]
hostname_mode: stock   # stock (default), auto, or custom
# hostname: shop-printer
```

- **Stock (U1)** (`stock`, predefinição) — mantém o nome de anfitrião do sistema como `U1` e não executa o monitor de mudança de nome em segundo plano. Ao regressar de `auto` ou `custom`, repõe `U1` e renova a concessão DHCP.
- **Automatic (Printer Name)** (`auto`) — converte o nome da impressora definido no ecrã tátil ou no Fluidd num nome de anfitrião válido e monitoriza alterações de nome. Alguns segundos após uma alteração, o nome de anfitrião é atualizado e a impressora renova a concessão DHCP.
- **Custom…** (`custom`) — usa o nome de anfitrião fixo guardado em `[network] hostname` (1–63 letras, algarismos ou hífenes).

## Alterar o nome da impressora {#renaming-the-printer}

Quando **Automatic (Printer Name)** está selecionado, o nome da impressora é convertido numa etiqueta de nome de anfitrião RFC 1123:

- as letras passam a minúsculas
- os apóstrofos são removidos
- os espaços e outros caracteres passam a `-`
- os caracteres `-` repetidos são reduzidos a um e os caracteres `-` iniciais e finais são removidos
- o resultado é limitado a 63 caracteres

| Nome da impressora | Nome de anfitrião |
|--------------|----------|
| `U1` (predefinição) | `u1` |
| `Kim's U1 #2` | `kims-u1-2` |
| `Workshop U1` | `workshop-u1` |
| `打印机` | `u1` (não resta nada utilizável) |

## Configurar no Firmware Config {#configuring-in-firmware-config}

1. Abra [Firmware Config](firmware_config.md).
2. Aceda a **Settings > Network > Hostname** e escolha **Stock (U1)**, **Automatic (Printer Name)** ou **Custom…**.
3. Para **Custom…**, introduza um nome de anfitrião com 1–63 letras, algarismos ou hífenes.

![Definição do nome de anfitrião no Firmware Config](screenshots/hostname-setting.png)

![Introdução de um nome de anfitrião personalizado](screenshots/hostname-custom.png)

Para alterar um nome de anfitrião personalizado existente, escolha **Stock (U1)** ou **Automatic (Printer Name)** e volte a escolher **Custom…**.

A secção **Network** no topo do Firmware Config mostra o nome de anfitrião atual, com o domínio DNS do router adicionado se este o fornecer. Por exemplo: `workshop-u1.home.lan`.

![Nome de anfitrião atual na secção de estado Network](screenshots/hostname-status.png)

Se o nome não for resolvido, verifique as definições do router. Alguns routers não registam nomes de anfitrião DHCP no DNS ou exigem a ativação de «DHCP hostname registration» ou «Local DNS».
