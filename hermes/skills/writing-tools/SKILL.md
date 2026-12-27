---
name: writing-tools
description: Use before writing reusable helper scripts, converters, log analyzers, API wrappers, or multi-line snippets that do not ship with the project, or delegating work that may need them.
---

# Writing tools in Hermes

Find an existing catalog tool before building another. Code/tests/build glue that ship with the project are mission work, not Toolsmith work. Honor explicit user directions. A Toolsmith worker already holding the complete brief does not use this controller skill or dispatch itself recursively.

## Paths and catalog lookup

Use the exact plugin root/helper paths supplied by bootstrap. If missing, the plugin root is three directories above this skill's directory (`../../..`); resolve that directory to an absolute path with file tools before use. Preserve whitespace/quotes in paths using shell quoting, never interpolation into executable code.

Capture the caller's **absolute project directory**, not an assumed persistent `$PWD`. Run `<plugin>/bin/toolsmith-repo locate --project <absolute-project>` using a properly quoted argument. This is read-only; exit 8 means no project scope. Read/search only the literal catalog paths it returns, if present. Do not use `path` just to look for catalogs: it initializes/commits a repository. Inspect a matching tool's source and `--help` before use.

## Dispatch a worker

If no tool fits, write a brief using write_file with purpose, inputs/outputs, a safe example invocation, closest existing tool, and permission/data restrictions. Use a private scratch file. Run:

```
python3 <absolute-plugin>/bin/toolsmith-hermes prepare --project <absolute-project> --brief-file <absolute-brief-file>
```

Read the returned JSON. It contains the exact native `delegate_task` payload:

```
{"tasks": [{"goal": "...", "context": "complete worker instructions and brief"}]}
```

Call the real `delegate_task` tool with that payload; do not execute the JSON as shell. It contains the canonical worker body and both full references, adapted for Hermes. Do not shorten the handoff or pass only file names. Preserve its JSON project metadata, brief-length metadata, and literal brief. Before native approvals/dispatch, the plugin reconstructs canonical instructions/references from these inputs to prevent model-copy drift; malformed identified Toolsmith metadata is refused. This normalizer is not authentication or a sandbox and does not authorize any extra tool, scope, or action. Use the permissions already approved for this task; a request for a new grant or scope expansion goes to the user. Never use an approval-bypass switch.

A dispatch may return immediately with a background handle. Finish independent work, then end your turn with a short status and consume the completion when delivered. Do not poll its files, assume dispatch means success, execute a guessed path, or substitute a second writer. If dispatch is unavailable or denied, report the blocker; do not silently grant yourself additional permissions.

## Validate and use the result

Write only the worker's final reply block to a private scratch file, then run:

```
python3 <absolute-plugin>/bin/toolsmith-hermes check-reply --project <absolute-project> --reply-file <absolute-reply-file>
```

A validation error is not permission to execute the tool. `tool: none` is a blocked result: re-brief or report its note. A successful structural check verifies current catalog/path membership, not tool safety, instruction compliance, or evidence honesty. Review the assumptions and verification strength; inspect the source before execution. Mutating tools must be run with `--dry-run` first, reviewed, and subject to existing approvals before any real mutation. The worker may not perform the real mutation on user data.

Tell the user which tool was used/built, quoting its literal catalog line. Forward notices about repository creation, fallback identity, adoption of other files, or changed behavior.

## Boundaries

The upstream default is one shared tools repo at `~/.local/share/toolsmith/tools`, including across Hermes profiles. First authoring can initialize it. Existing non-Git directories can have all contents adopted at initialization; regular installs may commit other pending/ignored files in the same scope's bin directory. Explain this before first use on an existing directory. No automatic remote backup is configured.

All tools-repo changes go through the upstream helper. Fresh child context and prompt restrictions are **not filesystem isolation**. If the task requires enforced write/read restrictions, stop until a real permitted execution boundary exists. Native approval policies remain authoritative. The upstream helper's initial creation is not covered by its subsequent write lock; serialize first use and report that crash-proof/first-use concurrency is not guaranteed.
