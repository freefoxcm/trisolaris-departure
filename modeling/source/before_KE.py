from pathlib import Path
from mathutils import Vector,Matrix
from math import radians
import os,sys,json,bpy as b
s=b.context.scene;objects=b.data.objects;S=5000.
import sys
def proof(n,v,target,label,roll=0,width=None,frame=820):
 s.frame_set(frame)
 o=objects['Radar.%d'%n].parent
 for obj in s.objects:
  if obj.type=='MESH' and obj.parent:obj.visible_camera=obj==o or obj.parent==o
 cam=b.data.cameras.new('KC proof');ob=objects.new('KC proof',cam);s.collection.objects.link(ob);s.camera=ob
 cam.clip_start=100;cam.clip_end=1.5e8;cam.sensor_width=36;cam.sensor_fit='HORIZONTAL'
 cam.dof.use_dof=False;ob.rotation_mode='QUATERNION'
 vec=Vector(v);ctr=Vector(target)
 ob.location=o.matrix_world.translation+vec*S
 ob.rotation_quaternion=((ctr-vec).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(radians(roll),3,'Z')).to_quaternion()
 b.context.view_layer.update()
 pts=[]
 for item in [o]+[ch for ch in o.children if ch.type=='MESH']:
  a=np.empty(len(item.data.vertices)*3,np.float32);item.data.vertices.foreach_get('co',a)
  pts.append((a.reshape((-1,3))@np.array(item.matrix_world.to_3x3()).T+np.array(item.matrix_world.translation)-np.array(ob.location))@np.array(ob.rotation_quaternion.to_matrix()))
 local=np.concatenate(pts);uv=-local[:,:2]/local[:,2:]
 mn=uv.min(0);mx=uv.max(0);cn=(mn+mx)/2
 scale=min(.918/(mx[0]-mn[0]),.492/(mx[1]-mn[1]))
 if width:scale=(vec-ctr).length/width;cn=(0,0)
 cam.lens=scale*36;cam.shift_x=cn[0]*scale;cam.shift_y=cn[1]*scale
 if label=='Side':
  cam.type='ORTHO';cam.ortho_scale=S*514;cam.shift_x=0;cam.shift_y=0
 out=('KE-test-' if quick else 'KD-')+label+str(n)+'.png'
 Path(out[:-4]+'.json').write_text(json.dumps(dict(frame=frame,eye=v,target=target,roll=roll,focusWidth=width,lens=cam.lens,shift=[cam.shift_x,cam.shift_y]),indent=2))
 s.render.filepath=os.path.abspath(out)
 print('FRAMING',out,round(cam.lens,3),flush=True)
 b.ops.render.render(write_still=True)
 objects.remove(ob,do_unlink=True);b.data.cameras.remove(cam)
import numpy as np
quick='quick' in sys.argv
s.render.use_motion_blur=False;s.render.resolution_percentage=65 if quick else 100;s.cycles.samples=6 if quick else 32
s.render.use_persistent_data=True

s.cycles.device='CPU';s.cycles.samples=18
proof(20,(800,33,0),(0,33,0),'Side')
