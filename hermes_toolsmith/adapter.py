"""Read-only registration and controller bootstrap; never launches workers."""
from pathlib import Path
import shlex

ROOT = Path(__file__).resolve().parents[1]


def register(ctx):
    skill = ROOT / 'hermes' / 'skills' / 'writing-tools' / 'SKILL.md'
    if not skill.is_file():
        raise RuntimeError(f'Toolsmith Hermes skill missing: {skill}')
    ctx.register_skill('writing-tools', skill)
    cli = shlex.quote(str(ROOT / 'bin' / 'toolsmith-hermes'))
    helper = shlex.quote(str(ROOT / 'bin' / 'toolsmith-repo'))
    bootstrap = (
        'Toolsmith (Hermes): For reusable helper scripts that do not ship with the project, '
        'load toolsmith:writing-tools before writing code. Mission code, tests and build glue '
        'stay in their project and follow its rules. Explicit user instructions win. '
        'If you are already the Toolsmith worker, follow your supplied worker brief; do not delegate recursively.\n'
        f'Plugin root: {ROOT}\n'
        f'Read-only discovery: {helper} locate --project /absolute/caller/project\n'
        f'Worker handoff: python3 {cli} prepare --project /absolute/caller/project --brief-file /absolute/brief.txt\n'
        'Do not initialize the tools repo just to search it. Dispatch only via the native delegate_task tool; '
        'consume the completed result before executing any returned tool. Fresh context is not a sandbox; '
        'existing approvals, security rules and user restrictions still apply.\n'
    )

    def pre_llm_call(is_first_turn=None, platform=None, **kwargs):
        if is_first_turn and platform != 'subagent':
            return {'context': bootstrap}
        return None

    ctx.register_hook('pre_llm_call', pre_llm_call)
