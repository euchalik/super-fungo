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
W='/home/claude/work/legs/'; f='/home/claude/super-fungo/models/pl_feet.json'; P=list(np.load(W+'feet.npy',allow_pickle=True)); P=[skirt(q) if q['name'].endswith('-leg') and q['name']!='bare-leg' else q for q in P]; np.save(W+'feet2.npy',np.array(P,object),allow_pickle=True); glwq.write(f,P); T={}
def clean(t):      # the canvas shoe: its lining and tongue were dark, striped and carried a maker's name; plain canvas there, shaded softly (v1239)
    m=np.zeros(t.shape[:2],np.uint8); m[380:1024,492:712]=255; M=t[:,:,:3].max(2); d=cv2.dilate(((M<176)&(m>0)).astype(np.uint8),np.ones((5,5))); m=m*d; yy,xx=np.mgrid[:t.shape[0],:t.shape[1]]; m[(xx-492)*1.0+(yy-380)*1.0<150]=0; m[M<4]=0
    l=t[:,:,:3].astype(np.float32).max(2); w=(l>4).astype(np.float32); s=cv2.GaussianBlur(l*w,(0,0),14)/(cv2.GaussianBlur(w,(0,0),14)+1e-3); s=np.clip(.55+.45*(s-70)/120,.55,1)[:,:,None]; c=np.array([44,152,222.])*s; o=t.copy(); q=cv2.GaussianBlur(m,(0,0),1.2).astype(np.float32)[:,:,None]/255; q=q*(m>0)[:,:,None]; o[:,:,:3]=np.clip(t[:,:,:3]*(1-q)+c*q,0,255); return o
if __name__=='__main__' and not cv2.imread(W+'t_canvas0.png') is not None: cv2.imwrite(W+'t_canvas0.png',cv2.imread(W+'t_canvas.png'))
cv2.imwrite(W+'t_canvas.png',clean(cv2.imread(W+'t_canvas0.png')))
for k in ('boot','chukka','canvas','combat','oxford'):
    for s,n,q in (('t_'+k,k,84),('c_'+k,k+'_c',86)): cv2.imwrite(W+n+'.webp',cv2.imread(W+s+'.png'),[cv2.IMWRITE_WEBP_QUALITY,q]); T[n]='data:image/webp;base64,'+base64.b64encode(open(W+n+'.webp','rb').read()).decode()
j=json.load(open(f)); j['extras']=dict(tex=T,joints=json.load(open(W+'joints.json')),credit='Shoes: Google Scanned Objects by Google Research, CC-BY 4.0, changed. Legs: MakeHuman body, CC0.'); json.dump(j,open(f,'w'),separators=(',',':')); d=open(f,'rb').read(); print('KB',len(d)//1024,'gz',len(gzip.compress(d,9))//1024)
