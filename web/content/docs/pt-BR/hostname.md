---
title: "Nome de host da impressora"
---

# Nome de host da impressora {#printer-hostname}

A impressora pode enviar ao roteador o nome de host original (`U1`), o nome configurado da impressora ou um nome personalizado ao solicitar um endereço IP (DHCP). A maioria dos roteadores domésticos adiciona esse nome ao DNS local para que você acesse a impressora por um endereço como `http://workshop-u1.home.lan` em vez do endereço IP.

Por padrão, o ForgeU1 usa **Original (U1)** para manter o comportamento do firmware original até você ativar nomes de host automáticos ou personalizados no Firmware Config.

## Modos {#modes}

Configure o modo em [Firmware Config](firmware_config.md), em **Configurações > Rede > Nome de host**, ou em `extended/extended2.cfg` sob `[network]`:

```ini
[network]
hostname_mode: stock   # stock (default), auto, or custom
# hostname: shop-printer
```

- **Original (U1)** (`stock`, padrão) — mantém o nome de host do sistema como `U1` e não executa o monitor de renomeação em segundo plano. Retornar de `auto` ou `custom` restaura `U1` e renova a concessão DHCP.
- **Automático (nome da impressora)** (`auto`) — transforma o nome da impressora definido na tela sensível ao toque ou no Fluidd em um nome de host válido e monitora renomeações. Alguns segundos após uma renomeação, o nome de host é atualizado e a impressora renova sua concessão DHCP.
- **Personalizado…** (`custom`) — usa o nome de host fixo armazenado em `[network] hostname` (1–63 letras, dígitos ou hífens).

## Renomear a impressora {#renaming-the-printer}

Quando **Automático (nome da impressora)** está selecionado, o nome da impressora é convertido em um rótulo de nome de host RFC 1123:

- letras são convertidas em minúsculas
- apóstrofos são removidos
- espaços e outros caracteres tornam-se `-`
- caracteres `-` repetidos são reduzidos a um e caracteres `-` no início e fim são removidos
- o resultado é limitado a 63 caracteres

| Nome da impressora | Nome de host |
|--------------|----------|
| `U1` (padrão) | `u1` |
| `Kim's U1 #2` | `kims-u1-2` |
| `Workshop U1` | `workshop-u1` |
| `打印机` | `u1` (nada utilizável restou) |

## Configurar no Firmware Config {#configuring-in-firmware-config}

1. Abra [Firmware Config](firmware_config.md).
2. Acesse **Configurações > Rede > Nome de host** e escolha **Original (U1)**, **Automático (nome da impressora)** ou **Personalizado…**.
3. Para **Personalizado…**, informe um nome de host de 1–63 letras, dígitos ou hífens.

![Configuração do nome de host no Firmware Config](screenshots/hostname-setting.png)

![Inserindo um nome de host personalizado](screenshots/hostname-custom.png)

Para alterar um nome de host personalizado existente, escolha **Original (U1)** ou **Automático (nome da impressora)** e escolha **Personalizado…** novamente.

A seção **Rede** no topo do Firmware Config mostra o nome de host atual, com o domínio DNS do roteador adicionado se ele fornecer um. Por exemplo: `workshop-u1.home.lan`.

![Nome de host atual na seção de estado da rede](screenshots/hostname-status.png)

Se o nome não for resolvido, verifique as configurações do roteador. Alguns roteadores não registram nomes de host DHCP no DNS ou exigem a ativação de "registro de nome de host DHCP" ou "DNS local".
