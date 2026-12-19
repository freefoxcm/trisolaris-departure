import bpy as b
s=b.context.scene
print(s.name,s.world, s.render.engine,s.use_nodes)
for c in b.data.collections: print("collection",c.name,len(c.objects))
for o in s.objects:
 if o.name=='Mothership' or o.type=='SUN' or o.type=='LIGHT' and o.data.type=='SUN' or o.type=='MESH' and not o.parent:print(o.name,o.type,tuple(o.location),tuple(o.dimensions),tuple(o.rotation_euler),o.parent,[(m.name) for m in o.users_collection],o.data.energy if o.type=='LIGHT' else '')
print(s.cycles.samples,s.cycles.use_adaptive_sampling,s.cycles.adaptive_threshold,s.cycles.denoiser,s.cycles.max_bounces,s.render.use_motion_blur)
print(list(s.world.node_tree.nodes))
print(s.compositing_node_group)
