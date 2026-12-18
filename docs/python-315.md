# Python 3.15 qualification and CI notes (Skills)

The repository's general Skills toolchain keeps Python 3.10 support. The
Qdrant Memory Runtime installer requires Python 3.11+ and now has a verified
Python 3.15 CI lock.

## Evidence (2026-12-16)

- Baseline main: `def5f969d316ae9a90bd8bc93ad1ae075d9938c6`.
- `Python 3.15.3` fresh environment with hash-locked
  `.github/requirements-ci-3.15.txt` (`PyYAML==6.0.4`, `pytest==9.0.3`,
  `requests==2.34.2`): `python scripts/validate_skills.py` passed;
  `python -m pytest -q tests`: **458 passed, 38 skipped, 35 subtests passed**.
- Native macOS installer security contracts on 3.15:
  `tests/test_installer_native_acl.py tests/test_install_runtime_versions.py`:
  **85 passed, 3 skipped** (Windows-only tests skipped; macOS/Linux native
  paths executed).
- `tests/test_ci_acceptance.py`, `tests/test_ci_platform_scope.py` and
  `tests/test_ci_gate.py`: **89 passed** after the workflow updates.
- No installer Python-version ceiling was found; Python 3.15 passes the
  existing version gates. No background runtime/provider was started and no
  personal profile or memory was modified.

## Linux-first CI changes

- `validate.yml` replaces the generic Python 3.14 package matrix leg with
  Python 3.15 (keeping Python 3.10 for repository-wide compatibility) and adds
  the hash-locked 3.15 requirements snapshot.
- Generic macOS packaging and Darwin ACL tests, the legacy Runtime, Pi host,
  and distribution use `macos-26-intel`. Current Runtime/Hermes and standalone
  MCP SDK 2.x use the Apple Silicon `xcode-27` image. The standalone binary lock
  requires `cryptography==50.0.2`, which has no macOS Intel wheel. The existing
  check names and qualification scope are unchanged; the actual runner label is
  recorded in the job and its uploaded report name.
- macOS jobs are policy-controlled by a trusted-base `scope` job and
  `.github/scripts/ci_platform_scope.py`:
  - ordinary/documentation changes do not schedule macOS runners;
  - native-sensitive changes run only representative macOS jobs (`packages`
    Python 3.15, current Runtime E2E, standalone SDK 2.x);
  - `workflow_dispatch` with `full_native_qualification=true` and `main` pushes
    run the full generic Linux/Windows matrix plus representative native macOS
    jobs (Python 3.15 packages, current Runtime E2E, standalone SDK 2.x), while
    legacy E2E, Pi host and distribution native jobs run only for full
    qualification; this preserves release evidence while avoiding macOS
    Python/SDK matrix expansion.
- Legacy Runtime E2E, generic Pi host and skills-CLI distribution native jobs
  run only for full/main qualification; Linux retains their complete generic
  coverage. Native macOS ACL/installer tests remain in the package native job
  and are never silently removed; `tests/test_ci_acceptance.py` was kept and
  updated for the new matrix.
- `workbuddy-preview.yml` no longer triggers on feature-branch pushes; PRs
  remain the single feature-branch lane.

## Remaining blockers

- Windows-specific installer paths were not executed in this macOS session;
  the new 3.15 lock covers the generic package tests and macOS native paths.
- Real Hermes Hub/Pi host network acceptance remains an opt-in/environment
  lane and was not changed by this qualification.
- Runtime local embeddings remain blocked by upstream `onnxruntime` on 3.15,
  and Hermes Host excludes 3.15 (`requires-python <3.15`); see Runtime
  `docs/python-315.md`.
