"""Require upstream override tests to keep temporary files in TMPDIR."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class UpstreamTempTests(unittest.TestCase):
    def test_override_suite_obeys_tmpdir(self):
        with tempfile.TemporaryDirectory(prefix='toolsmith-upstream-tmp-', dir=os.environ['TMPDIR']) as temp:
            root = Path(temp)
            bindir = root / 'bin'
            bindir.mkdir()
            wrapper = bindir / 'mktemp'
            wrapper.write_text('#!/bin/bash\nfor arg in "$@"; do\n case "$arg" in /tmp/*) printf "system-temp denied\\n" >&2; exit 23;; esac\ndone\nexec /usr/bin/mktemp "$@"\n')
            wrapper.chmod(0o755)
            env = dict(os.environ, HOME=str(root), TMPDIR=str(root), PATH=str(bindir)+':/usr/bin:/bin', GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL='/dev/null')
            proc = subprocess.run(['/bin/bash', str(ROOT / 'tests/test-test-repo.sh')], env=env, cwd=ROOT, text=True, capture_output=True, timeout=120)
            self.assertEqual(proc.returncode, 0, proc.stdout+'\n'+proc.stderr)


if __name__ == '__main__':
    unittest.main()
