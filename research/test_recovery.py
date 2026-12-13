"""Synthetic checks for event dating, filtering, and archive parsing."""
import csv
import json
import tempfile
import unittest
from contextlib import chdir, redirect_stdout
from io import StringIO
from pathlib import Path
from zipfile import ZipFile

from article_recovery import date_value
from index_mirror import scan
from recovery import clock, earlier, temporal_check


class RecoveryTest(unittest.TestCase):
    def test_clock(self):
        tid = (1500000000123 - 1288834974657) << 22
        self.assertEqual(clock(tid), 1500000000)
        self.assertTrue(temporal_check(tid, 1500000002))
        self.assertFalse(temporal_check(tid, 1500000003))
        self.assertIsNone(clock(101))
        self.assertIsNone(date_value('None'))
        self.assertIsNone(date_value('0.0'))

    def test_first_pair_filters_conflicts(self):
        events = {1: (10, 4), 2: (10, 3), 3: (11, 2), 4: (12, 1)}
        index = {1: 'a', 2: 'a', 3: None, 4: 'b'}
        self.assertEqual(earlier(events, index, {'a': 'real', 'b': None}), {'a': {10: 3}})

    def test_index_rejects_wrong_root_and_separates_roles(self):
        with tempfile.TemporaryDirectory() as folder, chdir(folder):
            with ZipFile('sample.zip', 'w') as z:
                prefix = 'source_real/abc/'
                z.writestr(prefix + 'tweets.json', json.dumps({'tweets': [
                    dict(user_id=7, tweet_id=100, created_at=1234)]}))
                rt = dict(id_str='111', user={'id_str': '9'}, created_at=1240,
                          retweeted_status={'id_str': '100'})
                z.writestr(prefix + 'retweets.json', json.dumps({'100': [rt], '200': [rt]}))
                z.writestr(prefix + 'replies.json', json.dumps({'100': [
                    dict(id=222, user_id=10, created_at=1360)]}))
            with redirect_stdout(StringIO()):
                scan('sample.zip')
            self.assertEqual(Path('mirror.tsv').read_text().splitlines(), [
                't\tabc\t100\t100\t7\t1234', 'r\tabc\t100\t111\t9\t1240',
                'c\tabc\t100\t222\t10\t1360'])

    def test_revised_coverage(self):
        with Path(__file__).with_name('recovered_overlap.csv').open() as f:
            counts = {r['source']: int(r['n_input']) for r in csv.DictReader(f)
                      if r['strata'] == 'none' and r['sample'] == 'all'}
        self.assertEqual(counts, {'gossipcop': 17690, 'politifact': 668})


if __name__ == '__main__':
    unittest.main()
