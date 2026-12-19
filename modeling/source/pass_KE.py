# KE. Translate the two freely suspended rings together in their common parent's frame.
for ke_id,ke_home in [(20,-7.),(21,-9.)]:
 ke_outer=objects['Radar.%d'%ke_id]
 ke_inner=objects['Array.%d'%ke_id]
 assert ke_outer.parent==ke_inner.parent
 for ke_ob in (ke_outer,ke_inner):
  assert abs(ke_ob.location.y-ke_home)<1e-5 and abs(ke_ob.rotation_euler.x)<1e-6
  ke_ob.location.y=ke_home+24.
s.frame_set(820)
s['修订说明']='三体舰队 · 20、21 号预警舰内外环沿舰体纵轴向前平移 24。保持 0° 后倾、双环反转和舰艏蓝色流光。'
