---
title: "Perguntar à IA"
---

# Perguntar à IA {#ask-ai}

Ask AI é um painel experimental de diagnóstico para a Snapmaker U1. Apresenta um estado da impressora em modo apenas de leitura e guias curtos retirados da documentação ForgeU1. Esses guias funcionam sem acesso à internet ou modelo do navegador.

## Ativar o painel {#enable-the-panel}

1. Abra **Firmware Config → Settings → Integrations**.
2. Ative **Ask AI (Experimental)** enquanto a impressora está inativa.
3. Recarregue o Fluidd, Mainsail ou Firmware Config e abra **Ask AI**.

A definição está desativada por predefinição. Desative-a e recarregue os separadores abertos da impressora para remover o painel.

## Procurar orientação local {#find-local-guidance}

Pergunte sobre uma impressão em pausa, erro da cabeça de ferramenta, transmissão da câmara, primeira camada ou etiqueta RFID. Escolha **Find local guidance** para verificar a impressora no separador atual. Uma pergunta vazia apresenta o estado e pode sugerir um guia para uma impressão em pausa ou falhada.

O estado inclui o estado da impressão, a cabeça de ferramenta ativa e as temperaturas medidas e pretendidas dos aquecedores. Uma leitura abaixo do valor pretendido pode refletir o aquecimento normal. Compare-a com a evolução em tempo real no painel. Para erros, registe o código completo apresentado no ecrã da impressora.

Os guias reconhecem palavras-chave no idioma do painel e em inglês. No estado `standby`, o Klipper não indica nenhuma impressão ativa. A calibração pode ainda estar a decorrer.

Quando a autenticação web estiver ativa, inicie sessão antes de usar o painel. Se o Moonraker ou o Klipper não conseguirem comunicar o estado, os guias locais continuam disponíveis depois de carregar o painel.

## Perguntar ao modelo do navegador {#ask-the-browser-model}

**Ask on-device AI** fornece a pergunta, o estado filtrado e um guia local relevante à API `LanguageModel` integrada no navegador. Cada clique autoriza um pedido. O navegador tem de disponibilizar a API numa página segura e já ter o modelo disponível. HTTP simples num endereço da rede local da impressora continua a permitir orientações locais.

O assistente não inicia descargas. Se o navegador não tiver um modelo instalado, recusar um pedido ou atingir o limite de 20 segundos do modelo, use as orientações locais. As respostas do modelo podem conter erros. Verifique-as no ecrã da impressora e no guia ForgeU1 referido.

## Utilização de dados e recursos {#data-and-resource-use}

As perguntas estão limitadas a 480 caracteres. O assistente lê uma única consulta fixa de estado do Moonraker por pedido. Descarta campos não reconhecidos, incluindo nomes de ficheiros, registos e mensagens de estado em texto livre. Não inclua palavras-passe nem outros segredos nas perguntas.

A impressora serve recursos estáticos e encaminha o pedido de estado pelo servidor web existente. A pesquisa de orientações e a inferência do modelo decorrem no navegador. O assistente não tem conta de fornecedor, chave de API ou ligação à nuvem. Não guarda histórico de conversa e limpa o painel ao fechar. Não pode enviar comandos à impressora nem alterar definições.

A memória usada pelo modelo do navegador depende do dispositivo e navegador utilizados. A utilização de memória da impressora com outros componentes opcionais ainda não foi medida.
