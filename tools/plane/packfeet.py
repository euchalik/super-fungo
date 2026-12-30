# work/legs/feet.npy + the pictures of shoes and cloth -> models/pl_feet.json
import sys,json,numpy as np,cv2,base64,gzip; sys.path.insert(0,'/home/claude/super-fungo/tools/oak'); import glwq
W='/home/claude/work/legs/'; f='/home/claude/super-fungo/models/pl_feet.json'; import subprocess; subprocess.run([sys.executable,'/home/claude/super-fungo/tools/plane/legs3.py'],check=True); P=list(np.load(W+'feet2.npy',allow_pickle=True)); P+=list(np.load(W+'flat.npy',allow_pickle=True)); glwq.write(f,P); T={}
def clean(t):      # the canvas shoe: its lining and tongue were dark, striped and carried a maker's name; plain canvas there, shaded softly (v1239)
    m=np.zeros(t.shape[:2],np.uint8); m[380:1024,492:712]=255; M=t[:,:,:3].max(2); d=cv2.dilate(((M<176)&(m>0)).astype(np.uint8),np.ones((5,5))); m=m*d; yy,xx=np.mgrid[:t.shape[0],:t.shape[1]]; m[(xx-492)*1.0+(yy-380)*1.0<150]=0; m[M<4]=0
    l=t[:,:,:3].astype(np.float32).max(2); w=(l>4).astype(np.float32); s=cv2.GaussianBlur(l*w,(0,0),14)/(cv2.GaussianBlur(w,(0,0),14)+1e-3); s=np.clip(.55+.45*(s-70)/120,.55,1)[:,:,None]; c=np.array([44,152,222.])*s; o=t.copy(); q=cv2.GaussianBlur(m,(0,0),1.2).astype(np.float32)[:,:,None]/255; q=q*(m>0)[:,:,None]; o[:,:,:3]=np.clip(t[:,:,:3]*(1-q)+c*q,0,255); return o
if __name__=='__main__' and not cv2.imread(W+'t_canvas0.png') is not None: cv2.imwrite(W+'t_canvas0.png',cv2.imread(W+'t_canvas.png'))
def sides(t):      # (v1245) round the sole the scan's white had torn into the orange cloth: orange again, down to a clean line
    q=[r for r in P if r['name']=='canvas-shoe'][0]; p=np.array(q['pos']); n=np.array(q['nrm']); u=np.array(q['uv']); H,Wd=t.shape[:2]; m=np.zeros((H,Wd),np.uint8); hm=np.zeros((H,Wd),np.float32)
    for f_ in np.array(q['idx']):
        c=p[f_].mean(0); nn=n[f_].mean(0)
        if 1.0<c[1]<2.0 and (-c[2]>2.9 and (abs(c[0]-.3)>.75 or -c[2]>5.2 or c[1]<1.55 and abs(nn[1])<.6)): cv2.fillPoly(m,[np.round(np.c_[u[f_,0]*Wd,(1-u[f_,1])*H]*16).astype(np.int32)],255,cv2.LINE_8,4)
    m=cv2.dilate(m,np.ones((3,3),np.uint8)); T_=t.astype(np.float32); pale=(T_.max(2)-T_.min(2)<70)&(T_.max(2)>70)&(m>0); pale=cv2.dilate(pale.astype(np.uint8),np.ones((5,5)))*(m>0); a=cv2.GaussianBlur(pale.astype(np.float32),(0,0),1.3)[:,:,None]; g=cv2.GaussianBlur(T_.mean(2),(0,0),3)[:,:,None]/200; o=T_*(1-a)+np.array([34,140,214.])*np.clip(.55+.45*g,.5,1.1)*a; print('sneaker sides',int(pale.sum())); return o.clip(0,255).astype(np.uint8)
cv2.imwrite(W+'t_canvas.png',sides(clean(cv2.imread(W+'t_canvas0.png'))))
for k in ('boot','chukka','canvas','combat','oxford'):
    for s,n,q in (('t_'+k,k,84),('c_'+k,k+'_c',86)): cv2.imwrite(W+n+'.webp',cv2.imread(W+s+'.png'),[cv2.IMWRITE_WEBP_QUALITY,q]); T[n]='data:image/webp;base64,'+base64.b64encode(open(W+n+'.webp','rb').read()).decode()
cv2.imwrite(W+'bare.webp',cv2.resize(cv2.imread(W+'t_bare.png'),(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,88]); T['bare']='data:image/webp;base64,'+base64.b64encode(open(W+'bare.webp','rb').read()).decode()
j=json.load(open(f)); j['extras']=dict(tex=T,tat='data:image/webp;base64,'+base64.b64encode(open('/home/claude/work/tat/tat.webp','rb').read()).decode(),joints=json.load(open(W+'joints.json')),credit='Shoes: Google Scanned Objects by Google Research, CC-BY 4.0, changed. Legs: MakeHuman body, CC0.'); json.dump(j,open(f,'w'),separators=(',',':')); d=open(f,'rb').read(); print('KB',len(d)//1024,'gz',len(gzip.compress(d,9))//1024)
