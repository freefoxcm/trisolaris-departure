from pathlib import Path
from PIL import Image
import numpy as np, json
# Centre samples from the two unobstructed rows of the rendered bow close-up.
top=[(476,262),(515,259),(553,256),(591,253),(630,249),(669,246),(708,243),(748,239),(789,236),(831,232),(872,229),(914,225)]
low=[(490,405),(528,404),(566,403),(604,402),(642,401),(681,400),(721,400),(761,399),(801,398),(842,397),(883,396),(926,395)]
samples=[]
for k in range(45):
 with Image.open(Path('KC-motion')/('%04d.png'%k)) as im:
  rgb=np.asarray(im)
  samples.append([[float(rgb[y-3:y+4,x-4:x+5,0].mean()) for x,y in row] for row in (top,low)])
val=np.array(samples)
amplitude=np.ptp(val,axis=0)
# Phase of the fundamental is less sensitive to the broad peak than its maximum pixel.
t=np.arange(len(samples))
peaks=(-np.angle((val*np.exp(-2j*np.pi*t[:,None,None]/45)).sum(axis=0))*45/(2*np.pi))%45
print('Sweep phase in preview frames',peaks.round(2))
print('Minimum channel excursion',amplitude.min())
step = np.diff(peaks,axis=1) % 45  # Phase wraps at the end of the 45-frame loop.
assert np.all((step>2)&(step<4))
assert np.max(np.abs(peaks[0]-peaks[1]))<.4 and amplitude.min()>175
Path('KC-flow-check.json').write_text(json.dumps(dict(visible_samples=[top,low],phase=peaks.round(3).tolist(),amplitude=amplitude.round(2).tolist()),indent=2))
