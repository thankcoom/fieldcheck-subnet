import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace as Obj
from unittest import TestCase
from unittest.mock import Mock,call
from testnet_read import ENDPOINT,FIELDS,snapshot

class ReadOnlyTest(TestCase):
    def setUp(self):
        self.c=Mock(network='test',endpoint=ENDPOINT,finalized_block=120)
        self.price=Obj(netuid=0,rao=1000000001)
        self.c.at.return_value.subnets.subnet_registration_cost.return_value=self.price
        self.c.query.side_effect=[0,720,1000000000,810,1798468860000]
    def test_pinned_reads(self):
        row=snapshot(self.c)
        self.assertEqual(row['registration_cost_test_tao'],'1.000000001')
        self.assertEqual(row['activation_delay_blocks'],0)
        self.c.at.assert_called_once_with(120)
        self.assertEqual(self.c.query.call_args_list,
           [call(('SubtensorModule',key),block=120) for key in FIELDS]+[call(('Timestamp','Now'),block=120)])
        self.c.execute.assert_not_called()
        self.c.submit_call.assert_not_called()
    def test_refuse_mainnet(self):
        self.c.network='finney'
        self.assertRaises(ValueError,snapshot,self.c)
        self.c.at.assert_not_called()
    def test_refuse_custom_endpoint(self):
        self.c.endpoint='ws://localhost:9944'
        self.assertRaises(ValueError,snapshot,self.c)
        self.c.at.assert_not_called()
    def test_bad_block(self):
        for value in (None,True,0,-1):
            self.c.finalized_block=value
            self.assertRaises(ValueError,snapshot,self.c)
    def test_bad_currency(self):
        self.price.netuid=4
        self.assertRaises(ValueError,snapshot,self.c)
    def test_negative_cost(self):
        self.price.rao=-1
        self.assertRaises(ValueError,snapshot,self.c)
    def test_missing_value_aborts(self):
        self.c.query.side_effect=[None]
        self.assertRaises(ValueError,snapshot,self.c)
    def test_no_network_default(self):
        p=subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('testnet_read.py'))],
                         capture_output=True,text=True,check=True,timeout=4)
        self.assertIn('Offline by default',p.stderr)
        self.assertEqual(p.stdout,'')
    def test_archived_observation_consistency(self):
        from decimal import Decimal
        r=json.loads(Path(__file__).with_name('testnet-observation.json').read_text())
        self.assertEqual(r['endpoint'],ENDPOINT)
        self.assertEqual(Decimal(r['registration_cost_test_tao'])*10**9,r['registration_cost_rao'])
        self.assertGreaterEqual(r['registration_cost_rao'],r['minimum_registration_rao'])
        self.assertLessEqual(r['block_time_utc'],r['read_at_utc'])
