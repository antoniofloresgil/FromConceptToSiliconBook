#!/usr/bin/env python3
"""Tests of the bibliography checker."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_bibliography as checker  # noqa: E402

GOOD = '@misc{a,\n  title = {{RISC-V}},\n  url = {https://x.org/a},\n  urldate = {2026-01-01}\n}\n'


class Bibliography(unittest.TestCase):
    def problems(self, bib, cited):
        return ' | '.join(checker.check(bib, cited)[0])

    def test_good(self):
        self.assertEqual(self.problems(GOOD, {'a'}), '')

    def test_rejections(self):
        twin = GOOD.replace('{a,', '{b,')
        for bib, cited, message in [
                (GOOD, set(), 'never cited'), (GOOD, {'a', 'z'}, 'z: cited but not defined'),
                (GOOD + twin, {'a', 'b'}, 'same address'), (GOOD + GOOD, {'a'}, 'defined twice'),
                (GOOD.replace('{{RISC-V}}', '{RISC-V}'), {'a'}, 'not protected'),
                (GOOD.replace('urldate', 'note'), {'a'}, 'year or an access date'),
                (GOOD.replace('  title', '    title'), {'a'}, 'not protected')]:
            with self.subTest(message=message):
                self.assertIn(message, self.problems(bib, cited))

    def test_cited_keys(self):
        text = 'See @a, [@b; @c, Section 2] and @fig-x; me@mail.org `@d`\n```\n@e\n```\n'
        self.assertEqual(checker.cited_keys(text), {'a', 'b', 'c'})


if __name__ == '__main__':
    unittest.main()
