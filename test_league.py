import json
import unittest
from league import challenge,prepare,verify,run,allocate,group_outputs,MAX_BYTES
from miner import reply

class League(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out=run(seeds=range(300,303))
    def setUp(self):
        rows,self.truth=challenge(300,'one drift')
        self.task,self.lookup=prepare('trial-0',rows,self.truth,99)
        self.good=reply(self.task,'median')
    def check(self,answer):
        return verify(json.dumps(answer).encode(),'trial-0',self.lookup,self.truth)
    def test_no_targets_on_wire(self):
        self.assertEqual(set(self.task),{'round','rows'})
        self.assertEqual(set(self.task['rows'][0]),{'references','reading','id','unit'})
        self.assertTrue(set(self.lookup).isdisjoint(self.truth))
    def test_cross_peer_replay(self):
        rows,t=challenge(300,'one drift')
        task,_=prepare('trial-0',rows,t,100)
        self.assertRaises(ValueError,self.check,reply(task,'median'))
    def test_wrong_round(self):
        self.assertRaises(ValueError,self.check,dict(self.good,round='stale'))
    def test_malformed(self):
        for answer in (None,{'round':'trial-0','answers':False},dict(self.good,extra=3)):
            self.assertRaises(ValueError,self.check,answer)
        self.assertRaises(ValueError,verify,b' '* (MAX_BYTES+1),'trial-0',self.lookup,self.truth)
    def test_duplicate(self):
        self.good['answers'][0]=self.good['answers'][1]
        self.assertRaises(ValueError,self.check,self.good)
    def test_order_invariance(self):
        original=self.check(self.good)
        self.good['answers'].reverse()
        self.assertEqual(original,self.check(self.good))
    def test_skip_gets_no_share(self):
        self.assertEqual(self.out['metrics']['skip']['accepted'],0)
        self.assertEqual(self.out['shares']['skip'],0)
    def test_budget(self):
        self.assertAlmostEqual(sum(self.out['shares'].values()),1)
        self.assertTrue(all(0<=x<=1 for x in self.out['shares'].values()))
    def test_no_advantage_no_award(self):
        simple=run([300],('range','majority'))
        self.assertEqual(sum(simple['shares'].values()),0)
    def test_clones_share_one_budget(self):
        base=run(range(300,303),('majority','range','single','median'))
        group=sum(self.out['shares'][m] for m in ('median','clone','near'))
        self.assertAlmostEqual(base['shares']['median'],group)
    def test_group_boundary(self):
        metrics={m:dict(accepted=1,rounds=1,utility=1) for m in 'abc'}
        groups=group_outputs(metrics,{'a':'0'*200,'b':'0'*199+'1','c':'0'*198+'11'})
        self.assertEqual(groups,{'a':['a','b'],'c':['c']})
    def test_correlation_cost(self):
        m=self.out['metrics']['median']['scenarios']
        self.assertGreater(m['one drift'],m['two drift'])
    def test_deterministic_reexecution(self):
        self.assertEqual(self.out,run(range(300,303)))
    def test_missing_control_stops_allocation(self):
        metrics={name:dict(values) for name,values in self.out['metrics'].items()}
        metrics['range']['accepted']=0
        self.assertEqual(sum(allocate(metrics,self.out['groups']).values()),0)
    def test_validated_artifact(self):
        from presentation import present
        page=present(run())
        self.assertEqual(page.count('<tr data-peer='),210)
        self.assertNotIn('LEAGUE_ROWS',page)
        self.assertIn('62.90%',page)
        self.assertIn('Incomplete batch',page)
