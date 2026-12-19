for sg in (-1,1):
 for xl,ys in [([31,34,37,40,43,46,49,52],range(118,147,2)),([64,68,72,76,80,84,88,92,96,99],range(58,109,3))]:
  print('x',sg,xl)
  for y in ys:print(y,' '.join('%5.2f'%height(x*sg,y) for x in xl))
