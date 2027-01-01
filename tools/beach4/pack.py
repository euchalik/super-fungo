"""-> models/b4_kit.json and data_b4.js (pictures)"""
import sys,pickle,gzip,json,base64,numpy as np,cv2; sys.path.insert(0,'/home/claude/super-fungo/tools/cactus'); import glqc as glq; W='/home/claude/work/bc/'; G='/home/claude/super-fungo/'
g=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); parts=[]
def out(n,P,N,C,UV,F,a=None):
    for s in range(0,len(F),21000): f=F[s:s+21000]; u,i=np.unique(f,return_inverse=True); parts.append(dict(name=n,mat=n,pos=g(P[u]),nrm=g(N[u]),col=np.c_[np.clip(C[u],0,1),np.ones(len(u)) if a is None else a[u]],idx=i.reshape(-1,3),uv=UV[u]))
D=pickle.load(open(W+'party.pkl','rb'))
for m,q in D.items():
    F=q['F']
    if m=='wood' : 
        cx=q['P'][F].mean(1)[:,0]; k=np.floor((cx+20)/30).astype(int)      # near and far apart, so what is off the screen is not drawn
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; n=len(q['P']); lb=cc(sp.coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(n,n)),directed=False)[1]; lf=lb[F[:,0]]; cm=np.bincount(lf,cx)/np.maximum(np.bincount(lf),1); k=np.floor((cm[lf]+20)/30).astype(int)
        for j in np.unique(k): out(m,q['P'],q['N'],q['C'],np.zeros((n,2)),F[k==j])
    else: out(m,q['P'],q['N'],q['C'],np.zeros((len(q['P']),2)),F)
S=pickle.load(open(W+'sea.pkl','rb'))
for n,l in S.items():
    for q in l: out(n+('_eye' if q['m']=='eye' else ''),q['P'],q['N'],q['C'],q['UV'],q['F'],q['W'])
glq.write(G+'models/b4_kit.json',parts); print(len(parts),'parts',sum(len(p['idx']) for p in parts),'tris',len(gzip.compress(open(G+'models/b4_kit.json','rb').read(),9))//1024,'KB gz')
e=lambda im,q:'data:image/webp;base64,'+base64.b64encode(cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes()).decode()
J=json.load(open(W+'party.json')); J['L']={k:[float(v) for v in l[0]['L']] for k,l in S.items()}
open(G+'data_b4.js','w').write('window.B4_TEX='+json.dumps({'whale':e(cv2.imread(W+'sk_whale.png'),84),'clouds':e(cv2.imread(W+'clouds.png',cv2.IMREAD_UNCHANGED),82)})+';\nwindow.B4_P='+json.dumps(J,separators=(',',':'))+';\n'); print(len(open(G+'data_b4.js').read())//1024,'KB pictures')
