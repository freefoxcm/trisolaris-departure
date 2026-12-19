import bpy as b,collections
s=b.context.scene
print('glare',[(a.name,getattr(a,'quality',None),getattr(a,'glare_type',None)) for a in s.compositing_node_group.nodes])
print('MOD',collections.Counter(m.type for o in s.objects for m in o.modifiers))
for o in [a for a in s.objects if a.name in ('低层云底','中层云脊','高层云顶','高层大气','Sphere','Escort.003','Attack.22','Vigil.24','Mothership')]:
 print('ASSET',o.name,len(o.data.vertices),[m.type for m in o.modifiers],sum(len(m.node_tree.nodes) for m in o.data.materials if m and m.node_tree))
for a in [s.cycles,s.render]:
 for k in dir(a):
  if k.startswith(('volume','use_persistent','denois','motion','compo','use_light','use_fast','use_animated','use_camera','adaptive','use_auto','resolution','sample','use_denois')):print(k,getattr(a,k))
print('total material/nodes',len(b.data.materials),sum(len(m.node_tree.nodes) for m in b.data.materials if m and m.node_tree))
print('active drivers',sum(len(m.node_tree.animation_data.drivers) for m in b.data.materials if m and m.node_tree and m.node_tree.animation_data))
print('world',len(s.world.node_tree.nodes))
