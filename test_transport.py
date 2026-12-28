from importlib.util import find_spec
from types import SimpleNamespace as Obj
from unittest import TestCase,skipUnless
from unittest.mock import Mock,patch
import json
from transport import (VERSION,MAX_BYTES,decode,encode,respond,read_test_directory,
                       sdk_snapshot,directory,exchange,Peer)
from example_validator import demo
from league import prepare,challenge

class TransportTests(TestCase):
    def setUp(self):
        self.rows,self.truth=challenge(300,'one drift')
        self.task=prepare('local-300',self.rows,self.truth,77)[0]
        self.payload=encode(dict(self.task,version=VERSION,uid=7))
        self.graph=Obj(netuid=42,neurons=[Obj(uid=1,hotkey="A",active=True),
                                           Obj(uid=2,hotkey="B",active=False)])
    def test_real_subprocess(self):
        r=demo()
        self.assertEqual(r['records'],100)
        self.assertEqual(r['accuracy'],0.93)
    def test_memory_equals_process(self):
        self.assertEqual(demo(),demo(lambda p,d:respond(d,p.uid)))
    def test_testnet_only(self):
        mock=Mock(network='finney')
        self.assertRaises(ValueError,read_test_directory,mock,42)
        mock.subnets.metagraph.assert_not_called()
    def test_read_fixture(self):
        mock=Mock(network='test')
        mock.subnets.metagraph.return_value=self.graph
        self.assertEqual(read_test_directory(mock,42),{1:Peer(1,'A')})
        mock.subnets.metagraph.assert_called_once_with(netuid=42)
    def test_reject_changed_subnet(self):
        self.assertRaises(ValueError,directory,self.graph,22)
    def test_hotkey_collision(self):
        self.graph.neurons[1].hotkey='A'
        self.assertRaises(ValueError,directory,self.graph,42)
    def test_uid_collision(self):
        self.graph.neurons[1].uid=1
        self.assertRaises(ValueError,directory,self.graph,42)
    def test_wrong_peer(self):
        self.assertRaises(ValueError,respond,self.payload,8)
    def test_reject_tampered_responder(self):
        def tamper(peer,body):
            return encode(dict(decode(respond(body,peer.uid)),uid=4))
        self.assertRaises(ValueError,demo,tamper)
    def test_reject_unexpected_targets(self):
        self.task['rows'][0]['truth']='gap'
        self.assertRaises(ValueError,respond,encode(dict(self.task,version=VERSION,uid=7)),7)
    def test_nonfinite_and_wrong_numeric_types(self):
        for value in (float('nan'),float('inf'),False,'hot',1e8):
            self.task['rows'][0]['reading']=value
            blob=json.dumps(dict(self.task,version=VERSION,uid=7)).encode()
            self.assertRaises(ValueError,respond,blob,7)
    def test_reject_duplicate_fields(self):
        self.assertRaises(ValueError,decode,b'{"version":"fieldcheck/1","version":"fieldcheck/1"}')
    def test_version_and_size(self):
        for payload in (b'',b' '* (MAX_BYTES+1),b'{"version":"v2"}',b'[]'):
            self.assertRaises(ValueError,decode,payload)
    def test_bad_reference_count(self):
        self.task['rows'][0]['references']=[4,8]
        self.assertRaises(ValueError,respond,encode(dict(self.task,version=VERSION,uid=7)),7)

@skipUnless(find_spec('bittensor') is not None,'optional SDK 11.3.18 unavailable')
class SDKTests(TestCase):
    def test_real_typed_graph_local_exchange(self):
        from sdk_demo import demo as sdk_demo
        r=sdk_demo()
        self.assertEqual(r['macro_f1'],demo()['macro_f1'])
        self.assertFalse(r['live_network'])
    def test_sdk_type_gate(self):
        self.assertRaises(ValueError,sdk_snapshot,Obj(netuid=1),1)
    def test_cold_client_signature(self):
        import bittensor as bt
        with patch('socket.socket.connect',side_effect=AssertionError('offline only')), \
             patch('socket.getaddrinfo',side_effect=AssertionError('offline only')):
            client=bt.Subtensor(network='test')
            self.assertEqual(client.network,'test')
            self.assertTrue(callable(client.subnets.metagraph))
