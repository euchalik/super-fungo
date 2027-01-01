"""Six butterflies' wings, one side each (body along the left edge, ahead is up). -> work/pr/wings.png, 3 x 2 cells of 320"""
import numpy as np,cv2; from scipy.interpolate import CubicSpline as CS
S=3; Z=320; n=Z*S; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); yy,xx=np.mgrid[0:n,0:n]/n; c3=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],np.float32)/255
def poly(p): t=np.linspace(0,1,len(p)+1); return CS(t,np.array(p+p[:1]),bc_type='periodic')(np.linspace(0,1,400))
F1=[(.01,.45),(.08,.28),(.34,.11),(.72,.03),(.94,.07),(.93,.20),(.84,.36),(.70,.50),(.40,.54),(.12,.52)]; H1=[(.01,.47),(.20,.47),(.52,.50),(.76,.58),(.82,.72),(.72,.88),(.50,.96),(.28,.90),(.11,.70)]
F2=[(.01,.45),(.08,.26),(.32,.08),(.66,.02),(.92,.09),(.97,.24),(.88,.42),(.70,.54),(.40,.55),(.12,.52)]; H2=[(.01,.47),(.20,.47),(.54,.50),(.80,.58),(.88,.74),(.76,.90),(.52,.97),(.28,.91),(.11,.70)]
H3=[(.01,.47),(.20,.47),(.52,.50),(.74,.58),(.76,.70),(.66,.80),(.63,.90),(.59,.985),(.53,.97),(.52,.86),(.36,.84),(.12,.68)]
#      fore hind  inner     outer     hind in   hind out  border    vein width, border width, spots
SP=[(F1,H1,'ffb02e','f4690f','ffb53a','f0620c','1c100c',1.5,.055,'monarch'),(F2,H2,'5fe0ff','1467f0','4fd2ff','1a56e8','0c1030',.5,.060,'morpho'),(F1,H3,'fff06a','ffd21f','fff27a','ffcf2a','15110c',.9,.050,'swallow'),
    (F1,H1,'ff9ad0','f0358f','ffb9dd','e8308c','4a0d3a',.7,.045,'rose'),(F2,H1,'c79bff','7a35e8','d9b0ff','8a3cf0','220a48',.6,.050,'violet'),(F1,H2,'8ff5c8','11b795','ffd36a','ff8a3a','07302c',.7,.050,'jade')]
out=np.zeros((2*Z,3*Z,4),np.float32)
for q,(f,h,a,b,a2,b2,bd,vw,bw,kind) in enumerate(SP):
    im=np.zeros((n,n,4),np.float32); bd=c3(bd)
    for p,c0,c1,o,fore in((poly(h),a2,b2,(.04,.50),0),(poly(f),a,b,(.02,.46),1)):
        m=np.zeros((n,n),np.uint8); cv2.fillPoly(m,[(p*n).astype(np.int32)],255,cv2.LINE_AA); D=cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5)/n; r=np.hypot(xx-o[0],yy-o[1]); g=ss(.12,.80,r)[...,None]; c=c3(c0)*(1-g)+c3(c1)*g
        # veins fan out from the root; between them, near the edge, pale spots in the dark border
        v=np.zeros((n,n),np.uint8); E=p[np.linspace(60,330,8 if fore else 7).astype(int)]; sp=np.zeros((n,n),np.float32)
        for k,e in enumerate(E):
            cc=(o[0]*.45+e[0]*.55,o[1]*.62+e[1]*.38); t=np.linspace(0,1,40)[:,None]; z=(1-t)**2*np.array(o)+2*t*(1-t)*np.array(cc)+t*t*e; cv2.polylines(v,[(z*n).astype(np.int32)],False,255,max(2,int(vw*2.2*S)),cv2.LINE_AA)
        for k in np.linspace(66,326,17).astype(int):
            e=p[k]; d=np.array(o)-e; L=np.linalg.norm(d); s_=e+d/L*(bw*.62); sp=np.maximum(sp,ss(.0125,.008,np.hypot(xx-s_[0],yy-s_[1])))
        wob=.010*np.sin(np.arctan2(yy-o[1],xx-o[0])*22); edge=ss(bw*1.25,bw*.95,D+wob)*ss(.10,.30,r)
        if kind=='swallow' and fore:      # tiger bars down from the front edge
            for X,l in((.20,.20),(.36,.26),(.52,.22),(.66,.15)): top=np.interp(X,p[:200,0][np.argsort(p[:200,0])],p[:200,1][np.argsort(p[:200,0])]); edge=np.maximum(edge,ss(.028,.018,np.abs(xx-X+.25*(yy-top)))*ss(top+l,top+l-.05,yy))
        if kind=='monarch' and fore: edge=np.maximum(edge,ss(.66,.78,xx)*ss(.24,.14,yy)); sp=np.maximum(sp,np.max([ss(.021,.014,np.hypot((xx-X)*.8,yy-Y)) for X,Y in((.76,.14),(.84,.17),(.71,.20))],0))
        vv=cv2.GaussianBlur(v.astype(np.float32)/255,(0,0),.5*S)[...,None]*(.9 if vw>1 else .55); c=c*(1-vv)+bd*vv; c=c*(1-edge[...,None])+bd*edge[...,None]; w=np.array([1,.97,.88]) if kind!='morpho' else np.array([.80,.95,1.]); c=c*(1-sp[...,None])+w*sp[...,None]
        if kind in('rose','violet','jade','swallow') and not fore or kind=='jade':      # an eye on the wing
            X,Y=(.60,.25) if fore else ((.58,.73) if kind!='swallow' else (.56,.78)); z=np.hypot(xx-X,yy-Y)
            for R,col in((.075,'fff3c8'),(.058,bd),(.036,'35b6ff' if kind!='violet' else 'ffcf4a'),(.014,'ffffff')): col=c3(col) if isinstance(col,str) else col; k=ss(R+.005,R-.003,z)[...,None]; c=c*(1-k)+col*k
        c=c*(1-.35*np.exp(-r/.07))[...,None]; M=(m/255.)[...,None]; im[...,:3]=np.where(M>0,c*M+im[...,:3]*(1-M),im[...,:3]); im[...,3:]=np.maximum(im[...,3:],M)
    al=cv2.resize(im[...,3],(Z,Z),interpolation=cv2.INTER_AREA); col=cv2.resize(im[...,:3]*im[...,3:],(Z,Z),interpolation=cv2.INTER_AREA)/np.maximum(al,1e-3)[...,None]; col=np.where(al[...,None]<.03,bd,col); out[q//3*Z:q//3*Z+Z,q%3*Z:q%3*Z+Z]=np.dstack([col,al])
u=np.clip(out*255,0,255).astype(np.uint8); cv2.imwrite('/home/claude/work/pr/wings.png',np.dstack([u[...,2::-1],u[...,3]]))
v=out[...,:3]*out[...,3:]+np.array([.45,.6,.85])*(1-out[...,3:]); cv2.imwrite('/tmp/wi.png',(np.vstack([np.hstack([x for k in range(3) for x in (v[j*Z:j*Z+Z,k*Z:k*Z+Z][:,::-1],v[j*Z:j*Z+Z,k*Z:k*Z+Z])]) for j in(0,1)])[...,::-1]*255).astype(np.uint8))
