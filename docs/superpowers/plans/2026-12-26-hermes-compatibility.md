# Hermes Compatibility Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkboxes for tracking; active-profile installation is a separate approval gate.

**Goal:** Deliver a tested, installable native Hermes compatibility fork of Toolsmith.
**Architecture:** Retain canonical upstream assets; add root registration, one Hermes overlay skill, and a standard-library handoff CLI. Native delegation remains the parent agent's operation.
**Tech Stack:** Python standard library/unittest, Bash/Git upstream helper, installed Hermes PluginManager.
**Spec:** `docs/superpowers/specs/2026-12-26-hermes-compatibility-design.md`

## Global Constraints
- Work on `hermes/compatibility`, preserve upstream history/generated assets.
- No new service, dependency, permissions bypass, or real user-data mutation.
- Tests use scratch HOME/TMPDIR/config; active profile installation follows validation and review.
- Existing helper initialization race and dirty-file adoption remain documented upstream limitations.

## Review Focus
- Paths containing whitespace/quotes must remain literal data in task JSON.
- Missing canonical assets must fail before dispatch.
- Duplicate fields and escaping symlinks must fail reply validation.
- First-turn worker bootstrap must not recurse.
- Real discovery, not stub register(), must select the native plugin.

### Task 1: Native packaging and controller skill
**Files:** Create `plugin.yaml`, `__init__.py`, `hermes_toolsmith/__init__.py`, `hermes_toolsmith/adapter.py`, `hermes/skills/writing-tools/SKILL.md`, `tests/hermes/test_adapter.py`.
**Interfaces:** `adapter.register(ctx)` registers `writing-tools` and a read-only first-controller-turn pre_llm_call hook.
- [x] Write unittest checks for actual PluginManager native discovery and namespaced description, first/later/child hook behavior, read-only load and missing skill failure.
- [x] Run `python -m unittest discover -s tests/hermes -p 'test_adapter.py' -v`; observe missing root-native behavior fail.
- [x] Implement thin registration and Hermes-specific workflow without modifying generated assets.
- [x] Rerun the named tests; expect all pass. Commit by explicit paths.

### Task 2: Complete native worker handoff and result validation
**Files:** Create `hermes_toolsmith/handoff.py`, `bin/toolsmith-hermes`, `tests/hermes/test_handoff.py`.
**Interfaces:** `prepare_task(project: Path, brief: str) -> dict` returns a real delegate_task `tasks` payload; `check_reply(project: Path, reply: str) -> dict` returns validated fields/blocked status; both use canonical assets and explicit paths. CLI `prepare --project ABS --brief-file FILE`, `check-reply --project ABS --reply-file FILE` emits JSON, nonzero on invalid input/blocked result.
- [x] Tests must fail first for complete asset embedding, project validation, missing assets, Claude-to-Hermes assumption adaptation, special-character paths, actual installed catalog/path matching, escaping symlinks, duplicate/unknown/missing fields, invalid enums, and tool:none.
- [x] Implement stdlib helper with subprocess argv lists, no shell interpolation, and no automatic tool execution or child launches.
- [x] Run `python -m unittest discover -s tests/hermes -p 'test_handoff.py' -v`; expect all pass. Commit explicit paths.

### Task 3: Real integration, documentation, review
**Files:** Add `docs/install/hermes-compatibility.md` (preserve the generated `docs/install/hermes.md`); add compatibility attribution/verification record and isolated integration tests; minimally fix `tests/test-test-repo.sh` to honor TMPDIR.
**Interfaces:** Installable Git branch retaining the upstream tree and a reproducible acceptance record.
- [x] Pin scratch-only TMPDIR test behavior with a failing check; fix only that fixture.
- [x] Run full `tests/run` with isolated HOME/Git/TMPDIR, and all Hermes tests.
- [x] Exercise real native discovery co-loaded with Superpowers, a real child creating/reusing a read-only fixture tool, and a mutating fixture's non-mutating dry-run. Do not claim unexecuted cases.
- [x] Independent fresh-context whole-branch review; fix blocking findings with RED/GREEN tests and rerun affected/full suites.
- [x] Commit clean feature branch. Verify fork/ref after any remote write. Installer warnings need explicit Toolsmith-specific approval, not inferred security-scan override.

## Execution rulings
The approved research report is the design authority; this plan is executable bookkeeping, not another user decision. Native implementation with one independent final review is appropriate for the small adapter; an independent task worker may own Task 2 in a separate worktree. Public release/license text and security-scan overrides are separate decisions if they block the verified install path.
