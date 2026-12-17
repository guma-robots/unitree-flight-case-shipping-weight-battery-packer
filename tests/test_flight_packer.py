import copy
import json
from pathlib import Path
import tempfile
import unittest

from unitree_flight_packer import DEFAULT_DEMO_PACKLIST, audit_flight_pack
from unitree_flight_packer.cli import main as cli_main


class TestFlightPacker(unittest.TestCase):
    def test_01_demo_air_cao_split_warns_only_for_cao_and_custom_rate(self) -> None:
        report = audit_flight_pack(copy.deepcopy(DEFAULT_DEMO_PACKLIST))
        self.assertEqual(report.status, "WARN")
        self.assertEqual(report.total_crates, 4)
        self.assertGreaterEqual(report.total_chargeable_kg, report.total_actual_kg)
        self.assertIsNone(report.estimated_freight_usd)
        cfg_div5k = copy.deepcopy(DEFAULT_DEMO_PACKLIST)
        cfg_div5k["volumetric_divisor"] = 5000.0
        r5k = audit_flight_pack(cfg_div5k)
        self.assertGreater(r5k.total_chargeable_kg, r5k.total_actual_kg)
        codes = {f.code for f in report.findings}
        self.assertIn("AIR_CAO_SPECIAL_PROVISION_REMINDER", codes)
        self.assertIn("FREIGHT_CUSTOM_QUOTE_ONLY", codes)

    def test_02_sub300wh_with_user_forwarder_quote_passes_clean(self) -> None:
        cfg = {
            "consignment_id": "go2_eu_pass",
            "shipping_mode": "air_cao",
            "freight_rate_mode": "user_forwarder_quote",
            "user_quote_per_kg_usd": 8.0,
            "fleet_purpose": "lab_research",
            "un383_report_ready": True,
            "msds_ready": True,
            "preowned_fleet": True,
            "prepack_48pt_check_ok": True,
            "crates": [
                {
                    "crate_id": "case_go2_01",
                    "platform": "go2",
                    "qty": 2,
                    "length_cm": 78.0,
                    "width_cm": 48.0,
                    "height_cm": 44.0,
                    "gross_weight_kg": 26.0,
                    "foam_cradle_locked": True,
                    "installed_battery_count": 2,
                    "spare_battery_count_in_case": 0,
                    "battery_wh": 295.0,
                    "battery_soc_pct": 27.0,
                }
            ],
        }
        report = audit_flight_pack(cfg)
        self.assertEqual(report.status, "PASS")
        self.assertEqual(report.findings, [])
        self.assertIsNotNone(report.estimated_freight_usd)

    def test_03_loose_spares_mixed_into_robot_air_crate_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_PACKLIST)
        cfg["crates"][0]["spare_battery_count_in_case"] = 2
        report = audit_flight_pack(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("LOOSE_SPARES_MIXED_IN_ROBOT_CRATE", {f.code for f in report.findings})

    def test_04_un3480_dg_box_over_30pct_soc_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_PACKLIST)
        cfg["crates"][1]["battery_soc_pct"] = 46.0
        report = audit_flight_pack(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("UN3480_DG_BOX_OVER_30_SOC", {f.code for f in report.findings})

    def test_05_high_wh_on_passenger_air_express_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_PACKLIST)
        cfg["shipping_mode"] = "air_express"
        report = audit_flight_pack(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("OVER_300WH_REQUIRES_AIR_CAO_OR_SEA", {f.code for f in report.findings})

    def test_06_h1_2_in_stage_choreography_fleet_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_PACKLIST)
        cfg["crates"][0]["platform"] = "h1_2"
        report = audit_flight_pack(cfg)
        self.assertEqual(report.status, "REJECT")
        self.assertIn("RESEARCH_PLATFORM_IN_STAGE_FLEET", {f.code for f in report.findings})

    def test_07_unlocked_foam_cradle_and_missing_48pt_check_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_PACKLIST)
        cfg["crates"][0]["foam_cradle_locked"] = False
        cfg["prepack_48pt_check_ok"] = False
        report = audit_flight_pack(cfg)
        self.assertEqual(report.status, "REJECT")
        codes = {f.code for f in report.findings}
        self.assertIn("FOAM_CRADLE_UNLOCKED", codes)
        self.assertIn("MISSING_48PT_PREPACK_CHECK", codes)

    def test_08_missing_un383_rejected_and_missing_msds_warns(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_PACKLIST)
        cfg["un383_report_ready"] = False
        cfg["msds_ready"] = False
        report = audit_flight_pack(cfg)
        self.assertEqual(report.status, "REJECT")
        codes = {f.code for f in report.findings}
        self.assertIn("MISSING_UN383_REPORT", codes)
        self.assertIn("MISSING_MSDS_SHEET", codes)

    def test_09_sea_lcl_allows_high_wh_without_air_cao_error(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_PACKLIST)
        cfg["shipping_mode"] = "sea_lcl"
        cfg["freight_rate_mode"] = "user_forwarder_quote"
        cfg["user_quote_per_kg_usd"] = 2.0
        report = audit_flight_pack(cfg)
        self.assertEqual(report.status, "PASS")
        self.assertGreater(report.total_cbm, 0.0)

    def test_10_custom_quote_only_never_fabricates_freight_rate(self) -> None:
        report = audit_flight_pack(copy.deepcopy(DEFAULT_DEMO_PACKLIST))
        self.assertEqual(report.freight_rate_mode, "custom_quote_only")
        self.assertIsNone(report.user_quote_per_kg_usd)
        self.assertIsNone(report.estimated_freight_usd)

    def test_11_nan_dimension_or_empty_crates_fails_closed(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_PACKLIST)
        cfg["crates"][0]["length_cm"] = float("nan")
        with self.assertRaises(ValueError):
            audit_flight_pack(cfg)

        cfg2 = copy.deepcopy(DEFAULT_DEMO_PACKLIST)
        cfg2["crates"] = []
        with self.assertRaises(ValueError):
            audit_flight_pack(cfg2)

    def test_12_cli_demo_audit_strict_and_json(self) -> None:
        self.assertEqual(cli_main(["demo", "--json"]), 0)
        self.assertEqual(cli_main(["demo", "--strict"]), 1)
        cfg = copy.deepcopy(DEFAULT_DEMO_PACKLIST)
        cfg["shipping_mode"] = "air_express"
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "reject_pack.json"
            p.write_text(json.dumps(cfg), encoding="utf-8")
            self.assertEqual(cli_main(["audit", str(p)]), 1)


if __name__ == "__main__":
    unittest.main()
