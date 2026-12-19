cams=[shot('折艏 / 全舰',(1580,1660,384),(0,487,-10),46),shot('折艏 / 舰腹',(1250,1760,-750),(0,540,-31),42),shot('折艏 / 正侧',(2420,424,-182),(0,432,-28),57)]
a=(D/'hammer_save.py').read_text(encoding='utf8')
exec(a[a.index('sun='):].replace("07  /  锤形垂舷","07  /  前垂艏与分层舰尾").replace("Mothership-01-Hammer","Mothership-01-Keel").replace("Hammer-","Keel-").replace("(0,370,-40)","(0,480,-32)").replace("sun.energy=1.16","sun.energy=.74"))
