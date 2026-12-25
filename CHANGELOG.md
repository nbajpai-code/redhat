# Changelog

All notable changes to **redhat** (`rhelops-kit`) are documented in this file.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-25

### Added
- **RHCSA (EX200) & RHCE (EX294) Exam Readiness Engine (`rhelops_kit/exam_planner.py`, #1):** Weighted domain competency scoring, 180/240-minute practical exam time-budgeting with reboot verification buffer, and SHA-256 scorecard digest.
- **Offline CIS/STIG Systemd & SSH Hardening Auditor (`rhelops_kit/sys_auditor.py`, `rhelops_kit/cli.py`, #2):** Static security checks for `sshd_config` and systemd `.service` units plus zero-dependency `rhelops-cli`.
- **CI, SAST & Automated Packaging (`.github/workflows/ci.yml`, `.github/workflows/release.yml`):** Ruff lint, Bandit SAST, pytest suite, and automated wheel/sdist/`SHA256SUMS.txt` GitHub Releases.
