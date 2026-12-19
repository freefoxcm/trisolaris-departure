from mathutils import Vector as V,Matrix
import bpy as b,json,math
from math import radians,cos,sin,pi
from pathlib import Path
D=Path(__file__).resolve().parent
roster=json.loads((D.parent/'R10-roster.json').read_text(encoding='utf8'))['active']
origin={k:V(v['offsetKm'])/5 for k,v in roster.items()}
# cuts, lens in mm, eye & focus relative to ship, roll and f-stop
cuts=[
(1,180,'01','交班',43,(79.25,439.30,31.78),(82.05,440.36,31.68),(84.4,446.26,31.27),(84.68,446.59,31.28),0,1.65),
(181,390,'01','舷侧',44,(728,1110,-314),(780,814,-277),(78,784,-96),(60,622,-63),-6,5.6),
(391,600,'05','羽翼',36,(299,-266,176),(347,-194,180),(9,-22,-13),(9,-32,-16),5,5.6),
(601,810,'22','点火',46,(203,-236,99),(246,-135,82),(6,-17,0),(7,4,0),-8,4.0),
(811,1020,'27','传讯',26,(300,-621,147),(441,-517,162),(-5,0,-57),(-17,0,-60),-6,4.5),
(1021,1230,'24','远行',39,(662,-1310,669),(969,-1120,771),(9,-195,-41),(1,-148,-29),4,5.6),
(1231,1440,'01','离泊',41,(490,-776,254),(708,-1090,396),(50,104,29),(28,184,28),-3,4.5),
(1441,1800,'01','启航',28,(0,0,0),(0,0,0),(0,440,0),(0,440,0),0,6.3)]
def pose(j,u):
 start,end,k,label,lens,e0,e1,t0,t1,roll,stop=cuts[j]
 t=u+.045*sin(pi*u)
 eye=origin[k]+V(e0).lerp(V(e1),t);aim=origin[k]+V(t0).lerp(V(t1),t);sx=sy=0
 if j==7:
  a=radians(-41-22*t);e=radians(14+9*t)
  eye=aim+V((cos(e)*cos(a),cos(e)*sin(a),sin(e)))*(3270+1630*(t+.13*sin(t*pi)))
  sx=.086-.011*t;sy=-.014;roll=-6.5+2.5*t;lens=31.5
 rot=((aim-eye).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(radians(roll),3,'Z')).to_quaternion()
 return eye,rot,lens,(aim-eye).length,sx,sy
def install(s):
 s.timeline_markers.clear();s.frame_start=1;s.frame_end=1800;s.render.fps=60;s.render.fps_base=1
 g=b.data.collections.new('00 · 摄影机 / 连续跟焦');s.collection.children.link(g)
 cams=[]
 for j,(start,end,key,label,lens,e0,e1,t0,t1,roll,stop) in enumerate(cuts):
  name='%02d · '%(j+1)+label
  c=b.data.cameras.new(name);a=b.data.objects.new(name,c);g.objects.link(a)
  c.sensor_width=36;c.sensor_fit='HORIZONTAL';c.clip_end=9e7;c.clip_start=.045 if j==0 else .8
  c.dof.use_dof=True;c.dof.aperture_blades=9;c.dof.aperture_fstop=stop;a.rotation_mode='QUATERNION'
  for f in range(start-1,end+2):
   a.location,a.rotation_quaternion,c.lens,c.dof.focus_distance,c.shift_x,c.shift_y=pose(j,(f-start)/(end-start))
   for prop in ['location','rotation_quaternion']:a.keyframe_insert(prop,frame=f)
   c.dof.keyframe_insert('focus_distance',frame=f)
   if j==7:
    for prop in ['shift_x','shift_y']:c.keyframe_insert(prop,frame=f)
  s.timeline_markers.new(name,frame=start).camera=a;cams.append(a)
 s.camera=cams[0];s.frame_set(1)
 return cams
