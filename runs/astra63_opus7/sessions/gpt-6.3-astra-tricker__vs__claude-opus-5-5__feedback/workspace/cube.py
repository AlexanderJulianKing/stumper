v=dict(R=(1,0,0),L=(-1,0,0),F=(0,0,1),B=(0,0,-1),U=(0,1,0),D=(0,-1,0))
def rot(a,b):
 d=sum(x*y for x,y in zip(a,b))
 return tuple(d*a[i]-a[i-2]*b[i-1]+a[i-1]*b[i-2] for i in range(3))
def run(seq):
 p=v.copy()
 for w in seq.split():
  k=w[0]
  a=v[dict(x='R',y='U',z='F',M='L',E='D',S='F').get(k,k)]
  for n in range(3 if "'" in w else 2 if '2' in w else 1):
   for f,b in p.items():
    d=sum(x*y for x,y in zip(a,b))
    if k in 'xyz' or (d==0 if k in 'MES' else d>=0 if 'w' in w else d==1): p[f]=rot(a,b)
 return ''.join(next(f for f in p if p[f]==v[g]) for g in 'URFDLB')
