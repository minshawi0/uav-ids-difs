import unittest
from score import *

class Tests(unittest.TestCase):
    def setUp(self):
        self.r=reference(Path('reference.csv'))
        self.data=pd.DataFrame([['AP','BIM','all','Initial','run','model','cohort','protocol',str(i),a,b]
            for i,(a,b) in enumerate([(1,1),(1,0),(1,1),(0,1),(0,0)])],columns=FIELDS)
    def test_denominator(self):
        x=score(self.r,self.data)
        self.assertEqual(x.local_asr_pct.isna().sum(),35)
        row=x.dropna(subset=['run_id']).iloc[0]
        self.assertAlmostEqual(row.local_asr_pct,100/3)
        self.assertAlmostEqual(row.local_robust_pct,200/3)
        self.assertAlmostEqual(row.local_clean_pct,60)
        self.assertEqual(row.new_errors_n,1)
    def test_duplicate(self):
        with self.assertRaises(ValueError):score(self.r,pd.concat([self.data,self.data]))
    def test_invalid(self):
        for k,v in [('clean_correct',0),('family','invalid'),('evaluated_correct',2),('sample_id','')]:
            with self.assertRaises(ValueError):score(self.r,self.data.assign(**{k:v}))
    def test_mixing(self):
        for k in META:
            x=self.data.copy()
            x.loc[0,k]='different'
            with self.assertRaises(ValueError):score(self.r,x)
    def test_published(self):
        c=comparisons(self.r)
        self.assertEqual(len(c),18)
        self.assertEqual((c.robust_change_pp>0).sum(),17)
        self.assertAlmostEqual(c.robust_change_pp.min(),-5.61)
        self.assertAlmostEqual(c.clean_change_pp.min(),-24.58)
if __name__=='__main__':unittest.main()
