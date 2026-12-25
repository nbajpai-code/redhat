"""Offline CIS/STIG security auditor for systemd units, sshd_config, and Ansible playbooks."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Dict, List


@dataclass(frozen=True)
class AuditFinding:
    """Single security or operational hardening finding."""

    rule_id: str
    severity: str
    message: str

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


@dataclass(frozen=True)
class HardeningReport:
    """Aggregated offline hardening audit result."""

    target: str
    score: int
    passed: bool
    findings: List[AuditFinding]

    def to_dict(self) -> Dict[str, object]:
        return {
            "target": self.target,
            "score": self.score,
            "passed": self.passed,
            "findings": [f.to_dict() for f in self.findings],
        }


def audit_sshd_config(config_text: str) -> HardeningReport:
    """Audit an OpenSSH daemon config against core RHEL CIS/RHCSA security controls."""
    settings: Dict[str, str] = {}
    for line in config_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = stripped.split(None, 1)
        if len(parts) == 2:
            settings[parts[0].lower()] = parts[1].strip().lower()

    findings: List[AuditFinding] = []
    if settings.get("permitrootlogin") != "no":
        findings.append(AuditFinding("SSH-001", "HIGH", "PermitRootLogin must be explicitly set to 'no'."))
    if settings.get("passwordauthentication") != "no":
        findings.append(AuditFinding("SSH-002", "MEDIUM", "PasswordAuthentication should be disabled ('no') in favor of SSH keys."))
    if settings.get("permitemptypasswords") == "yes":
        findings.append(AuditFinding("SSH-003", "CRITICAL", "PermitEmptyPasswords must never be 'yes'."))
    if settings.get("x11forwarding") == "yes":
        findings.append(AuditFinding("SSH-004", "LOW", "Disable X11Forwarding on headless servers."))
    max_auth = settings.get("maxauthtries")
    if max_auth is None or (max_auth.isdigit() and int(max_auth) > 4):
        findings.append(AuditFinding("SSH-005", "MEDIUM", "Set MaxAuthTries <= 4 to throttle brute-force attempts."))

    penalty = sum({"CRITICAL": 35, "HIGH": 25, "MEDIUM": 15, "LOW": 8}[f.severity] for f in findings)
    score = max(0, 100 - penalty)
    return HardeningReport(target="sshd_config", score=score, passed=score >= 80, findings=findings)


def audit_systemd_unit(unit_text: str) -> HardeningReport:
    """Audit a systemd .service unit for privilege sandboxing and restart resilience."""
    findings: List[AuditFinding] = []
    if not re.search(r"^\s*User\s*=\s*(?!root\b)\S+", unit_text, re.MULTILINE):
        findings.append(AuditFinding("SYS-001", "HIGH", "Run service as a dedicated non-root User=."))
    if not re.search(r"^\s*NoNewPrivileges\s*=\s*(yes|true)", unit_text, re.MULTILINE | re.IGNORECASE):
        findings.append(AuditFinding("SYS-002", "HIGH", "Enable NoNewPrivileges=yes."))
    if not re.search(r"^\s*ProtectSystem\s*=\s*(strict|full)", unit_text, re.MULTILINE | re.IGNORECASE):
        findings.append(AuditFinding("SYS-003", "MEDIUM", "Set ProtectSystem=strict or full."))
    if not re.search(r"^\s*PrivateTmp\s*=\s*(yes|true)", unit_text, re.MULTILINE | re.IGNORECASE):
        findings.append(AuditFinding("SYS-004", "LOW", "Enable PrivateTmp=yes."))
    if not re.search(r"^\s*Restart\s*=\s*(on-failure|always)", unit_text, re.MULTILINE | re.IGNORECASE):
        findings.append(AuditFinding("SYS-005", "LOW", "Configure Restart=on-failure for resilience."))

    penalty = sum({"HIGH": 25, "MEDIUM": 15, "LOW": 10}[f.severity] for f in findings)
    score = max(0, 100 - penalty)
    return HardeningReport(target="systemd_unit", score=score, passed=score >= 75, findings=findings)
