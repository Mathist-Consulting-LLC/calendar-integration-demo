"""Negative checks for broken traceability and generated documentation drift."""
import copy
import json
from pathlib import Path
import unittest

from scripts.check_requirements import guide, inspect, test_ids

ROOT = Path(__file__).resolve().parents[1]


class RequirementsCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads((ROOT / 'requirements/catalog.json').read_text())
        cls.mapping = json.loads((ROOT / 'requirements/test-map.json').read_text())
        cls.available = set(test_ids(unittest.TestLoader().discover(str(ROOT / 'tests'))))

    def test_catalog_and_generated_guide_agree(self):
        self.assertEqual(inspect(self.catalog, self.mapping, self.available), [])
        self.assertEqual((ROOT / 'requirements/guide.md').read_text(), guide(self.catalog, self.mapping))

    def test_missing_or_nonexistent_test_mapping_fails(self):
        for replacement in ([], ['test_missing.NoTests.test_absent']):
            mapping = copy.deepcopy(self.mapping)
            mapping[next(iter(mapping))] = replacement
            self.assertTrue(inspect(self.catalog, mapping, self.available))

    def test_duplicate_id_and_removed_criterion_fail(self):
        duplicate = copy.deepcopy(self.catalog)
        duplicate['requirements'].append(copy.deepcopy(duplicate['requirements'][0]))
        self.assertTrue(inspect(duplicate, self.mapping, self.available))
        removed = copy.deepcopy(self.catalog)
        removed['requirements'][0]['acceptance'] = []
        self.assertTrue(inspect(removed, self.mapping, self.available))

    def test_explanation_change_requires_guide_refresh(self):
        changed = copy.deepcopy(self.catalog)
        changed['requirements'][0]['plain_language'] = 'A changed explanation.'
        self.assertNotEqual(guide(changed, self.mapping), (ROOT / 'requirements/guide.md').read_text())
