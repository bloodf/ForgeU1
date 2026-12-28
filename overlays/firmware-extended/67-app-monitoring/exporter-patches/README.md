# U1 collectors

ForgeU1 builds the MIT-licensed `prometheus-klipper-exporter` from [v0.18.0](https://github.com/scross01/prometheus-klipper-exporter/tree/61658f12f56f0d40ac689853122a042f7b9081dd).
The backports are based on two contributions by `@reefland`.

- [#66](https://github.com/scross01/prometheus-klipper-exporter/pull/66) at `5ce7534142d250575fb57f10628b82a09184614a` adds labeled hotend readings and the active extruder. The fork skips missing values, deduplicates tool names and locks sensor maps while building the query.
- [#67](https://github.com/scross01/prometheus-klipper-exporter/pull/67) at `92a8f55e0dd8f402df809db1d5741d4293be7d04` adds the optional feeder module. The fork accepts channels 0–3 and checks the RGB or RGBA value before taking the first six digits.

The build installs the [license](LICENSE) with the exporter. Recheck both changes before updating the pin.
