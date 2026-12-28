import unittest
from fieldcheck import batch,submit,score,compare,inspect,report,Row,LABELS

class Lab(unittest.TestCase):
    def setUp(self):
        self.rows,self.truth=batch()
        self.answers=submit(self.rows,inspect)
    def test_class_balance(self):
        self.assertEqual([list(self.truth.values()).count(k) for k in LABELS],[24,4,4,4,4])
    def test_seed(self):
        self.assertEqual(batch(),batch(28))
        self.assertNotEqual(batch(),batch(29))
    def test_always_clean(self):
        r=score(self.truth,submit(self.rows,lambda row:'clean'))
        self.assertEqual(r['accuracy'],0.6)
        self.assertAlmostEqual(r['macro'],0.15)
    def test_identity(self):
        self.assertEqual(score(self.truth,self.answers[::-1])['macro'],1)
    def test_missing(self):
        self.assertRaises(ValueError,score,self.truth,self.answers[:-1])
    def test_duplicate(self):
        self.assertRaises(ValueError,score,self.truth,self.answers[:-1]+self.answers[:1])
    def test_bad_keys(self):
        for bad in [('invalid','unit'), (self.rows[0].key,'spurious'),(None,[]),('bad',),'']:
            self.assertRaises(ValueError,score,self.truth,[bad]+self.answers[1:])
    def test_missing_class(self):
        self.assertRaises(ValueError,score,{'one':'clean'},[('one','clean')])
    def test_seed_sweep(self):
        for n in range(100):
            rows,t=batch(n,size=51)
            self.assertEqual(score(t,submit(rows,inspect))['macro'],1)
    def test_size(self):
        for n in (0,9,5001,None,12.5):
            self.assertRaises(ValueError,batch,0,n)
    def test_reference_drift_exposes_blind_spot(self):
        biased=tuple(r._replace(reference_c=r.reference_c+5) for r in self.rows)
        self.assertLess(score(self.truth,submit(biased,inspect))['macro'],0.8)
    def test_report(self):
        page=report(self.rows,self.truth,compare(self.rows,self.truth),28)
        self.assertEqual(page.count('<tr data-tag='),40)
        self.assertEqual(page.count('<article>'),3)
        self.assertIn("40.0%",page)
        self.assertNotIn("ROW_LIST",page)
        self.assertNotIn('https://',page)
if __name__=='__main__':
    unittest.main()
