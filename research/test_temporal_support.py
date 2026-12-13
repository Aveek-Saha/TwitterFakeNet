"""Small tests for strictly chronological graph queries."""
import unittest
from temporal_support import support


def check(past, candidate=None):
    stories = {**past, 'query': candidate or {'a':10, 'b':11, 'c':12, 'd':13, 'e':14}}
    return support(dict.fromkeys(stories, 'test'), stories)['all']


class PathTest(unittest.TestCase):
    def test_strict_path(self):
        c = check({'p':{'x':1}, 'q':{'x':2, 'a':3}})
        self.assertEqual([c[f'one_depth{d}'] for d in range(1, 4)], [1, 1, 1])
        self.assertEqual(c['common_story'], 0)

    def test_simultaneous_and_later_messages_blocked(self):
        for earlier in [3, 4]:
            c = check({'p':{'x':1}, 'q':{'x':earlier, 'a':3}})
            self.assertEqual(c['one_depth1'], 1)
            self.assertEqual(c['one_depth2'], 0)
            self.assertEqual(c['one_depth3'], 0)

    def test_second_hop_without_third(self):
        c = check({'p':{'x':2}, 'q':{'x':2, 'a':3}})
        self.assertEqual(c['one_depth2'], 1)
        self.assertEqual(c['one_depth3'], 0)

    def test_exclude_history_after_start_even_for_later_sharers(self):
        c = check({'p':{'c':10, 'd':11}, 'q':{'c':12, 'd':16}})
        self.assertEqual(c['one_depth1'], 0)
        self.assertEqual(c['common_story'], 0)

    def test_both_orders_and_sixth(self):
        c = check({'p':{'a':1,'b':2,'f':3}, 'q':{'a':3,'b':4}, 'r':{'a':6,'b':5}},
                  dict(zip('abcdef', range(10,16))))
        for key in ['same','reverse','repeated_order','linked_sixth','returning_sixth','strict_sixth']:
            self.assertEqual(c[key], 1)
        self.assertEqual(c['tied_prefix'], 0)

    def test_tied_boundary_and_tied_previous_shares(self):
        c = check({'p':{'a':1,'b':1}}, dict(zip('abcdef',[10,11,12,13,14,14])))
        self.assertEqual(c['common_story'], 1)
        self.assertEqual(c['same']+c['reverse']+c['strict_sixth'], 0)
        self.assertEqual(c['tied_prefix'], 1)


if __name__ == '__main__':
    unittest.main()
