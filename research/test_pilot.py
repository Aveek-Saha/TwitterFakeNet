"""Leakage, representation and sensitivity tests with synthetic histories."""
import unittest

import numpy as np
import torch

from neighborhoods import DAY, query
from pilot import Aggregate, FOLDS, Network, epoch, inputs, partition
from score import paired
from screen import matches, similar, tokens


class PilotTest(unittest.TestCase):
    def test_agreement_and_near_duplicates(self):
        title = tokens('The red fox ran through a green forest')
        self.assertTrue(matches(title, 'Fox ran through green https://site.invalid/foo'))
        self.assertFalse(matches(title, 'red fox ran https://site.invalid/through/green/forest'))
        self.assertEqual(similar({'a':title, 'b':title | {'today'}, 'c':{'fox'}}), {'a','b'})

    def test_frozen_history_and_strict_paths(self):
        first = [(100+i, i) for i in range(5)]
        stories = {'query':first, 'old':[(20,5),(30,0),(30,6),(50,7)]}
        users = {i:[(t,'query')] for t,i in first}
        for t,i in stories['old']:
            users.setdefault(i,[]).insert(0,(t,'old'))
        before = query('query', users, stories)
        edge, peer = before[-2:]
        # Only the account at 20 can reach account 0 at 30.
        self.assertEqual(peer[1,0,0,:,0].sum(),1)
        self.assertEqual(peer[0,0,0,:,0].sum(),3)
        self.assertAlmostEqual(edge[1,0,0,1], np.log(2))
        users[0].extend([(100,'other'),(200,'future')])
        users[5].append((105,'other'))
        stories['old'].extend([(100,12),(105,8)])
        stories['query'].append((200,9))
        after = query('query',users,stories)
        for x,y in zip(before,after):
            np.testing.assert_array_equal(x,y)

    def test_embargo_and_roll_forward(self):
        v,t,end = map(epoch,FOLDS[0])
        times = np.array([epoch('2017-03'),v-DAY-1,v-DAY,v,t-DAY,t,end-1,end])
        train,val,test = partition(times,FOLDS[0])
        self.assertEqual(train.tolist(),[1])
        self.assertEqual(val.tolist(),[3])
        self.assertEqual(test.tolist(),[5,6])
        self.assertFalse(set(test)&set(partition(times,FOLDS[1])[2]))

    def test_masks_and_temporal_controls(self):
        agg = Aggregate(2)
        empty = agg(torch.rand(2,4,2),torch.zeros(2,4,1,dtype=torch.bool))
        self.assertEqual(empty.abs().sum().item(),0)
        data = {'personal':np.ones((2,5,2)), 'edge':np.ones((2,2,5,6,3),'f'),
                'peer':np.ones((2,2,5,6,4,3),'f')}
        base = np.ones((2,4))
        for mode in ('temporal','one_hop','ordered','static','tabular'):
            x = inputs(mode,data,base,[0])
            self.assertEqual(x[-1][...,2].sum()>0, mode in ('temporal','one_hop'))
            model = Network(mode,4)
            y = model(*x)
            self.assertTrue(torch.isfinite(y).all())
            if mode in ('one_hop','tabular'):
                x[-1].zero_()
                torch.testing.assert_close(y,model(*x))

    def test_paired_calendar_bootstrap(self):
        self.assertEqual(paired(np.ones(12)*.02,np.arange(12)*DAY),[.02,.02,.02])


if __name__ == '__main__':
    unittest.main()
