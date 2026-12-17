"""CLI entrypoint for unitree-flight-case-shipping-weight-battery-packer."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .packer import DEFAULT_DEMO_PACKLIST, PackReport, audit_flight_pack


def _format_report(report: PackReport) -> str:
    freight_str = (
        "custom_quote_only"
        if report.estimated_freight_usd is None
        else f"${report.estimated_freight_usd:,.2f} USD (@ ${report.user_quote_per_kg_usd:.2f}/kg)"
    )
    lines = [
        f"Unitree Flight-Case & UN3480/UN3481 Packing Audit [{report.status}]",
        (
            f"  Consignment / Mode : {report.consignment_id} | mode={report.shipping_mode}"
            f" | crates={report.total_crates}"
        ),
        (
            f"  Weight & Volume    : actual={report.total_actual_kg:,.2f} kg | dim={report.total_dim_kg:,.2f} kg"
            f" | chargeable={report.total_chargeable_kg:,.2f} kg | cbm={report.total_cbm:.4f} m^3 | freight={freight_str}"
        ),
    ]
    for item in report.crate_summaries:
        lines.append(
            f"  - {item.crate_id:24s} ({item.platform}, x{item.qty}):"
            f" actual={item.total_actual_kg:.1f}kg | dim={item.total_dim_kg:.1f}kg"
            f" | chg={item.total_chargeable_kg:.1f}kg | cbm={item.total_cbm:.4f}"
        )
    if not report.findings:
        lines.append("  Checks             : ALL PACKING & DG GATES PASSED (0 warnings, 0 blockers)")
    else:
        for finding in report.findings:
            lines.append(f"  [{finding.severity:6s}] {finding.code}: {finding.message}")
            lines.append(f"           Fix: {finding.remediation}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-flight-packer",
        description="Zero-dependency Unitree flight-case weight, UN3480/UN3481 split-box & 48-pt checker.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd_name in ("demo", "audit"):
        cmd = sub.add_parser(cmd_name)
        if cmd_name == "audit":
            cmd.add_argument("manifest", type=Path, help="Path to JSON flight-case packlist")
        cmd.add_argument("--json", action="store_true", help="Emit structured JSON report")
        cmd.add_argument("--strict", action="store_true", help="Exit 1 on WARN as well as REJECT")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        payload = dict(DEFAULT_DEMO_PACKLIST) if args.command == "demo" else json.loads(args.manifest.read_text(encoding="utf-8"))
        report = audit_flight_pack(payload)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(_format_report(report))

    if report.status == "REJECT":
        return 1
    if args.strict and report.status == "WARN":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
