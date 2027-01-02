"""Eric's own lion, zebra and elephant (Meshy, rigged in Blender Nov 12): the same bodies and walks; here their backs and feet are measured for the game's rules, the standing clip is given breath, ears and tail, baked. -> models/sv_*.json, sav/anim.json, sav/<k>_tex.jpg"""
import json,base64,numpy as np; O='/home/claude/work/sav/'; out={}; b64=lambda a,t:base64.b64encode(np.ascontiguousarray(a.astype(t)).tobytes()).decode()
def rot(ax,a): c,s=np.cos(a),np.sin(a); M=np.eye(4); i,j=[(1,2),(2,0),(0,1)][ax]; M[i,i]=c;M[j,j]=c;M[i,j]=-s;M[j,i]=s; return M
def about(p,R): A=np.eye(4);A[:3,3]=p;B=np.eye(4);B[:3,3]=-np.asarray(p); return A@R@B
for n in ('lion','zebra','elephant'):
    d=json.load(open(O+n+'.json')); m=d['mesh']; g=lambda k,t:np.frombuffer(base64.b64decode(m[k]),t); N=m['n']; P=g('pos','f4').reshape(-1,3).astype(float); J=g('sj','u1').reshape(-1,4); W=g('sw','u1').reshape(-1,4)/255.; W=W/W.sum(1,keepdims=True); bn=d['bones']; nb=len(bn); H=np.c_[P,np.ones(N)]
    cl={k:np.frombuffer(base64.b64decode(c['m']),'f4').reshape(c['n'],nb,4,4).transpose(0,1,3,2).astype(float) for k,c in d['clips'].items()}; wt=np.zeros((N,nb)); np.add.at(wt,(np.arange(N)[:,None].repeat(4,1),J),W)
    def pose(M): return np.einsum('vk,vkij,vj->vi',W,M[J],H)[:,:3]
    S0=cl['stand'][0]; Q0=pose(S0); joint=lambda a,b:(lambda w:(Q0*w[:,None]).sum(0)/max(w.sum(),1e-6))(wt[:,bn.index(a)]*wt[:,bn.index(b)]) if (wt[:,bn.index(a)]*wt[:,bn.index(b)]).sum()>1e-3 else None
    # ---- standing, alive: 4 s, ten keys a second
    K=40; I=np.repeat(S0[None],K,0); ph=np.arange(K)/K*2*np.pi; ch=lambda pre:[b for b in bn if b.startswith(pre)]; body=[b for b in bn if 'spine' in b]; mid=Q0[wt[:,[bn.index(b) for b in body]].sum(1)>.6]; c=(mid.min(0)+mid.max(0))/2 if len(mid) else Q0.mean(0); print(n,nb,[b for b in bn if b not in body][:60] if n=='lion' else '',c.round(2))
    for f in range(K):
        for b in body[1:-1]: Br=np.diag([1,1+.007*np.sin(ph[f]),1+.016*np.sin(ph[f]),1]); I[f,bn.index(b)]=about([c[0],c[1],0],Br)@I[f,bn.index(b)]
        for s_,nm in ((1,'L'),(-1,'R')):
            if 'DEF-ear.'+nm in bn:
                p=joint('DEF-ear.'+nm,'DEF-head'); 
                if p is not None:
                    a=(.20*max(0,np.sin(ph[f]))**2+.06*np.sin(ph[f]*2)) if n=='elephant' else .10*max(0,np.sin(ph[f]*2+s_))**6; side=np.sign(Q0[wt[:,bn.index('DEF-ear.'+nm)]>.5][:,2].mean())
                    for b in ('DEF-ear.'+nm,'DEF-ear.'+nm+'.001'): I[f,bn.index(b)]=about(p,rot(1,-side*a))@I[f,bn.index(b)]
        t=[b for b in bn if 'tail' in b]; 
        if n=='lion': t=[b for b in body if Q0[wt[:,bn.index(b)]>.5][:,0].mean()<-.75] if True else t
        for i in range(1,len(t)):
            p=joint(t[i],t[i-1]); 
            if p is None: continue
            for b in t[i:]: I[f,bn.index(b)]=about(p,rot(0,.085*np.sin(ph[f]-i*.5)))@I[f,bn.index(b)]
        tr=[b for b in bn if 'trunk' in b]
        for i in range(2,len(tr)):
            p=joint(tr[i],tr[i-1])
            if p is not None:
                for b in tr[i:]: I[f,bn.index(b)]=about(p,rot(2,.022*np.sin(ph[f]-i*.6)))@I[f,bn.index(b)]
    cl['stand']=I; fps={'walk':d['clips']['walk']['fps'],'stand':10}
    # ---- the line of its back, every key; and where each foot is
    X=np.arange(-2.5 if n=='elephant' else -1.3,(2.3 if n=='elephant' else 1.25),.05); pr={}; ft={}; rest=Q0; low=rest[:,1]<(.34 if n=='elephant' else .13); legs={k:low&((rest[:,0]>0)==(k[0]=='F'))&((rest[:,2]>0)==(k[1]=='R')) for k in('FL','FR','BL','BR')}
    ears=sum(wt[:,bn.index(b)] for b in bn if 'ear' in b or 'tail' in b) if any('ear.' in b or 'tail' in b for b in bn) else np.zeros(N)
    for k,M in cl.items():
        A=[]; B=[]
        for f in range(len(M)):
            Q=pose(M[f]); wd=(.30 if n=='elephant' else .11); s=(np.abs(Q[:,2])<wd)&(ears<(.93 if n=='elephant' else .3)); h=np.array([Q[s&(np.abs(Q[:,0]-x)<.045),1].max() if (s&(np.abs(Q[:,0]-x)<.045)).any() else -1 for x in X]); h=np.where(h<(1.9 if n=='elephant' else .78),-1,h); A.append(np.round(h*100).astype(int).tolist()); B.append([[round(float(Q[l,0].mean()),3),round(float(Q[l,1].min()),3),round(float(Q[l,2].mean()),3)] for l in legs.values()])
        pr[k]=A; ft[k]=B
    sp=float(d['info']['speed']); out[n]=dict(x0=float(X[0]),dx=.05,prof=pr,feet=ft,speed=sp,n={k:len(M) for k,M in cl.items()},fps=fps); w=np.array(ft['walk']); print('  feet y',w[:,:,1].min(0),w[:,:,1].max(0),'x',w[:,:,0].min(0),w[:,:,0].max(0),'back',pr['stand'][0][::4])
    dd=dict(bones=bn,mesh=dict(n=N,i32=m['i32'],pos=m['pos'],nrm=m['nrm'],uv=m['uv'],col=m['col'],idx=m['idx'],sj=m['sj'],sw=m['sw']),clips={k:dict(fps=fps[k],n=len(M),m=b64(M.transpose(0,1,3,2),'f4')) for k,M in cl.items()}); json.dump(dd,open('/home/claude/super-fungo/models/sv_%s.json'%n,'w'),separators=(',',':'))
json.dump(out,open(O+'anim.json','w'),separators=(',',':')); import os; print(os.path.getsize(O+'anim.json')//1024,'KB')
