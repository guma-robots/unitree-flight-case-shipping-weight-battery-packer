# unitree-flight-case-shipping-weight-battery-packer

<!-- JIFUBAO_TOP_DESK:START -->
> **Direct Hardware & Engineering Desk**: WhatsApp [**`+86 199 0379 9558`**](https://wa.me/8619903799558) | [**Direct Quote & Email Desk**](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-flight-case-shipping-weight-battery-packer) | CN `400-160-6010` / Used `400-110-1606`
> **New Unitree Export & Event Rental (EXW-DDP, custom quote)**: [**goomrobot.com Wholesale Quote**](https://goomrobot.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-flight-case-shipping-weight-battery-packer) | [**Event Rental**](https://goomrobot.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-flight-case-shipping-weight-battery-packer) *(H1-2/H2/H2-X research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export**: [**JiFuBao (`robotandpet.com`) 48-Pt Video Inspection**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-flight-case-shipping-weight-battery-packer) | [**Unitree Stock Guide**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-flight-case-shipping-weight-battery-packer)
> **Custom Dev & Shanghai Showroom**: [**Global Event Touring & Custom Fleet Dev**](https://www.lllrobots.com/motion-studio.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-flight-case-shipping-weight-battery-packer) | [**Book Shanghai Showroom Visit**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-flight-case-shipping-weight-battery-packer)

| Quick Spec | Verified Engineering Scope |
|---|---|
| **Target Hardware** | Unitree G1 / R1 / Go2 / B2 flight cases & battery packs *(B2/B2-W standard IP67 != B2-Ex)* |
| **Core Stack** | Gross weight, volumetric freight & UN38.3 battery separation planner |
| **Local Verification** | `python3 -m unittest discover -s tests` |
<!-- JIFUBAO_TOP_DESK:END -->

**Zero-dependency Python 3.9+ flight-case dimensional weight (`L * W * H / divisor`), cubic meters (`CBM`), `UN3480 / UN3481` lithium battery split-box rules, `<= 30% SoC` CAO air-freight vs ocean freight checking, and pre-pack 48-point checklist for Unitree `G1`, `R1`, `H1-2`, `Go2`, and `B2` shipments.**

[中文说明 (README_zh.md)](README_zh.md) · [Bilingual Packing Rules](https://guma-robots.github.io/unitree-flight-case-shipping-weight-battery-packer/) · [GitHub Pages Guide](docs/PACKER_UN3480_GATES_ZH_EN.md) · [GUMA Robots](https://www.lllrobots.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-flight-case-shipping-weight-battery-packer) · [JiFuBao 48-Pt Pre-Pack Inspection](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-flight-case-shipping-weight-battery-packer)

---


<!-- R49_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_coca_cola_baku_show.webp" alt="Unitree international tour flight-case logistics 2026"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-flight-case-shipping-weight-battery-packer">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://robotandpet.com/api/v1/assets/real-shots/go2-edu-bj-front.webp" alt="Unitree Go2 EDU crate & UN38.3 packing"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-flight-case-shipping-weight-battery-packer">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-flight-case-shipping-weight-battery-packer">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-flight-case-shipping-weight-battery-packer.git &amp;&amp; cd unitree-flight-case-shipping-weight-battery-packer &amp;&amp; PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-flight-case-shipping-weight-battery-packer"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-flight-case-shipping-weight-battery-packer"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-flight-case-shipping-weight-battery-packer"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-flight-case-shipping-weight-battery-packer"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R49_2026_VISUAL_HERO:END -->
## No Fabricated Freight Rates

This CLI never invents or embeds static carrier tariff tables. By default (`freight_rate_mode: "custom_quote_only"`), `user_quote_per_kg_usd` and `estimated_freight_usd` stay `null` until your freight forwarder enters an exact quote under `user_forwarder_quote`.

---

## Checked Flight-Case & DG Packing Gates

| Gate | Rule Summary | Status |
|---|---|---|
| Volumetric & CBM | Calculates `total_actual_kg`, `total_dim_kg`, `total_chargeable_kg`, and `total_cbm` per crate line | `PASS` / report |
| `UN3480 / UN3481` Split-Box | Blocks loose spare batteries mixed inside robot air cases (`PI967`); forces separate Class 9 `UN3480` DG box at `SoC <= 30.0%` | `REJECT` |
| `> 300 Wh` Air vs Sea | Rejects `> 300 Wh` batteries booked on passenger `air_express`; requires `air_cao` or `sea_lcl` / `sea_fcl` | `REJECT` / `WARN` |
| Stage vs Research Guard | Blocks `H1-2` / `H2` units in `stage_choreography` fleet manifests; requires `foam_cradle_locked=True` & 48-pt pre-pack check | `REJECT` |

---

## Quick Start

```bash
git clone https://github.com/guma-robots/unitree-flight-case-shipping-weight-battery-packer.git
cd unitree-flight-case-shipping-weight-battery-packer

# Run bundled G1 show-fleet split-box CAO demo
PYTHONPATH=src python3 -m unitree_flight_packer.cli demo

# Audit passing air-freight crate & rejecting unsplit/over-SoC packlist
PYTHONPATH=src python3 -m unitree_flight_packer.cli audit examples/g1_show_fleet_air_cao_pass.json --json
PYTHONPATH=src python3 -m unitree_flight_packer.cli audit examples/unsplit_over_soc_h2_reject.json

# Run 12 unit tests
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## Export Flight Cases & 48-Point Pre-Pack Support

- **Custom Flight Cases, Show Fleets & DDP Air/Sea (GUMA Robots)**: [Robots Studio Demo](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-flight-case-shipping-weight-battery-packer) · [DAQ Center Demo](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-flight-case-shipping-weight-battery-packer) · [GoOM Robot](https://goomrobot.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-flight-case-shipping-weight-battery-packer)
- **48-Point Pre-Owned Dispatch & Crating Verification (JiFuBao)**: [robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-flight-case-shipping-weight-battery-packer)
- **Contact**: `hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

License: `MIT`
