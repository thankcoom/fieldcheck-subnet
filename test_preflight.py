from datetime import timedelta
from unittest import TestCase
from preflight import assess,public_link,DEADLINE

class Gate(TestCase):
    def setUp(self):
        self.now=DEADLINE-timedelta(days=3)
        self.meta=dict(network='test',netuid=45,active=True,
                       **{key:'https://github.com/demo/'+key for key in ('validator','miner','registration','weights')})
        self.data=dict(repository='https://github.com/demo/project',walkthrough='https://github.com/demo/clip',
                       observed_netuid=45,subnet_is_active=True,subnet_emission_enabled=True,
                       validator_uid=0,miner_uid=1,validator_permit=True,accepted_responses=100,
                       evidence_checked_at=self.now.isoformat(),registration_block=10,
                       activation_block=20,weights_block=30,observation_block=40)
    def test_manual_review_only(self):
        out=assess(self.meta,self.data,self.now)
        self.assertEqual(out['status'],'MANUAL_REVIEW')
        self.assertFalse(out['network_checked'])
    def test_missing(self):
        self.assertEqual(assess({}, {}, self.now)['status'],'HOLD')
    def test_deadline(self):
        self.assertEqual(assess(self.meta,self.data,DEADLINE)['status'],'HOLD')
    def test_ambiguous_time(self):
        self.assertRaises(ValueError,assess,self.meta,self.data,self.now.replace(tzinfo=None))
    def test_reject_bad_metadata(self):
        for change in [dict(active=1),dict(network='local'),dict(netuid=0),dict(netuid=65536),dict(netuid=True)]:
            self.assertEqual(assess({**self.meta,**change},self.data,self.now)['status'],'HOLD')
    def test_conflicting_observations(self):
        for change in [dict(miner_uid=0),dict(validator_uid=False),dict(observed_netuid=46),
                       dict(validator_permit=False),dict(accepted_responses=0),dict(observation_block=22),
                       dict(subnet_is_active=False),dict(activation_block='unknown'),
                       dict(evidence_checked_at=DEADLINE.isoformat())]:
            self.assertEqual(assess(self.meta,{**self.data,**change},self.now)['status'],'HOLD')
    def test_emissions_not_equivalent_to_activation(self):
        out=assess(self.meta,dict(self.data,subnet_emission_enabled=False),self.now)
        self.assertTrue(out['notes'])
        self.assertEqual(out['status'],'MANUAL_REVIEW')
    def test_outdated(self):
        out=assess(self.meta,self.data,self.now+timedelta(days=2))
        self.assertTrue(out['notes'])
    def test_url_syntax(self):
        for url in ['http://github.com','https://localhost','https://10.0.0.1/a','https://[::1]/',
                    'https://example.org','https://sub.example.net','https://bad:port/',
                    'https://placeholder'+chr(64)+'github.com','https://site.com?a=private','file:///tmp','https://[']:
            self.assertFalse(public_link(url),url)
        self.assertTrue(public_link('https://github.com/demo/project#readme'))
