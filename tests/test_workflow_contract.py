"""Provider-boundary regressions for the existing simulation contract."""
import copy
import unittest
from unittest.mock import patch

from calendar_demo.models import PlanItem
from calendar_demo.reconciliation import build_plan
from calendar_demo.workflow import execute
from test_reconciliation import provider_row, source, state


class WorkflowContractTests(unittest.TestCase):
    def assert_held(self, events, current):
        before = copy.deepcopy(current)
        with patch('calendar_demo.workflow.SimulatedProvider.apply') as apply:
            after, report = execute(events, current, apply=True, approved_actions={'create', 'update'})
        apply.assert_not_called()
        self.assertEqual(after, before)
        self.assertEqual(report['operations'], [])
        self.assertTrue(report['items'])
        self.assertTrue(all(item['outcome'] == 'review' for item in report['items']))

    def test_cancellation_never_reaches_provider(self):
        for rows in ([], [provider_row()]):
            with self.subTest(rows=rows):
                self.assert_held([source(status='canceled')], state(rows))

    def test_invalid_source_never_reaches_provider(self):
        for field in source():
            with self.subTest(field=field, omitted=True):
                event = source()
                del event[field]
                self.assert_held([event], state([provider_row()]))
            for value in (None, '', ' '):
                with self.subTest(field=field, value=value):
                    self.assert_held([source(**{field: value})], state([provider_row()]))
        for changes in ({'status': 'unknown'}, {'starts_at': 'not-a-date'},
                        {'starts_at': '2026-11-10T18:00:00'},
                        {'ends_at': '2026-11-10T18:00:00-07:00'}):
            with self.subTest(changes=changes):
                self.assert_held([source(**changes)], state([provider_row()]))

    def test_ambiguous_or_invalid_identity_never_reaches_provider(self):
        cases = [([source(' a '), source('a')], state()),
                 ([source()], state([provider_row(), provider_row(provider_id='provider-2')])),
                 ([source()], state([provider_row(source_id=' ')])),
                 ([source()], state([provider_row(provider_id=' ')])),
                 ([source('new')], state([provider_row(), provider_row('other')]))]
        for events, current in cases:
            with self.subTest(events=events, current=current):
                self.assert_held(events, current)

    def test_unapproved_change_never_reaches_provider(self):
        current = state([provider_row(description='Keep')])
        before = copy.deepcopy(current)
        with patch('calendar_demo.workflow.SimulatedProvider.apply') as apply:
            after, report = execute([source()], current, apply=True, approved_actions={'create'})
        apply.assert_not_called()
        self.assertEqual(after, before)
        self.assertEqual(report['outcome_summary'], {'not_approved': 1})

    def test_prewrite_recheck_stops_changed_plan(self):
        for action, source_id, provider_id in (('review', 'source-1', ''),
                                               ('create', 'changed-source', ''),
                                               ('create', 'source-1', 'changed-provider')):
            with self.subTest(action=action, source_id=source_id, provider_id=provider_id):
                current = state()
                initial = build_plan([source()], current)
                held = [PlanItem(source_id, action, 'State changed after planning', provider_id=provider_id)]
                with patch('calendar_demo.workflow.build_plan', side_effect=[initial, held]), \
                        patch('calendar_demo.workflow.SimulatedProvider.apply') as apply:
                    after, report = execute([source()], current, apply=True, approved_actions={'create'})
                apply.assert_not_called()
                self.assertEqual(after, state())
                self.assertEqual(report['outcome_summary'], {'review': 1})

    def test_update_preserves_unmanaged_fields_and_identity(self):
        current = state([provider_row(description='Old', provider_note='Keep fictional note')])
        current, first = execute([source()], current, apply=True, approved_actions={'update'})
        self.assertEqual(current['destination_events'], [provider_row(provider_note='Keep fictional note')])
        self.assertEqual(first['operations'], [{'action': 'update', 'source_id': 'source-1', 'provider_id': 'provider-1'}])
        _, second = execute([source()], current, apply=True, approved_actions={'update'})
        self.assertEqual(second['outcome_summary'], {'skip': 1})
        self.assertEqual(second['operations'], [])

    def test_failure_does_not_block_later_safe_item(self):
        current = state([provider_row(description='Keep')], {'failures': {'update:source-1': 'Fictional failure'}})
        current, report = execute([source(), source('later')], current, apply=True, approved_actions={'create', 'update'})
        self.assertEqual(report['outcome_summary'], {'applied': 1, 'provider_error': 1})
        self.assertEqual([item['outcome'] for item in report['items']], ['provider_error', 'applied'])
        self.assertEqual([op['source_id'] for op in report['operations']], ['later'])
        self.assertEqual(current['destination_events'][0]['description'], 'Keep')
        self.assertEqual(len(current['destination_events']), 2)
