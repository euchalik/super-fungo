"""Eric's own lion, zebra and elephant (Meshy, rigged in Blender Nov 12): the same bodies and walks; here their backs and feet are measured for the game's rules, the standing clip is given breath, ears and tail, baked. -> models/sv_*.json, sav/anim.json, sav/<k>_tex.jpg"""
import json,base64,numpy as np; O='/home/claude/work/sav/'; out={}; b64=lambda a,t:base64.b64encode(np.ascontiguousarray(a.astype(t)).tobytes()).decode()
def rot(ax,a): c,s=np.cos(a),np.sin(a); M=np.eye(4); i,j=[(1,2),(2,0),(0,1)][ax]; M[i,i]=c;M[j,j]=c;M[i,j]=-s;M[j,i]=s; return M
def about(p,R): A=np.eye(4);A[:3,3]=p;B=np.eye(4);B[:3,3]=-np.asarray(p); return A@R@B
def loop(V,F,W):
    """one round of smoothing subdivision on the welded body: corners keep their own picture coordinates (done by the caller)"""
    n=len(V); E=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,inv,cnt=np.unique(E,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); op=np.r_[F[:,2],F[:,0],F[:,1]]; s=np.zeros((len(u),3)); np.add.at(s,inv,V[op]); mid=V[u].mean(1); good=cnt==2; EV=np.where(good[:,None],.375*(V[u[:,0]]+V[u[:,1]])+.125*s,mid)
    bd=np.zeros(n,bool); bd[u[~good].ravel()]=True; deg=np.bincount(u.ravel(),minlength=n); nb=np.zeros((n,3)); np.add.at(nb,u[:,0],V[u[:,1]]); np.add.at(nb,u[:,1],V[u[:,0]]); be=np.where(deg==3,.1875,.375/np.maximum(deg,1)); V2=np.where((bd|(deg<3))[:,None],V,V*(1-deg*be)[:,None]+nb*be[:,None]); m=len(F); e=n+inv.reshape(3,m).T; F2=np.vstack([np.c_[F[:,0],e[:,0],e[:,2]],np.c_[F[:,1],e[:,1],e[:,0]],np.c_[F[:,2],e[:,2],e[:,1]],np.c_[e[:,0],e[:,1],e[:,2]]]); return np.vstack([V2,EV]),F2,np.vstack([W,W[u].mean(1)])
