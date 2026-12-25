"""Unit tests for rhelops_kit.exam_planner."""

import pytest

from rhelops_kit.exam_planner import EX200_DOMAINS, evaluate_readiness, get_exam_blueprint


def test_ex200_readiness_passing() -> None:
    scores = {k: 85.0 for k in EX200_DOMAINS}
    report = evaluate_readiness("EX200", scores)
    assert report.predicted_pass is True
    assert report.weighted_score_percent == 85.0
    assert report.weakest_domains == []
    assert len(report.digest_sha256) == 64


def test_ex294_readiness_identifies_weak_domains() -> None:
    report = evaluate_readiness(
        "EX294",
        {
            "ansible_inventory_and_cfg": 90.0,
            "playbooks_and_modules": 50.0,
            "variables_facts_vault": 45.0,
            "roles_and_collections": 80.0,
            "jinja2_templates_handlers": 75.0,
            "storage_users_services_automation": 75.0,
        },
    )
    assert report.predicted_pass is False
    assert "playbooks_and_modules" in report.weakest_domains
    assert "variables_facts_vault" in report.weakest_domains


def test_invalid_exam_or_score_raises() -> None:
    with pytest.raises(ValueError):
        get_exam_blueprint("EX999")
    with pytest.raises(ValueError):
        evaluate_readiness("EX200", {"selinux_and_security": 120.0})
