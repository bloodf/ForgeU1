# 04-modular-updates

Provides read-only layered updates for extended firmware features and standalone
`extended-pkg` app manifest overrides without reflashing a full `.bin` image.

- `extended-module`: CLI managing `check`, `install`, `boot-activate`,
  `confirm-boot`, `rollback`, `reset`, and `status`.
- `S49modular-layer`: activates `/oem/modules/extended/active` after
  `S49extended-config` and before `S49nginx_conf`, `S50dropbear`, `S60klipper`,
  `S61moonraker`, and `S90lmd`.
- `S99modular-confirm`: confirms boot in the background only after Moonraker
  answers HTTP `200` or `401` on `/server/info`, Firmware Config answers HTTP
  `200` on `/api/enabled` (when enabled and `/oem/printer_data/.fluidd`
  exists), and the Klipper process (`klippy.py`) is running.
- `19_modular_updates.yaml`: Firmware Config toggle (`[components] modular_updates`,
  default `true`) and upgrade quick actions.

Boot-loop protection automatically rolls back `active` to `previous` (or the
read-only Base image) if two consecutive boots fail to reach
`S99modular-confirm` confirmation. `extended-recover.txt` clears active layers
and app overrides; `full-recover.txt` removes `/oem/modules`.

See [`docs/modular_updates.md`](../../../docs/modular_updates.md) for details.
