---
title: "Projeto da integração Spoolman"
---

# Projeto da integração Spoolman {#spoolman-integration-design}

# Campos personalizados do Spoolman {#spoolman-custom-fields}

| Entidade | Chave | Finalidade |
|--------|-----|---------|
| `spool` | `card_uids` | UIDs NFC hexadecimais em maiúsculas associados à bobina, separados por vírgulas |
| `filament` | `variant` | Subtipo / variante do filamento (por exemplo, "Silk", "Matte") |

Ambos os campos usam a convenção de string serializada duas vezes do Spoolman: o valor interno é codificado em JSON antes do armazenamento, portanto um único UID `"AABBCCDD"` é armazenado como `"\"AABBCCDD\""`. `spoollink` os decodifica na leitura e codifica novamente na gravação.

## Campo personalizado `card_uids` {#card_uids-custom-field}

UIDs de etiquetas NFC são armazenados em um campo personalizado do Spoolman chamado `card_uids` na entidade de bobina.

### Definição do campo (criada no primeiro teste de conexão) {#field-definition-created-on-first-connection-test}

```json
{
  "key": "card_uids",
  "name": "Card UIDs",
  "entity_type": "spool",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

### Formato de transmissão {#wire-format}

O valor `extra.card_uids` é uma **string codificada em JSON** — o próprio valor da string é envolvido em aspas JSON pelo cliente antes do envio, de modo que chega como uma string JSON contendo outra string JSON:

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

Após a decodificação, a string interna é uma lista de UIDs hexadecimais em maiúsculas separados por vírgulas:

```
AABBCCDD,11223344
```

### Regra de codificação {#encoding-rule}

Antes da gravação, a string de UIDs separados por vírgulas deve ser codificada em JSON:

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### Regra de decodificação {#decoding-rule}

Na leitura, remova as aspas JSON externas se presentes; trate tanto a forma codificada quanto a bruta:

```
raw = "\"AABBCCDD,11223344\""
decoded = AABBCCDD,11223344
uids = ["AABBCCDD", "11223344"]
```

### Corpo PATCH para `card_uids` {#patch-body-for-card_uids}

```json
{
  "extra": {
    "card_uids": "\"AABBCCDD,11223344\""
  }
}
```

---

## Formato de UID {#uid-format}

UIDs de etiquetas NFC são formatados como **hexadecimal em maiúsculas sem separadores**:

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## Lógica de sincronização ("Adicionar à atual, remover das demais") {#sync-logic-add-to-current-remove-from-others}

Quando uma etiqueta NFC é lida ou atribuída a uma bobina:

1. **Busque** a bobina de destino por `GET api/v1/spool/{id}`.
2. **Acrescente** o UID da etiqueta a `extra.card_uids` se ainda não estiver presente.
3. **Grave** a lista de UIDs atualizada por `PATCH api/v1/spool/{id}`.
4. **Procure** outras bobinas ativas que contenham o mesmo UID. Busque bobinas em
   páginas de 1.000 usando `limit` e `offset`, depois filtre por `card_uids`. Uma página incompleta encerra a busca. Um ID de bobina repetido invalida o resultado.
5. **Remova** o UID de `card_uids` de cada outra bobina e grave por `PATCH`.

A reconciliação do cache usa o mesmo retrato paginado e mantém o cache intacto se uma página falhar. O Filament Manager também pagina bobinas ativas e mostra cada ID de bobina uma vez. A ferramenta de migração inclui bobinas arquivadas.

---

## Campo personalizado `variant` (filamento) {#variant-custom-field-filament}

A variante de filamento (por exemplo, "Silk", "Matte") é armazenada em um campo personalizado do Spoolman chamado `variant` na entidade de filamento.

### Definição do campo (criada no primeiro teste de conexão) {#field-definition-created-on-first-connection-test-1}

```json
{
  "key": "variant",
  "name": "Variant",
  "entity_type": "filament",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

O valor segue a mesma convenção de string codificada em JSON que `card_uids`:

```
extra.variant = "\"Silk\""
```

### Corpo de criação de filamento com variante {#create-filament-body-with-variant}

```json
{
  "name": "Galaxy Black Silk",
  "material": "PLA",
  "extra": {
    "variant": "\"Silk\""
  }
}
```

# Etiquetas nativas do Spoolman {#spoolman-native-tags}

O Spoolman v0.27.0 adicionou etiquetas NFC/RFID indexadas pelo UID do hardware ([Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)). Uma etiqueta pertence a exatamente uma bobina ou filamento, e seu UID é normalizado para hexadecimal em maiúsculas sem separadores, a mesma forma usada por `card_uids`.

| Operação | Solicitação |
|-----------|---------|
| Consultar | `GET api/v1/spool?tag={uid}` |
| Vincular | `POST api/v1/spool/{id}/tag` com `{"uid": "{uid}"}`; `409` com `spool_id` se outra bobina a possuir |
| Desvincular | `DELETE api/v1/spool/{id}/tag/{uid}` |

Respostas de bobina trazem as etiquetas vinculadas como `tags: [{"uid": ...}]`.

## Escolher o armazenamento {#choosing-the-store}

SpoolLink e Filament Manager usam exatamente um armazenamento, definido por `tag_store` na seção `[spoolman]` de `extended2.cfg` e incluído na seção `[spoollink]` do Moonraker:

- `card_uids` (padrão) - o campo personalizado `card_uids`, em todas as versões do Spoolman.
- `native` (experimental) - etiquetas nativas. O SpoolLink verifica `GET api/v1/info` na inicialização e antes de cada
  resolução de cartão até informar `0.27.0` ou mais recente; em um servidor antigo, resoluções de cartão falham com erro em vez de usar uma alternativa.

## Troca e migração {#switching-and-migration}

A configuração **Spoolman Tag Storage** no firmware-config troca o armazenamento. Ela para o Moonraker, executa `spoollink_migrate.py --host {url} {store}`, define `tag_store` somente se a migração tiver sucesso e inicia o Moonraker novamente. O script lista todas as bobinas (`limit=1000&offset=...&allow_archived=true`, paginado em todas as páginas) e move cada vínculo para o armazenamento selecionado.

Para `native`, para cada entrada `card_uids`:

- vincula-a como etiqueta nativa e depois a remove de `card_uids`;
- remove-a de `card_uids` sem vincular se outra bobina já tiver a etiqueta
  (`409`), pois a etiqueta é o vínculo mais recente;
- mantém-na em `card_uids` e informa quando o mesmo UID está em várias bobinas ou
  quando o vínculo falha.

Para `card_uids`, para cada etiqueta de bobina: acrescenta-a a `card_uids` (criando o campo se necessário), remove o UID de `card_uids` de qualquer outra bobina e desvincula a etiqueta. Em um Spoolman anterior a `0.27.0` não há etiquetas e nada é movido.

A ação **Retry Spoolman Tag Migration** (Troubleshooting no firmware-config) executa o script novamente para o armazenamento atual, tentando novamente o que ficou no lugar.

# Fluxo do componente `spoollink` {#spoollink-component-flow}

`spoollink` é um componente Moonraker (`moonraker/components/spoollink.py`), carregado quando uma seção `[spoollink]` está presente na configuração do Moonraker. Ele é executado no loop de eventos do Moonraker e usa diretamente os componentes integrados `http_client`, `klippy_apis` e `spoolman`, portanto não mantém sua própria conexão WebSocket.

1. Na construção, `spoollink` chama `server.register_remote_method("spoollink_resolve_spool", ...)`;
   O Moonraker o registra novamente no Klipper a cada `ready` do Klippy, para que o vínculo sobreviva a reinicializações do Klipper.
2. Na inicialização (`component_init`), `spoollink` chama `GET api/v1/field/spool` e
   `GET api/v1/field/filament` para verificar se os campos personalizados `card_uids` e `variant` existem, criando-os por `POST api/v1/field/{entity}/{key}` se estiverem ausentes (`card_uids` somente quando for o [armazenamento de UID do cartão](#choosing-the-store)). Com `tag_store: native`, primeiro verifica `GET api/v1/info` quanto ao suporte a etiquetas nativas.
3. O Klipper (ou AFC) chama `spoollink_resolve_spool` com `channel`, `spool_id` e/ou `card_uid`.
   `POST /server/spoollink/assign` executa a mesma etapa diretamente, sem G-code. Com `spool_id: 0`, ele chama `spoollink/set` com `status: "clear"` e desvincula o cartão.
4. `spoollink` resolve a bobina a partir do Spoolman:
   - Por ID: `GET api/v1/spool/{id}`
   - Por UID do cartão: `GET api/v1/spool?tag={uid}` com etiquetas nativas, caso contrário
     `GET api/v1/spool?limit=1000` filtrado no cliente por `extra.card_uids`
     (UIDs hexadecimais em maiúsculas codificados em JSON e separados por vírgulas).
5. Se `spool_id` e `card_uid` forem fornecidos, qualquer outra bobina que contenha o mesmo
   UID o terá removido primeiro — um UID só pode pertencer a uma bobina por vez. Depois, se o cartão ainda não estiver na bobina, `spoollink` o vincula: `POST api/v1/spool/{id}/tag` com etiquetas nativas, caso contrário `PATCH api/v1/spool/{id}` com `{"extra": {"card_uids": "\"UID1,UID2\""}}` (string codificada em JSON, conforme exigido pela API de campos personalizados do Spoolman).
6. Em caso de sucesso, `spoollink` envia as informações de filamento resolvidas ao Klipper chamando o
   endpoint `spoollink/set` (registrado pelo roteador Klipper `[spoollink]`), que as mescla em `filament_protocol.FILAMENT_INFO_STRUCT` e aplica a `print_task_config`.
7. Quando `force_generic_vendor` do SpoolLink está ativado, metadados de filamento não Snapmaker
   enviados ao Klipper usam `Generic` como fornecedor e limpam a variante. O objeto Spoolman resolvido, ID de bobina, UID de cartão, dados de cache, acompanhamento da bobina ativa e relatórios de uso permanecem inalterados.
8. O Klipper armazena os metadados em `print_task_config` e notifica os assinantes.
   `AFC_lane.get_status()` disponibiliza `spool_id` ao Fluidd/Mainsail.
9. Quando `clear_missing_card` está ativado (padrão), uma atualização `filament_detect`
   com `CARD_EVENT_TIME` mais recente, sem `CARD_UID`, sem `CARD_TYPE` e com `OFFICIAL` falso é uma leitura que não encontrou cartão. Se a bobina do canal foi aplicada por `spoollink` a partir de uma leitura de cartão e `print_task_config` ainda mantém esse ID de bobina, `spoollink` limpa o canal por `spoollink/set` com informações vazias (serializado no bloqueio do canal), como o Klipper original faz quando o filamento é removido. A bobina não é alterada no Spoolman e o cartão permanece vinculado, portanto a próxima leitura do cartão a carrega novamente. Nada é limpo para uma bobina aplicada sem cartão (`SET_SPOOL_ID` em um canal vazio), para uma etiqueta que respondeu mas não pôde ser lida (`CARD_TYPE` definido), após a bobina do canal ter sido alterada em outro lugar, após uma limpeza direta por `/server/spoollink/assign` ou na primeira leitura após reiniciar o Klipper, pois o cartão que definiu a bobina é acompanhado apenas na memória do Moonraker.


# Testes {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh` executa `spoolman_test.py` em um contêiner `ghcr.io/donkie/spoolman` novo por versão (`0.27.0` e `0.26.1` por padrão, ou as versões informadas). O teste carrega o componente `spoollink` real com partes simuladas do Moonraker e executa `spoollink_migrate.py` e os comandos firmware-config em um `extended2.cfg` temporário. Ele cobre os dois armazenamentos de UID de cartão, migração nos dois sentidos e recusa de etiquetas nativas em um Spoolman antigo. Exige Docker e Python 3, e PyYAML para as verificações do firmware-config.

`spoollink_assign_test.py`, no mesmo diretório, testa `/server/spoollink/assign` e a limpeza `spoollink/set` sem Docker, com um Spoolman em memória.
