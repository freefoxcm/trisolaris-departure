from pathlib import Path
D=Path(__file__).resolve().parent
text0=(D/'flat_check.py').read_text(encoding='utf8')
exec(text0.split('arc=gather()')[0].replace('01-Arc','01-FlatDeck'))
aft=gather()
def order(p):
 p=p[p[:,1]>802]
 return p[np.lexsort(p.T)]
for k in ref:
 assert np.array_equal(order(ref[k]),order(aft[k])),k
print('Identical to blunt deck',len(ref),sum(len(order(p)) for p in ref.values()),max(ref['Mothership'][:,1]),max(aft['Mothership'][:,1]),flush=True)
exec((D/'tri_check.py').read_text(encoding='utf8'))
