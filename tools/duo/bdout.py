# bdout.write: a creature for the level (models/bd_<n>.json): skin, moves per frame, and a face: eyeballs, lids and gleams on bones of their own that the game turns (duo.js)
import numpy as np,json,base64,zlib,cv2,os,math
W='/home/claude/work/duo/'; G3=np.array([[0,-1,0],[0,0,1],[-1,0,0.]]); G=np.eye(4); G[:3,:3]=G3; Gi=G.T
def write(n,HT,P,N,UV,T,WM,B,clips,Z,off,col):
    B=list(B); off=np.array(off,float); H=B.index('head'); FB=['lidU.L','lidD.L','gl.L','lidU.R','lidD.R','gl.R']; A=B+FB
    tex=cv2.imread(W+n+'_tex.png'); th=1024; S=[(14,12,12),(250,250,250),col['lid'][::-1],col['ring'][::-1]]; strip=np.zeros((64,1024,3),np.uint8)
    for i,c in enumerate(S): strip[:,i*256:(i+1)*256]=c
    big=np.vstack([tex,strip]); ps=[P];ns=[N];us=[np.c_[UV[:,0],(1-UV[:,1])*1024/1088]];ts=[T];ws=[np.c_[WM,np.zeros((len(P),6))]]; k=len(P)
    for s,S_ in enumerate('LR'):
        for nm,c,b in (('ball',0,H),('ring',3,H),('glA',1,len(B)+s*3+2),('glB',1,len(B)+s*3+2),('lidU',2,len(B)+s*3),('lidD',2,len(B)+s*3+1)):
            p=Z[nm+S_+'_P']+off; ps.append(p); ns.append(Z[nm+S_+'_N']); us.append(np.tile([(c*256+128)/1024,1056/1088],(len(p),1))); ts.append(Z[nm+S_+'_T']+k); w=np.zeros((len(p),len(A))); w[:,b]=1; ws.append(w); k+=len(p)
    P=np.vstack(ps)*HT; N=np.vstack(ns); U=np.vstack(us); T=np.vstack(ts); WM=np.vstack(ws); gp=P@G3.T; gn=N@G3.T
    q=float(np.abs(gp).max()/32000); z=lambda a:base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(),9)).decode(); top=np.argsort(-WM,1)[:,:4]; w4=np.take_along_axis(WM,top,1); w4/=w4.sum(1,keepdims=True); wi=np.floor(w4*255+.5).astype(int); wi[:,0]+=255-wi.sum(1)
    F=dict(pos=np.round(gp/q).astype(np.int16),nrm=np.round(gn*127).astype(np.int8),col=np.full((len(P),4),255,np.uint8),idx=T.astype(np.uint16),sj=top.astype(np.uint8),sw=wi.astype(np.uint8)); mesh=dict(n=len(P),q=1,ps=q,i32=False,z=1)
    for a,b in F.items(): mesh[a]=z(b); mesh['L_'+a]=b.nbytes
    mesh['uv']=base64.b64encode(np.round(U*65535).clip(0,65535).astype(np.uint16).tobytes()).decode(); C={}
    for nm,(fps,fr) in clips.items():
        o=[]
        for D in fr:
            for b in A: m=D[b if b in D else 'head'].copy(); m[:3,3]*=HT; o.append((G@m@Gi).T.ravel())
        a=np.array(o,np.float16); C[nm]=dict(fps=fps,n=len(fr),h=1,m=z(a),L=a.nbytes)
    f=lambda v:[round(float(x),5) for x in G3@v]; face=dict(b=len(B),head=H,R=round(float(Z['R'])*HT,5),ab=[round(float(x)*HT,5) for x in Z['ab']],eyes=[dict(o=f((Z['O'][i]+off)*HT),n=f(Z['n'][i]),up=f(Z['up'][i]),rt=f(Z['rt'][i])) for i in (0,1)])
    cv2.imwrite(W+n+'_bd.webp',big,[cv2.IMWRITE_WEBP_QUALITY,90]); out='/home/claude/super-fungo/models/bd_%s.json'%n
    json.dump(dict(bones=A,mesh=mesh,clips=C,face=face,tex='data:image/webp;base64,'+base64.b64encode(open(W+n+'_bd.webp','rb').read()).decode()),open(out,'w'),separators=(',',':')); print('bd',n,'verts',len(P),'tris',len(T),'KB',os.path.getsize(out)//1024,'bones',len(A))
