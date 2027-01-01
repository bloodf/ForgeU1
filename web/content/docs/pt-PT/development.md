---
title: "Compilar a partir do código-fonte"
---

# Compilar a partir do código-fonte {#building-from-source}

## Compreender as overlays {#understanding-overlays}

O ForgeU1 modifica o firmware original da Snapmaker através de overlays. Cada overlay pode executar uma ou mais destas tarefas.

- Adicionar patches para modificar ficheiros existentes do firmware
- Copiar ficheiros adicionais para o sistema de ficheiros raiz do firmware
- Executar scripts de compilação para instalar componentes
- Ativar funcionalidades sem alterar o código-fonte do firmware de base

Cada overlay é autónoma e numerada para controlar a ordem de aplicação. Esta abordagem modular facilita:
- Ativar ou desativar funcionalidades incluindo ou excluindo overlays
- Adicionar modificações personalizadas sem conflitos

Para componentes externos de terceiros, consulte [Integrações de terceiros](design/third_party.md).

Para detalhes sobre a API RFID externa e o mapeamento, consulte [Suporte RFID externo](design/filament_detect.md).

Para funcionalidades que dependem da placa principal, consulte [Versões da impressora](design/printer_versions.md).

## Pré-requisitos {#prerequisites}

- Git com suporte para submódulos
- Docker com o respetivo daemon em execução

O script `./dev.sh` compila e executa um contentor Debian Trixie com as ferramentas de compilação nativas e os compiladores cruzados ARM64 utilizados na compilação do firmware. Não executa um sistema Debian ARM64.

No Windows, utilize WSL2 com integração do Docker Desktop e mantenha a cópia do repositório no sistema de ficheiros Linux do WSL, por exemplo `~/src`. O lançador `./dev.sh` verifica o tipo de sistema de ficheiros da cópia e para antes de iniciar o Docker quando o WSL utiliza um sistema de ficheiros montado do Windows (`drvfs` ou `9p`). Mova o repositório para o sistema de ficheiros Linux do WSL e volte a executar o comando. O Git obtém ficheiros de texto com finais de linha LF, incluindo scripts sem extensão. Antes de criar a imagem squashfs, a compilação para se um script preparado tiver uma shebang CRLF ou se não for possível concluir a análise do sistema de ficheiros.

## Repositório do código-fonte {#source-repository}

