"""No Docker daemon, cargo invocation or database connection is needed for these checks."""

from contextlib import redirect_stderr
import importlib.util
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock


SPEC = importlib.util.spec_from_file_location('pg', Path(__file__).resolve().parents[1] / 'run_server_pg_tests.py')
pg = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pg)


class DatabaseTaskTests(unittest.TestCase):
    def setUp(self):
        base = Path(os.environ['TMPDIR']).resolve()
        if sys.platform == 'darwin':
            self.assertIn(pg.ALICE / 'CodexTmp', base.parents)
        temp = tempfile.TemporaryDirectory(prefix='pg-controller-', dir=base)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def reject(self, *args):
        with mock.patch.object(sys, 'argv', ['test', *map(str, args)]), mock.patch.object(pg, 'run_tests') as run:
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                pg.main()
            run.assert_not_called()

    def test_required_private_directory(self):
        self.reject()
        for path in ('.', '/', self.root / 'missing', self.root / '..'):
            self.reject('--task-root', path)
        if sys.platform == 'darwin':
            self.reject('--task-root', Path.home())
            self.reject('--task-root', pg.ALICE / 'CodexTmp')
            with mock.patch.object(Path, 'is_mount', return_value=False):
                self.reject('--task-root', self.root)
        with mock.patch.object(os, 'access', return_value=False):
            self.reject('--task-root', self.root)

    def test_reject_symlinks_before_running(self):
        link = self.root / 'alias'
        link.symlink_to(self.root.parent, target_is_directory=True)
        self.reject('--task-root', link)
        for name in ('cargo-target', 'pg-tests'):
            path = self.root / name
            path.symlink_to(self.root.parent, target_is_directory=True)
            self.reject('--task-root', self.root)
            self.assertTrue(path.is_symlink())
            path.unlink()

    def test_exclusive_directory_is_released_on_failure(self):
        with self.assertRaisesRegex(RuntimeError, 'cancel'):
            with pg.exclusive_task(self.root) as isolation:
                self.assertEqual(isolation.parent, self.root)
                self.reject('--task-root', self.root)
                raise RuntimeError('cancel')
        self.assertFalse(isolation.exists())

    def test_external_database_and_task_settings_are_ignored(self):
        with mock.patch.dict(os.environ, AXMOL_TEST_DATABASE_URL='stale', PGHOST='stale', DATABASE_URL='stale',
                             AXMOL_TEST_TASK_ROOT='stale', CARGO_TARGET_DIR='stale', AXMOL_PRERELEASE_RUN='stale'):
            env = pg.cargo_environment(self.root)
        for name in ('AXMOL_TEST_DATABASE_URL', 'PGHOST', 'DATABASE_URL', 'AXMOL_PRERELEASE_RUN'):
            self.assertNotIn(name, env)
        for name in ('TMPDIR', 'TMP', 'TEMP', 'AXMOL_TEST_TASK_ROOT'):
            self.assertEqual(env[name], str(self.root))
        self.assertEqual(Path(env['CARGO_TARGET_DIR']), self.root / 'cargo-target')


if __name__ == '__main__':
    unittest.main()
