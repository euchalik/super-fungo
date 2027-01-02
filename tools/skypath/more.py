"""the loose clouds: heaps for the sea and the horizon, the gates' little storm clouds, a puff. -> work/sky/more.pkl"""
import math,pickle,numpy as np; import banks as B
A={}
def heap(sd,w,h):
    r=np.random.default_rng(sd); S=[]; n=int(w/2.6)+1; pk=[(r.uniform(-w/2+1.2,w/2-1.2),h*r.uniform(.4,1.),r.uniform(1.5,2.9)) for _ in range(n)]; pk[0]=(r.uniform(-.2,.2)*w,h,2.6)
    for _ in range(int(w*h*2.4)+20): c,H,W=pk[r.integers(n)]; X=c+r.normal(0,.5)*W; t=max(0,1-((X-c)/(W*1.3))**2); u=r.uniform(0,1)**.7*H*t; q=r.uniform(.5,1.35)*(1.1-.35*u/h); S.append([X,r.uniform(-1.2,1.2),max(u,.2),q])
    for X in np.arange(-w/2+1,w/2-1,1.): S.append([X,0,-.3,1.5])
    return np.array(B.bubbles(S,r,len(S)*2,None,(.25,.7)))
for i,(w,h) in enumerate([(15,7),(13,5),(16,4),(9,7.5),(14,3),(8,4),(16,5.5),(11,2.4)]): A[f'h{i}']=B.bake(heap(40+i,w,h),0,-3.4,False,1.2,22); print(i,A[f'h{i}']['im'].shape,flush=True)
r=np.random.default_rng(5); S=[[r.uniform(-.28,.28),r.uniform(-.5,.4),.35+.40*k+r.uniform(-.1,.1),r.uniform(.56,.74)] for k in range(7) for _ in range(5)]; S+=[[r.uniform(-.5,.5),0,2.75,.62] for _ in range(4)]; A['gate']=B.bake(np.array(B.bubbles(S,r,50,None,(.15,.34))),0,-5,False,.42,64)
# the funnel: three ropes of cloud wound into one; four tiles of it, made to repeat
r=np.random.default_rng(21); P=4.; one=[]; m=13      # the funnel: two fat strands wound round each other, heaped like the banks; the same four tiles again and again
for q in range(2):
    for j in range(m): a=2*math.pi*(q/2+2*j/m); one.append([.29*math.cos(a),.24*math.sin(a),P*j/m+r.uniform(-.03,.03),r.uniform(.24,.37)])
one=B.boil(one,r,2,(.45,.70),.3); S=[[x,y,z+P*k,R_] for k in range(-1,4) for x,y,z,R_ in one]+[[0,.12,z,.24] for z in np.arange(-4,16,.15)]
f=B.shoot(np.array(S),0,72,0.,None,-99.,30); H=f['im']; px=72; y1=int(round((f['u1']-(P+P*.5))*px)); n=int(P*px); a=H[y1:y1+n]; b=H[y1+n:y1+2*n] if y1+2*n<=len(H) else H[y1-n:y1]; w=np.linspace(0,1,n)[:,None,None]; w=w*w*(3-2*w); al=a[...,3:]*w+b[...,3:]*(1-w); q=(a[...,:3]*a[...,3:]*w+b[...,:3]*b[...,3:]*(1-w))/np.maximum(al,1e-4); xs=np.where(al[...,0].max(0)>.01)[0]; c=(f['x0']+np.array([xs[0],xs[-1]+1])/px); A['twist']=dict(im=np.concatenate([q,al],-1)[:,xs[0]:xs[-1]+1],x0=c[0],x1=c[1],u0=0.,u1=P); print('twist',A['twist']['im'].shape,c)
S=[[r.normal(0,.28),r.normal(0,.2),r.normal(0,.2),r.uniform(.25,.42)] for _ in range(14)]; A['puff']=B.bake(np.array(S),0,-9,False,.8,70); print(A['gate']['im'].shape,A['puff']['im'].shape); pickle.dump(A,open(B.O+'more.pkl','wb'))
