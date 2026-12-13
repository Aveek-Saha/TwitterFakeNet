"""Synthetic checks for monthly snapshots, follow directions and separation of inputs."""
import unittest

import numpy as np
import torch
from scipy import sparse

from diffusion import (BLOCKS, DAY, follow_filters, follow_metadata, group_stats,
                       partition_recent, propagate, rewire, roll_history)
from follow_graph import internal_graph, public_graph
from follow_lists import parse
from network_models import HISTORY, context


class NetworkTest(unittest.TestCase):
    def test_list_boundaries_and_large_ids(self):
        owner = 2**57+3
        n,target = parse(f'{owner},22, 22\n{owner+1}'.encode(),owner)
        self.assertEqual(n,4)
        self.assertEqual(target.tolist(),[22,owner+1])
        self.assertEqual(parse(b'',owner)[0],0)
        with self.assertRaises(ValueError):
            parse(b'22 unknown',owner)
        nodes,a = internal_graph(np.array([owner,22,33]),np.array([0,2,2,4]),
                                 np.array([22,owner+1,44,55]),np.array([22,44,77]))
        self.assertEqual(nodes.tolist(),[owner,22,33,44,77])
        self.assertEqual(a.nonzero()[0].tolist(),[0,2])
        self.assertEqual(a.indices.tolist(),[1,3])
        flags,degree = follow_metadata(a,np.array([2,0,2]),np.arange(5)[None])
        self.assertEqual(flags[0,1].tolist(),[True,False,True])
        self.assertEqual(flags[0,3].tolist(),[False,False,True])
        np.testing.assert_allclose(degree[0,0],np.log1p([2,1,0]))

    def test_direction_and_query_order(self):
        a = sparse.csr_matrix([[0,1,0,1,0],[1,0,0,0,0],[1,0,0,0,0]],dtype='f')
        q = np.array([[3,1,2,4,0],[0,1,2,3,4]])
        features = propagate(follow_filters(a,q),np.arange(1,6)[:,None],3)
        np.testing.assert_allclose(features[1,0],[3,2.5,2,2])
        np.testing.assert_allclose(features[0,0],[0,1,0,1])
        np.testing.assert_allclose(features[0],features[1,q[0]])
        shuffled = rewire(a)
        for axis in (0,1):
            np.testing.assert_array_equal(a.sum(axis),shuffled.sum(axis))
        self.assertFalse(np.array_equal(a.toarray(),shuffled.toarray()))

    def test_month_cutoff_recent_window_and_unknown_members(self):
        cut = 100*DAY
        t = np.array([1,cut-60*DAY,cut-1,cut,cut+1])
        u = np.array([0,1,2,3,1])
        s = np.array([0,1,1,1,2])
        x,a = roll_history(t,u,s,5,cut)
        before,b = roll_history(t[:3],u[:3],s[:3],5,cut)
        np.testing.assert_array_equal(x,before)
        np.testing.assert_array_equal(a.toarray(),b.toarray())
        labels = partition_recent(t,u,s,cut,5)
        self.assertEqual(labels.tolist(),[-1,0,0,-1,-1])
        query = np.arange(5)[None]
        stats = group_stats(x,labels,query)
        np.testing.assert_allclose(stats[0,1,:9],x[1:3].mean(0))
        np.testing.assert_allclose(stats[0,1,-4:],[1,np.log(3),2,1])
        self.assertFalse(stats[0,0,:-1].any())
        empty,_ = roll_history(t,u,s,5,0)
        self.assertFalse(group_stats(empty,np.full(5,-1),query).any())

    def test_historical_channels_exclude_snapshot(self):
        blocks = {k:torch.ones(2,5,v) for k,v in BLOCKS.items()}
        changed = {k:v if k in ('walk','community','local') else 99*v for k,v in blocks.items()}
        for mode in HISTORY:
            torch.testing.assert_close(context(blocks,mode),context(changed,mode))
        self.assertFalse(context(blocks,'blind').any())
        self.assertFalse(torch.equal(context(blocks,'follow'),context(changed,'follow')))
        changed['random'].fill_(5)
        self.assertFalse(torch.equal(context(changed,'follow'),context(changed,'random')))

    def test_release_pools_small_groups_and_suppresses_concentrated_links(self):
        labels = np.repeat([0,1,2,3],[25,25,2,1])
        a = sparse.lil_matrix((53,53))
        a[0,25:50] = 1
        a[25:30,:5] = 1
        view = public_graph(a.tocsr(),labels)
        self.assertEqual(view['links'],[[1,0,25]])
        self.assertEqual(view['nodes'][-1],[3,0])
