"""Negative mission input tests; synthetic coordinates are never issued for flight."""
import copy,unittest,json
from mission_compile import compile_mission
class MissionTests(unittest.TestCase):
 def setUp(self):self.m={'home':{'latitude_deg':1,'longitude_deg':2},'rth_altitude_m':15,'waypoints':[{'latitude_deg':1.0001,'longitude_deg':2,'altitude_m_relative_home':8,'speed_m_s':1}]}
 def test_encoding_and_terminal_rth(self):
  s,r=compile_mission(self.m);self.assertIn('wp 0 1 10001000 20000000 800 100 0 0 0',s);self.assertIn('wp 1 4 0 0 0 1 0 0 165',s);self.assertNotIn('arm',s.replace('# Confirm mission in Configurator; this script does not arm or send anything.',''))
 def test_missing_coordinates(self):
  self.m['home']['latitude_deg']=None
  with self.assertRaises(ValueError):compile_mission(self.m)
 def test_nan(self):
  self.m['waypoints'][0]['latitude_deg']=float('nan')
  with self.assertRaises(ValueError):compile_mission(self.m)
 def test_radius(self):
  self.m['waypoints'][0]['latitude_deg']=1.1
  with self.assertRaises(ValueError):compile_mission(self.m)
 def test_low_altitude(self):
  self.m['waypoints'][0]['altitude_m_relative_home']=1
  with self.assertRaises(ValueError):compile_mission(self.m)
 def test_excess_speed(self):
  self.m['waypoints'][0]['speed_m_s']=3
  with self.assertRaises(ValueError):compile_mission(self.m)
 def test_excess_path(self):
  a=copy.deepcopy(self.m['waypoints'][0]);b=copy.deepcopy(a);a['latitude_deg']=1.0008;b['latitude_deg']=.9992;self.m['waypoints']=[a,b,a]
  with self.assertRaises(ValueError):compile_mission(self.m)
 def test_rth_floor(self):
  self.m['rth_altitude_m']=5
  with self.assertRaises(ValueError):compile_mission(self.m)
if __name__=='__main__':unittest.main(verbosity=2)
