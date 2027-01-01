"""-> models/cr_kit.json, cr_an.json, data_cr.js"""
import sys,pickle,gzip,json,base64,numpy as np,cv2,math
sys.path.insert(0,'/home/claude/super-fungo/tools/cactus'); sys.path.insert(0,'/home/claude/super-fungo/tools/feast2'); import types; glq=types.ModuleType('glq'); exec(open('/home/claude/super-fungo/tools/cactus/glqc.py').read().replace('np.round(n*127/8)*8','np.round(n*127/2)*2'),glq.__dict__); import machine as M; UVS={}
O='/home/claude/work/cs/out/'; G='/home/claude/super-fungo/'; g=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); parts=[]; names=[]
def out(n,mat,P,N,C,UV,F):
    for s in range(0,len(F),21000): f=F[s:s+21000]; u,i=np.unique(f,return_inverse=True); parts.append(dict(name=n,mat=mat,pos=g(P[u]),nrm=g(N[u]),col=np.c_[np.clip(C[u],0,1),np.ones(len(u))],idx=i.reshape(-1,3),uv=UV[u]))
for k,d in [('sec',M.sector())]+list(M.props().items())+[('pav',M.pavilion()),('drum',M.drum())]:
    for m,q in d.items():
        if m in('wood','tub','oak','wall','roof','floor'): lo=q['UV'].min(0); hi=q['UV'].max(0); UVS[m]=[round(float(v),4) for v in(*lo,*(hi-lo))]; q['UV']=(q['UV']-lo)/(hi-lo)
        out(k+'.'+m,k+'.'+m,q['P'],q['N'],q['C'],q['UV'],q['F'])
glq.write(G+'models/cr_kit.json',parts); print('kit',len(parts),sum(len(p['idx']) for p in parts)); parts=[]
import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI
import bpy
def thin(P,F,n):
    me=bpy.data.meshes.new('t'); me.from_pydata(P.tolist(),[],F.tolist()); ob=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(ob); m=ob.modifiers.new('d','DECIMATE'); m.ratio=n/len(F); m.use_collapse_triangulate=True; e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co',v); f=np.array([list(p.vertices) for p in e.polygons]); return v.reshape(-1,3),f
A=pickle.load(open(O+'an.pkl','rb')); POLE=dict(horse=885/172,dragon=985/155,giraffe=612/113,rooster=978/165); SC=dict(horse=.92,dragon=.92,giraffe=.80,rooster=.92); J={}
for k,a in A.items():
    s=SC[k]; off=np.array([POLE[k],0,a['lo']]); P=(a['P']-off)*s; N=a['N']; F=a['F']; out(k,k,P,N,np.ones((len(P),3)),a['uv'],F); p2,f2=thin(P,F,3600); from scipy.spatial import cKDTree; i=cKDTree(P).query(p2)[1]; out(k+'_s',k+'_s',p2,N[i],np.ones((len(p2),3)),a['uv'][i],f2)
    R=RMI(trimesh.Trimesh(P*10,F,process=False)); x=np.arange(P[:,0].min(),P[:,0].max(),.1); v=np.full(len(x),-9.)
    for dy in(-.48,-.35,-.22): o=np.c_[x,0*x+dy,0*x+40]*10; l,i,_=R.intersects_location(o,np.tile([0,0,-1.],(len(x),1)),multiple_hits=False); v[i]=np.maximum(v[i],l[:,2]/10)
    J[k]=dict(x0=round(float(x[0]),3),dx=.1,top=[None if q<-5 else round(float(q),2) for q in v],hi=round(float(P[:,2].max()),2)); print(k,J[k]['x0'],round(float(x[-1]),2),'seat',J[k]['top'][int(-x[0]/.1)-8],'hi',J[k]['hi'])
