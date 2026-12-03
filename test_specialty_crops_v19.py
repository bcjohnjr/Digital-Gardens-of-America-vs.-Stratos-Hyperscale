import unittest
from specialty_crops_v19 import run,calc,CROPS,SITES
class TestCrops(unittest.TestCase):
 def test_no_double_count(self):
  for a,b in zip(CROPS,calc()):self.assertAlmostEqual(b['fresh_sold_kg']+b['dried_sold_kg']/a['recovery'],a['area_m2']*a['fresh_kg_m2'])
 def test_ledger(self):
  r=run(); self.assertAlmostEqual(r['scenarios']['central']['annual_net_usd'],sum(x['net_usd'] for x in r['rows_per_site'])*SITES)
 def test_honey(self):self.assertEqual(run()['annual_honey_lb'],11160)
 def test_sensitivity(self):
  r=run()['scenarios'];self.assertLess(r['low']['annual_net_usd'],r['central']['annual_net_usd']);self.assertGreater(r['high']['annual_net_usd'],r['central']['annual_net_usd'])
 def test_heat(self):self.assertGreater(run()['scenarios']['central']['annual_dryer_heat_mwh'],0)
if __name__=='__main__':unittest.main()
