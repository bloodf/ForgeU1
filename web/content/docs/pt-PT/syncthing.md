---
title: "Syncthing"
---

# Syncthing {#syncthing}

O Syncthing partilha ficheiros como G-code entre dispositivos de confiança. É experimental, está desativado por predefinição e requer o firmware ForgeU1 v1.1.0 Base. O ForgeU1 descarrega a versão estável Linux arm64 fixada quando o ativa.

## Configurar o Syncthing {#set-up-syncthing}

1. Ative a autenticação Web em [Firmware Config](firmware_config.md) e inicie sessão no Fluidd ou no Mainsail. Utilize uma rede de confiança.
2. Com a impressora inativa, abra **Integrações** no Firmware Config e ative o **Syncthing**. A transferência requer uma ligação à Internet.
3. Abra a ligação **Syncthing** ou visite `/syncthing/` no mesmo endereço da impressora. Em **Actions → Settings → GUI**, defina imediatamente um nome de utilizador e uma palavra-passe para a interface. O Syncthing inicia sem credenciais próprias para a interface. Quando a autenticação Web está desativada, os clientes considerados de confiança pelo Moonraker podem aceder à interface antes de definir uma palavra-passe.
4. Adicione cada dispositivo pelo respetivo ID e escolha uma pasta dedicada para partilhar. Mantenha a configuração da impressora, as credenciais e os ficheiros necessários a uma impressão ativa fora das pastas partilhadas. Emparelhe apenas dispositivos de confiança.

A interface escuta em `127.0.0.1:8384`. O Fluidd e o Mainsail encaminham `/syncthing/` e verificam a autorização do Moonraker. Com a autenticação Web ativa, um navegador precisa de uma sessão válida no Moonraker, além de qualquer autenticação configurada na interface do Syncthing. As alterações ao serviço no Firmware Config respeitam **Proteger impressões ativas**.

## Utilização de recursos e recuperação {#resource-use-and-recovery}

O Syncthing é executado como `lava`, com afinidade a um único CPU, `nice 10` e um limite de memória cgroup de `192 MiB` na impressora. O ForgeU1 gere as atualizações. Análises e transferências grandes continuam a utilizar CPU, armazenamento e largura de banda da rede.

O estado é guardado em `/oem/printer_data/syncthing/`, incluindo chaves dos dispositivos, configuração, base de dados e registos. Desativar o Syncthing remove o programa descarregado e preserva o estado e os ficheiros partilhados. Se o Syncthing estiver ativado e o programa estiver em falta no arranque, o ForgeU1 tenta repô-lo em segundo plano. Consulte `/run/syncthing-download.log` para erros de transferência.

Ambos os mecanismos de recuperação por USB repõem a predefinição de Syncthing desativado. `extended-recover.txt` também preserva o estado do Syncthing e os ficheiros partilhados. Faça uma cópia de segurança dos dados antes de utilizar `full-recover.txt`.

## Segurança da versão {#release-security}

O ForgeU1 fixa atualmente `2.2.0`. A correção da sandbox do sistema de ficheiros do Syncthing, acompanhada em [Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021), está ausente desta versão. O ForgeU1 utiliza versões estáveis. Limite a sincronização a pastas dedicadas e dispositivos de confiança enquanto a correção não estiver disponível numa versão estável.
