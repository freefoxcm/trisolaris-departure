import bpy as b,json
s=b.context.scene;s.frame_set(820)
print("SHIPS "+json.dumps({x.name:[x.data.name,[g.name for g in x.vertex_groups],list(x.location),[m.name for m in x.data.materials]] for x in s.objects if x.type=='MESH' and x.parent and x.name.startswith(('Escort','Strike'))},ensure_ascii=True))
