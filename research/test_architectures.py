"""Synthetic checks for the causal projection and multi-state prediction."""
import unittest
from unittest.mock import patch

import numpy as np
import torch

from architectures import PairNetwork, path_loss, rollout, transform, transitions
from pairs import relations
from training import device_for


class ArchitectureTests(unittest.TestCase):
    def test_frozen_relations(self):
        t = np.array([[11,20,51],[13,0,50],[0,22,0],[0,0,10],[0,0,0]])
        r = relations(t,np.array([4,2,1]),50)
        self.assertAlmostEqual(r[0,1,3],.5)
        self.assertAlmostEqual(r[1,0,2],1/np.sqrt(2))
        self.assertEqual(r[0,1,-1],1)
        self.assertEqual(r[1,0,-1],-1)
        self.assertEqual(r[1,2,0],1)
        self.assertEqual(r[1,2,1],0)
        self.assertEqual(r[1,4,0],0)
        t[:2,2] = [120,100]
        np.testing.assert_equal(r,relations(t,np.array([4,2,1]),50))
        np.testing.assert_equal(r.diagonal(axis1=0,axis2=1),0)

    def test_transition_rollout_and_objective(self):
        z = torch.zeros((3,11),requires_grad=True)
        p = rollout(z)
        m = transitions(z)
        torch.testing.assert_close(m.sum(-1),torch.ones_like(m[...,0]))
        torch.testing.assert_close(p.sum(-1),torch.ones_like(p[...,0]))
        torch.testing.assert_close(p[0,1],torch.tensor([1/9,1/9+1/6,1/9+1/6+1/3]))
        self.assertTrue((p[...,2].diff(dim=1)>=0).all())
        y = torch.tensor([[0,1,2],[2,2,2],[1,1,1]])
        loss = path_loss(z,y)
        self.assertAlmostEqual(loss.item(),(4*np.log(3)+3*np.log(2))/9,places=6)
        loss.backward()
        self.assertTrue(torch.isfinite(z.grad).all())

    def test_pair_controls(self):
        torch.manual_seed(10)
        a = torch.rand(3,5,5,8)
        x = [torch.rand(3,4),torch.rand(3,5,2),torch.rand(3,5,6,3),torch.rand(3,5,6,4,3)]
        b = torch.tensor(transform(a.numpy(),'permuted'))
        np.testing.assert_equal(transform(a.numpy(),'untimed')[...,4:],0)
        pooled = PairNetwork('pooled',4)
        torch.testing.assert_close(pooled(*x,a),pooled(*x,b))
        net = PairNetwork('pairs',4)
        idx = [2,4,1,0,3]
        # Reindex both nodes and their relations, holding the global summary fixed.
        torch.testing.assert_close(net(*x,a), net(x[0],*(v[:,idx] for v in x[1:]),a[:,idx][:,:,idx]))
        self.assertFalse(torch.equal(net(*x,a),net(*x,b)))

    def test_cuda_missing_is_explicit(self):
        with patch('torch.cuda.is_available',return_value=False):
            with self.assertRaisesRegex(RuntimeError,'CUDA unavailable'):
                device_for('cuda')
        self.assertEqual(device_for('cpu'),torch.device('cpu'))


if __name__=='__main__':
    unittest.main()
