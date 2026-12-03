import unittest
import timber_v19 as t
class TestTimber(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.r=t.run()
 def test_stock(self): self.assertAlmostEqual(self.r['stock_tco2'],self.r['dry_wood_t']*.5*44/12)
 def test_shell(self): self.assertAlmostEqual(self.r['annual_shell_saving_t'],(self.r['steel_shell_t']-self.r['hybrid_shell_t'])/20)
 def test_zero_eligible(self):
  for x in self.r['sensitivity']:
   if x['eligible']==0: self.assertAlmostEqual(x['compute_storage_adjusted_t_per_trillion'],self.r['compute_timber_only_t_per_trillion'])
 def test_ideal(self): self.assertAlmostEqual(self.r['ideal']['annualized_durable_t'],self.r['stock_tco2']/20)
 def test_no_additionality(self): self.assertTrue(all(x['annualized_durable_t']==0 for x in self.r['sensitivity'] if x['additionality']==0))
 def test_four_year(self): self.assertTrue(all(x['life_y']==4 for x in t.load('lifecycle_results.json')['rows']))
 def test_threshold(self): self.assertTrue(all(x['credit_fraction_threshold']>=0 for x in self.r['thresholds']))
if __name__=='__main__':unittest.main()