for n in ('lion','zebra','elephant'):
    d=json.load(open(O+n+'.json')); m=d['mesh']; g=lambda k,t:np.frombuffer(base64.b64decode(m[k]),t); N=m['n']; P=g('pos','f4').reshape(-1,3).astype(float); J=g('sj','u1').reshape(-1,4); W=g('sw','u1').reshape(-1,4)/255.; W=W/W.sum(1,keepdims=True); bn=d['bones']; nb=len(bn); H=np.c_[P,np.ones(N)]
    cl={k:np.frombuffer(base64.b64decode(c['m']),'f4').reshape(c['n'],nb,4,4).transpose(0,1,3,2).astype(float) for k,c in d['clips'].items()}; wt=np.zeros((N,nb)); np.add.at(wt,(np.arange(N)[:,None].repeat(4,1),J),W)
    def pose(M): return np.einsum('vk,vkij,vj->vi',W,M[J],H)[:,:3]
    S0=cl['stand'][0]; Q0=pose(S0); joint=lambda a,b:(lambda w:(Q0*w[:,None]).sum(0)/max(w.sum(),1e-6))(wt[:,bn.index(a)]*wt[:,bn.index(b)]) if (wt[:,bn.index(a)]*wt[:,bn.index(b)]).sum()>1e-3 else None
    if n=='elephant':      # at rest his trunk hangs straight down, only its tip curled: the climb
        tr=[b for b in bn if 'trunk' in b]; pr_=['DEF-head']+tr
        for i in range(len(tr)):
            Q=pose(S0); jo=lambda a,b:(lambda w:(Q*w[:,None]).sum(0)/w.sum())(wt[:,bn.index(a)]*wt[:,bn.index(b)]); p=jo(tr[i],pr_[i]); q=jo(tr[i+1],tr[i]) if i+1<len(tr) else Q[wt[:,bn.index(tr[i])]>.8].mean(0); d_=q-p; want=np.arctan2(-1,(0.05,0.,.0,.02,.42)[i]); a=(want-np.arctan2(d_[1],d_[0])+np.pi)%(2*np.pi)-np.pi
            for b in tr[i:]: S0[bn.index(b)]=about(p,rot(2,a*.96))@S0[bn.index(b)]
        Q0=pose(S0); tw_=wt[:,[bn.index(b) for b in tr]].sum(1)>.5; print('  trunk front edge',[(round(y,1),round(float(Q0[tw_&(abs(Q0[:,1]-y)<.06),0].max()),2),round(float(Q0[tw_&(abs(Q0[:,1]-y)<.06),0].min()),2)) for y in np.arange(.2,2.3,.2) if (tw_&(abs(Q0[:,1]-y)<.06)).any()],'lowest',Q0[tw_,1].min().round(2))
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
    UVo=g('uv','f4').reshape(-1,2).astype(float); Fo=g('idx','u4' if m['i32'] else 'u2').reshape(-1,3).astype(int); key=np.round(P*2e4).astype(np.int64); _,fi,wi=np.unique(key,axis=0,return_index=True,return_inverse=True); wi=wi.ravel(); Fw=wi[Fo]; ok=(Fw[:,0]!=Fw[:,1])&(Fw[:,1]!=Fw[:,2])&(Fw[:,0]!=Fw[:,2]); Fw=Fw[ok]; cu=UVo[Fo[ok]]; WW=np.zeros((len(fi),nb)); cn=np.bincount(wi); np.add.at(WW,wi,wt); WW/=cn[:,None]
    V2,F2,W2=loop(P[fi],Fw,WW); a_,b_,c_=cu[:,0],cu[:,1],cu[:,2]; ab,bc,ca=(a_+b_)/2,(b_+c_)/2,(c_+a_)/2; C2=np.concatenate([np.stack([a_,ab,ca],1),np.stack([b_,bc,ab],1),np.stack([c_,ca,bc],1),np.stack([ab,bc,ca],1)])
    fn=np.cross(V2[F2[:,1]]-V2[F2[:,0]],V2[F2[:,2]]-V2[F2[:,0]]); N2=np.zeros_like(V2); [np.add.at(N2,F2[:,i],fn) for i in range(3)]; N2/=np.maximum(np.linalg.norm(N2,axis=1,keepdims=True),1e-12)
    def pack(V_,N_,W_,F_,C_):
        k=np.c_[F_.ravel(),np.round(C_.reshape(-1,2)*16384).astype(np.int64)]; u,ii,iv=np.unique(k,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); vi=u[:,0]; w=W_[vi]; j4=np.argsort(-w,1)[:,:4]; w4=np.take_along_axis(w,j4,1); w4=w4/w4.sum(1,keepdims=True); q=np.round(w4*255).astype(int); q[:,0]+=255-q.sum(1); return dict(n=len(u),i32=True,pos=b64(V_[vi],'f4'),nrm=b64(N_[vi],'f4'),uv=b64(C_.reshape(-1,2)[ii],'f4'),idx=b64(iv,'u4'),sj=b64(j4,'u1'),sw=b64(np.clip(q,0,255),'u1'))
    hi=pack(V2,N2,W2,F2,C2); nl=len(fi); fn=np.cross(V2[:nl][Fw[:,1]]-V2[:nl][Fw[:,0]],V2[:nl][Fw[:,2]]-V2[:nl][Fw[:,0]]); lo_=pack(V2[:nl],N2[:nl],W2[:nl],Fw,cu) if n!='elephant' else None; print('  body',hi['n'],len(F2))
    dd=dict(bones=bn,mesh=hi,**(dict(fur=lo_) if lo_ else {}),clips={k:dict(fps=fps[k],n=len(M),m=b64(M.transpose(0,1,3,2),'f4')) for k,M in cl.items()}); json.dump(dd,open('/home/claude/super-fungo/models/sv_%s.json'%n,'w'),separators=(',',':'))
json.dump(out,open(O+'anim.json','w'),separators=(',',':')); import os; print(os.path.getsize(O+'anim.json')//1024,'KB')
