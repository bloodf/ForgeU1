---
title: "Syncthing"
---

# Syncthing {#syncthing}

O Syncthing compartilha arquivos como G-code entre dispositivos confiáveis. É experimental, está desativado por padrão e requer o firmware ForgeU1 v1.1.0 Base. O ForgeU1 baixa a versão estável Linux arm64 fixada quando você o ativa.

## Configurar o Syncthing {#set-up-syncthing}

1. Ative a autenticação web no [Firmware Config](firmware_config.md) e entre no Fluidd ou Mainsail. Use uma rede confiável.
2. Com a impressora ociosa, abra **Integrações** no Firmware Config e ative **Syncthing**. O download requer conexão com a internet.
3. Abra o link **Syncthing** ou acesse `/syncthing/` no mesmo endereço da impressora. Em **Actions → Settings → GUI**, defina imediatamente um usuário e uma senha para a interface. O Syncthing inicia sem credenciais próprias para a interface. Quando a autenticação web está desativada, clientes confiáveis para o Moonraker podem acessar a interface antes de você definir uma senha.
4. Adicione cada dispositivo pelo ID e escolha uma pasta dedicada para compartilhar. Mantenha configurações da impressora, credenciais e arquivos necessários a uma impressão ativa fora das pastas compartilhadas. Associe apenas dispositivos confiáveis.

A interface escuta em `127.0.0.1:8384`. Fluidd e Mainsail encaminham `/syncthing/` e verificam a autorização do Moonraker. Com a autenticação web ativada, o navegador precisa de um login Moonraker válido além de qualquer login da interface Syncthing configurado. Alterações de serviço no Firmware Config seguem **Proteger impressões ativas**.

## Uso de recursos e recuperação {#resource-use-and-recovery}

O Syncthing é executado como `lava`, com afinidade a uma única CPU, `nice 10` e limite de memória do cgroup de `192 MiB` na impressora. O ForgeU1 gerencia atualizações. Verificações e transferências grandes ainda usam CPU, armazenamento e banda de rede.

O estado fica em `/oem/printer_data/syncthing/`, incluindo chaves de dispositivo, configuração, banco de dados e registros. Desativar o Syncthing remove o programa baixado e mantém o estado e os arquivos compartilhados. Se o Syncthing estiver ativado e o programa estiver ausente na inicialização, o ForgeU1 tenta restaurá-lo em segundo plano. Verifique `/run/syncthing-download.log` para erros de download.

Ambos os acionadores de recuperação USB retornam o Syncthing ao padrão desativado. `extended-recover.txt` também mantém o estado e os arquivos compartilhados do Syncthing. Faça backup dos dados antes de usar `full-recover.txt`.

## Segurança da versão {#release-security}

O ForgeU1 fixa atualmente a versão `2.2.0`. A correção do isolamento do sistema de arquivos do Syncthing, acompanhada em [Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021), não está presente nessa versão. O ForgeU1 usa versões estáveis. Limite a sincronização a pastas dedicadas e dispositivos confiáveis enquanto a correção não estiver disponível em uma versão estável.
