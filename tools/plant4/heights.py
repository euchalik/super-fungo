"""how high the food stands along his path, column by column -> heights.json (whole tiles; his drawn feet settle the rest: up .3, down .9)"""
import sys,json,math,numpy as np; sys.path.insert(0,'/home/claude/super-fungo/tools/feast2'); import os; os.chdir('/home/claude/super-fungo/tools/feast2'); import food as FD
RNG=dict(rolls=(6,22),cran=(23,39),mash=(101,111),turkey=(133,152),gravy=(131,133),cran2=(163,179),plates=(183,204),center=(208,239)); H={}; SK=('flame','herb','crumb2','gravy','gravyt')
for n,(a,b) in RNG.items():
    f,x0=FD.DISH[n]; xs=np.arange(a,b,.125)+.0625; top=np.zeros(len(xs))
    for m,(P,N,C,F) in f().join().items():
        if m in SK: continue
        T=(P+[x0,0,0])[F]; T=T[(T[:,:,1].min(1)<=0)&(T[:,:,1].max(1)>=0)]
        for t in T:
            pts=[]
            for i in range(3):
                p,q=t[i],t[(i+1)%3]
                if (p[1]<=0)!=(q[1]<=0): k=p[1]/(p[1]-q[1]); pts.append(p+(q-p)*k)
            if len(pts)<2: continue
            p,q=sorted(pts[:2],key=lambda v:v[0]); i0,i1=np.searchsorted(xs,[p[0]-.05,q[0]+.05])
            if i1>i0: z=np.interp(xs[i0:i1],[p[0],q[0]],[p[2],q[2]]); top[i0:i1]=np.maximum(top[i0:i1],z)
    for c in range(a,b): h=top[(xs>c+.18)&(xs<c+.82)]; H[c]=(float(np.median(h)),float(h.max()))
out={}
for c,(h,mx) in H.items(): out[c]=max(out.get(c,0),max(0,math.ceil(h-.33)))
# no pits between two things that touch
for c in sorted(out):
    if c-1 in out and c+1 in out and out[c]<min(out[c-1],out[c+1])-1 and c not in(192,193,194,195): out[c]=min(out[c-1],out[c+1])
out[105]=out[106]=6; out[19]=2; out[150]=6; out[151]=6; out[152]=0; out[235]=min(out[235],7); out[234]=min(out[234],7)
for c in (193,194): out[c]=0
print(' '.join('%d:%.1f>%d'%(c,H[c][0],out[c]) for c in sorted(H))); json.dump(out,open('/home/claude/super-fungo/tools/plant4/heights.json','w'))
