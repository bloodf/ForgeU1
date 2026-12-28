---
title: "Conceção da integração Spoolman"
---

# Conceção da integração Spoolman {#spoolman-integration-design}

# Campos personalizados do Spoolman {#spoolman-custom-fields}

| Entidade | Chave | Finalidade |
|--------|-----|---------|
| `spool` | `card_uids` | UID NFC hexadecimais em maiúsculas, separados por vírgulas, associados à bobina |
| `filament` | `variant` | Subtipo / variante do filamento (por exemplo, "Silk", "Matte") |

Ambos os campos utilizam a convenção de cadeias duplamente serializadas do Spoolman: o valor interno é codificado em JSON antes de ser guardado, pelo que um único UID `"AABBCCDD"` é guardado como `"\"AABBCCDD\""`. `spoollink` descodifica-os na leitura e volta a codificá-los na escrita.

## Campo personalizado `card_uids` {#card_uids-custom-field}

Os UID das etiquetas NFC são guardados num campo personalizado Spoolman chamado `card_uids` na entidade da bobina.

### Definição do campo (criada no primeiro teste de ligação) {#field-definition-created-on-first-connection-test}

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

O valor `extra.card_uids` é uma **cadeia codificada em JSON** — o próprio valor da cadeia é envolvido em aspas JSON pelo cliente antes do envio, chegando como uma cadeia JSON que contém outra cadeia JSON:

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

Depois de descodificada, a cadeia interna é uma lista de UID hexadecimais em maiúsculas, separados por vírgulas:

```
AABBCCDD,11223344
```

### Regra de codificação {#encoding-rule}

Antes de escrever, a cadeia de UID separados por vírgulas tem de ser codificada em JSON:

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### Regra de descodificação {#decoding-rule}

Na leitura, remova as aspas JSON exteriores, se existirem; trate tanto a forma codificada como a forma em bruto:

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

## Formato do UID {#uid-format}

Os UID das etiquetas NFC são formatados em **hexadecimal maiúsculo sem separadores**:

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## Lógica de sincronização ("Adicionar à atual, remover das restantes") {#sync-logic-add-to-current-remove-from-others}

Quando uma etiqueta NFC é lida ou atribuída a uma bobina:

1. **Obter** a bobina de destino através de `GET api/v1/spool/{id}`.
2. **Acrescentar** o UID da etiqueta a `extra.card_uids` se ainda não estiver presente.
3. **Escrever** a lista atualizada de UID através de `PATCH api/v1/spool/{id}`.
4. **Procurar** outras bobinas ativas que contenham o mesmo UID. Obter bobinas em
   páginas de 1.000 com `limit` e `offset`, filtrando depois por `card_uids`. Uma página incompleta termina a pesquisa. Um ID de bobina repetido invalida o resultado.
5. **Remover** o UID de `card_uids` de cada uma das outras bobinas e guardar através de `PATCH`.

A reconciliação da cache utiliza o mesmo snapshot paginado e mantém a cache intacta se uma página falhar. O Filament Manager também percorre as bobinas ativas por páginas e apresenta cada ID de bobina uma vez. A ferramenta de migração inclui bobinas arquivadas.

---

## Campo personalizado `variant` (filamento) {#variant-custom-field-filament}

A variante do filamento (por exemplo, "Silk", "Matte") é guardada num campo personalizado Spoolman chamado `variant` na entidade do filamento.

### Definição do campo (criada no primeiro teste de ligação) {#field-definition-created-on-first-connection-test-1}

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

O valor segue a mesma convenção de cadeia codificada em JSON que `card_uids`:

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

O Spoolman v0.27.0 adicionou etiquetas NFC/RFID identificadas pelo UID de hardware ([Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)). Uma etiqueta pertence a exatamente uma bobina ou filamento e o seu UID é normalizado para hexadecimal maiúsculo sem separadores, o mesmo formato que `card_uids` utiliza.

