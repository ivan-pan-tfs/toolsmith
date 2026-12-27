# Hermes compatibility fork

This fork retains Toolsmith's canonical helper, agent, references, generated adapters and Git history from `prime-radiant-inc/toolsmith` v0.1.1 (`4a650992966c43a12b7563bd5749d97083019bd2`). Root native registration takes precedence over the portable manifest on the tested Hermes revision.

## Installation

Use a pinned verified commit of the compatibility branch, not the fork's unchanged main branch. Do not disable security scanning or reuse another plugin's scan override. A scanner refusal requires review and Toolsmith-specific operator approval.

The compatibility checkout can be installed locally through the normal plugin installer using a `file://` Git URL after its changes are committed. Remote installation requires publishing the compatibility branch and pinning its commit; no remote availability is implied by this document.

After installation, read back `hermes plugins show toolsmith`, and start a new chat so the first-turn bootstrap is included. The plugin should register `toolsmith:writing-tools`. The overlay skill delegates via native `delegate_task`; it is not a separate named Claude agent.

## Behavior

- Source tree: `hermes_toolsmith/`, root `plugin.yaml` and `__init__.py`.
- Workflow: `hermes/skills/writing-tools/SKILL.md`.
- CLI: `python3 bin/toolsmith-hermes prepare --project ABS --brief-file FILE` returns a complete native delegation payload.
- Result checking: `python3 bin/toolsmith-hermes check-reply --project ABS --reply-file FILE` checks the final worker block against real installed paths/catalogs. It does not execute the tool or prove its safety.
- Bootstrap and catalog discovery do not initialize a repository. The first actual authoring request can initialize the upstream default shared tools repo.
- Native background delegation returns later; dispatch acknowledgement is not a completed tool build.
- Tool-request middleware reconstructs canonical Toolsmith instructions/references from the explicit JSON project path and length-delimited brief before native guardrails/approvals run. It addresses observed model-copy drift, preserves native options/unrelated tasks, and refuses malformed identified Toolsmith contexts. It neither authenticates the parent nor adds permissions.

## Storage and safety

The upstream default remains `~/.local/share/toolsmith/tools`, shared across Hermes profiles. No PATH modification, remote backup, automatic execution or sandbox is added. Existing non-Git directories can have all contents committed at initialization. Regular installs may adopt other dirty/ignored files from the same scope's bin directory. Existing helper writes use cooperative locking, but first initialization and power-loss recovery are not guaranteed transactions. Serialize first use.

All existing approvals, security instructions, and explicit user directions remain authoritative. Child prompts are not filesystem access controls. Stop if required enforcement is unavailable; do not treat prompt instructions or a fresh conversation as isolation.

## Verification commands

Run Hermes tests with the interpreter associated with the installed Hermes so imports resolve:

Create an explicit private scratch directory first; `TMPDIR` is a prerequisite for the adapter/temp-fixture tests (it is not assumed to exist in a fresh shell):

```
mkdir -p "$HOME/.cache/toolsmith-test-scratch"
TMPDIR="$HOME/.cache/toolsmith-test-scratch" python -m unittest discover -s tests/hermes -v
```

The adapter suite drives actual Hermes PluginManager discovery in temporary homes; its Superpowers co-load test uses `TOOLSMITH_SUPERPOWERS_ROOT` when supplied and otherwise checks the conventional installation path. Missing optional Superpowers is explicitly skipped. All temporary directories respect TMPDIR.

Run `bash tests/run` with isolated HOME, Git configuration, TMPDIR and a system-only PATH. The only canonical upstream change is a test-fixture portability fix: the shallow override test honors TMPDIR while a separate read-only check preserves the original top-level path regression. `bin/toolsmith-repo` is unchanged.

## Attribution and license status

Upstream package manifests declare MIT and name Jesse Vincent as author. The inspected upstream release did not contain a standalone license text/copyright notice. This fork retains those declarations and notices, does not invent an upstream copyright holder or broaden the license, and records this unresolved redistribution caveat. Obtain the missing upstream license materials before publishing a separately packaged public release.

See the approved design and implementation plan under `docs/superpowers/` for scope and acceptance gates. Only the verification record describes which live-model tests have actually run; deterministic tests alone do not establish autonomous workflow parity.
