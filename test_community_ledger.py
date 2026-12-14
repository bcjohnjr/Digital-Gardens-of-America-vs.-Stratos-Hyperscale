import unittest,json
import community_ledger as cl
class TestCommunityLedger(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.o=cl.run()
 def test_gross(self):self.assertAlmostEqual(self.o['gross_mt_y'],2.2147256495943592,places=7)
 def test_full(self):self.assertAlmostEqual(self.o['main'][0]['net_t_per_trillion'],-34.8356,places=3)
 def test_no_seaweed(self):self.assertAlmostEqual(self.o['main'][2]['net_t_per_trillion'],-5.3783,places=3)
 def test_restrictive(self):self.assertAlmostEqual(self.o['main'][3]['net_t_per_trillion'],13.9984,places=3)
 def test_no_credit(self):self.assertAlmostEqual(self.o['main'][4]['net_t_per_trillion'],67.00757,places=3)
 def test_uncertainty(self):
  for z in self.o['credit_sensitivity']:self.assertAlmostEqual(z['net_mt_y'],z['gross_mt_y']+z['additional_program_mt_y']-z['credit_mt_y'])
 def test_common_benchmark(self):
  a,b=self.o['benchmark'][:2];self.assertAlmostEqual(a['t_per_trillion']/b['t_per_trillion'],6.25)
 def test_orbital_grid(self):
  v=[z for z in self.o['orbital_sensitivity'] if z['scenario']=='central' and z['spacecraft_kgco2e_kg']==15 and z['relative_output_multiplier']==1];self.assertLess(v[0]['t_per_trillion'],v[1]['t_per_trillion']);self.assertLess(v[1]['t_per_trillion'],v[2]['t_per_trillion'])
if __name__=='__main__':unittest.main()
