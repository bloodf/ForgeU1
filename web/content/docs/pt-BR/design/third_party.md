---
title: "Integrações de terceiros"
---

# Integrações de terceiros {#third-party-integrations}

Integrações de terceiros neste firmware são tratadas por um sistema de download sob demanda com verificação criptográfica.

## Princípios de projeto {#design-principles}

Componentes externos não essenciais às operações principais da impressora e de tamanho significativo não são incluídos na imagem de firmware. Em vez disso, eles são:

1. Obtidos sob demanda quando ativados pelo usuário
2. Fixados em versões específicas
3. Verificados por somas SHA256

Isso reduz o tamanho da imagem de firmware, permite atualizações independentes de componentes e mantém a separação entre funcionalidades principais e opcionais.

## Padrão de implementação {#implementation-pattern}

Componentes externos são instalados por `extended-pkg`, um único gerenciador de pacotes compartilhado por todas as integrações. A obtenção do arquivo, verificação da soma, extração e alteração do destino de `latest` ocorrem ali; uma integração apenas declara *o que* obter em um arquivo de definição que `extended-pkg` carrega de `/usr/local/share/extended-pkg/<name>`.

`extended-pkg` é distribuído no overlay `01-system-utils`; cada definição é distribuída com o overlay responsável pelo aplicativo.

### Exemplo {#example}

A integração VPN (`extended-pkg tailscale`) demonstra esse padrão:

```bash
PKG_LABEL="Tailscale"
PKG_VERSION=1.92.5
PKG_URL="https://pkgs.tailscale.com/stable/tailscale_${PKG_VERSION}_arm64.tgz"
PKG_SHA256=13a59c3181337dfc9fdf9dea433b04c1fbf73f72ec059f64d87466b79a3a313c
PKG_BINARIES="tailscale tailscaled"
```

Características:
- Versão fixada em `1.92.5`
- Baixa do repositório de pacotes upstream
- Soma SHA256 definida no código para verificação
- Não incluído na imagem de firmware
- Instalado em `/oem/apps/tailscale/tailscale-${PKG_VERSION}`, com `/oem/apps/tailscale/latest` apontando para ele

### Referência de definição {#definition-reference}

Três variáveis são obrigatórias:

| Variável | Significado |
| --- | --- |
| `PKG_VERSION` | Versão fixada. |
| `PKG_URL` | URL do arquivo — um `.zip` ou tarball compactado com gzip. |
| `PKG_SHA256` | Soma esperada desse arquivo. |

As demais são opcionais e usam valores padrão derivados de `<name>`:

| Variável | Padrão | Significado |
| --- | --- | --- |
| `PKG_LABEL` | `<name>` | Nome legível usado em mensagens. |
| `PKG_APP_DIR` | `/oem/apps/<name>` | Raiz de instalação. |
| `PKG_PREFIX` | `<name>` | Nome do diretório versionado, sem `-$PKG_VERSION`. Defina quando o arquivo não for extraído em `<name>-<version>`. |
| `PKG_STRIP_COMPONENTS` | `1` | Diretórios iniciais removidos durante a extração, `1` ou `0`. Defina `0` quando os arquivos estiverem no nível superior do pacote, e não dentro de um único diretório. |
| `PKG_BINARIES` | *(nenhum)* | Caminhos relativos ao diretório de instalação que devem existir e ser executáveis para o pacote ser considerado instalado. Quando vazio, basta que o diretório exista. |
| `PKG_CLEAN_PATHS` | *(nenhum)* | Caminhos adicionais removidos por `clean`, como diretórios de estado fora da raiz de instalação. |
| `PKG_LEGACY_DIR` | *(nenhum)* | Um diretório de instalação anterior a `latest`. Usado até uma atualização substituí-lo e removido quando isso ocorre. |

Uma definição que precise de mais do que um download pode definir:

```bash
pkg_post_install() {
    local staging=$1
    ...
}
```

Ela é executada após a extração, mas antes de mover a instalação para o destino, no diretório temporário; retornar um valor diferente de zero faz a instalação falhar. O OctoEverywhere a usa para criar seu virtualenv.

### Adicionar uma integração {#adding-an-integration}

1. Coloque uma definição em
   `overlays/firmware-extended/<overlay>/root/usr/local/share/extended-pkg/<name>` definindo pelo menos `PKG_VERSION`, `PKG_URL` e `PKG_SHA256`.
2. Defina `PKG_BINARIES` para que `check` possa distinguir uma instalação completa de uma parcial.
3. Chame `extended-pkg <name> download` na ação firmware-config do overlay,
   e `extended-pkg <name> exec <binary>` onde quer que o aplicativo seja iniciado.
4. Documente o componente conforme os requisitos abaixo.

Não deve ser necessário alterar o próprio `extended-pkg`; se for, a alteração deve ficar atrás de uma nova opção `PKG_*`, em vez de um caso especial baseado no nome do aplicativo.

## Versionamento estrito {#strict-versioning}

Cada componente externo é fixado em uma versão específica:
- Números de versão são definidos no código da definição do pacote
- Sem atualizações automáticas
- Atualizações exigem atualização de firmware com nova versão e soma de verificação
- A mesma versão de firmware obtém a mesma versão do componente externo

Downloads são verificados por somas SHA256. Se a verificação falhar, a instalação é interrompida.

## Interface do gerenciador de pacotes {#package-manager-interface}

`extended-pkg <name> <command>` fornece:

- `check` - verificar se o componente está instalado
- `needs_upgrade` - informar se a versão instalada difere da versão fixada
- `download` - baixar, verificar e instalar o componente
- `upgrade` - baixar novamente e reinstalar sobre uma instalação existente
- `clean` - remover o componente instalado
- `exec <binary> [args...]` - executar um binário do componente instalado

## Requisitos de documentação {#documentation-requirements}

Componentes de terceiros devem ser documentados no arquivo da categoria correspondente (por exemplo, `docs/vpn.md`, `docs/cloud.md`) com:

1. **Descrição técnica neutra** - explique o que o componente faz sem linguagem promocional
2. **Instruções de instalação** - como ativar e baixar o componente
3. **Configuração** - etapas necessárias de preparo ou configuração
4. **Uso** - como usar o componente após a instalação
5. **Limitações** - restrições ou problemas conhecidos
6. **Referência a este documento** - link para este documento de projeto para detalhes técnicos

A documentação deve permanecer factual e neutra, evitando material de marketing ou afirmações subjetivas.
