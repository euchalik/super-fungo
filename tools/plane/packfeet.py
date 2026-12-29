# work/legs/feet.npy + the pictures of shoes and cloth -> models/pl_feet.json
import sys,json,numpy as np,cv2,base64,gzip; sys.path.insert(0,'/home/claude/super-fungo/tools/oak'); import glwq
def skirt(q):      # the front of the ankle was cut off above the tongue: carry its edge down into the shoe (v1239)
    from collections import Counter
    p=np.array(q['pos'],float); F=np.array(q['idx']); n=np.array(q['nrm'],float); c=np.array(q['col'],float); _,w=np.unique(p.round(4),axis=0,return_inverse=True); w=w.ravel(); E=Counter(); D={}
    for t in F:
        for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): k=tuple(sorted((w[a],w[b]))); E[k]+=1; D[k]=(a,b)
    cz=p[:,2].min()*.5+p[:,2].max()*.5; ed=[D[k] for k,v in E.items() if v==1 and p[list(D[k]),1].max()<3.9 and p[list(D[k]),1].min()>1.5 and p[list(D[k]),2].mean()>-6.6]
    P=[p];N=[n];C=[c];G=[F]; m=len(p)
    for a,b in ed:
        q4=np.array([p[a],p[b],p[b]*[.96,0,1]+[0,1.2,-.25],p[a]*[.96,0,1]+[0,1.2,-.25]]); nn=(n[a]+n[b])/2*[1,0,1]; nn/=np.linalg.norm(nn)+1e-9; cc=np.array([c[a],c[b],c[b]*[.35,.3,.28,1],c[a]*[.35,.3,.28,1]]); P.append(q4); N.append(np.array([n[a],n[b],nn,nn])); C.append(cc); G.append(np.array([[m+1,m,m+3],[m+1,m+3,m+2]])); m+=4
    print(q['name'],'skirt',len(ed)); return dict(q,pos=np.vstack(P).astype(np.float32),nrm=np.vstack(N).astype(np.float32),col=np.vstack(C).astype(np.float32),idx=np.vstack(G))
