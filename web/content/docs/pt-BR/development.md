---
title: "Compilação a partir do código-fonte"
---

# Compilação a partir do código-fonte {#building-from-source}

## Entendendo os overlays {#understanding-overlays}

O ForgeU1 modifica o firmware original da Snapmaker por meio de overlays. Cada overlay pode executar uma ou mais destas tarefas.

- Adicionar patches para modificar arquivos existentes do firmware
- Copiar arquivos adicionais para o sistema de arquivos raiz do firmware
- Executar scripts durante a compilação para instalar componentes
- Ativar recursos sem alterar o código-fonte do firmware base

Cada overlay é independente e numerado para controlar a ordem de aplicação. Essa abordagem modular facilita:
- Ativar ou desativar recursos incluindo ou excluindo overlays
- Adicionar modificações personalizadas sem conflitos

Para componentes externos de terceiros, consulte [Integrações de terceiros](design/third_party.md).

Para detalhes sobre APIs e mapeamento de RFID externo, consulte [Suporte a RFID externo](design/filament_detect.md).

Para recursos que dependem da placa principal, consulte [Versões da impressora](design/printer_versions.md).

## Pré-requisitos {#prerequisites}

- Git com suporte a submódulos
- Docker com o daemon em execução

O script `./dev.sh` compila e executa um contêiner Debian Trixie com as ferramentas de compilação nativas e os compiladores cruzados ARM64 usados na compilação do firmware. Ele não executa um sistema Debian ARM64.

No Windows, use WSL2 com integração ao Docker Desktop e mantenha o checkout no sistema de arquivos Linux do WSL, como `~/src`. O lançador `./dev.sh` verifica o tipo de sistema de arquivos do checkout e para antes de iniciar o Docker quando o WSL usa um sistema de arquivos montado do Windows (`drvfs` ou `9p`). Mova o repositório para o sistema de arquivos Linux do WSL e execute o comando novamente. O Git obtém arquivos de texto com finais de linha LF, incluindo scripts sem extensão. Antes de criar a imagem squashfs, o processo de compilação para se um script preparado tiver shebang com CRLF ou se não conseguir concluir a varredura do sistema de arquivos.

## Repositório de código-fonte {#source-repository}

