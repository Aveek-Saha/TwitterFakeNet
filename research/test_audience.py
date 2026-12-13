"""Synthetic checks for the audience expansion screen."""
import csv
import unittest
from pathlib import Path
from audience import DAY, audit, outcomes, rates

EARLY = [(i, i) for i in range(5)]
PAST = {0: {'p'}, 2: {'q'}, 5: {'q'}, 6: {'z'}}


class AudienceTest(unittest.TestCase):
    def test_separate_no_observations_newcomers_and_disjoint_histories(self):
        for tail, key in [([], 'no_arrivals'), ([(10, 9)], 'only_newcomers'),
                          ([(11, 5)], 'linked_only'), ([(10, 5), (11, 6)], 'outside_present')]:
            self.assertEqual(outcomes(EARLY + tail, PAST, 2*DAY, 24)[key], 1)

    def test_horizon_and_exclusions(self):
        self.assertTrue(outcomes(EARLY + [(4, 5)], PAST, 2*DAY, 24)['boundary_tie'])
        self.assertTrue(outcomes(EARLY, PAST, DAY, 1)['late_cutoff'])
        self.assertTrue(outcomes(EARLY, {0: {'p'}}, 2*DAY, 24)['too_little_history'])
        c = outcomes(EARLY + [(3604, 5), (3605, 6)], PAST, 2*DAY, 1)
        self.assertEqual(c['linked_only'], 1)

    def test_frozen_history_precedes_start(self):
        # User 6 joins p at the query start and q after it. Neither counts.
        first = {'a': dict(EARLY + [(6, 10)]), 'p': {0: -1, 6: 0},
                 'q': {2: -1, 6: 2}, 'z': {6: -3}, 'end': {4: 2*DAY}}
        totals, _ = audit(dict.fromkeys(first, 'src_real'), first)
        self.assertEqual(totals[24, 'all', 'all', 'all']['outside_present'], 1)

    def test_fixed_count_ties_and_newcomers(self):
        past = dict(PAST)
        past.update({i: {'p'} for i in range(10, 14)})
        tail = [(5, 9), (6, 5), (7, 10), (8, 11), (9, 12), (10, 6)]
        self.assertEqual(outcomes(EARLY + tail, past, 2*DAY, 24)['outside_in_five'], 1)
        c = outcomes(EARLY + tail + [(10, 13)], past, 2*DAY, 24)
        self.assertEqual((c['outside_present'], c['five_known']), (1, 0))

    def test_published_counts_partition_same_cohort(self):
        with Path(__file__).with_name('audience.csv').open() as stream:
            for r in csv.DictReader(stream):
                total = sum(int(r[k]) for k in ('boundary_tie', 'late_cutoff', 'too_little_history', 'eligible'))
                partition = sum(int(r[k]) for k in ('no_arrivals', 'only_newcomers', 'linked_only', 'outside_present'))
                self.assertEqual(total, int(r['reached_five']))
                self.assertEqual(partition, int(r['eligible']))
                self.assertLessEqual(int(r['outside_in_five']), int(r['outside_present']))

    def test_same_stories_for_fixed_volume(self):
        rows = [dict(label=l, five_known=n, outside_present=y, outside_in_five=z)
                for l, n, y, z in [('fake', 1, 1, 1), ('real', 1, 1, 0), ('fake', 0, 0, 0)]]
        self.assertEqual(rates(rows, 'outside_if_five', []), (1, 2, 1, 100, 100))
        self.assertEqual(rates(rows, 'outside_in_five', []), (1, 2, 1, 100, 0))

    def test_comparison_requires_both_labels(self):
        rows = [dict(label=l, month=m, outside_present=y) for l, m, y in
                [('fake', 1, 1), ('real', 1, 0), ('real', 1, 1), ('fake', 2, 0)]]
        self.assertEqual(rates(rows, 'outside_present', ['month']), (1, 3, 1, 100, 50))
        self.assertEqual(rates(rows[:1], 'outside_present', []), (0, 0, 0, None, None))
