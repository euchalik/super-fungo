# packhi.py : baked groups (hi_<group>) -> models/pl_seat.json, pl_stuff.json : cleaned of grain (Intel's denoiser), toned like the rest of the cabin, as webp. (v1241)
import sys,json,os,base64,numpy as np,cv2,gzip; sys.path.insert(0,'/home/claude/super-fungo/tools/oak'); import glwq,oidn
W='/home/claude/work/pl/'; M='/home/claude/super-fungo/models/'
def dn(P):
    P=np.ascontiguousarray(P.astype(np.float32)); R=np.zeros_like(P); d=oidn.NewDevice(); oidn.CommitDevice(d); f=oidn.NewFilter(d,'RT'); oidn.SetSharedFilterImage(f,'color',P,oidn.FORMAT_FLOAT3,P.shape[1],P.shape[0]); oidn.SetSharedFilterImage(f,'output',R,oidn.FORMAT_FLOAT3,P.shape[1],P.shape[0])
    try: oidn.RawFunctions.oidnSetFilterBool(f,b'hdr',True)
    except Exception as e: print('hdr',e)
    oidn.CommitFilter(f); oidn.ExecuteFilter(f); print(oidn.GetDeviceError(d)); return R
def tm(x): x=np.maximum(0,x); y=x**(1/2.2); return np.where(y<.70,y,.70+.26*(1-np.exp(-(y-.70)/.26)))
EXP={'seat':2.05,'stuff':2.6}; Q={'seat':84,'stuff':84}
for g in sys.argv[1:]:
    P=np.load(W+f'hi_{g}_raw.npy'); hole=P.max(2)<=0; R=dn(np.minimum(P,6)); R=R*.8+np.minimum(P,6)*.2 if 0 else R; C=tm(R*EXP[g]); C=(C*255).clip(0,255).astype(np.uint8)[:,:,::-1]; f=W+f'hi_{g}.webp'; cv2.imwrite(f,C,[cv2.IMWRITE_WEBP_QUALITY,Q[g]]); cv2.imwrite(W+f'hi_{g}.jpg',C)
    parts=list(np.load(W+f'hi_{g}.npy',allow_pickle=True)); F=M+f'pl_{g}.json'; glwq.write(F,parts); j=json.load(open(F)); j['extras']=dict(tex='data:image/webp;base64,'+base64.b64encode(open(f,'rb').read()).decode()); json.dump(j,open(F,'w'),separators=(',',':')); d=open(F,'rb').read(); print(g,[(p['name'],len(p['idx'])) for p in parts],'tex KB',os.path.getsize(f)//1024,'gz KB',len(gzip.compress(d,9))//1024)
