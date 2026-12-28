import unittest
from verify import readiness,verify

class Reproduction(unittest.TestCase):
    def test_artifacts(self):
        from contextlib import redirect_stdout
        from io import StringIO
        with redirect_stdout(StringIO()):
            verify()
    def test_localnet_rejected(self):
        self.assertIn("Need the public Bittensor test network",readiness(dict(network="local",netuid=1)))
    def test_invalid_ids(self):
        for value in (True,0,-1,'42',None,0.5):
            self.assertTrue(any('NetUID' in s for s in readiness({'netuid':value})))
    def test_no_self_certification(self):
        self.assertEqual(len(readiness(dict(network='test',netuid=100,active=True))),4)
