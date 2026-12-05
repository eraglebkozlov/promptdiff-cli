import unittest

from promptdiff.core import diff_texts, is_constraint, normalize_line


class ConstraintDetectionTest(unittest.TestCase):
    def test_detects_modal_constraint(self):
        self.assertTrue(is_constraint('You must cite sources.'))

    def test_ignores_neutral_line(self):
        self.assertFalse(is_constraint('Use a friendly tone.'))

    def test_normalizes_whitespace(self):
        self.assertEqual(normalize_line('  keep   it  short '), 'keep it short')


class DiffTextsTest(unittest.TestCase):
    def test_removed_constraint_is_flagged(self):
        result = diff_texts(
            '''You must cite sources.
Be concise.
''',
            '''Be concise.
''',
        )
        self.assertEqual(len(result.removed_constraints), 1)
        self.assertEqual(result.removed_constraints[0].old_text, 'You must cite sources.')
        self.assertEqual(result.stats.removed, 1)

    def test_modified_constraint_is_flagged(self):
        result = diff_texts(
            '''Answer in at most 3 bullets.
''',
            '''Answer in 3 bullets.
''',
        )
        self.assertEqual(len(result.removed_constraints), 1)
        self.assertEqual(result.changes[0].kind, 'modified')

    def test_added_lines_are_not_removed_constraints(self):
        result = diff_texts(
            '''Be concise.
''',
            '''Be concise.
Never use jargon.
''',
        )
        self.assertEqual(result.removed_constraints, ())
        self.assertEqual(result.stats.added, 1)

    def test_json_shape(self):
        payload = diff_texts(
            '''old
''',
            '''new
''',
        ).as_dict()
        self.assertEqual(set(payload), {'changes', 'removed_constraints', 'stats'})
        self.assertIn('modified', payload['stats'])
