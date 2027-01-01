"""-> models/sl_trees.json, models/sl_kit.json, data_sl.js (every lamp: place, chance, sway)"""
import pickle,json,base64,gzip,types,sys,math,os,numpy as np
sys.path.insert(0,'/home/claude/super-fungo/tools/carousel'); glq=types.ModuleType('glq'); exec(open('/home/claude/super-fungo/tools/cactus/glqc.py').read().replace('np.round(n*127/8)*8','np.round(n*127/2)*2').replace('cc*255/CS_','cc*255').replace('.round(','.round(') .replace('*CS_)','*1)'),glq.__dict__)
O='/home/claude/work/sl/'; G='/home/claude/super-fungo/'; g=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); r=np.random.default_rng(2); nr=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); parts=[]
def out(n,P,N,C,F,UV=None,a=None):
    for s in range(0,len(F),21000): f=F[s:s+21000]; u,i=np.unique(f,return_inverse=True); parts.append(dict(name=n,mat=n,pos=g(P[u]),nrm=g(N[u]),col=np.c_[np.clip(C[u],0,1),np.ones(len(u))],idx=i.reshape(-1,3),uv=None if UV is None else UV[u]))
enc=lambda S:np.sqrt(np.clip(S/230,0,1))
LAMP={}
def lamps(k,B):      # x u d int16 in 1/200 tile, then chance, class, sway, along : uint8
    q=np.zeros(len(B),dtype=[('p','<i2',3),('c','u1',4)]); q['p']=np.round(np.c_[B[:,0],B[:,2],B[:,1]]*200).clip(-32767,32767); q['c']=np.c_[r.integers(0,256,len(B)),B[:,3],np.clip(B[:,4]*255,0,255),np.clip(B[:,5]*255,0,255)].astype(np.uint8); LAMP[k]=base64.b64encode(q.tobytes()).decode()
tot=0
for k in range(11):
    t=pickle.load(open(O+f't{k}.pkl','rb')); S=enc(t['S']); out(f'bark{k}',t['P'],t['N'],np.c_[S,S,S],t['F']); x0=float(t['x'])
    # the cord itself, along the limbs near his path
    if k<8:
        V=[];NN=[];F=[];n0=0
        for q,n,cls in t['cords']:
            if cls in('crown','back','root'): continue
            q=q[::3]; n=n[::3]; tg=nr(np.gradient(q,axis=0)); sd=np.cross(tg,n)*.034; m=len(q); V+=[q+sd+n*.040,q-sd+n*.040]; NN+=[n,n]; i=np.arange(m-1); ok=(n[:-1,1]<.35)&(np.linalg.norm(np.diff(q,axis=0),axis=1)<.6); i=i[ok]; F.append(np.r_[np.c_[i,i+m,i+m+1],np.c_[i,i+m+1,i+1]]+n0); n0+=2*m
        V=np.vstack(V); NN=np.vstack(NN); F=np.vstack(F); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); b=(fn*NN[F[:,0]]).sum(1)<0; F[b]=F[b][:,::-1]; out(f'cord{k}',V,NN,np.ones((len(V),3)),F)
    B=t['B']; B=np.c_[B[:,:3]-[x0,0,0],B[:,3],0*B[:,0],0*B[:,0]]; D=t['DB']; ph=np.minimum(D[:,4],1); D=np.c_[D[:,:3]-[x0,0,0],(8+D[:,3]%240),np.minimum(1,ph*t['DR'][D[:,3].astype(int),3]/14),ph]; lamps(f't{k}',np.r_[B,D]); tot+=len(B)+len(D)
glq.write(G+'models/sl_trees.json',parts); print('trees',sum(len(p['idx']) for p in parts),'lamps',tot); parts=[]
P=pickle.load(open(O+'parts.pkl','rb'))
for k,v in P.items():
    if 'F' in v: S=enc(v['S']*1.2); out(k,v['P'],v['N'],np.c_[S,S,S],v['F']); B=v['B']; lamps(k,np.c_[B,0*B[:,0],0*B[:,0],0*B[:,0]])
    else:
        for m,q in v.items(): out((k+'__'+m) if k.startswith('ax_') else k+'.'+m,q['P'],q['N'],q['C'],q['F'],q['UV'])
glq.write(G+'models/sl_kit.json',parts); print('kit',sum(len(p['idx']) for p in parts))
open(G+'data_sl.js','w').write('window.SL_LAMP='+json.dumps(LAMP)+';\n'); print('data',len(gzip.compress(open(G+'data_sl.js','rb').read(),9))//1024,'KB gz'); [print(f,len(gzip.compress(open(G+'models/'+f,'rb').read(),9))//1024,'KB gz') for f in('sl_trees.json','sl_kit.json')]
