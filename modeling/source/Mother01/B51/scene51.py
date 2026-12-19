from pathlib import Path
import sys,math,json,time,bpy as b
from mathutils import Vector as V,Quaternion,Matrix
from math import radians,sin,cos,pi
d=Path(__file__).resolve().parent
w=d.parents[1]/'work'/'B51'
s=b.context.scene;rd=s.render;cy=s.cycles
fleet='Keel' in __import__('pathlib').Path(b.data.filepath).name;tag='F' if fleet else 'M';v=Path(b.data.filepath).stem[-3:]
r=s.objects['Mothership']
ships={str(o['舰号']).zfill(2):o for o in r.parent.children if o.type=='MESH'}
args=sys.argv[sys.argv.index('--')+1:]
def val(v):
    try:return tuple(round(i,4) for i in v)
    except:return v
def look(a):return val(a.matrix_world.to_quaternion()@V((0,0,-1)))
def inspect():
    print(s.name,rd.engine,rd.resolution_x,rd.resolution_percentage,rd.fps,rd.use_motion_blur,rd.motion_blur_shutter,rd.use_compositing,cy.samples,cy.max_bounces,s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,rd.use_persistent_data)
    print('COMPOSITOR',[(n.name,n.type,[(i.name,val(i.default_value)) for i in n.inputs if hasattr(i,'default_value') and not i.is_linked][:6]) for n in s.compositing_node_group.nodes] if s.compositing_node_group else None)
    print('world',[(n.name,n.type) for n in s.world.node_tree.nodes])
    print('motion',r.parent.name, r.parent.animation_data is not None)
    for m in sorted(s.timeline_markers,key=lambda m:m.frame):
        s.frame_set(m.frame);c=m.camera;cd=c.data;f=cd.dof
        print('shot',m.name,m.frame,c.name,cd.lens,cd.sensor_width,f.use_dof,f.aperture_fstop,f.focus_distance,f.focus_object,val(c.matrix_world.translation),look(c),'target',val(c.matrix_world.translation+c.matrix_world.to_quaternion()@V((0,0,-f.focus_distance))),'root',val(r.matrix_world.translation))
    print('LIGHTS',len([o for o in s.objects if o.type=='LIGHT']))
    for o in s.objects:
        if o.type=='LIGHT' and (not o.parent or o.data.type=='SUN' or '检修' in o.name and o.parent==r):print(o.name,o.data.type,o.data.energy,val(o.data.color),val(o.location),look(o),o.hide_render)
    for k,o in sorted(ships.items()):print(k,o.name,val(o.matrix_world.translation),val(o.dimensions),val(o.rotation_euler))
    for k in ('01','06','08','02'):
        if k not in ships:continue
        o=ships[k]
        ex=[a for a in o.children_recursive if any(j in a.name for j in ('尾焰','推进','喷流','喷口','检修位','卷盘'))]
        for a in ex[:24]:
            print(a.name,a.type,val(o.matrix_world.inverted()@a.matrix_world.translation),val(a.dimensions),[m.name for m in a.data.materials][:6] if a.type=='MESH' else '')
    print('materials',[m.name for m in b.data.materials if any(j in m.name for j in ('尾焰','推进','喷流','喷口','等离子','焰心'))][:60])
if __name__=='__main__':inspect()