Compile a partir do [repositório ForgeU1](https://github.com/bloodf/ForgeU1). O site Next.js para Vercel utiliza `web/` e é publicado em [forgeu1.vercel.app](https://forgeu1.vercel.app). Os pacotes offline de **Ajuda e documentação** da impressora provêm de `docs/` através de `scripts/build_docs_bundle.py`.

### Utilizar o espelho Codeberg {#using-codeberg-mirror}

Para obter as dependências de câmara e ecrã de terceiros `paxx12` a partir do [Codeberg](https://codeberg.org/paxx12-snapmaker-u1), configure o Git para reescrever o prefixo de URL `paxx12`.

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

Esta definição global afeta todos os repositórios que utilizam o prefixo indicado.

## Início rápido {#quick-start}

Compile as ferramentas e descarregue o firmware:

```bash
./dev.sh make tools
./dev.sh make firmware
```

A compilação verifica as transferências face aos valores SHA256 fixados. Só substitui uma transferência em cache depois de a substituição passar na verificação.

Compile o perfil ForgeU1 `extended`.

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

Os fluxos de lançamento definem `FIRMWARE_SOURCE_URL` como o URL do repositório onde são executados, e a imagem guarda-o em `/etc/FIRMWARE_SOURCE_URL`. Outras compilações não têm este ficheiro.

Abra uma shell no ambiente de desenvolvimento:

```bash
./dev.sh bash
```

## Testes {#tests}

Execute os testes de transferência e cache sem descarregar o firmware original:

```bash
./dev.sh make test-downloads
```

Execute a suite de testes completa:

```bash
./dev.sh make test
```

O alvo completo executa os testes de regressão de transferência, cache e proteção da compilação, compila as ferramentas de firmware e verifica que a imagem original fixada sobrevive à extração e reempacotamento byte a byte. Descarrega a imagem original se ainda não estiver em cache. Os testes de proteção da compilação abrangem a rejeição do sistema de ficheiros WSL e a deteção de shebangs CRLF nos ficheiros preparados.

A CI dos pull requests executa esta suite antes de compilar os perfis rolling atuais. Uma execução mais recente para o mesmo pull request cancela a execução anterior; pull requests distintos são executados independentemente.

## Mods {#mods}

O argumento `PROFILE` é interpretado como `<firmware>[-<mod>]*`: um nome de firmware obrigatório, seguido de zero ou mais nomes de mods opcionais, cada um ligado por `-`. O nome do firmware seleciona overlays de `overlays/firmware-<firmware>/` e cada nome de mod acrescenta overlays de `overlays/mods/<mod>/`. Os mods podem ser combinados livremente, por exemplo `extended-devel`, `extended-qemu` ou `extended-devel-qemu`.

Execute `make mods` para listar os firmwares e mods atualmente disponíveis.

Consulte [Mods](mods.md) para as convenções de nomes e regras de contribuição de um mod próprio.

## Overlays {#overlays}

As overlays estão organizadas em categorias consoante o seu âmbito e os mods de compilação. Cada overlay é numerada para indicar a ordem de aplicação na respetiva categoria.

### Categorias de overlays {#overlay-categories}

- **common/** - Modificações principais aplicadas a todas as compilações de firmware
- **firmware-\<name\>/** - Modificações específicas de um firmware, por exemplo `firmware-extended/`
- **mods/\<name\>/** - Overlays opcionais e combináveis ativadas ao adicionar `-<name>` a `PROFILE`, por exemplo `mods/devel/`

## Opções de compilação {#build-options}

- `extended-devel` - Adiciona as overlays do mod `devel` de `overlays/mods/devel/`
  - por exemplo `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` - Adiciona as overlays do mod `qemu` de `overlays/mods/qemu/` (hotplug de eth0 e mapeamento hwdb de virtio-touch para o ambiente de desenvolvimento QEMU)
  - por exemplo `./dev.sh make build PROFILE=extended-qemu`
  - Os perfis QEMU utilizam gzip para SquashFS porque o kernel do emulador fixado não consegue montar imagens Zstandard. Os perfis da impressora continuam a utilizar Zstandard.
  - O QEMU mantém a hora do computador através do relógio virtual para que o navegador aceite novas sessões.
- `extended-afc` - **Experimental; incluído nos lançamentos ForgeU1.** Adiciona as overlays do mod `afc` de `overlays/mods/afc/`, integrando o [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) completo para hardware AFC físico (hubs, buffers, controlo de pistas) através do barramento CAN. Consulte [Mod AFC experimental](#experimental-afc-mod) abaixo.
  - por exemplo `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` - **Experimental; incluído nos lançamentos ForgeU1.** Adiciona o mod `multiace` mantido de `overlays/mods/multiace/` para suporte Anycubic ACE. É um perfil separado de `extended-afc`.
  - por exemplo `./dev.sh make build PROFILE=extended-multiace`

### Funcionalidades do mod de desenvolvimento {#devel-mod-features}

Ao executar firmware compilado com o mod `devel`, estão disponíveis ferramentas adicionais de desenvolvimento:

**Gestor de pacotes Entware**

> O Entware é considerado um componente de confiança muito reduzida,
> e poderá ser removido a qualquer momento no futuro sem aviso.

O mod de desenvolvimento inclui suporte Entware para instalar pacotes adicionais. Após iniciar o firmware de desenvolvimento, inicialize o Entware:

```bash
entware-ctrl init
```

Isto configura o ambiente Entware em `/userdata/extended/entware` e instala os pacotes de arranque.

Outros comandos entware-ctrl:

- `entware-ctrl start` - Ativar o Entware (montar /opt)
- `entware-ctrl stop` - Desativar o Entware (desmontar /opt)
- `entware-ctrl nuke` - Remover completamente a instalação do Entware

Após a inicialização, utilize `opkg` para instalar pacotes do repositório Entware.

### Mod AFC experimental {#experimental-afc-mod}

> **Experimental**: O mod `afc` não é mantido pelo ForgeU1 (consulte
> [Mods](mods.md#rules)) e pode deixar de funcionar ou ser removido a qualquer momento sem
> aviso. É incluído nos lançamentos ForgeU1 como perfil opcional e permanece
> desativado no Firmware Config até ser explicitamente ativado.

Ao contrário da [camada de compatibilidade AFC-Lite](afc-lite.md), que apenas comunica o estado e está incluída na compilação normal `extended`, o mod `afc` adiciona o [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) **real** para quem tem hardware AFC físico (hubs, buffers, controlo de pistas) ligado por barramento CAN. Este mod:

- Clona `AFC-Klipper-Add-On` do upstream durante a compilação para
  `/home/lava/AFC-Klipper-Add-On`.
- Adiciona regras udev que iniciam o chip CAN integrado a 1 Mbps para que os
  MCU AFC externos possam ser alcançados — consulte [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md) para instruções de ligação e gravação do firmware dos MCU.
- Aplica patches ao analisador de metadados G-code do Moonraker e ao tratamento de extrusoras do Klipper
  para compatibilidade com as extrusoras de pistas virtuais do AFC.
- Disponibiliza uma opção **Ativar o plugin AFC-Klipper-Add-On** em
  **Integrações** na configuração do firmware do Fluidd/Mainsail, que executa o instalador do próprio AFC-Klipper-Add-On para o integrar no Klipper. Está desativada por predefinição, mesmo em compilações `extended-afc`. O AFC Lite e o suplemento completo são mutuamente exclusivos: ativar o suplemento completo remove a configuração do AFC Lite, e a ativação do AFC Lite enquanto o suplemento completo está ativo é recusada — desative primeiro o suplemento completo.

### Estrutura de diretórios {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### Estrutura de uma overlay {#overlay-structure}

Cada diretório de overlay pode conter:

- `patches/` - Ficheiros de patch aplicados ao firmware extraído
- `root/` - Ficheiros copiados para o sistema de ficheiros raiz do firmware
- `scripts/` - Scripts de compilação executados durante a compilação do firmware
- `pre-scripts/` - Scripts executados antes do processo de compilação principal

### Ordem de aplicação {#application-order}

As overlays são aplicadas pela seguinte ordem:

1. Todas as overlays de `common/` (por ordem numérica)
1. Overlays específicas do firmware de `firmware-${firmware}/` (por ordem numérica)
1. Overlays específicas de mods de `mods/${mod}/` (por ordem numérica), para cada `-${mod}` em `PROFILE`, pela ordem indicada

### Funções do Firmware Config {#firmware-config-functions}

As overlays acrescentam entradas à página do Firmware Config através de ficheiros YAML em `/usr/local/share/firmware-config/functions/`. Cada carregamento da página avalia o `get_cmd` e o `if` de cada entrada, e o Firmware Config é executado com um limite de memória de 96 MB, por isso prefira formas que não iniciem um processo:

- Um `get_cmd` exatamente igual a `[/usr/local/bin/extended-config.py, get, <file>, <section>, <key>, <default>]` é lido no próprio processo (o mesmo analisador e os mesmos valores predefinidos do script).
- Um `if` que utilize `config` compara um valor do `extended2.cfg` sem executar um comando.

As secções de estado, definições, ações, ações rápidas e ligações só são apresentadas quando o respetivo `if` opcional é satisfeito. Uma condição é uma das seguintes:

```yaml
# Um comando de shell, verdadeiro quando termina com 0
if: test -e /var/run/printer-v1

# Um valor de configuração. `default` aplica-se quando a chave não está definida (vazio se omitido),
# `file` lê outro ficheiro de configuração que não o extended2.cfg e tem de ser um caminho absoluto
if: {config: [components, upgrade], default: none, is: stable}

# `is` corresponde a qualquer valor de uma lista, `not` a nenhum deles
if: {config: [components, upgrade], default: none, not: [none, beta]}

# AND: todas as condições da lista são satisfeitas. `all:` faz o mesmo que uma lista simples
if:
  - test -e /etc/FIRMWARE_UPGRADE_URL
  - {config: [components, upgrade], default: none, is: [stable, beta]}

# OR: pelo menos uma é satisfeita. `any` e `all` podem ser aninhados
if:
  any:
    - all:
        - test -e /var/run/printer-v1
        - {config: [camera, usb], default: none, is: paxx12}
    - {config: [camera, internal], default: paxx12, is: paxx12}
```

`any` e `all` param na primeira condição que decide o resultado, por isso coloque as verificações de configuração antes dos comandos. Uma lista simples só é permitida no nível superior; dentro de `any` ou `all`, utilize `all:`.

Os valores são comparados como texto. Os booleanos do YAML passam a `true` e `false`, por isso coloque `yes`, `no`, `on` e `off` entre aspas quando o ficheiro de configuração contiver essas palavras.

Uma entrada é ocultada, e o motivo registado, quando a condição é inválida ou não pode ser avaliada, por exemplo com uma chave desconhecida, uma lista vazia, um comando que demore mais de 5 segundos ou um ficheiro de configuração que não possa ser interpretado. Uma secção de estado com `if` também fica oculta enquanto nenhum dos seus itens tiver um valor.

A condição é verificada novamente antes de executar uma definição ou ação, por isso uma página aberta não consegue executar uma entrada que já não está disponível. `if` substitui `if_cmd`, `if_config` e o `condition` das ligações. Uma entrada que ainda tenha uma destas chaves é ocultada e registada.

### Integrar patches upstream do Klipper {#integrating-upstream-klipper-patches}

A overlay `11-patch-klipper` em `firmware-extended/` adapta commits upstream do Klipper. Para adicionar novos patches:

1. **Descarregue o commit como patch do GitHub:**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   O GitHub disponibiliza qualquer commit como patch ao acrescentar `.patch` ao URL do commit.

2. **Atribua um nome com prefixo de ordem e hash do commit:**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **Coloque no caminho de destino dentro da overlay:**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   O diretório `patches/` corresponde à raiz do firmware, pelo que `patches/home/lava/klipper/` aplica patches a `/home/lava/klipper/` onde o Klipper está instalado.

4. **Edite o patch para remover blocos irrelevantes:**
   Os commits upstream incluem frequentemente `docs/` e alterações de configuração que não se aplicam. Remova esses blocos, mantendo apenas as alterações de código Python em `klippy/`.

5. **Documente no README da overlay:**
   Atualize `11-patch-klipper/README.md` com ligações para os commits upstream.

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

Edite `vars.mk` para configurar o firmware de base e o kernel.

## Extrair o firmware {#extract-firmware}

Para extrair e examinar o firmware de base:

```bash
./dev.sh make extract
```

Resultado: `tmp/extracted-<version>/` (o `FIRMWARE_VERSION` de `vars.mk`)

## Atualizar o firmware {#upgrade-firmware}

Para compilar e instalar o firmware diretamente numa impressora ligada:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

Exemplo:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

Por predefinição, o script utiliza `snapmaker` como palavra-passe SSH. Para utilizar outra palavra-passe:

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## Processo de lançamento {#release-process}

O projeto utiliza GitHub Actions e versionamento semântico (`vMAJOR.MINOR.PATCH`) para lançamentos:

1. Adicione uma secção para o lançamento em [CHANGELOG.md](../CHANGELOG.md) (ou deixe `scripts/generate_changelog.py` classificar os commits desde a etiqueta SemVer anterior)
2. Envie uma etiqueta de versão como `v1.0.0` em `main` (ou execute `.github/workflows/release.yaml` manualmente)
3. Os perfis ForgeU1 (`extended`, `extended-afc`, `extended-multiace`), as camadas modulares e o manifesto de aplicações são compilados
4. As notas de lançamento categorizadas e as somas de verificação são geradas e publicadas no GitHub Releases

## Ferramentas {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool` - Ferramenta de pacotes de firmware Android
- `img_maker` - Criar imagens Rockchip
- `img_unpack` - Extrair imagens Rockchip
- `mkkrnlimg` - Criar imagens do kernel

### upfile {#upfile}

Utilitário de extração de firmware para ficheiros de atualização Snapmaker.