| Operação | Pedido |
|-----------|---------|
| Procurar | `GET api/v1/spool?tag={uid}` |
| Associar | `POST api/v1/spool/{id}/tag` com `{"uid": "{uid}"}`; `409` com `spool_id` se outra bobina a detiver |
| Desassociar | `DELETE api/v1/spool/{id}/tag/{uid}` |

As respostas das bobinas incluem as etiquetas associadas como `tags: [{"uid": ...}]`.

## Escolher o armazenamento {#choosing-the-store}

O SpoolLink e o Filament Manager utilizam exatamente um armazenamento, definido por `tag_store` na secção `[spoolman]` de `extended2.cfg` e apresentado na secção Moonraker `[spoollink]`:

- `card_uids` (predefinição) - o campo personalizado `card_uids`, em todas as versões do Spoolman.
- `native` (experimental) - etiquetas nativas. O SpoolLink verifica `GET api/v1/info` no arranque e antes de cada
  resolução de cartão até este indicar `0.27.0` ou posterior; num servidor mais antigo, a resolução de cartões falha com um erro em vez de recorrer a uma alternativa.

## Mudança e migração {#switching-and-migration}

A definição **Armazenamento de etiquetas Spoolman** no firmware-config muda o armazenamento. Para o Moonraker, executa `spoollink_migrate.py --host {url} {store}`, define `tag_store` apenas se a migração tiver êxito e volta a iniciar o Moonraker. O script lista todas as bobinas (`limit=1000&offset=...&allow_archived=true`, paginado em todas as páginas) e move cada associação para o armazenamento selecionado.

Para `native`, para cada entrada `card_uids`:

- associa-a como etiqueta nativa e remove-a de `card_uids`;
- remove-a de `card_uids` sem associar se outra bobina já tiver a etiqueta
  (`409`), pois a etiqueta é a associação mais recente;
- deixa-a em `card_uids` e comunica-a quando o mesmo UID está em várias bobinas ou
  a associação falha.

Para `card_uids`, para cada etiqueta de bobina: acrescenta-a a `card_uids` (criando o campo se estiver em falta), remove o UID de `card_uids` de qualquer outra bobina e depois desassocia a etiqueta. Num Spoolman anterior a `0.27.0` não existem etiquetas e nada é movido.

A ação **Voltar a tentar a migração de etiquetas Spoolman** (resolução de problemas do firmware-config) volta a executar o script para o armazenamento atual, tentando novamente o que ficou por migrar.

# Fluxo do componente `spoollink` {#spoollink-component-flow}

`spoollink` é um componente Moonraker (`moonraker/components/spoollink.py`), carregado quando existe uma secção `[spoollink]` na configuração do Moonraker. É executado no ciclo de eventos do Moonraker e utiliza diretamente os componentes integrados `http_client`, `klippy_apis` e `spoolman`, pelo que não mantém uma ligação WebSocket própria.

1. Na construção, `spoollink` chama `server.register_remote_method("spoollink_resolve_spool", ...)`;
   O Moonraker volta a registá-lo no Klipper em cada `ready` do Klippy, pelo que a associação sobrevive a reinícios do Klipper.
