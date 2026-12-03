import math
import unittest
import lifecycle_model as lm
import orbital_model as om
class TestLifecycle(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=lm.run()
 def test_lifecycle_sum(self):
  for x in self.r['rows']:
   self.assertAlmostEqual(x['total_t_y'],sum(x[k] for k in ['energy_t_y','hardware_t_y','infrastructure_t_y','launch_t_y','ground_network_t_y','reentry_t_y','disposal_t_y']),places=6)
 def test_cohort(self):
  for x in self.r['rows']:self.assertAlmostEqual(x['t_per_trillion'],x['cohort_t']/x['cohort_tokens']*1e12)
 def test_matched_service(self):
  ref=self.r['rows'][0]['annual_tokens']
  for x in self.r['rows']:self.assertLess(abs(x['annual_tokens']/ref-1),.005)
 def test_four_year(self):
  x=self.r['launch'][1];self.assertEqual(x['life_y'],4);self.assertAlmostEqual(x['retired_mass_t_y'],x['mass_t']/4)
 def test_eclipse(self):
  p=lm.load('orbital_parameters.json');self.assertGreater(om.thermal(p,.35)['solar_m2'],om.thermal(p,0)['solar_m2']);self.assertGreater(om.thermal(p,.35)['battery_kwh'],0)
 def test_radiation(self):self.assertGreater(om.radiator(100,300,.9,110,2),om.radiator(100,340,.9,110,2))
 def test_noise(self):self.assertAlmostEqual(lm.level(60,60),63.0102999566)
 def test_heat(self):
  for x in self.r['heat']:self.assertAlmostEqual(x['delta_f'],1.8*x['delta_c'])
 def test_launch_annualization(self):
  x=self.r['launch'][1];self.assertEqual(x['launches_y'],x['launches_initial']/4)
 def test_propulsion(self):self.assertAlmostEqual(self.r['launch'][1]['launch_direct_co2_t'],1278000*2.75/1000)
 def test_no_negative_carbon(self):self.assertTrue(all(x['t_per_trillion']>0 for x in self.r['rows']))
 def test_gas_vs_dga(self):self.assertGreater(self.r['rows'][1]['t_per_trillion'],self.r['rows'][0]['t_per_trillion'])
if __name__=='__main__':unittest.main()