glq.write(G+'models/cr_an.json',parts); print('an',sum(len(p['idx']) for p in parts))
# the hall's wall, its roof and its floor, painted here
r=np.random.default_rng(4); W,H=1024,1100; im=np.zeros((H,W,3),np.float32); yy,xx=np.mgrid[0:H,0:W]; B=lambda a,s:cv2.GaussianBlur(a,(0,0),s,borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT)
lap=((yy%30)/30.); im[:]=(np.array([.43,.47,.45])[::-1]*(1-.22*(lap<.10)[...,None])*(.92+.12*lap[...,None])); im*=(1+.05*B(r.normal(size=(H,W)),5)[...,None]/.06*.4)
out_=np.zeros((H,W,3),np.float32); g0=np.array([.98,.80,.46]); g1=np.array([.30,.42,.20]); t=np.clip((yy-180)/560.,0,1)[...,None]; out_[:]=g0*(1-t)+g1*t; 
for i in range(900):
    x,y=r.integers(0,W),int(170+r.random()**1.1*640); rad=int(r.uniform(7,26)); c=np.array([(.95,.78,.34),(.52,.60,.24),(.25,.38,.17),(.85,.55,.22),(1.,.93,.70)][r.integers(5)])*r.uniform(.7,1.15); m=np.zeros((H,W),np.float32); y0,y1,x0,x1=max(0,y-32),min(H,y+32),max(0,x-32),min(W,x+32); q=np.hypot(yy[y0:y1,x0:x1]-y,xx[y0:y1,x0:x1]-x); k=(.42*np.clip((rad-q)/2.,0,1)*(.7+.3*np.clip(q/rad,0,1)**4))[...,None]; out_[y0:y1,x0:x1]=out_[y0:y1,x0:x1]*(1-k)+c*k
for i in range(5): x=r.integers(60,W-60); w=r.integers(10,26); out_[:,x-w//2:x+w//2]*=.62
out_=B(out_,2.2); win=(yy>190)&(yy<820); fr=np.zeros((H,W),bool)
for e in np.linspace(0,W,5): fr|=np.abs(xx-e)<15
for e in(190,350,820): fr|=np.abs(yy-e)<15
fr|=(np.abs((xx%(W//8))-0)<5)|(np.abs((yy-190)%158)<4); q=win&~fr; im[q]=out_[q][:, :]; im[q]*=1.15; f2=win&fr; im[f2]=np.array([.09,.17,.14]); im[(yy>=805)&(yy<850)]=np.array([.12,.20,.17]); im[(yy>1050)]=np.array([.12,.20,.17]); im[(yy<40)]=np.array([.12,.20,.17])
wl=np.clip(im[...,::-1],0,1)
ro=np.zeros((512,512,3),np.float32); y2,x2=np.mgrid[0:512,0:512]; b=x2//32; tone=r.uniform(.86,1.1,16)[b%16]; ro[:]=np.array([.36,.52,.55]); ro*=(tone*(1-.45*((x2%32)<2)))[...,None]; ro*=(1+.05*cv2.GaussianBlur(r.normal(size=(512,512)),(0,0),sigmaX=.8,sigmaY=14)*6)[...,None]; ro=np.clip(ro[...,::-1],0,1)
fl=np.zeros((512,512,3),np.float32); fl[:]=(.30,.34,.38); fl*=(1+.9*cv2.GaussianBlur(r.normal(size=(512,512)),(0,0),9)+.06*r.normal(size=(512,512)))[...,None]; fl=np.clip(fl,0,1)
e=lambda im,q,ext='.webp':'data:image/webp;base64,'+base64.b64encode(cv2.imencode(ext,im,[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes()).decode(); rd=lambda n:cv2.imread(O+n+'.png',cv2.IMREAD_UNCHANGED)
T={n:e(rd(n),84) for n in('board','shield','drum','drumlow','deck','tub')}; T.update({n:e(rd('tx_'+n),84) for n in('horse','horse_palomino','horse_bay','horse_black','dragon','giraffe','rooster')}); u8=lambda a:(a*255).astype(np.uint8); cv2.imwrite(O+'wall.png',u8(wl)); T['wall']=e(u8(wl),80); T['roof']=e(u8(ro),78); T['floor']=e(u8(fl),60)
open(G+'data_cr.js','w').write('window.CR_TEX='+json.dumps(T)+';\nwindow.CR_AN='+json.dumps(J,separators=(',',':'))+';\nwindow.CR_UV='+json.dumps(UVS)+';\n'); print('data',len(open(G+'data_cr.js').read())//1024,'KB'); [print(f,len(gzip.compress(open(G+'models/'+f,'rb').read(),9))//1024,'KB gz') for f in('cr_kit.json','cr_an.json')]