2. No arranque (`component_init`), `spoollink` chama `GET api/v1/field/spool` e
   `GET api/v1/field/filament` para verificar que os campos personalizados `card_uids` e `variant` existem, criando-os através de `POST api/v1/field/{entity}/{key}` se estiverem em falta (`card_uids` apenas quando é o [armazenamento de UID de cartões](#choosing-the-store)). Com `tag_store: native` verifica primeiro `GET api/v1/info` para suporte de etiquetas nativas.
3. O Klipper (ou AFC) chama `spoollink_resolve_spool` com `channel`, `spool_id` e/ou `card_uid`.
   `POST /server/spoollink/assign` executa diretamente o mesmo passo, sem G-code. Com `spool_id: 0` chama antes `spoollink/set` com `status: "clear"` e desassocia o cartão.
4. `spoollink` resolve a bobina a partir do Spoolman:
   - Por ID: `GET api/v1/spool/{id}`
   - Por UID do cartão: `GET api/v1/spool?tag={uid}` com etiquetas nativas, caso contrário
     `GET api/v1/spool?limit=1000` filtrado no cliente por `extra.card_uids`
     (UID hexadecimais em maiúsculas, separados por vírgulas e codificados em JSON).
5. Se forem fornecidos `spool_id` e `card_uid`, qualquer outra bobina que contenha o mesmo
   UID perde-o primeiro — um UID só pode pertencer a uma bobina de cada vez. Depois, se o cartão ainda não estiver na bobina, `spoollink` associa-o: `POST api/v1/spool/{id}/tag` com etiquetas nativas, caso contrário `PATCH api/v1/spool/{id}` com `{"extra": {"card_uids": "\"UID1,UID2\""}}` (cadeia codificada em JSON, conforme exigido pela API de campos personalizados do Spoolman).
6. Em caso de sucesso, `spoollink` envia a informação de filamento resolvida para o Klipper chamando o
   endpoint `spoollink/set` (registado pelo router Klipper `[spoollink]`), que a combina com `filament_protocol.FILAMENT_INFO_STRUCT` e aplica a `print_task_config`.
7. Quando `force_generic_vendor` do SpoolLink está ativado, os metadados de filamento não Snapmaker
   enviados ao Klipper utilizam `Generic` como fornecedor e limpam a variante. O objeto Spoolman resolvido, o ID da bobina, o UID do cartão, os dados em cache, o acompanhamento da bobina ativa e a comunicação de utilização permanecem inalterados.
8. O Klipper guarda os metadados em `print_task_config` e notifica os subscritores.
   `AFC_lane.get_status()` disponibiliza `spool_id` ao Fluidd/Mainsail.
9. Quando `clear_missing_card` está ativado (predefinição), uma atualização `filament_detect`
   com `CARD_EVENT_TIME` mais recente, sem `CARD_UID`, sem `CARD_TYPE` e com `OFFICIAL` falso é uma leitura que não encontrou cartão. Se a bobina do canal tiver sido aplicada por `spoollink` a partir de uma leitura de cartão e `print_task_config` ainda contiver esse ID de bobina, `spoollink` limpa o canal através de `spoollink/set` com informação vazia (serializado no bloqueio do canal), tal como o Klipper original faz quando o filamento é removido. A bobina não é alterada no Spoolman e o cartão permanece associado, pelo que a próxima leitura do cartão volta a carregá-la. Nada é limpo para uma bobina aplicada sem cartão (`SET_SPOOL_ID` num canal vazio), para uma etiqueta que respondeu mas não pôde ser lida (`CARD_TYPE` definido), após a bobina do canal ter sido alterada noutro local, após uma limpeza direta através de `/server/spoollink/assign` ou na primeira leitura após o reinício do Klipper, pois o cartão que definiu a bobina é acompanhado apenas na memória do Moonraker.


# Testes {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh` executa `spoolman_test.py` num contentor `ghcr.io/donkie/spoolman` novo por versão (`0.27.0` e `0.26.1` por predefinição, ou as versões indicadas). O teste carrega o componente real `spoollink` com partes simuladas do Moonraker e executa `spoollink_migrate.py` e os comandos firmware-config num `extended2.cfg` temporário. Abrange ambos os armazenamentos de UID de cartões, a migração em ambas as direções e a recusa de etiquetas nativas num Spoolman mais antigo. Requer Docker e Python 3, e PyYAML para as verificações do firmware-config.

`spoollink_assign_test.py`, no mesmo diretório, testa `/server/spoollink/assign` e a limpeza de `spoollink/set` sem Docker, com um Spoolman em memória.