Compile a partir do [repositório ForgeU1](https://github.com/bloodf/ForgeU1). O site Next.js para Vercel usa `web/` e é publicado em [forgeu1.vercel.app](https://forgeu1.vercel.app). Os pacotes offline de **Ajuda e documentação** da impressora vêm de `docs/` por meio de `scripts/build_docs_bundle.py`.

### Uso do espelho Codeberg {#using-codeberg-mirror}

Para obter dependências de câmera e tela `paxx12` de terceiros do [Codeberg](https://codeberg.org/paxx12-snapmaker-u1), configure o Git para reescrever o prefixo de URL `paxx12`.

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

Essa configuração global afeta todos os repositórios que usam o prefixo especificado.

## Início rápido {#quick-start}

Compile as ferramentas e baixe o firmware:

```bash
./dev.sh make tools
./dev.sh make firmware
```

A compilação verifica os downloads usando valores SHA256 fixados. Ela substitui um download em cache somente após a substituição passar na verificação.

Compile o perfil `extended` do ForgeU1.

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

Os fluxos de trabalho de lançamento definem `FIRMWARE_SOURCE_URL` como a URL do repositório em que são executados, e a imagem a armazena em `/etc/FIRMWARE_SOURCE_URL`. Outras compilações não têm esse arquivo.

Abra um shell no ambiente de desenvolvimento:

```bash
./dev.sh bash
```

## Testes {#tests}

Execute os testes de download e cache sem baixar o firmware original:

```bash
./dev.sh make test-downloads
```

Execute a suíte completa de testes:

```bash
./dev.sh make test
```

O alvo completo executa os testes de regressão de download, cache e proteções de compilação, compila as ferramentas de firmware e verifica se a imagem original fixada permanece idêntica byte a byte após a extração e o reempacotamento. Ele baixa a imagem original se ela ainda não estiver em cache. Os testes de proteção de compilação cobrem a rejeição do sistema de arquivos do WSL e a detecção de shebang com CRLF em arquivos preparados.

A CI de pull requests executa essa suíte antes de compilar os perfis rolling atuais. Uma execução mais recente do mesmo pull request cancela a anterior; pull requests diferentes são executados independentemente.

## Mods {#mods}

O argumento `PROFILE` é interpretado como `<firmware>[-<mod>]*`: um nome obrigatório de firmware, seguido por zero ou mais nomes opcionais de mods, cada um ligado por `-`. O nome do firmware seleciona overlays de `overlays/firmware-<firmware>/`, e cada nome de mod adiciona overlays de `overlays/mods/<mod>/`. Mods podem ser combinados livremente, por exemplo `extended-devel`, `extended-qemu` ou `extended-devel-qemu`.

Execute `make mods` para listar os firmwares e mods disponíveis no momento.

Consulte [Mods](mods.md) para convenções de nomenclatura e regras para contribuir com seu próprio mod.

## Overlays {#overlays}

Os overlays são organizados em categorias conforme seu escopo e os mods de compilação. Cada overlay é numerado para indicar sua ordem de aplicação na categoria.

### Categorias de overlays {#overlay-categories}

- **common/** - Modificações principais aplicadas a todas as compilações de firmware
- **firmware-\<name\>/** - Modificações específicas de um firmware, por exemplo `firmware-extended/`
- **mods/\<name\>/** - Overlays opcionais e combináveis ativados pela adição de `-<name>` a `PROFILE`, por exemplo `mods/devel/`

## Opções de compilação {#build-options}

- `extended-devel` - Adiciona os overlays do mod `devel` de `overlays/mods/devel/`
  - por exemplo `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` - Adiciona os overlays do mod `qemu` de `overlays/mods/qemu/` (conexão dinâmica de eth0 e mapeamento hwdb de virtio-touch para o ambiente de desenvolvimento QEMU)
  - por exemplo `./dev.sh make build PROFILE=extended-qemu`
  - Perfis QEMU usam gzip para SquashFS porque o kernel fixado do emulador não consegue montar imagens Zstandard. Perfis de impressora continuam usando Zstandard.
  - O QEMU mantém a hora do computador pelo relógio virtual para que o navegador aceite novas sessões de login.
- `extended-afc` - **Experimental; incluído nos lançamentos do ForgeU1.** Adiciona os overlays do mod `afc` de `overlays/mods/afc/`, integrando o [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) completo para hardware AFC físico (hubs, buffers e controle de vias) por barramento CAN. Consulte [Mod AFC experimental](#experimental-afc-mod) abaixo.
  - por exemplo `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` - **Experimental; incluído nos lançamentos do ForgeU1.** Adiciona o mod mantido `multiace` de `overlays/mods/multiace/` para suporte ao Anycubic ACE. Este é um perfil separado de `extended-afc`.
  - por exemplo `./dev.sh make build PROFILE=extended-multiace`

### Recursos do mod devel {#devel-mod-features}

Ao executar firmware compilado com o mod `devel`, ferramentas adicionais de desenvolvimento ficam disponíveis:

**Gerenciador de pacotes Entware**

> O Entware é considerado um componente de baixa confiança,
> e pode ser removido a qualquer momento sem aviso prévio.

O mod devel inclui suporte ao Entware para instalar pacotes adicionais. Após iniciar o firmware devel, inicialize o Entware:

```bash
entware-ctrl init
```

Isso configura o ambiente Entware em `/userdata/extended/entware` e instala os pacotes de inicialização.

Outros comandos do entware-ctrl:

- `entware-ctrl start` - Ativar o Entware (montar /opt)
- `entware-ctrl stop` - Desativar o Entware (desmontar /opt)
- `entware-ctrl nuke` - Remover completamente a instalação do Entware

Após a inicialização, use `opkg` para instalar pacotes do repositório Entware.

### Mod AFC experimental {#experimental-afc-mod}

> **Experimental**: O mod `afc` não é mantido pelo ForgeU1 (consulte
> [Mods](mods.md#rules)) e pode deixar de funcionar ou ser removido a qualquer momento sem
> aviso. Ele é distribuído nos lançamentos do ForgeU1 como perfil opcional e permanece
> desativado no Firmware Config até ser explicitamente ativado.

Ao contrário do [AFC-Lite Stub](afc-lite.md), uma camada de compatibilidade que apenas informa o estado e está incluída na compilação `extended` normal, o mod `afc` adiciona o [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) **real** para quem tem hardware AFC físico (hubs, buffers e controle de vias) conectado por barramento CAN. Ele:

- Clona `AFC-Klipper-Add-On` do projeto de origem durante a compilação em
  `/home/lava/AFC-Klipper-Add-On`.
- Adiciona regras udev que inicializam o chip CAN integrado a 1 Mbps para que as
  MCUs AFC externas possam ser acessadas — consulte [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md) para instruções de cabeamento e gravação de firmware na MCU.
- Aplica patches ao parser de metadados de G-code do Moonraker e ao tratamento de extrusoras do Klipper
  para compatibilidade com as extrusoras de vias virtuais do AFC.
- Disponibiliza a opção **Enable AFC-Klipper-Add-On Plugin** em
  **Integrations** na configuração de firmware do Fluidd/Mainsail, que executa o instalador do próprio AFC-Klipper-Add-On para integrá-lo ao Klipper. Ela fica desativada por padrão, mesmo em compilações `extended-afc`. O AFC Lite e o complemento completo são mutuamente exclusivos: ativar o complemento completo remove a configuração do AFC Lite, e ativar o AFC Lite enquanto o complemento completo está ativo é recusado — desative primeiro o complemento completo.

### Estrutura de diretórios {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### Estrutura de overlays {#overlay-structure}

Cada diretório de overlay pode conter:

- `patches/` - Arquivos de patch aplicados ao firmware extraído
- `root/` - Arquivos copiados para o sistema de arquivos raiz do firmware
- `scripts/` - Scripts executados durante a compilação do firmware
- `pre-scripts/` - Scripts executados antes do processo principal de compilação

### Ordem de aplicação {#application-order}

Os overlays são aplicados na seguinte ordem:

1. Todos os overlays de `common/` (em ordem numérica)
1. Overlays específicos do firmware de `firmware-${firmware}/` (em ordem numérica)
1. Overlays específicos de mods de `mods/${mod}/` (em ordem numérica), para cada `-${mod}` em `PROFILE`, na ordem informada

### Funções do Firmware Config {#firmware-config-functions}

Os overlays adicionam entradas à página do Firmware Config com arquivos YAML em `/usr/local/share/firmware-config/functions/`. Cada carregamento da página avalia o `get_cmd` e o `if` de cada entrada, e o Firmware Config roda com um limite de memória de 96 MB, então prefira formas que não iniciam um processo:

- Um `get_cmd` exatamente igual a `[/usr/local/bin/extended-config.py, get, <file>, <section>, <key>, <default>]` é lido no próprio processo (mesmo parser e mesmos padrões do script).
- Um `if` que usa `config` compara um valor do `extended2.cfg` sem executar um comando.

Seções de status, configurações, ações, ações rápidas e links só aparecem quando o `if` opcional é atendido. Uma condição é uma das seguintes:

```yaml
# Um comando de shell, verdadeiro quando termina com 0
if: test -e /var/run/printer-v1

# Um valor de configuração. `default` vale quando a chave não está definida (vazio se omitido),
# `file` lê outro arquivo de configuração que não o extended2.cfg e deve ser um caminho absoluto
if: {config: [components, upgrade], default: none, is: stable}

# `is` corresponde a qualquer valor de uma lista, `not` a nenhum deles
if: {config: [components, upgrade], default: none, not: [none, beta]}

# AND: todas as condições da lista são atendidas. `all:` faz o mesmo que uma lista simples
if:
  - test -e /etc/FIRMWARE_UPGRADE_URL
  - {config: [components, upgrade], default: none, is: [stable, beta]}

# OR: pelo menos uma é atendida. `any` e `all` podem ser aninhados
if:
  any:
    - all:
        - test -e /var/run/printer-v1
        - {config: [camera, usb], default: none, is: paxx12}
    - {config: [camera, internal], default: paxx12, is: paxx12}
```

`any` e `all` param na primeira condição que decide o resultado, então coloque as verificações de configuração antes dos comandos. Uma lista simples só é permitida no nível superior; dentro de `any` ou `all`, use `all:`.

Os valores são comparados como texto. Booleanos do YAML viram `true` e `false`, então coloque `yes`, `no`, `on` e `off` entre aspas quando o arquivo de configuração contiver essas palavras.

Uma entrada é ocultada, e o motivo registrado no log, quando a condição é inválida ou não pode ser avaliada, por exemplo com uma chave desconhecida, uma lista vazia, um comando que leva mais de 5 segundos ou um arquivo de configuração que não pode ser interpretado. Uma seção de status com `if` também fica oculta enquanto nenhum dos seus itens tiver um valor.

A condição é verificada novamente antes de executar uma configuração ou ação, então uma página aberta não consegue executar uma entrada que não está mais disponível. `if` substitui `if_cmd`, `if_config` e o `condition` dos links. Uma entrada que ainda tenha uma dessas chaves é ocultada e registrada no log.

### Integração de patches do Klipper upstream {#integrating-upstream-klipper-patches}

O overlay `11-patch-klipper` em `firmware-extended/` adapta commits upstream do Klipper. Para adicionar novos patches:

1. **Baixe o commit como patch do GitHub:**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   O GitHub disponibiliza qualquer commit como patch ao adicionar `.patch` à URL do commit.

2. **Nomeie com prefixo de ordem e hash do commit:**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **Coloque no caminho de destino dentro do overlay:**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   O diretório `patches/` corresponde à raiz do firmware, portanto `patches/home/lava/klipper/` aplica patches a `/home/lava/klipper/`, onde o Klipper está instalado.

4. **Edite o patch para remover trechos irrelevantes:**
   Commits upstream costumam incluir alterações em `docs/` e configurações que não se aplicam. Remova esses trechos, mantendo apenas as alterações de código Python em `klippy/`.

5. **Documente no README do overlay:**
   Atualize `11-patch-klipper/README.md` com links para os commits upstream.

## Estrutura do projeto {#project-structure}

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## Configuração {#configuration}

Edite `vars.mk` para configurar o firmware base e o kernel.

## Extrair firmware {#extract-firmware}

Para extrair e examinar o firmware base:

```bash
./dev.sh make extract
```

Saída: `tmp/extracted-<version>/` (o `FIRMWARE_VERSION` de `vars.mk`)

## Atualizar firmware {#upgrade-firmware}

Para compilar e instalar o firmware diretamente em uma impressora conectada:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

Exemplo:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

Por padrão, o script usa `snapmaker` como senha SSH. Para usar outra senha:

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## Processo de lançamento {#release-process}

O projeto usa GitHub Actions e versionamento semântico (`vMAJOR.MINOR.PATCH`) para lançamentos:

1. Adicione uma seção para o lançamento em [CHANGELOG.md](../CHANGELOG.md) (ou deixe `scripts/generate_changelog.py` classificar os commits desde a tag SemVer anterior)
2. Envie uma tag de versão como `v1.0.0` em `main` (ou execute `.github/workflows/release.yaml` manualmente)
3. Os perfis ForgeU1 (`extended`, `extended-afc`, `extended-multiace`), as camadas modulares e o manifesto de aplicativos são compilados
4. Notas de lançamento categorizadas e somas de verificação são geradas e publicadas no GitHub Releases

## Ferramentas {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool` - Ferramenta de pacote de firmware Android
- `img_maker` - Criar imagens Rockchip
- `img_unpack` - Extrair imagens Rockchip
- `mkkrnlimg` - Criar imagens de kernel

### upfile {#upfile}

Utilitário de extração de firmware para arquivos de atualização da Snapmaker.
