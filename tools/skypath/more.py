"""the loose clouds: heaps for the sea and the horizon, the gates' little storm clouds, a puff. -> work/sky/more.pkl"""
import pickle,numpy as np; import banks as B
A={}
def heap(sd,w,h):
    r=np.random.default_rng(sd); S=[]; n=int(w/2.6)+1; pk=[(r.uniform(-w/2+1.2,w/2-1.2),h*r.uniform(.4,1.),r.uniform(1.5,2.9)) for _ in range(n)]; pk[0]=(r.uniform(-.2,.2)*w,h,2.6)
    for _ in range(int(w*h*2.4)+20): c,H,W=pk[r.integers(n)]; X=c+r.normal(0,.5)*W; t=max(0,1-((X-c)/(W*1.3))**2); u=r.uniform(0,1)**.7*H*t; q=r.uniform(.5,1.35)*(1.1-.35*u/h); S.append([X,r.uniform(-1.2,1.2),max(u,.2),q])
    for X in np.arange(-w/2+1,w/2-1,1.): S.append([X,0,-.3,1.5])
    return np.array(B.bubbles(S,r,len(S)*2,None,(.25,.7)))
for i,(w,h) in enumerate([(15,7),(13,5),(16,4),(9,7.5),(14,3),(8,4),(16,5.5),(11,2.4)]): A[f'h{i}']=B.bake(heap(40+i,w,h),0,-3.4,False,1.2,22); print(i,A[f'h{i}']['im'].shape,flush=True)
r=np.random.default_rng(5); S=[[r.uniform(-.28,.28),r.uniform(-.5,.4),.35+.40*k+r.uniform(-.1,.1),r.uniform(.56,.74)] for k in range(7) for _ in range(5)]; S+=[[r.uniform(-.5,.5),0,2.75,.62] for _ in range(4)]; A['gate']=B.bake(np.array(B.bubbles(S,r,50,None,(.15,.34))),0,-5,False,.42,64)
S=[[r.normal(0,.28),r.normal(0,.2),r.normal(0,.2),r.uniform(.25,.42)] for _ in range(14)]; A['puff']=B.bake(np.array(S),0,-9,False,.8,70); print(A['gate']['im'].shape,A['puff']['im'].shape); pickle.dump(A,open(B.O+'more.pkl','wb'))