def hem(q,BODY):        # (v1244) the simulated cuffs had folded in on themselves here and there, which showed as a dark hole: they are let out round and even again, falling free of the ankle
    from collections import Counter
    from scipy.sparse import coo_matrix,diags
    p=np.array(q['pos'],float); F=np.array(q['idx']); K,w=np.unique(p.round(4),axis=0,return_inverse=True); w=w.ravel(); n=len(K); I=w[F]; E=np.sort(np.vstack([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1); U,c=np.unique(E,axis=0,return_counts=True); lo=np.percentile(K[np.unique(U[c==1])][:,1],8)
    bd=np.zeros(n,bool); be=U[c==1]; be=be[(K[be][:,:,1]<lo+3.6).all(1)]; bd[be.ravel()]=True; A=coo_matrix((np.ones(len(U)*2),(np.r_[U[:,0],U[:,1]],np.r_[U[:,1],U[:,0]])),(n,n)).tocsr(); B=coo_matrix((np.ones(len(be)*2),(np.r_[be[:,0],be[:,1]],np.r_[be[:,1],be[:,0]])),(n,n)).tocsr(); M=diags((~bd).astype(float))@A+B; dg=np.asarray(M.sum(1)).ravel(); M=diags(1/np.maximum(dg,1))@M; t=np.clip((lo+3.4-K[:,1])/2.6,0,1); t=t*t*(3-2*t); t[dg==0]=0; X=K.copy()
    for _ in range(70): X=X+(M@X-X)*(.6*t)[:,None]
    uv=np.array(q['uv'],float); hh=[abs(np.corrcoef(uv[:,j],p[:,1])[0,1]) for j in (0,1)]; j=int(np.argmax(hh)); v0=np.zeros(n); cn=np.bincount(w,minlength=n); v0=np.bincount(w,uv[:,j],n)/cn; sp=np.abs(uv[:,j]-v0[w]).max(); v=v0.copy()      # the stitching runs level with the cuff again
    for _ in range(70): v=v+(M@v-v)*(.6*t)
    if sp<.02: uv[:,j]+=(v-v0)[w]
    print('uv',j,np.round(hh,2),'seam',round(sp,3))
    # smoothing draws it in: back out to the girth it had
    k=t>0; Z=X[k]; O=K[k]; bins=np.linspace(O[:,1].min(),O[:,1].max()+1e-6,9); b=np.digitize(O[:,1],bins)-1; r0=np.zeros(8); r1=np.zeros(8); cx=np.zeros((8,2))
    for j in range(8):
        m=b==j
        if m.sum()<6: r0[j]=r1[j]=1; cx[j]=cx[j-1]; continue
        cx[j]=Z[m][:,[0,2]].mean(0); r0[j]=np.percentile(np.linalg.norm(O[m][:,[0,2]]-O[m][:,[0,2]].mean(0),axis=1),62); r1[j]=np.percentile(np.linalg.norm(Z[m][:,[0,2]]-cx[j],axis=1),50)
    mid=(bins[1:]+bins[:-1])/2; f_=np.interp(O[:,1],mid,r0/r1); c_=np.c_[np.interp(O[:,1],mid,cx[:,0]),np.interp(O[:,1],mid,cx[:,1])]; f_=1+(np.clip(f_,1,1.6)-1)*t[k]; Z[:,[0,2]]=c_+(Z[:,[0,2]]-c_)*f_[:,None]; X[k]=Z
    if q['name'] in ('combat-cloth','oxford-cloth'): X[:,1]-=.9*t      # down over the top of the boot
    from scipy.spatial import cKDTree      # the shoe and the ankle push the cloth out, as in the simulation, a little smoothing after each push
    bp=[];bn=[]
    for r in BODY:
        a_=np.array(r['pos'],float); T_=a_[np.array(r['idx'])]; g_=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]); L_=np.linalg.norm(g_,axis=1); k_=L_>1e-7; T_=T_[k_]; g_=g_[k_]/L_[k_][:,None]; vn_=np.array(r['nrm'],float)[np.array(r['idx'])[k_]].mean(1); g_*=np.sign((g_*vn_).sum(1)+1e-9)[:,None]
        for w_ in ((1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)): bp.append((T_*np.array(w_)[None,:,None]).sum(1)); bn.append(g_)
    bp=np.vstack(bp); bn=np.vstack(bn); hiq=bp[:,1]>1.0; bp=bp[hiq]; bn=bn[hiq]; low=K[:,1]<lo+5; ctr=X[t>.3][:,[0,2]].mean(0)
    # outward for a leg inside a trouser is away from the leg's middle at that height
    ys=np.arange(1,bp[:,1].max(),.25); cx=np.array([np.median(X[low&(np.abs(X[:,1]-max(y,X[low][:,1].min()+.4))<.6)][:,[0,2]],0) for y in ys]); tr=cKDTree(bp); GAP=.20
    for it in range(60):
        L=np.where(low)[0]; dd,ii=tr.query(X[L],k=12); c_=np.c_[np.interp(X[L][:,1],ys,cx[:,0]),np.interp(X[L][:,1],ys,cx[:,1])]; rad=X[L][:,[0,2]]-c_; rl=np.linalg.norm(rad,axis=1); rd=np.c_[rad[:,0]/rl,0*rl,rad[:,1]/rl]
        # how far the body reaches along this direction, among the body points at this height and bearing
        out_=np.zeros(len(L)); q_=bp[ii]-X[L][:,None]; al=(q_*rd[:,None]).sum(2); si=np.linalg.norm(q_-al[:,:,None]*rd[:,None],axis=2); re=np.where(si<.22,al,-9).max(1); out_=np.clip(re+GAP,0,.5)
        X[L]+=rd*out_[:,None]
        if it<52: X=X+(M@X-X)*(.30*np.clip(t*1.5,0,1))[:,None]
    print('  still inside',int((out_>.05).sum()))
    pn=X[w]; fn=np.cross(pn[F[:,1]]-pn[F[:,0]],pn[F[:,2]]-pn[F[:,0]]); N=np.zeros((n,3)); [np.add.at(N,I[:,j],fn) for j in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; nn=N[w]; o=np.array(q['nrm'],float); tw=t[w][:,None]; sg=np.sign((nn*o).sum(1).mean()); nn=o*(1-tw)+nn*sg*tw; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    print(q['name'],'hem moved up to',np.linalg.norm(X-K,axis=1).max().round(2),'girth',(r0/r1).round(2)); return dict(q,uv=uv.astype(np.float32),pos=pn.astype(np.float32),nrm=nn.astype(np.float32))
W='/home/claude/work/legs/'; f='/home/claude/super-fungo/models/pl_feet.json'; P=list(np.load(W+'feet.npy',allow_pickle=True)); P=[skirt(q) if q['name'].endswith('-leg') and q['name']!='bare-leg' else q for q in P]; P=[dict(q,idx=np.array([t for t in q['idx'] if np.array(q['pos'])[t,1].min()<2.55])) if q['name']=='oxford-shoe' else q for q in P];      # the scan's torn collar
P=[hem(q,[r for r in P if r['name'].split('-')[0]==q['name'].split('-')[0] and not r['name'].endswith(('-cloth','-nail'))]) if q['name'].endswith('-cloth') else q for q in P]; np.save(W+'feet2.npy',np.array(P,object),allow_pickle=True); glwq.write(f,P); T={}
def clean(t):      # the canvas shoe: its lining and tongue were dark, striped and carried a maker's name; plain canvas there, shaded softly (v1239)
    m=np.zeros(t.shape[:2],np.uint8); m[380:1024,492:712]=255; M=t[:,:,:3].max(2); d=cv2.dilate(((M<176)&(m>0)).astype(np.uint8),np.ones((5,5))); m=m*d; yy,xx=np.mgrid[:t.shape[0],:t.shape[1]]; m[(xx-492)*1.0+(yy-380)*1.0<150]=0; m[M<4]=0
    l=t[:,:,:3].astype(np.float32).max(2); w=(l>4).astype(np.float32); s=cv2.GaussianBlur(l*w,(0,0),14)/(cv2.GaussianBlur(w,(0,0),14)+1e-3); s=np.clip(.55+.45*(s-70)/120,.55,1)[:,:,None]; c=np.array([44,152,222.])*s; o=t.copy(); q=cv2.GaussianBlur(m,(0,0),1.2).astype(np.float32)[:,:,None]/255; q=q*(m>0)[:,:,None]; o[:,:,:3]=np.clip(t[:,:,:3]*(1-q)+c*q,0,255); return o
if __name__=='__main__' and not cv2.imread(W+'t_canvas0.png') is not None: cv2.imwrite(W+'t_canvas0.png',cv2.imread(W+'t_canvas.png'))
cv2.imwrite(W+'t_canvas.png',clean(cv2.imread(W+'t_canvas0.png')))
for k in ('boot','chukka','canvas','combat','oxford'):
    for s,n,q in (('t_'+k,k,84),('c_'+k,k+'_c',86)): cv2.imwrite(W+n+'.webp',cv2.imread(W+s+'.png'),[cv2.IMWRITE_WEBP_QUALITY,q]); T[n]='data:image/webp;base64,'+base64.b64encode(open(W+n+'.webp','rb').read()).decode()
j=json.load(open(f)); j['extras']=dict(tex=T,joints=json.load(open(W+'joints.json')),credit='Shoes: Google Scanned Objects by Google Research, CC-BY 4.0, changed. Legs: MakeHuman body, CC0.'); json.dump(j,open(f,'w'),separators=(',',':')); d=open(f,'rb').read(); print('KB',len(d)//1024,'gz',len(gzip.compress(d,9))//1024)
