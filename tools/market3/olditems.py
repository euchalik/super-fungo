"""the bursts and Eric's three nuggets, taken over from the first kit's models/mk_items into mk3_bits (corner colors as they were)"""
import json,base64,zlib,numpy as np,sys; sys.path.insert(0,'.'); import glq
from meshlib import smooth_normals
j=json.load(open('/home/claude/super-fungo/models/mk_items.json')); u=j['buffers'][0]['uri']; b=base64.b64decode(u.split(',',1)[1]); b=zlib.decompress(b) if 'zlib' in u[:40] else b
CT={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8,5122:np.int16,5120:np.int8}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; n=NC[a['type']]; t=CT[a['componentType']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); sz=np.dtype(t).itemsize; st=v.get('byteStride') or n*sz
    if st==n*sz: r=np.frombuffer(b,t,a['count']*n,o).reshape(-1,n)
    else: r=np.stack([np.frombuffer(b,t,n,o+k*st) for k in range(a['count'])])
    return r/{5123:65535,5121:255,5122:32767,5120:127}[a['componentType']] if a.get('normalized') else r
out=[]; S={}
for nd in j['nodes']:
    if 'mesh' not in nd: continue
    t,s=np.array(nd.get('translation',[0,0,0])),np.array(nd.get('scale',[1,1,1]))
    for pr in j['meshes'][nd['mesh']]['primitives']:
        nm=j['materials'][pr['material']]['name']; 
        if not nm.startswith(('it_bz','it_dino')): continue
        A=pr['attributes']; P=acc(A['POSITION'])*s+t; F=acc(pr['indices']).reshape(-1,3).astype(int); C=acc(A['COLOR_0'])[:,:3] if 'COLOR_0' in A else np.ones((len(P),3)); uv=acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else np.zeros((len(P),2)); N=acc(A['NORMAL']) if 'NORMAL' in A else smooth_normals(P,F); k,mt=nm.split('__')
        if mt=='dx_matte': out.append(dict(name=k+'__D_crumb',mat=k+'__D_crumb',pos=P,nrm=N,col=np.c_[np.sqrt(np.clip((.55+.45*np.clip(P[:,1]/1.2,0,1))[:,None]*np.ones((1,3))/2.,0,1)),np.ones(len(P))],uv=np.c_[uv[:,0],1-uv[:,1]],idx=F)); continue
        if mt.startswith('fx_'): C=C*np.array([.42,.66,.22])*(.8+.4*(np.random.default_rng(3).random((len(P),1))))
        S[k]=(P,N,np.clip(C,0,1),F); out.append(dict(name=k+'__V_wax',mat=k+'__V_wax',pos=P,nrm=N,col=np.c_[np.clip(C,0,1),np.ones(len(P))],uv=None,idx=F))
def dye(new,old,c,s=1.):
    P,N,C,F=S[old]; g=C.mean(1,keepdims=True); g=g/g.mean(); out.append(dict(name=new+'__V_wax',mat=new+'__V_wax',pos=P*s,nrm=N,col=np.c_[np.clip(np.array(c)*g,0,1),np.ones(len(P))],uv=None,idx=F))
for i in range(3): dye('it_bzred%d'%i,'it_bzcrumb%d'%i,(.86,.20,.17),1.0+.2*i); dye('it_bzcream%d'%i,'it_bzcrumb%d'%i,(.97,.90,.66),.85+.2*i); dye('it_bzrind%d'%i,'it_bzpeel%d'%(i%2),(.16,.36,.12),1.0); dye('it_bzskinr%d'%i,'it_bzpeel%d'%(i%2),(.72,.07,.09),.8); dye('it_bzyel%d'%i,'it_bzcrumb%d'%i,(.99,.88,.52),.8+.2*i); dye('it_bzpeelb%d'%i,'it_bzpeel%d'%(i%2),(.95,.76,.12),1.1)
dye('it_bzdropr','it_bzjuice',(.90,.13,.10)); dye('it_bzdropc','it_bzjuice',(.98,.95,.80)); dye('it_bzice','it_bzjuice',(.80,.93,1.),1.3)
glq.write('/home/claude/super-fungo/models/mk3_bits.json',out); print(len(out),sum(len(p['idx']) for p in out),sorted(S))
