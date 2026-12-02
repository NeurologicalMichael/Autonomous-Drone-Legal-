"""Generate a bounded INAV mission from supplied coordinates, without device I/O."""
import json,math,argparse
from pathlib import Path
def number(x,label):
 if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x):raise ValueError(label+' must be a finite number')
 return x
def coordinates(w):
 lat=number(w.get('latitude_deg'),'latitude');lon=number(w.get('longitude_deg'),'longitude')
 if not -90<=lat<=90 or not -180<=lon<=180:raise ValueError('coordinate out of range')
 return lat,lon
def distance(a,b):
 p,q=map(math.radians,(a[0],b[0]));dp=q-p;dl=math.radians(b[1]-a[1]);h=math.sin(dp/2)**2+math.cos(p)*math.cos(q)*math.sin(dl/2)**2
 return 6371000*2*math.asin(min(1,math.sqrt(h)))
def compile_mission(data):
 home=coordinates(data['home']);rows=data['waypoints'];rth=number(data['rth_altitude_m'],'RTH altitude')
 if not 5<=rth<=20:raise ValueError('initial RTH altitude must be 5..20 m and reviewed against obstacles')
 if not 1<=len(rows)<=10:raise ValueError('initial mission requires 1..10 waypoints')
 out=['# GENERATED: physical acceptance, local airspace and obstacle review still required.','wp reset',f'set nav_rth_altitude = {round(rth*100)}']
 last=home;path=0;max_alt=0
 for i,w in enumerate(rows):
  point=coordinates(w);alt=number(w.get('altitude_m_relative_home'),'altitude');speed=number(w.get('speed_m_s',1),'speed')
  if distance(home,point)>100:raise ValueError('all initial waypoints must be within 100 m of specified home')
  if not 5<=alt<=20 or not .5<=speed<=1:raise ValueError('initial altitude 5..20 m, speed 0.5..1 m/s')
  path+=distance(last,point);last=point;max_alt=max(max_alt,alt)
  out.append(f'wp {i} 1 {round(point[0]*1e7)} {round(point[1]*1e7)} {round(alt*100)} {round(speed*100)} 0 0 0')
 path+=distance(last,home)
 if path>300:raise ValueError('initial mission total horizontal path must be <=300 m including return')
 if rth<max_alt:raise ValueError('RTH floor must be >= highest waypoint altitude')
 # INAV RTH action: p1=1 requests landing; final flag 0xA5=165.
 out.extend([f'wp {len(rows)} 4 0 0 0 1 0 0 165','wp save','wp','# Confirm mission in Configurator; this script does not arm or send anything.'])
 return '\n'.join(out)+'\n',{'distance_m':round(path,2),'radius_limit_m':100,'waypoints':len(rows),'ending':'RTH with landing request','home_coordinate_is_plan_reference':'Actual home is established by INAV on arming; verify it matches this plan.'}
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args();out,report=compile_mission(json.loads(a.input.read_text()))
 a.output.write_text(out);a.output.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
