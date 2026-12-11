import numpy as np
import json
rng=np.random.default_rng(20261210)
T,D,H,L=23,32,64,3
x=rng.normal(size=(T,D)); mask=np.tril(np.ones((T,T),bool))
weights=[tuple(rng.normal(size=s)/np.sqrt(s[0]) for s in [(D,D)]*4+[(D,H),(D,H),(H,D)]) for _ in range(L)]
def norm(x): return x/np.sqrt(np.mean(x*x,axis=-1,keepdims=True)+1e-6)
def softmax(s):
 p=np.exp(s-np.max(s,axis=-1,keepdims=True)); return p/p.sum(axis=-1,keepdims=True)
def dense(x,w): return x@w
def tiled(x,w,b):
 out=np.zeros((len(x),w.shape[1]))
 for j in range(0,w.shape[1],b):
  for i in range(0,w.shape[0],b): out[:,j:j+b]+=x[:,i:i+b]@w[i:i+b,j:j+b]
 return out
def att(q,k,v,b=None,bad=False):
 if b is None:return softmax(np.where(mask,q@k.T/np.sqrt(D),-np.inf))@v
 m=np.full(T,-np.inf); z=np.zeros(T); a=np.zeros((T,D)); count=np.zeros(T)
 for j in range(0,T,b):
  s=np.where(mask[:,j:j+b],q@k[j:j+b].T/np.sqrt(D),-np.inf)
  valid=np.any(mask[:,j:j+b],axis=1)
  if bad:
   a[valid]+=softmax(s[valid])@v[j:j+b]; count[valid]+=1; continue
  mm=np.maximum(m,s.max(axis=1)); p=np.exp(s-mm[:,None]); scale=np.exp(m-mm)
  z=z*scale+p.sum(axis=1); a=a*scale[:,None]+p@v[j:j+b]; m=mm
 return a/(count if bad else z)[:,None]
def run(b=None,bad=False):
 y=x.copy()
 for wq,wk,wv,wo,wg,wu,wd in weights:
  mm=dense if b is None else lambda x,w:tiled(x,w,b)
  n=norm(y); q,k,v=[mm(n,w) for w in (wq,wk,wv)]
  y=y+mm(att(q,k,v,b,bad),wo); n=norm(y); g=mm(n,wg); u=mm(n,wu)
  y=y+mm((g/(1+np.exp(-g)))*u,wd)
 return y
ref=run(); results={str(b):float(np.max(np.abs(run(b)-ref))) for b in (1,4,7,16)}
bad=float(np.max(np.abs(run(4,True)-ref)))
assert max(results.values())<1e-10 and bad>1e-3
print(json.dumps({'seed':20261210,'layers':L,'tokens':T,'hidden':D,'ffn':H,'dtype':'float64','max_abs_error':results,'bad_local_softmax_max_abs_error':bad},indent=2))
