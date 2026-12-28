---
title: "Perguntar à IA"
---

# Perguntar à IA {#ask-ai}

Ask AI é um painel experimental de solução de problemas para Snapmaker U1. Ele mostra um resumo somente para leitura da impressora e guias curtos extraídos da documentação do ForgeU1. Esses guias funcionam sem acesso à internet ou modelo no navegador.

## Ativar o painel {#enable-the-panel}

1. Abra **Firmware Config → Configurações → Integrações**.
2. Ative **Ask AI (Experimental)** enquanto a impressora estiver ociosa.
3. Recarregue o Fluidd, Mainsail ou Firmware Config e abra **Ask AI**.

A configuração é desativada por padrão. Desative-a e recarregue as abas abertas da impressora para remover o painel.

## Buscar orientação local {#find-local-guidance}

Pergunte sobre uma impressão pausada, erro de ferramenta, transmissão de câmera, primeira camada ou etiqueta RFID. Escolha **Buscar orientação local** para verificar a impressora na aba atual. Uma pergunta vazia fornece um resumo e pode sugerir um guia para uma impressão pausada ou com falha.

O resumo inclui o estado da impressão, a ferramenta ativa e as temperaturas medidas e alvo dos aquecedores. Uma leitura abaixo da temperatura alvo pode refletir aquecimento normal. Compare-a com a tendência ao vivo no painel. Em caso de erros, registre o código completo exibido na tela da impressora.

Os guias reconhecem palavras-chave no idioma do painel e em inglês. No estado `standby`, o Klipper não indica uma impressão ativa. A calibração ainda pode estar em andamento.

Quando a autenticação web estiver ativada, entre antes de usar o painel. Se o Moonraker ou Klipper não puder informar o estado, os guias locais continuam disponíveis após o carregamento do painel.

## Perguntar ao modelo do navegador {#ask-the-browser-model}

**Perguntar à IA no dispositivo** fornece a pergunta, o resumo sanitizado e um guia local relevante à API integrada `LanguageModel` do navegador. Cada clique autoriza uma solicitação. O navegador deve disponibilizar a API em uma página segura e já ter o modelo disponível. HTTP simples no endereço LAN da impressora ainda permite usar a orientação local.

O assistente não inicia downloads. Se o navegador não tiver um modelo instalado, recusar uma solicitação ou atingir o limite de 20 segundos do modelo, use a orientação local. Respostas do modelo podem conter erros. Confira-as com a tela da impressora e o guia ForgeU1 indicado.

## Uso de dados e recursos {#data-and-resource-use}

As perguntas são limitadas a 480 caracteres. O assistente lê uma única consulta fixa de estado do Moonraker por solicitação. Ele descarta campos não reconhecidos, incluindo nomes de arquivos, registros e mensagens de estado em texto livre. Não inclua senhas ou outros segredos nas perguntas.

A impressora fornece arquivos estáticos e encaminha a solicitação de estado pelo servidor web existente. A busca de orientação e a inferência do modelo ocorrem no navegador. O assistente não tem conta de provedor, chave de API nem conexão com a nuvem. Ele não armazena histórico de conversas e limpa o painel ao fechá-lo. Ele não pode enviar comandos à impressora nem alterar configurações.

A memória usada pelo modelo do navegador depende do dispositivo e navegador utilizados. O uso de memória da impressora com outros componentes opcionais ainda não foi medido.
