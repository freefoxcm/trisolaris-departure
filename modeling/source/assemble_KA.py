from pathlib import Path
def src(file):return Path(file+'.py').read_text(encoding='utf-8-sig')
j=src('keel_JE').split('stepsave("JE-rebuilt")')[0]
base=src('yard_JE').split('def axes(')[0]
hm=src('pass_HM')
windows=hm[hm.index('class ReceiverDeck'):hm.index('class Sectors')]
windows=windows.replace('ReceiverDeck','KA_Optics').replace('self.zone=0','self.zone=self.o.vertex_groups[-1].index').replace('channel=receiver_light(self.o,outer,number,k)','channel=self.glass+1+k').replace('36.04-(1.5 if number==21 else 0)','27.72').replace('25.06 if k==1 else 18.07','27.72').replace('(-10.4 if k==1 else -2.5)-.52*(number-20)','outer.location.y').replace('-4.01+x,-6.31+sign*y','outer.location.y+x,sign*y')
ka=windows+'\n'+src('pass_KA')+'\n'
Path('keel_KA.py').write_text(j+'\n'+ka+'stepsave("KA-rebuilt")\n',encoding='utf8')
Path('yard_KA.py').write_text(base+'\n'+ka+'stepsave("KA")\n'+src('views_KA'),encoding='utf8')
