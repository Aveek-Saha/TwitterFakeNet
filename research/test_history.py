"""Check frozen event features, cross-account paths and validation-only selection."""
import unittest

import numpy as np
import torch

from history_controls import intervene
from history_models import CANDIDATES, MODES, HistoryModel, article_messages, choose
from memory import FIELDS, history


class HistoryTest(unittest.TestCase):
    def test_freeze_and_concurrent_events(self):
        origin = np.array([20])
        accounts = np.arange(5)[None,:]
        events = [(5,0,0),(5,1,0),(6,0,1),(7,2,0),(11,3,1),(14,1,2)]
        def extract(records):
            ts,user,story = np.array(records).T
            return history(ts,user,story,origin,accounts,3)
        before = extract(events)
        after = extract(events+[(20,4,0),(21,4,2),(45,1,4)])
        for a,b in zip(before,after):
            np.testing.assert_array_equal(a,b)
        x,group,degree = before
        self.assertEqual(degree.tolist(),[[2,2,1,1,0]])
        self.assertEqual(group[0,0,1],group[0,1,1])
        self.assertEqual(group[0,0,1],group[0,2,2])
        self.assertEqual(x[0,0,1,FIELDS.index('position')],0)
        self.assertAlmostEqual(x[0,0,1,FIELDS.index('growth')],np.log(2))
        self.assertAlmostEqual(x[0,0,1,FIELDS.index('size')],np.log(4))
        self.assertFalse(x[0,4].any())

    def test_hyperedge_membership_and_padding(self):
        z = torch.tensor([1.,7.,9.,5.,6.,8.]).reshape(1,3,2,1)
        group = torch.tensor([[[0,1],[1,2],[1,0]]])
        messages = article_messages(z,group)
        expected = torch.tensor([[[0.,22/3],[22/3,5.],[22/3,0.]]])
        torch.testing.assert_close(messages[...,0],expected)
        torch.testing.assert_close(messages,article_messages(z,group*37))

    def test_order_and_structure_controls(self):
        torch.manual_seed(0)
        group = torch.tensor([[[0,1,2],[0,2,3],[0,0,0],[4,2,5],[0,1,6]]])
        base = torch.randn(1,4)
        user = torch.rand(1,5,2)
        x = torch.randn(1,5,3,len(FIELDS))
        detached = torch.arange(1,16).reshape(group.shape)*(group>0)
        for mode in CANDIDATES:
            model = HistoryModel(mode,4,True)
            y = model(base,user,x,group)
            self.assertEqual(y.shape,(1,11))
            self.assertTrue(torch.isfinite(y).all())
            torch.testing.assert_close(y,model(base,user,x+100*(group==0).unsqueeze(-1),group))
            changed = model(base,user,x,detached)
            self.assertEqual(not torch.allclose(y,changed),mode in ('hypergraph','hybrid'))
            order = [0,2,1]
            reordered = model(base,user,x[:,:,order],group[:,:,order])
            self.assertEqual(not torch.allclose(y,reordered),mode in ('recurrent','hybrid'))

    def test_interventions_keep_event_membership(self):
        group = np.arange(12).reshape(1,1,12)
        x = np.broadcast_to(group[...,None],(1,1,12,len(FIELDS))).copy()
        shuffled,ids = intervene(x,group,'shuffle')
        np.testing.assert_array_equal(np.sort(ids),group)
        np.testing.assert_array_equal(shuffled[...,0],ids)
        self.assertEqual(ids[0,0,0],0)
        limited,short = intervene(x,group,'short')
        self.assertFalse(short[:,:,:6].any())
        np.testing.assert_array_equal(limited[:,:,6:],x[:,:,6:])
        masked,_ = intervene(x,group,'at_event')
        self.assertFalse(masked[...,FIELDS.index('growth')].any())
        np.testing.assert_array_equal(masked[...,FIELDS.index('age')],group)
        self.assertFalse(intervene(x,group,'empty')[0].any())

    def test_selects_new_candidate_by_validation_only(self):
        truth = np.array([0,1])
        pred = {k:np.full((3,2),.5) for k in MODES}
        pred['reference'] = np.array([[.1,.9]])
        pred['hypergraph'] = np.array([[.2,.8]])
        self.assertEqual(choose(pred,truth)[0],'hypergraph')


if __name__=='__main__':
    unittest.main()
