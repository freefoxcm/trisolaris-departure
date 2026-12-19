import sys, numpy as np
def preview(mode):
    quick=mode=='draft'
    s.frame_set(820)
    cam=b.data.cameras.new('LA inspection')
    ob=objects.new('LA inspection',cam)
    s.collection.objects.link(ob)
    s.camera=ob
    cam.clip_start=100
    cam.clip_end=1.5e8
    cam.sensor_width=36
    cam.sensor_fit='HORIZONTAL'
    cam.dof.use_dof=False
    ob.rotation_mode='QUATERNION'
    s.render.resolution_percentage=60 if quick else 100
    s.render.use_motion_blur=False
    s.cycles.samples=6 if quick else 36
    s.render.use_persistent_data=True
    s.render.image_settings.file_format='PNG'
    shots=[
      (6,(173,-227,87),(0,0,5),-10,'Aft',0),
      (7,(168,244,126),(0,1,4),-5,'Bow',0),
      (8,(152,121,118),(2,0,13),-8,'Detail',82),
      (15,(103,-12,304),(0,0,5),-2,'Deck',0),
      (16,(-135,-220,153),(0,0,5),4,'Port',0),
      (17,(146,135,57),(0,0,4),-5,'Low',0)]
    for n,eye,at,roll,label,width in shots[:(3 if quick or mode=='before' else 6)]:
        ship=vessels[n-1]
        for obj in s.objects:
            if obj.type=='MESH' and obj.parent:obj.visible_camera=obj==ship
        vec=Vector(eye)
        target=axes(n-1)@Vector(at)
        ob.location=ship.matrix_world.translation+vec*S
        ob.rotation_quaternion=((target-vec).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(radians(roll),3,'Z')).to_quaternion()
        b.context.view_layer.update()
        v=ship.data.vertices
        pts=np.empty(len(v)*3,np.float32)
        v.foreach_get('co',pts)
        local=(pts.reshape((-1,3))@np.array(ship.matrix_world.to_3x3()).T+np.array(ship.matrix_world.translation)-np.array(ob.location))@np.array(ob.rotation_quaternion.to_matrix())
        uv=-local[:,:2]/local[:,2:]
        mn=uv.min(0)
        mx=uv.max(0)
        ctr=(mn+mx)/2
        scale=min(.906/(mx[0]-mn[0]),.475/(mx[1]-mn[1]))
        if width:scale=(vec-target).length/width;ctr=(0,0)
        label=label+('%02d'%n)
        path=Path('LA-'+label+'.json')
        if mode=='before':
            info=json.loads(path.read_text())
            cam.lens=info['lens']
            cam.shift_x,cam.shift_y=info['shift']
        else:
            cam.lens=scale*36
            cam.shift_x=ctr[0]*scale
            cam.shift_y=ctr[1]*scale
            if not quick:
                path.write_text(json.dumps(dict(id=n,lens=cam.lens,position=list(ob.location),rotation=list(ob.rotation_quaternion),shift=[cam.shift_x,cam.shift_y],object=ship.name,frame=s.frame_current),indent=2))
        s.render.filepath=os.path.abspath(('LA-' if mode=='final' else 'LA-'+mode+'-')+label+'.png')
        print('FRAMING',s.render.filepath,round(cam.lens,3),flush=True)
        b.ops.render.render(write_still=True)
mode=sys.argv[-1]
if mode=='final':
    stepsave('LA')
if mode in ('final','draft','before'):preview(mode)
