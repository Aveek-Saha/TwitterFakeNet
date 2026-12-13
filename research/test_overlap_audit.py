"""Checks for the prior-overlap comparison and the archived aggregate tables."""
import csv
import unittest
from pathlib import Path

from overlap_audit import contrast, host, rows


class OverlapTest(unittest.TestCase):
    def test_history_is_strict_and_audience_stops_at_five(self):
        query = dict(zip('abcdef', [10, 11, 12, 13, 14, 14]))
        for t, expected in [(9, 1), (10, 0), (11, 0)]:
            first = {'q': query, 'old': {'a': 8, 'b': t, 'f': 7}}
            record, = rows({'q': 'gossipcop_real'}, first, {'q': 'example.com'})
            self.assertEqual(record['overlap'], expected)
            self.assertEqual(record['returning'], 1 + expected)
            self.assertTrue(record['tied'])

    def test_weight_is_minimum_cell_size(self):
        # Two strata weighted 1 and 2. The third lacks a comparison.
        records = [dict(group=g, overlap=o, fake=f)
                   for g, o, f in [(1, 1, 1), (1, 1, 0), (1, 0, 1),
                                   (2, 0, 0), (2, 0, 0), (2, 1, 1), (2, 1, 1),
                                   (3, 0, 1)]]
        self.assertEqual(contrast(records, ('group',)), (2, 7, 3, 83.33, 33.33, 50.0))

    def test_no_overlap_in_support_is_undefined(self):
        records = [dict(host=h, overlap=o, fake=0)
                   for h, o in [('', 0), ('', 1), ('a', 1), ('b', 0)]]
        self.assertEqual(contrast(records, ('host',)), (0, 0, 0, None, None, None))
        self.assertEqual(host('WWW.Example.org/a'), 'example.org')

    def test_unstratified_rates_agree_with_independent_path_screen(self):
        base = Path(__file__).parent
        with (base / 'temporal_support.csv').open() as f:
            counts = {r['condition']: r for r in csv.DictReader(f)}
        with (base / 'overlap_audit.csv').open() as f:
            raw = {r['source']: r for r in csv.DictReader(f)
                   if r['sample'] == 'all' and r['strata'] == 'none'}
        self.assertEqual(set(raw), {'gossipcop', 'politifact'})
        for source, r in raw.items():
            fake, real = source + '_fake', source + '_real'
            total, shared = counts['stories'], counts['common_story']
            a, b = int(shared[fake]), int(shared[real])
            c, d = int(total[fake]) - a, int(total[real]) - b
            self.assertEqual(int(r['n_input']), a + b + c + d)
            self.assertEqual(float(r['gap_pp']), round(100 * (a/(a+b) - c/(c+d)), 2))


if __name__ == '__main__':
    unittest.main()
