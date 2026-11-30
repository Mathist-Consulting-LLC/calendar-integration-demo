"""Exercise real CLI/storage paths with isolated files and forbidden networking."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from calendar_demo import cli, storage


class CliContractTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.generated = Path(self.directory.name) / 'generated'
        self.generated.mkdir()
        for target, value in [('calendar_demo.storage.GENERATED', self.generated),
                              ('socket.socket.connect', AssertionError('network forbidden')),
                              ('socket.create_connection', AssertionError('network forbidden'))]:
            mock = patch(target, value) if isinstance(value, Path) else patch(target, side_effect=value)
            mock.start()
            self.addCleanup(mock.stop)

    def run_cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(list(args)), 0)

    def read(self, scenario, kind):
        return json.loads((self.generated / f'{scenario}-{kind}.json').read_text())

    def test_dry_run_writes_no_files_and_approval_flags_are_paired(self):
        self.run_cli()
        self.assertEqual(list(self.generated.iterdir()), [])
        for args in (['run', '--apply'], ['run', '--approve', 'create']):
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error:
                    cli.main(args)
                self.assertEqual(error.exception.code, 2)
        self.assertEqual(list(self.generated.iterdir()), [])

    def test_portfolio_apply_reload_is_idempotent(self):
        args = ('run', '--apply', '--approve', 'create', '--approve', 'update')
        self.run_cli(*args)
        self.assertEqual(len(self.read('portfolio', 'report')['operations']), 2)
        first = self.read('portfolio', 'state')
        self.run_cli(*args)
        report = self.read('portfolio', 'report')
        self.assertEqual(report['operations'], [])
        self.assertEqual(report['outcome_summary'], {'review': 3, 'skip': 3})
        self.assertEqual(self.read('portfolio', 'state'), first)
        self.assertEqual(sorted(p.name for p in self.generated.iterdir()),
                         ['portfolio-report.json', 'portfolio-state.json'])

    def test_uncertainty_survives_cli_reload(self):
        args = ('run', '--scenario', 'uncertain-write', '--apply', '--approve', 'create')
        self.run_cli(*args)
        first = self.read('uncertain-write', 'state')
        report = self.read('uncertain-write', 'report')
        self.assertEqual(report['outcome_summary'], {'uncertain': 1})
        self.assertEqual(len(report['operations']), 1)
        self.assertEqual(len(first['destination_events']), 1)
        self.assertIn('demo-uncertain-201', first['uncertain_operations'])
        self.run_cli(*args)
        report = self.read('uncertain-write', 'report')
        self.assertEqual(report['outcome_summary'], {'review': 1})
        self.assertEqual(report['operations'], [])
        self.assertEqual(self.read('uncertain-write', 'state'), first)
