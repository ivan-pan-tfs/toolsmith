# Hermes compatibility design

Approved basis: the user's approval of the Toolsmith/Hermes research recommendation, following the source-referenced report at `~/.hermes/research/toolsmith-hermes-research.md`.

## Intent and approach
Make Toolsmith installable as a native Hermes plugin, retaining its upstream repository helper and canonical methodology. A skill-only install misses the native bootstrap; a new MCP server/daemon would duplicate native delegation. Use a root native plugin and a small Hermes-specific skill/handoff layer instead.

## Scope
- Root native manifest/entry point, outside everyharness's generated assets.
- Hermes writing-tools skill with explicit native dispatch, foreground/background result handling, absolute project paths, and no child recursion.
- Standard-library CLI prepares a complete fresh-worker brief from canonical upstream assets, normalizes Claude-only path/authority assumptions for Hermes, and checks the final structured reply against actual installed catalogs. It does not execute the returned tool, bypass approvals, launch subprocess agents, or grant new permissions.
- Native pre-dispatch normalizer restores canonical worker/reference prose from the explicit JSON project path and length-delimited brief before regular native policy checks. It preserves other tasks/options, refuses malformed identified Toolsmith metadata, and is not an authentication or sandbox boundary.
- Bootstrap advertises exact plugin/helper paths on first controller turns only; loading is read-only and must never initialize the tools repo.
- Isolated real-runtime discovery/install tests plus upstream helper regression tests; live model-driven tool creation and reuse before any active-profile installation.

## Invariants
Preserve upstream Git history and generated files. Keep explicit user/system/security instructions authoritative. Fresh context is not a sandbox. Full handoff includes agent body and both reference files. Missing assets/invalid replies fail closed. The explicit project path must exist and be absolute. Tool paths must be absolute, executable, within allowed global/project bin scopes, and match a literal catalog line; symlinks escaping those scopes are rejected. Duplicate/unknown/missing fields, wrong enum values, and mutating ran-example claims are rejected. `tool: none` is a blocked outcome, not success.

Keep global storage at the upstream default; do not initialize or alter the user's real tools repository in tests. No automatic execution of a returned tool or real mutation. Existing helper first-initialization race and same-scope dirty-file adoption remain disclosed upstream limitations, not claimed fixes.

## Installation and distribution
Create the requested GitHub fork and a compatibility feature branch, not changes on main. Keep the active Hermes profile unchanged until verification and independent review finish. Use the normal installer/security scanner and do not reuse consent to override Superpowers' warning for Toolsmith. Preserve upstream attribution; missing upstream license text remains an explicit redistribution caveat, not an invented copyright notice.

## Acceptance
Actual Hermes discovery selects native mode, registers the namespaced skill and first-turn hook, and skips child turns. Full handoff and reply validation pass deterministic failure-path tests. Full upstream suite runs in scratch, with only necessary scratch-path portability adjustment to its test fixture. A live Hermes worker creates a tiny read-only tool and reuses it; a mutating fixture proves dry-run does not change bytes. Co-load with Superpowers is exercised. Report any unperformed/security-blocked acceptance gate honestly.
