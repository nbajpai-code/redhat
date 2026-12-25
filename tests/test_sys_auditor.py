"""Unit tests for rhelops_kit.sys_auditor and CLI."""

import json
from pathlib import Path

import pytest

from rhelops_kit.cli import main
from rhelops_kit.sys_auditor import audit_sshd_config, audit_systemd_unit


def test_audit_sshd_config_hardened_vs_insecure() -> None:
    good = "PermitRootLogin no\nPasswordAuthentication no\nMaxAuthTries 3\nX11Forwarding no\n"
    rep_good = audit_sshd_config(good)
    assert rep_good.passed is True
    assert rep_good.score == 100

    bad = "PermitRootLogin yes\nPasswordAuthentication yes\nPermitEmptyPasswords yes\nX11Forwarding yes\n"
    rep_bad = audit_sshd_config(bad)
    assert rep_bad.passed is False
    assert any(f.rule_id == "SSH-003" for f in rep_bad.findings)


def test_audit_systemd_unit_hardened_vs_root() -> None:
    good = "[Service]\nUser=appuser\nNoNewPrivileges=yes\nProtectSystem=strict\nPrivateTmp=yes\nRestart=on-failure\n"
    assert audit_systemd_unit(good).score == 100

    bad = "[Service]\nUser=root\nExecStart=/usr/bin/app\n"
    rep = audit_systemd_unit(bad)
    assert rep.passed is False
    assert len(rep.findings) == 5


def test_cli_blueprint_and_sshd(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["blueprint", "EX200"]) == 0
    bp = json.loads(capsys.readouterr().out)
    assert bp["duration_minutes"] == 180

    cfg = tmp_path / "sshd_config"
    cfg.write_text("PermitRootLogin no\nPasswordAuthentication no\nMaxAuthTries 3\n", encoding="utf-8")
    assert main(["audit-sshd", str(cfg)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["passed"] is True
