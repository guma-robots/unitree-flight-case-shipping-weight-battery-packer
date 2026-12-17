# Unitree Flight-Case Packing & UN3480/UN3481 Rules (EN / 中文)

Rules implemented in `unitree_flight_packer.packer.audit_flight_pack`:

1. **No Fabricated Freight Unit Rates**
   - `freight_rate_mode="custom_quote_only"` keeps `user_quote_per_kg_usd=null` and `estimated_freight_usd=null`, issuing `FREIGHT_CUSTOM_QUOTE_ONLY` (`WARN`).
   - `freight_rate_mode="user_forwarder_quote"` multiplies explicit `user_quote_per_kg_usd * total_chargeable_kg`.

2. **Dimensional Weight & CBM Calculation**
   - `dim_kg = (length_cm * width_cm * height_cm) / volumetric_divisor` (`6000` IATA air default; `5000` express).
   - `chargeable_kg = max(gross_weight_kg, dim_kg)`; `cbm = (L * W * H) / 1,000,000`.

3. **UN3480 / UN3481 Lithium Battery Split-Box & >300 Wh CAO**
   - Loose spares inside robot air crates (`spare_battery_count_in_case > 0` for non-`battery_dg_box` on `air_cao`/`air_express`) raise `LOOSE_SPARES_MIXED_IN_ROBOT_CRATE` (`REJECT`).
   - Standalone `UN3480` DG box with `battery_soc_pct > 30.0` raises `UN3480_DG_BOX_OVER_30_SOC` (`REJECT`).
   - `> 300 Wh` battery packs under `air_express` raise `OVER_300WH_REQUIRES_AIR_CAO_OR_SEA` (`REJECT`).

4. **Pre-Pack Lock & Research Platform Boundary**
   - `h1_2` / `h2` / `h2_x` inside `stage` manifests raise `RESEARCH_PLATFORM_IN_STAGE_FLEET` (`REJECT`).
   - `foam_cradle_locked=False` or `preowned_fleet=True` without `prepack_48pt_check_ok=True` raises `REJECT`.
