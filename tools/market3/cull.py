import bpy,sys,time,pickle,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector
OUT=pickle.load(open('/home/claude/work/mk/out/baked.pkl','rb')); DYN=('items','scale','dinobox'); obs=[k for k,d in OUT.items() if 'L' in d]; t0=time.time()
# ---- what can be seen: rays from where the camera goes to every triangle's middle
solid=[k for k in obs if k[0] not in DYN and k[0]!='bananas']; Vs,Fs,of=[],[],{}; n=0
for k in solid: Vs.append(OUT[k]['P']); Fs.append(OUT[k]['F']+n); of[k]=n; n+=len(OUT[k]['P'])
Vs=np.vstack(Vs); Fs=np.vstack(Fs); bv=BVHTree.FromPolygons(Vs.tolist(),Fs.tolist(),epsilon=0); print('bvh',round(time.time()-t0),flush=True)
def eye_rows(x):
    for a,b,l in ((-9,27,(-42.5,-38.5,-47)),(27,67,(-42.5,-34,-29.5)),(67,98,(-30,-36,-24,-45)),(98,131,(-41,-37,-46)),(131,148,(-42.5,-38)),(148,180,(-42.5,-36.5,-32)),(180,186,(-37,-45,-32)),(186,243,(-45.5,-40,-35,-31)),(243,400,(-42.5,-37,-32))):
        if a<=x<b: return l
    return (-42.5,)
tot=[0,0]; BF=((24.26,0.),(52.,0.),(24.26,-.24),(24.26,.24),(52.,-.2),(52.,.2),(24.26,-.5),(24.26,.5)); BF2=BF+((24.26,-.12),(24.26,.12),(24.26,.06),(24.26,-.06),(24.26,-.36),(24.26,.36),(52.,.1),(52.,-.1))
for k in solid:
    P,F=OUT[k]['P'],OUT[k]['F']; A,B,C=P[F[:,0]],P[F[:,1]],P[F[:,2]]; c=(A+B+C)/3; nr=np.cross(B-A,C-A); nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-12; ar=np.linalg.norm(np.cross(B-A,C-A),axis=1)/2; vis=np.zeros(len(F),bool); Q=[c,c+(A-c)*.86,c+(B-c)*.86,c+(C-c)*.86]; glow='glow' in k[1]
    for i in range(len(F)):
        done=False
        for pt in (Q if ar[i]>1.2 else Q[:1]):
          if done: break
          x,d,u=pt[i]
          for (back,f) in (BF2 if k[0]=='store' else BF):
              D=d+back; cx=min(330,max(-4,x+f*D)); 
              for eu in eye_rows(cx)+((-56.,-50.) if k[0]=='store' else ()):
                  if abs(u-eu)>.30*D+1.5: continue
                  v=np.array([x-cx,D,u-eu]); 
                  if v@nr[i]>0.02*D: continue
                  L=float(np.linalg.norm(v)); h=bv.ray_cast(Vector((cx,-back,eu)),Vector(v/L),L+1)
                  if h[0] is None or h[3]>L-.10: done=True; break
              if done: break
        vis[i]=done
    vv=np.zeros(len(P),bool); vv[F[vis].ravel()]=True; keep=vv[F].any(1); OUT[k]['keep']=keep; tot[0]+=len(F); tot[1]+=keep.sum()
print('seen',tot,round(time.time()-t0),'s',flush=True); pickle.dump(OUT,open('/home/claude/work/mk/out/baked.pkl','wb'))
