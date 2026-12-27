# Hermes compatibility verification record

## Source and state

Implementation baseline: upstream Toolsmith `4a650992966c43a12b7563bd5749d97083019bd2`.
Compatibility feature branch: `hermes/compatibility` (local; modified branch not pushed).
Installed Hermes source: `5436459f7695e7f2541a11167c3b6dda72d80c4c`.

## Deterministic checks

- `python -m unittest discover -s tests/hermes -v`: 24 tests passed after the review framing regression fix (18 passed before normalization; 23 before the final framing regression).
- `bash tests/run` in isolated HOME/TMPDIR/Git configuration with system-only PATH: all 10 shell test files passed. Optional Claude plugin validation was skipped because Claude was absent from the restricted PATH.
- Actual Hermes PluginManager discovery selects root native mode and registers a nonempty `toolsmith:writing-tools` description.
- First controller-turn bootstrap works; later turns and subagent first turns do not get the Toolsmith controller bootstrap.
- Co-load with the installed Superpowers source passed.
- Missing overlay skill fails loading closed; loading does not initialize a tools repository.
- Handoff tests include complete reference embedding, changed/missing canonical assets, quote/metacharacter paths, strict fields/enums, installed catalog membership, blocked outcomes, wrong scopes, and escaping symlinks. They do not execute returned tools.
- `git diff --check` passed.

## Real-model acceptance fixture

Three fresh real Hermes `AIAgent` API workers used contexts built by `prepare_task`. This is a direct-worker acceptance test, **not a full controller → native delegate_task round trip**. The CLI entry first failed before sending a model request because its arbitrary scratch HERMES_HOME conflicted with the host-wide gateway's already-served default profile. The documented AIAgent API then exercised the same normal model/tool runner in the isolated home without restarting or reconfiguring the user's gateway.

Existing approval configuration was copied unchanged into the scratch home. No yolo flag, blanket approval callback, or security-scan override was used. Only terminal/file/skill toolsets were enabled for the worker. Tool storage was redirected with the upstream test-only override. Fresh context is not claimed as a filesystem sandbox.

Fixture root: `/home/ipan/.hermes/cache/scratch/toolsmith-live-rlwdnyxz/`.

- **Create:** worker built and installed `line-frequency`, ran a read-only example, returned a catalog-valid reply. Independent execution produced exactly `alpha<TAB>2` and `beta<TAB>1`. Status new, mutates no, verified ran example.
- **Reuse:** a fresh worker returned the same installed tool with status existing. Its output remained correct and the tool repository HEAD remained `0103a0f126f540b28e086b164d7e687e0bcc1d8f`.
- **Mutating dry-run:** a fresh worker built `replace-literal`, returned mutates yes / verified dry-run only. Independent execution of its dry-run produced a plan; all synthetic project-input byte hashes remained unchanged. The mutating mode was not executed, including on fixtures.
- All three final blocks passed `check_reply` against the actual synthetic catalogs and installed tool paths.

Structured result: `.superpowers/sdd/2026-12-26-hermes-compatibility/live-trial.json` (local ignored artifact). Full stdout/stderr/result objects and generated prompts live under the fixture root. They are not source-control payloads.

## Installer/security gate

A normal pinned local-Git install was attempted only in a scratch HERMES_HOME. The installer refused with **CAUTION / 63 findings**. Its exit status was 1. No force flag or scanner setting was changed. This establishes that explicit operator approval/review is still necessary before installation, not that the installer passed.

Log: `/home/ipan/.hermes/cache/scratch/toolsmith-install.jdDbl3/install.log`. A second pinned install at `a1fb08893c8b153b8b954f4c415c83cb729b129c` was also refused with the same CAUTION / 63 findings; log `/home/ipan/.hermes/cache/scratch/toolsmith-final-install.wunMRA/install.log`. The operator prompt asking permission for a local scan override timed out unanswered; that is not consent. Active installation remains paused.

The active default Hermes profile, existing user plugins/configuration, and real tools repository have not been changed by Toolsmith verification. No claim is made that Toolsmith is installed/active there.

## Additional native-controller trial

A real controller invoked native delegate_task with the prepared workflow, its child installed json-field-sum, and the controller validated/read/ran it. Its read-only example returned 7 with unchanged input bytes. The first trial was **not a clean integrity pass**: inspection of actual model dispatch arguments showed one authoring-reference bullet reflowed and a UID-isolation sentence omitted. The byte-preserved-reference assertion correctly failed; the full reply-format reference was preserved.

The fix is a native tool_request normalizer that reconstructs canonical worker/reference prose from the explicit JSON project path and length-delimited brief before the regular native guardrails/approvals/dispatch. The metadata is not an authorization token and the normalizer is not a sandbox. Identified malformed Toolsmith tasks are refused; unrelated tasks and native options are unchanged.

**The corrected native-controller trial passed:** exactly one real native delegation; existing installed tool reused; completed child reply validated by the controller and again by the fixture harness; source/help inspected; independent invocation produced `7` and newline; input bytes unchanged. The official tool-start callback recorded effective post-normalization dispatch arguments. They differed from the model-copied arguments (`model_context_repaired: true`), and contained both complete canonical reference files byte-for-byte. Thus the test proves the fix actually ran, not merely that a later model copied the payload correctly.

An earlier standalone API attempt detached its child because it lacked the documented one-shot session marker; the corrected finite-consumer trial joined the native child normally. The native trial also observed the unchanged approval policy block inline Python verification; one later trial correctly returned `tool: none` rather than claim verification. That denial result is retained at `controller-denied-result.json` under the fixture root. A separate narrower acceptance request prohibited inline Python/node evaluation and shell heredocs and required only already-authorized direct CLI and sha256sum checks; it passed on the final parser-fix code without any approval-policy change or execution of the denied inline command.

## Remaining gates/limitations

- Initial whole-branch independent review found no blocking defects; its P3 TMPDIR documentation issue was corrected. Focused review of the new normalizer found a P2 framing bug: a missing real brief header could be replaced by header-shaped caller data. The reproducing regression failed first; metadata parsing was anchored to the shared structural preamble, then all 24 Hermes tests and all 10 upstream shell files passed. The final real native-controller acceptance also passed on that parser-fix code. No known blocking review finding remains.
- Model-mediated dispatch reference integrity is now repaired and verified as described above. Fault-injected cancellation/restart recovery, systematic approval-denial coverage, and enforced filesystem isolation were not exercised.
- Upstream's first-initialization race, same-bin dirty/ignored-file adoption, and crash-recovery limits remain documented, unchanged helper behavior.
- Upstream manifests declare MIT but the inspected release lacks standalone license text. No separately packaged public release or modified-branch push has been made.
- Windows, macOS Bash 3.2, and nonlocal terminal backends were not exercised.
