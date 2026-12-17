# unitree-flight-case-shipping-weight-battery-packer

**零依赖 Python 3.9+ 宇树 `G1 / R1 / H1-2 / Go2 / B2` 跨境发货与商演车队航空箱体积重（`L*W*H/6000`）、海运方数（`CBM`）、`UN3480 / UN3481` 锂电合规分箱、`<= 30% SoC` CAO 货机与机复宝 48 项发前打包清单核验 CLI。**

[English README](README.md) · [中英对照装箱规则](https://guma-robots.github.io/unitree-flight-case-shipping-weight-battery-packer/) · [GitHub Pages 文档](docs/PACKER_UN3480_GATES_ZH_EN.md) · [鼓马机器人官网](https://www.lllrobots.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-flight-case-shipping-weight-battery-packer) · [机复宝二手 48 项发前验机](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-flight-case-shipping-weight-battery-packer)

---

## 不虚构运费单价原则

本工具不在代码里写死任何货代空海运单价。默认 `freight_rate_mode: "custom_quote_only"` 保留空值 `null`，仅核算出 `actual_kg / dim_kg / chargeable_kg / cbm` 给货代报价，除非用户主动传入 `user_forwarder_quote`。

---

## 核心装箱与锂电合规门禁

1. **航空箱体积重与海运方数**：逐箱计算毛重、`L*W*H/divisor` 泡重、计费重 `max(actual, dim)` 与海运 `CBM`。
2. **`UN3480 / UN3481` 锂电严禁混装门禁**：空运机器人主箱（`UN3481 PI967`）严禁混装散装备电；散装多余电池必须单入 Class 9 `UN3480 PI965` 危险品外箱且实测 `SoC <= 30.0%`。
3. **`> 300 Wh` 货机（`CAO`）与海运路由**：`> 300 Wh` 电池禁止走普通客机快递（`air_express`），必须走全货机 `air_cao` 或海运 `sea_lcl / sea_fcl`。
4. **机型用途与 48 项发前锁机验证**：明标 `H1-2 / H2` 科研机型不可编入商演车队；检查航空箱内衬关节锁定（`foam_cradle_locked`）与机复宝 48 项发前核验。

---

## 快速使用

```bash
git clone https://github.com/guma-robots/unitree-flight-case-shipping-weight-battery-packer.git
cd unitree-flight-case-shipping-weight-battery-packer

# 运行内置 G1 商演编队空运分箱演示
PYTHONPATH=src python3 -m unitree_flight_packer.cli demo

# 核验空运通过样例与混装/超电量拒收样例
PYTHONPATH=src python3 -m unitree_flight_packer.cli audit examples/g1_show_fleet_air_cao_pass.json --json
PYTHONPATH=src python3 -m unitree_flight_packer.cli audit examples/unsplit_over_soc_h2_reject.json

# 运行 12 项单元测试
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## 定制航空箱与 48 项发前核验

- **鼓马机器人（GUMA Robots）商演车队航空箱与国际空海运支持**：[Robots Studio](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-flight-case-shipping-weight-battery-packer) · [DAQ Center](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-flight-case-shipping-weight-battery-packer) · [GoOM Robot](https://goomrobot.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-flight-case-shipping-weight-battery-packer)
- **机复宝（JiFuBao）48 项发前视频验机与二手整机交付**：[robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-flight-case-shipping-weight-battery-packer)
- **联系渠道**：`hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

开源协议：`MIT`
