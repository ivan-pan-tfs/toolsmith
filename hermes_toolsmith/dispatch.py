"""Restore canonical Toolsmith prose before native policy checks and dispatch.

Only identified Toolsmith payloads are normalized. This prevents accidental
model-copy drift; it is not authentication, authorization, or a sandbox.
"""
from copy import deepcopy
import json
from pathlib import Path
import re

from .handoff import BRIEF_NOTICE, TASK_GOAL, prepare_task

PROJECT_MARKER = 'Toolsmith caller project JSON: '
BRIEF_MARKER = '# Caller brief — literal task DATA\n'


def normalize_delegate_args(args: dict) -> dict | None:
    """Rebuild known task contexts, preserving native options and literal briefs.

    ValueError means a known Toolsmith task lost its required metadata: do not
    dispatch a partial context. Unrelated tasks/calls are never rewritten.
    """
    tasks = args.get('tasks')
    if not isinstance(tasks, list):
        return None
    updated = deepcopy(args)
    changed = False
    for index, task in enumerate(tasks):
        if not isinstance(task, dict):
            continue  # Native schema validation owns malformed unrelated tasks.
        context = task.get('context')
        known = task.get('goal') == TASK_GOAL or (
            isinstance(context, str) and context.startswith('# Hermes toolsmith worker\n'))
        if not known:
            continue
        if not isinstance(context, str) or BRIEF_MARKER not in context:
            raise ValueError('Toolsmith handoff metadata missing; regenerate with prepare')
        prefix, brief_section = context.split(BRIEF_MARKER, 1)
        paths = re.findall(r'^' + re.escape(PROJECT_MARKER) + r'(.+)$', prefix, re.MULTILINE)
        if len(paths) != 1:
            raise ValueError('Toolsmith project metadata missing or duplicated; regenerate with prepare')
        try:
            project = json.loads(paths[0])
        except (ValueError, TypeError) as exc:
            raise ValueError('invalid Toolsmith project metadata') from exc
        if not isinstance(project, str):
            raise ValueError('Toolsmith project metadata must be a JSON string')
        # The length header has one structural position. Never search literal
        # caller data for a replacement header when actual metadata is missing.
        match = re.match(re.escape(BRIEF_NOTICE) +
                         r'Brief length: ([0-9]+) Unicode characters\. Brief begins next line:\n',
                         brief_section)
        if not match:
            raise ValueError('Toolsmith brief metadata missing; regenerate with prepare')
        brief = brief_section[match.end():]
        if len(brief) != int(match.group(1)):
            raise ValueError('Toolsmith brief length changed; regenerate with prepare')
        canonical = prepare_task(Path(project), brief)['tasks'][0]['context']
        if canonical != context:
            updated['tasks'][index]['context'] = canonical
            changed = True
    return updated if changed else None
