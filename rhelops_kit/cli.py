"""Zero-dependency CLI for rhelops-kit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Optional

from rhelops_kit.__version__ import __version__
from rhelops_kit.exam_planner import evaluate_readiness, get_exam_blueprint
from rhelops_kit.sys_auditor import audit_sshd_config, audit_systemd_unit


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="rhelops-cli", description="Red Hat RHCSA/RHCE & Hardening CLI")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    bp = sub.add_parser("blueprint", help="Show EX200 or EX294 domain weights")
    bp.add_argument("exam", choices=["EX200", "EX294"])

    rd = sub.add_parser("readiness", help="Score candidate readiness from JSON domain map")
    rd.add_argument("exam", choices=["EX200", "EX294"])
    rd.add_argument("--scores-json", required=True, help="JSON object mapping domain->score (0..100)")

    ssh = sub.add_parser("audit-sshd", help="Audit an sshd_config file against RHEL CIS checks")
    ssh.add_argument("path", help="Path to sshd_config")

    sysd = sub.add_parser("audit-unit", help="Audit a systemd .service unit file")
    sysd.add_argument("path", help="Path to systemd unit file")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "blueprint":
        print(json.dumps(get_exam_blueprint(args.exam), indent=2))
    elif args.command == "readiness":
        scores: Dict[str, float] = json.loads(args.scores_json)
        print(json.dumps(evaluate_readiness(args.exam, scores).to_dict(), indent=2))
    elif args.command == "audit-sshd":
        text = Path(args.path).read_text(encoding="utf-8")
        print(json.dumps(audit_sshd_config(text).to_dict(), indent=2))
    elif args.command == "audit-unit":
        text = Path(args.path).read_text(encoding="utf-8")
        print(json.dumps(audit_systemd_unit(text).to_dict(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
