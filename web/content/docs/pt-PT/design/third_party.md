---
title: "Integrações de terceiros"
---

# Integrações de terceiros {#third-party-integrations}

As integrações de terceiros neste firmware são tratadas por um sistema de transferência a pedido com verificação criptográfica.

## Princípios de conceção {#design-principles}

Os componentes externos que não são essenciais às operações principais da impressora e têm dimensão significativa não são incluídos na imagem de firmware. Em vez disso, são:

1. Obtidos a pedido quando ativados pelo utilizador
2. Fixados a versões específicas
3. Verificados através de somas SHA256

Isto reduz o tamanho da imagem de firmware, permite atualizações independentes dos componentes e mantém a separação entre funcionalidades principais e opcionais.

## Padrão de implementação {#implementation-pattern}

Os componentes externos são instalados por `extended-pkg`, um gestor de pacotes único partilhado por todas as integrações. A obtenção do arquivo, a verificação da soma, a extração e a alteração do destino de `latest` ocorrem aí; uma integração declara apenas *o que* obter, num ficheiro de definição que `extended-pkg` carrega de `/usr/local/share/extended-pkg/<name>`.

`extended-pkg` é incluído na overlay `01-system-utils`; cada definição é incluída na overlay responsável pela aplicação.

### Exemplo {#example}

A integração VPN (`extended-pkg tailscale`) demonstra este padrão:

```bash
PKG_LABEL="Tailscale"
PKG_VERSION=1.92.5
PKG_URL="https://pkgs.tailscale.com/stable/tailscale_${PKG_VERSION}_arm64.tgz"
PKG_SHA256=13a59c3181337dfc9fdf9dea433b04c1fbf73f72ec059f64d87466b79a3a313c
PKG_BINARIES="tailscale tailscaled"
```

Características:
- Versão fixada em `1.92.5`
- Transferência do repositório de pacotes upstream
- Soma SHA256 incorporada para verificação
- Não incluído na imagem de firmware
- Instalado em `/oem/apps/tailscale/tailscale-${PKG_VERSION}`, com `/oem/apps/tailscale/latest` a apontar para esse local

### Referência das definições {#definition-reference}

São necessárias três variáveis:

| Variável | Significado |
| --- | --- |
| `PKG_VERSION` | Versão fixada. |
| `PKG_URL` | URL do arquivo — um `.zip` ou um tarball comprimido com gzip. |
| `PKG_SHA256` | Soma de verificação esperada desse arquivo. |

As restantes são opcionais e têm valores predefinidos derivados de `<name>`:

| Variável | Predefinição | Significado |
| --- | --- | --- |
| `PKG_LABEL` | `<name>` | Nome legível utilizado nas mensagens. |
| `PKG_APP_DIR` | `/oem/apps/<name>` | Raiz da instalação. |
| `PKG_PREFIX` | `<name>` | Nome do diretório com versão, sem `-$PKG_VERSION`. Defina-o quando o arquivo não for extraído para `<name>-<version>`. |
| `PKG_STRIP_COMPONENTS` | `1` | Diretórios iniciais removidos durante a extração, `1` ou `0`. Defina `0` quando os ficheiros do arquivo estão no nível superior, em vez de dentro de um único diretório. |
| `PKG_BINARIES` | *(nenhum)* | Caminhos relativos ao diretório de instalação que têm de existir e ser executáveis para o pacote ser considerado instalado. Quando vazio, basta que o diretório exista. |
| `PKG_CLEAN_PATHS` | *(nenhum)* | Caminhos adicionais que `clean` remove, como diretórios de estado fora da raiz de instalação. |
| `PKG_LEGACY_DIR` | *(nenhum)* | Um diretório de instalação anterior a `latest`. Utilizado até ser substituído por uma atualização, sendo então removido. |

Uma definição que precise de mais do que uma transferência pode definir:

```bash
pkg_post_install() {
    local staging=$1
    ...
}
```

É executada após a extração mas antes de a instalação ser movida para o destino, no diretório temporário; devolver um valor diferente de zero faz falhar a instalação. O OctoEverywhere utiliza-a para criar o seu virtualenv.

### Adicionar uma integração {#adding-an-integration}

1. Coloque uma definição em
   `overlays/firmware-extended/<overlay>/root/usr/local/share/extended-pkg/<name>` definindo pelo menos `PKG_VERSION`, `PKG_URL` e `PKG_SHA256`.
2. Defina `PKG_BINARIES` para que `check` distinga uma instalação completa de uma parcial.
3. Chame `extended-pkg <name> download` a partir da ação firmware-config da overlay,
   e `extended-pkg <name> exec <binary>` onde quer que a aplicação seja iniciada.
4. Documente o componente de acordo com os requisitos abaixo.

Não devem ser necessárias alterações ao próprio `extended-pkg`; se forem, devem ficar atrás de uma nova opção `PKG_*` em vez de um caso especial baseado no nome da aplicação.

## Controlo rigoroso de versões {#strict-versioning}

Cada componente externo está fixado a uma versão específica:
- Os números de versão estão incorporados na definição do pacote
- Sem atualizações automáticas
- As atualizações requerem uma atualização de firmware com nova versão e soma de verificação
- A mesma versão de firmware obtém a mesma versão do componente externo

As transferências são verificadas através de somas SHA256. Se a verificação falhar, a instalação é interrompida.

## Interface do gestor de pacotes {#package-manager-interface}

`extended-pkg <name> <command>` fornece:

- `check` - verificar se o componente está instalado
- `needs_upgrade` - indicar se a versão instalada difere da versão fixada
- `download` - descarregar, verificar e instalar o componente
- `upgrade` - voltar a descarregar e reinstalar sobre uma instalação existente
- `clean` - remover o componente instalado
- `exec <binary> [args...]` - executar um binário do componente instalado

## Requisitos de documentação {#documentation-requirements}

Os componentes de terceiros têm de ser documentados no ficheiro da categoria relevante (por exemplo, `docs/vpn.md`, `docs/cloud.md`), com:

1. **Descrição técnica neutra** - explicar o que o componente faz sem linguagem promocional
2. **Instruções de instalação** - como ativar e descarregar o componente
3. **Configuração** - quaisquer passos de preparação ou configuração necessários
4. **Utilização** - como utilizar o componente depois de instalado
5. **Limitações** - restrições ou problemas conhecidos
6. **Referência a este documento** - ligação a este documento de conceção para detalhes técnicos

A documentação deve permanecer factual e neutra, evitando materiais promocionais ou afirmações subjetivas.
