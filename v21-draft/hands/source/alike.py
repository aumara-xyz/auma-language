# how alike are two signs at a glance: hand mask only, no arrows, 48x60
import numpy as np, itertools
from defs import *
from scipy.ndimage import gaussian_filter
ks=[k for k in S if S[k].get('body',True) and k not in('nuna?',) and '-' not in k[1:-1]]
cam=camera(-.052,-.200,.545); M={}
for k in ks:
    X,F,P=place(*S[k]['hand']); z,n,i=Scene().add(X,F,1).render(cam,192,240)
    m=gaussian_filter((i>0).astype(float),6); M[k]=(m-m.mean())/m.std()
r=sorted(((M[a]*M[b]).mean(),a,b) for a,b in itertools.combinations(ks,2))[::-1]
print(len(ks),len(r)); [print(f'{x:.2f} {a} {b}') for x,a,b in r[:14]]
