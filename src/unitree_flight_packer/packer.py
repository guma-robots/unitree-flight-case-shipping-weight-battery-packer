"""Pure-Python Unitree flight-case dimensional weight, UN3480/UN3481 & 48-pt packer."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from typing import Any, Dict, List, Optional


PLATFORMS = {"g1", "r1", "h1_2", "go2", "b2", "battery_dg_box"}
RESEARCH_ONLY_PLATFORMS = {"h1_2", "h2", "h2_x"}
SHIPPING_MODES = {"air_cao", "air_express", "sea_lcl", "sea_fcl"}

DEFAULT_DEMO_PACKLIST: Dict[str, Any] = {
    "consignment_id": "g1_show_fleet_singapore_air_demo",
    "shipping_mode": "air_cao",
    "volumetric_divisor": 6000.0,
    "freight_rate_mode": "custom_quote_only",
    "user_quote_per_kg_usd": None,
    "fleet_purpose": "stage_choreography",
    "un383_report_ready": True,
    "msds_ready": True,
    "preowned_fleet": True,
    "prepack_48pt_check_ok": True,
    "crates": [
        {
            "crate_id": "case_g1_show_01",
            "platform": "g1",
            "qty": 3,
            "length_cm": 92.0,
            "width_cm": 56.0,
            "height_cm": 52.0,
            "gross_weight_kg": 48.0,
            "foam_cradle_locked": True,
            "installed_battery_count": 3,
            "spare_battery_count_in_case": 0,
            "battery_wh": 432.0,
            "battery_soc_pct": 27.0,
        },
        {
            "crate_id": "dg_box_un3480_spares_01",
            "platform": "battery_dg_box",
            "qty": 1,
            "length_cm": 54.0,
            "width_cm": 40.0,
            "height_cm": 34.0,
            "gross_weight_kg": 22.0,
            "foam_cradle_locked": True,
            "installed_battery_count": 0,
            "spare_battery_count_in_case": 6,
            "battery_wh": 432.0,
            "battery_soc_pct": 26.0,
        },
    ],
}


@dataclass(frozen=True)
class CrateLineSummary:
    """Computed weights and cubic volume for one crate SKU line."""

    crate_id: str
    platform: str
    qty: int
    total_actual_kg: float
    total_dim_kg: float
    total_chargeable_kg: float
    total_cbm: float


@dataclass(frozen=True)
class PackFinding:
    """Single deterministic packing, UN3480/UN3481, or 48-pt verification finding."""

    code: str
    severity: str
    message: str
    remediation: str


@dataclass(frozen=True)
class PackReport:
    """Structured shipping weight, CBM, DG split-box, and 48-pt verdict."""

    consignment_id: str
    shipping_mode: str
    status: str
    total_crates: int
    total_actual_kg: float
    total_dim_kg: float
    total_chargeable_kg: float
    total_cbm: float
    freight_rate_mode: str
    user_quote_per_kg_usd: Optional[float]
    estimated_freight_usd: Optional[float]
    crate_summaries: List[CrateLineSummary]
    findings: List[PackFinding]

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["crate_summaries"] = [asdict(item) for item in self.crate_summaries]
        payload["findings"] = [asdict(item) for item in self.findings]
        return payload


def _finite_num(value: Any, name: str, allow_zero: bool = True) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{name} must be finite (got {value!r})")
    if allow_zero and num < 0.0:
        raise ValueError(f"{name} must be >= 0")
    if not allow_zero and num <= 0.0:
        raise ValueError(f"{name} must be > 0")
    return num


def audit_flight_pack(manifest: Dict[str, Any]) -> PackReport:
    """Audit flight-case weights, UN3480/UN3481 battery split-box, and 48-pt pre-pack gates."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be a JSON object")

    consignment_id = str(manifest.get("consignment_id") or "unnamed_consignment").strip()
    shipping_mode = str(manifest.get("shipping_mode") or "air_cao").strip().lower()
    if shipping_mode not in SHIPPING_MODES:
        raise ValueError(f"unsupported shipping_mode {shipping_mode!r}; expected {sorted(SHIPPING_MODES)}")

    divisor = _finite_num(manifest.get("volumetric_divisor", 6000.0), "volumetric_divisor", allow_zero=False)
    rate_mode = str(manifest.get("freight_rate_mode") or "custom_quote_only").strip().lower()
    if rate_mode not in {"custom_quote_only", "user_forwarder_quote"}:
        raise ValueError("freight_rate_mode must be 'custom_quote_only' or 'user_forwarder_quote'")

    rate_raw = manifest.get("user_quote_per_kg_usd")
    rate_usd: Optional[float] = None
    if rate_mode == "user_forwarder_quote":
        if rate_raw is None:
            raise ValueError("user_quote_per_kg_usd is required when freight_rate_mode='user_forwarder_quote'")
        rate_usd = _finite_num(rate_raw, "user_quote_per_kg_usd", allow_zero=False)
    elif rate_raw is not None:
        rate_usd = _finite_num(rate_raw, "user_quote_per_kg_usd", allow_zero=False)

    crates_raw = manifest.get("crates")
    if not isinstance(crates_raw, list) or len(crates_raw) == 0:
        raise ValueError("crates must be a non-empty list")

    purpose = str(manifest.get("fleet_purpose") or "research").strip().lower()
    un383_ready = bool(manifest.get("un383_report_ready", False))
    msds_ready = bool(manifest.get("msds_ready", False))
    preowned = bool(manifest.get("preowned_fleet", False))
    prepack_48 = bool(manifest.get("prepack_48pt_check_ok", False))

    findings: List[PackFinding] = []
    summaries: List[CrateLineSummary] = []

    tot_crates = 0
    tot_actual = 0.0
    tot_dim = 0.0
    tot_chargeable = 0.0
    tot_cbm = 0.0
    any_high_wh = False

    for idx, raw in enumerate(crates_raw):
        if not isinstance(raw, dict):
            raise ValueError(f"crates[{idx}] must be an object")
        crate_id = str(raw.get("crate_id") or f"crate_{idx + 1}").strip()
        platform = str(raw.get("platform") or "").strip().lower()
        if platform not in PLATFORMS:
            raise ValueError(f"crates[{idx}].platform {platform!r} must be one of {sorted(PLATFORMS)}")

        qty_num = _finite_num(raw.get("qty"), f"crates[{idx}].qty", allow_zero=False)
        if int(qty_num) != qty_num:
            raise ValueError(f"crates[{idx}].qty must be an integer")
        qty = int(qty_num)

        length_cm = _finite_num(raw.get("length_cm"), f"crates[{idx}].length_cm", allow_zero=False)
        width_cm = _finite_num(raw.get("width_cm"), f"crates[{idx}].width_cm", allow_zero=False)
        height_cm = _finite_num(raw.get("height_cm"), f"crates[{idx}].height_cm", allow_zero=False)
        gross_kg = _finite_num(raw.get("gross_weight_kg"), f"crates[{idx}].gross_weight_kg", allow_zero=False)

        dim_one = (length_cm * width_cm * height_cm) / divisor
        cbm_one = (length_cm * width_cm * height_cm) / 1_000_000.0
        chg_one = max(gross_kg, dim_one)

        line_actual = round(gross_kg * qty, 2)
        line_dim = round(dim_one * qty, 2)
        line_chg = round(chg_one * qty, 2)
        line_cbm = round(cbm_one * qty, 4)

        tot_crates += qty
        tot_actual += line_actual
        tot_dim += line_dim
        tot_chargeable += line_chg
        tot_cbm += line_cbm

        summaries.append(
            CrateLineSummary(
                crate_id=crate_id,
                platform=platform,
                qty=qty,
                total_actual_kg=line_actual,
                total_dim_kg=line_dim,
                total_chargeable_kg=line_chg,
                total_cbm=line_cbm,
            )
        )

        # Platform stage-dance boundary
        if platform in RESEARCH_ONLY_PLATFORMS and "stage" in purpose:
            findings.append(
                PackFinding(
                    code="RESEARCH_PLATFORM_IN_STAGE_FLEET",
                    severity="REJECT",
                    message=f"Crate '{crate_id}' packs '{platform}', which is a research/industrial unit not for stage dance.",
                    remediation="Use G1/R1 for stage choreography; scope H1-2/H2 strictly to lab or industrial display.",
                )
            )

        if not bool(raw.get("foam_cradle_locked", False)):
            findings.append(
                PackFinding(
                    code="FOAM_CRADLE_UNLOCKED",
                    severity="REJECT",
                    message=f"Crate '{crate_id}' reports foam_cradle_locked=False; actuator joints risk transit shock.",
                    remediation="Verify custom CNC EVA cradle & joint immobilization straps before sealing flight case.",
                )
            )

        inst_bat = int(_finite_num(raw.get("installed_battery_count", 0), f"crates[{idx}].installed_battery_count"))
        spare_bat = int(_finite_num(raw.get("spare_battery_count_in_case", 0), f"crates[{idx}].spare_battery_count_in_case"))
        wh = _finite_num(raw.get("battery_wh", 295.0), f"crates[{idx}].battery_wh", allow_zero=False)
        soc = _finite_num(raw.get("battery_soc_pct", 28.0), f"crates[{idx}].battery_soc_pct")
        if soc > 100.0:
            raise ValueError(f"crates[{idx}].battery_soc_pct must be <= 100")

        if wh > 300.0 and (inst_bat > 0 or spare_bat > 0):
            any_high_wh = True

        # Air split-box rule: robot flight cases (UN3481 PI967) must NOT pack loose spares
        if platform != "battery_dg_box" and spare_bat > 0 and shipping_mode in {"air_cao", "air_express"}:
            findings.append(
                PackFinding(
                    code="LOOSE_SPARES_MIXED_IN_ROBOT_CRATE",
                    severity="REJECT",
                    message=f"Robot flight case '{crate_id}' mixes {spare_bat} loose spare batteries into air crate.",
                    remediation="Split loose spare packs into a separate Class 9 UN3480 PI965 DG outer box <= 30% SoC.",
                )
            )

        if platform == "battery_dg_box" and spare_bat > 0 and shipping_mode in {"air_cao", "air_express"} and soc > 30.0:
            findings.append(
                PackFinding(
                    code="UN3480_DG_BOX_OVER_30_SOC",
                    severity="REJECT",
                    message=f"UN3480 DG box '{crate_id}' SoC {soc:.1f}% exceeds mandatory 30.0% IATA PI965 ceiling.",
                    remediation="Discharge all loose packs to 25-30% SoC before UN3480 DG handover.",
                )
            )

    if not un383_ready:
        findings.append(
            PackFinding(
                code="MISSING_UN383_REPORT",
                severity="REJECT",
                message="un383_report_ready is False; carrier will reject lithium battery consignment.",
                remediation="Attach current UN38.3 test summary matching pack SKU before booking.",
            )
        )

    if not msds_ready:
        findings.append(
            PackFinding(
                code="MISSING_MSDS_SHEET",
                severity="WARN",
                message="msds_ready is False; forwarder terminal may hold crate at DG gate.",
                remediation="Attach current-year MSDS with packing list and commercial invoice.",
            )
        )

    if any_high_wh and shipping_mode == "air_express":
        findings.append(
            PackFinding(
                code="OVER_300WH_REQUIRES_AIR_CAO_OR_SEA",
                severity="REJECT",
                message="Consignment contains >300 Wh lithium packs incompatible with standard passenger-air express.",
                remediation="Route via Cargo Aircraft Only (air_cao) DG channel or sea_lcl / sea_fcl.",
            )
        )
    elif any_high_wh and shipping_mode == "air_cao":
        findings.append(
            PackFinding(
                code="AIR_CAO_SPECIAL_PROVISION_REMINDER",
                severity="WARN",
                message=">300 Wh air_cao consignment requires Class 9 Cargo Aircraft Only labels and DG booking.",
                remediation="Confirm CAO airway bill acceptance and DG surcharge with freight forwarder.",
            )
        )

    if preowned and not prepack_48:
        findings.append(
            PackFinding(
                code="MISSING_48PT_PREPACK_CHECK",
                severity="REJECT",
                message="Pre-owned fleet dispatch requires prepack_48pt_check_ok=True before crating.",
                remediation="Complete JiFuBao 48-point pre-pack inspection & serial check prior to sealing flight cases.",
            )
        )

    if rate_mode == "custom_quote_only":
        findings.append(
            PackFinding(
                code="FREIGHT_CUSTOM_QUOTE_ONLY",
                severity="WARN",
                message="Freight unit rate is 'custom_quote_only' (no hardcoded carrier rate assumed).",
                remediation="Pass total chargeable kg & CBM to freight forwarder for formal EXW/CIF/DDP quote.",
            )
        )

    est_freight = round(tot_chargeable * rate_usd, 2) if rate_usd is not None else None

    severities = {item.severity for item in findings}
    if "REJECT" in severities:
        status = "REJECT"
    elif "WARN" in severities:
        status = "WARN"
    else:
        status = "PASS"

    return PackReport(
        consignment_id=consignment_id,
        shipping_mode=shipping_mode,
        status=status,
        total_crates=tot_crates,
        total_actual_kg=round(tot_actual, 2),
        total_dim_kg=round(tot_dim, 2),
        total_chargeable_kg=round(tot_chargeable, 2),
        total_cbm=round(tot_cbm, 4),
        freight_rate_mode=rate_mode,
        user_quote_per_kg_usd=rate_usd,
        estimated_freight_usd=est_freight,
        crate_summaries=summaries,
        findings=findings,
    )
