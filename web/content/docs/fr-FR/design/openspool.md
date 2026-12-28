---
title: "Conception du format OpenSpool"
---

# Conception du format OpenSpool {#openspool-format-design}

Extensions propres à U1 du format JSON NDEF [OpenSpool](https://openspool.io/rfid.html) pour les tags de filament, écrites comme enregistrement NDEF de type MIME `application/json` sur les tags NTAG215/216.

## Exemples de données {#payload-examples}

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "color_hex": "#FF0000",
  "min_temp": 190,
  "max_temp": 220,
  "bed_min_temp": 50,
  "bed_max_temp": 60
}
```

Le champ OpenSpool non standard `subtype` permet de spécifier un sous-type de matériau :

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "type": "PETG",
  "subtype": "Rapid",
  "color_hex": "AFAFAF",
  "additional_color_hexes": ["EEFFEE","FF00FF"],
  "color_type": 0,
  "alpha": "FF",
  "brand": "Elegoo",
  "min_temp": "230",
  "max_temp": "260"
}
```

## Référence des champs {#field-reference}

**Champs obligatoires :**
- `protocol` - Doit être « openspool »
- `version` - Version de la spécification (par exemple « 1.0 »)
- `type` - Type de matériau (PLA, PETG, ABS, TPU, etc.)
- `color_hex` - Couleur au format hexadécimal (#RRGGBB)

**Champs standard facultatifs :**
- `brand` - Nom du fabricant
- `min_temp` / `max_temp` - Plage de température de buse en °C

**Champs étendus facultatifs (propres à U1) :**
- `bed_min_temp` / `bed_max_temp` - Plage de température du plateau en °C
- `subtype` - Variante de matériau (Basic, Rapid, HF, Silk, etc.)
- `alpha` - Transparence de la couleur (00-FF en hexadécimal, par défaut : FF)
- `additional_color_hexes` - Couleurs supplémentaires pour les bobines multicolores (jusqu’à 4)
- `color_type` - Répartition des couleurs d’une bobine multicolore, selon les valeurs `filament_colour_type` d’OrcaSlicer : `0` = dégradé, `1` = valeur par défaut (couleur unique ou segments). Vaut `1` par défaut si omis
- `weight` - Poids de la bobine en grammes
- `diameter` - Diamètre du filament en mm (par exemple 1.75)

## Convention de nommage Snapmaker Orca {#snapmaker-orca-naming-convention}

Snapmaker Orca exige que les filaments suivent ce modèle de nommage : `<brand> <type> <subtype>`

Exemples : `Generic PLA Basic`, `Elegoo PETG Rapid`
