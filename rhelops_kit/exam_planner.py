"""RHCSA (EX200) and RHCE (EX294) exam readiness & 150-minute time-budget engine."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Dict, List

EX200_DOMAINS: Dict[str, float] = {
    "essential_tools_and_shell": 0.14,
    "users_groups_permissions": 0.12,
    "storage_lvm_filesystems": 0.18,
    "systemd_boot_processes": 0.14,
    "networking_and_firewalld": 0.14,
    "selinux_and_security": 0.16,
    "containers_podman": 0.12,
}

EX294_DOMAINS: Dict[str, float] = {
    "ansible_inventory_and_cfg": 0.14,
    "playbooks_and_modules": 0.20,
    "variables_facts_vault": 0.16,
    "roles_and_collections": 0.18,
    "jinja2_templates_handlers": 0.14,
    "storage_users_services_automation": 0.18,
}

EXAM_META: Dict[str, Dict[str, object]] = {
    "EX200": {
        "title": "Red Hat Certified System Administrator (RHCSA)",
        "duration_minutes": 180,
        "passing_score_percent": 70.0,
        "domains": EX200_DOMAINS,
    },
    "EX294": {
        "title": "Red Hat Certified Engineer (RHCE)",
        "duration_minutes": 240,
        "passing_score_percent": 70.0,
        "domains": EX294_DOMAINS,
    },
}


@dataclass(frozen=True)
class DomainScore:
    """Weighted domain assessment with recommended exam time allocation."""

    domain: str
    weight: float
    proficiency_percent: float
    allocated_minutes: float
    status: str

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class ExamReadinessReport:
    """Readiness scorecard for an EX200 or EX294 lab exam candidate."""

    exam_code: str
    title: str
    weighted_score_percent: float
    passing_threshold_percent: float
    predicted_pass: bool
    weakest_domains: List[str]
    time_budget_minutes: int
    domain_breakdown: List[DomainScore]
    digest_sha256: str

    def to_dict(self) -> Dict[str, object]:
        data = asdict(self)
        data["domain_breakdown"] = [d.to_dict() for d in self.domain_breakdown]
        return data


def get_exam_blueprint(exam_code: str) -> Dict[str, object]:
    """Return metadata and domain weights for EX200 or EX294."""
    key = exam_code.strip().upper()
    if key not in EXAM_META:
        raise ValueError(f"Unsupported exam code '{exam_code}'. Choose from {sorted(EXAM_META)}.")
    return EXAM_META[key]


def evaluate_readiness(exam_code: str, scores: Dict[str, float]) -> ExamReadinessReport:
    """Score candidate readiness and allocate exam time across practical domains."""
    meta = get_exam_blueprint(exam_code)
    domains: Dict[str, float] = meta["domains"]  # type: ignore[assignment]
    duration: int = int(meta["duration_minutes"])  # type: ignore[arg-type]
    passing: float = float(meta["passing_score_percent"])  # type: ignore[arg-type]
    reserve_minutes = 20  # Reboot & persistence verification buffer
    working_minutes = duration - reserve_minutes

    breakdown: List[DomainScore] = []
    weighted_sum = 0.0
    weakest: List[str] = []

    for domain, weight in domains.items():
        raw = float(scores.get(domain, 0.0))
        if raw < 0.0 or raw > 100.0:
            raise ValueError(f"Domain '{domain}' score {raw} must be in [0, 100].")
        weighted_sum += raw * weight
        status = "READY" if raw >= 80.0 else ("BORDERLINE" if raw >= 65.0 else "AT_RISK")
        if raw < 70.0:
            weakest.append(domain)
        breakdown.append(
            DomainScore(
                domain=domain,
                weight=weight,
                proficiency_percent=round(raw, 2),
                allocated_minutes=round(working_minutes * weight, 1),
                status=status,
            )
        )

    weighted_score = round(weighted_sum, 2)
    predicted_pass = weighted_score >= passing and len(weakest) <= 1
    payload = json.dumps(
        {"exam": exam_code.upper(), "score": weighted_score, "weakest": weakest},
        sort_keys=True,
    )
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()

    return ExamReadinessReport(
        exam_code=exam_code.strip().upper(),
        title=str(meta["title"]),
        weighted_score_percent=weighted_score,
        passing_threshold_percent=passing,
        predicted_pass=predicted_pass,
        weakest_domains=weakest,
        time_budget_minutes=duration,
        domain_breakdown=breakdown,
        digest_sha256=digest,
    )
