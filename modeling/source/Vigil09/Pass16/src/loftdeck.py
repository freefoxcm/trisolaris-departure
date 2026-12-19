# Low spine and offset aft service fairing. Weathering is in metre coordinates.
wall([(74.29,21,-159,-119,4.71),(75.6,19.67,-155,-120,3.89),(76.34,14.71,-152.78,-126,2.21)],steel)
wall([(75.98,10.8,-154,-133,1.83),(77.66,8.21,-151,-137.5,1.68),(77.92,7.4,-150,-138,1.51)],field)
reframe((0,0,75.144),X,Y)
for sg in [-1,1]:
 for x,y,dy,w,m in [(14.7,-126,22,.136,seam),(15.03,-126,22,.093,silver),(10,-115,8,.091,graph)]:
  tab(x*sg,y,-.038,w,dy,.071,m,.021)
 for y in [-138,-132.25,-117.05]:
  tab(13.55*sg,y,-.061,8,.087,.088,seam,.013)
 for y in ([-135,-128] if sg>0 else [-137,-121.5]):
  tab(12*sg,y,-.071,3.57,5.67,.177,matt,.44)
  tab(12*sg,y,.085,3.34,5.43,.091,field,.336)
  tab(12*sg,y+1.72,.158,1.85,.351,.127,graph,.12)
  for k in (-1,1):
   for t0 in (-1,1):joint(sg*12+k*1.36,y+t0*2.27,.166)
 for y in [-129,-119]:
  tab(sg*16.3,y,-.16,1.34,3.92,.258,dark,.239)
  for j in range(6):tab(sg*16.3,y-1.32+j*.529,.057,1,.264,.171,slate,.052)
 # Dull ochre line along the crown, with clean mitered return towards the centre.
 pathpts=[(sg*17.37,-137),(sg*17.37,-112.14),(sg*10.85,-103.31),(0,-103.31)]
 for a,d in zip(pathpts,pathpts[1:]):
  strut(loc(*a,-.007),loc(*d,-.007),.47,.081,amber,.015)
 for yy in [-133,-119,-113]:
  tab(sg*17.37,yy,.032,.53,.092,.041,side,.018)
 for i in range(43):
  tab(sg*17.4+U(-.18,.18),U(-137,-112.5),.033,U(.032,.091),U(.03,.41),.013,C([alloy,side,graph]),.006)
 # A metal seam below the eyebrow.
 for y in [-135,-126,-116]:
  x=sg*20.39;rod((x,y,74.36),(x,y,74.66),.13,graph,10)
# The axial yellow stripe is visible in the wide shot.
tab(0,-113.4,-.051,3.18,17.8,.089,amber,.16)
tab(-2.09,-113.6,-.048,.35,16.9,.114,brass)
tab(0,-116.8,.038,3.56,.19,.039,matt)
tab(0,-117.26,.038,3.56,.072,.033,side)
for j in range(97):
 tab(U(-1.6,1.6),U(-121.9,-104.8),.04,U(.032,.166),U(.071,.61),.014,C([side,alloy,silver]),.006)
for x,y,h,r in [(-12.21,-141,5.9,.158),(9.38,-145,4.04,.12),(-9,-143,2.91,.097)]:
 a=V((x,y,75.06))
 rod(a-Z*.61,a+Z*.661,r*4.13,graph,16,r*3.45)
 rod(a+Z*.61,a+Z*h*.62,r*1.52,slate,12,r*.86)
 rod(a+Z*h*.57,a+Z*h,r*.61,alu,12,r*.287)
 rod(a+Z*h,a+Z*(h+.211),.136,nav if x<-11 else silver,12)
for x in [-3.5,3.65]:
 box(x,-130.61,76.34,3.01,6.27,.25,graph,.36)
 for y in range(6):
  box(x,-133+y*.919,76.53,2.45,.363,.24,side,.084)
for x in [-1.37,0,1.37]:
 tube([(x,-151.4,77.36),(x,-150,78.12),(x,-144,78.19),(x,-142,77.74)],.152,brass,10)
for y in [-149,-145]:
 box(0,y,78.31,4.42,.483,.26,slate,.084)
end('薄檐   /   折角标线、低舱与短桅',.01,hab)
