import numpy as np, math
TAU=2*math.pi
def cr(pts, x):
    """Catmull-Rom through (x, v...) control points, evaluated at array x (clamped)"""
    P=np.array(pts,float); xs=P[:,0]; V=P[:,1:]; x=np.clip(np.asarray(x,float), xs[0], xs[-1]); out=np.zeros((len(x),V.shape[1]))
    for k,xx in enumerate(x):
        i=max(0,min(len(xs)-2, np.searchsorted(xs,xx)-1)); t=(xx-xs[i])/(xs[i+1]-xs[i]+1e-12)
        p0=V[max(0,i-1)]; p1=V[i]; p2=V[i+1]; p3=V[min(len(xs)-1,i+2)]
        out[k]=0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)
    return out
def ss(e0,e1,x): t=np.clip((x-e0)/(e1-e0+1e-12),0,1); return t*t*(3-2*t)
def vnormals(P,I):
    N=np.zeros_like(P); f=np.cross(P[I[:,1]]-P[I[:,0]], P[I[:,2]]-P[I[:,0]])
    for k in range(3): np.add.at(N, I[:,k], f)
    l=np.linalg.norm(N,axis=1,keepdims=True); l[l==0]=1; return N/l
def grid_idx(nr, nc, wrap):
    I=[]
    for i in range(nr-1):
        for j in range(nc if wrap else nc-1):
            a=i*nc+j; b=i*nc+(j+1)%nc; I+= [(a,b,a+nc),(b,b+nc,a+nc)]
    return np.array(I,np.int64)
def mix(a,b,t): a=np.asarray(a,float); b=np.asarray(b,float); t=np.asarray(t,float)[...,None]; return a*(1-t)+b*t

class Fish:
    def __init__(s, sp): s.sp=sp; s.parts=[]
    # --- body ---
    def body(s, NI=80, NJ=36, n=2.0):
        sp=s.sp; xs=np.linspace(sp['xp']-0.015, sp['xn'], NI)
        # ease the nose: more rings toward the ends
        u=np.linspace(0,1,NI); u=0.5-0.5*np.cos(u*math.pi); xs=sp['xp']-0.015+(sp['xn']-sp['xp']+0.015)*u
        prof=cr(sp['prof'], xs)   # top, bot, halfwidth, zc
        P=[]; meta=[]
        for i,x in enumerate(xs):
            top,bot,w,zc=prof[i]; last=(i==NI-1)
            if last: top*=0.35; bot*=0.35; w*=0.35
            for j in range(NJ):
                a=TAU*j/NJ; ca=math.cos(a); sa=math.sin(a)
                wm=sp.get('wmul',1.0); y=w*wm*np.sign(sa)*abs(sa)**(2/n)*(1-0.18*ca*ca); z=zc+(top if ca>0 else bot)*np.sign(ca)*abs(ca)**(2/n)
                P.append((x,y,z)); meta.append((x, (z-zc)/((top if ca>=0 else bot)+1e-9), y, ca))
        P=np.array(P); I=grid_idx(NI,NJ,True)
        # caps: the peduncle end
        c0=len(P); P=np.vstack([P,[[xs[0]-0.004, 0, prof[0][3]]]]); meta.append((xs[0],0,0,0))
        I=np.vstack([I, [(c0,(j+1)%NJ,j) for j in range(NJ)]])
        c1=len(P); tn=prof[-1]; P=np.vstack([P,[[xs[-1]+0.006, 0, tn[3]]]]); meta.append((xs[-1],0,0,1))
        I=np.vstack([I, [(c1,(NI-1)*NJ+j,(NI-1)*NJ+(j+1)%NJ) for j in range(NJ)]])
        s.prof=lambda x: cr(sp['prof'],[x])[0]; s.n=n
        M=np.array(meta); C=sp['color'](s, 'body', M[:,0], M[:,1], M[:,2], M[:,3])
        if sp.get('gill'):   # the gill cover's edge: a fine dark curve, and a soft darker back (countershading)
            g=sp['gill']+0.035*M[:,1]; d=np.abs(M[:,0]-g); C=C*(1-0.35*np.clip(1-d/0.008,0,1)*(np.abs(M[:,1])<0.8))[:,None]
        C=C*(0.86+0.14*ss(0.9,-0.6,M[:,1]))[:,None]
        s.parts.append(dict(name='body', pos=P, idx=I[:, ::-1] if sp.get('flip') else I, col=C))
        return s
    def surf_at(s, x, zrel):
        top,bot,w,zc=s.prof(x); return top,bot,w,zc
    # --- fins: a sheet from a base curve outward ---
    def fin(s, name, base, outdir, length, NS=28, NT=10, curl=0.0, color_part=None, rays=True, side=0):
        """base: (NS,3) points; outdir: (NS,3) unit; length: (NS,) """
        P=[]; meta=[]
        for i in range(NS):
            for k in range(NT):
                t=k/(NT-1); b=base[i]; d=outdir[i]; L=length[i]
                p=b+d*L*t; p=p+np.array([0,curl*t*t*L*(1 if side>=0 else -1),0])
                P.append(p); meta.append((i/(NS-1), t, p[0], p[2]))
        P=np.array(P); I=grid_idx(NS,NT,False)
        M=np.array(meta); C=s.sp['color'](s, color_part or name, M[:,2], M[:,3], M[:,0], M[:,1])
        if rays:
            r=0.5+0.5*np.cos(M[:,0]*TAU*(NS/2.2)); C=C*(0.88+0.12*r[:,None])
        s.parts.append(dict(name=name, pos=P, idx=I, col=C, double=True)); return s
    def dorsal(s, x0, x1, hprof, lean=0.45, name='dorsal', NS=30, below=False):
        xs=np.linspace(x0,x1,30 if NS is None else NS); base=[]; L=[]; D=[]
        for i,x in enumerate(xs):
            top,bot,w,zc=s.prof(x); z = zc-bot*0.97 if below else zc+top*0.97
            base.append((x,0,z)); h=cr(hprof,[ (x-x0)/(x1-x0) ])[0][0]; L.append(max(0.002,h))
            d=np.array([-lean, 0, -1.0 if below else 1.0]); D.append(d/np.linalg.norm(d))
        return s.fin(name, np.array(base), np.array(D), np.array(L), NS=len(xs))
    def caudal(s, kind, Lc, hh0, hh1, NS=31, NT=12, name='caudal'):
        xp=s.sp['xp']; top,bot,w,zc=s.prof(xp+0.01); P=[]; meta=[]
        for i in range(NS):
            v=-1+2*i/(NS-1); av=abs(v)
            if kind=='round': L=Lc*(1-0.32*v*v)
            elif kind=='trunc': L=Lc*(1-0.08*v*v)
            elif kind=='fork': L=Lc*(0.62+0.38*av**1.3)
            elif kind=='lunate': L=Lc*(0.42+0.58*av**2.2)
            elif kind=='lyre': L=Lc*(0.40+0.60*av**2.0+0.55*max(0,av-0.8)**1.0*3)
            else: L=Lc
            for k in range(NT):
                t=k/(NT-1); hh=hh0+(hh1-hh0)*t**0.75
                P.append((xp+0.012-L*t, 0, zc+v*hh)); meta.append((v,t,xp-L*t,zc+v*hh))
        P=np.array(P); I=grid_idx(NS,NT,False); M=np.array(meta)
        C=s.sp['color'](s,'caudal',M[:,2],M[:,3],M[:,0],M[:,1]); r=0.5+0.5*np.cos(M[:,0]*math.pi*NS*0.42); C=C*(0.86+0.14*r[:,None])
        s.parts.append(dict(name=name,pos=P,idx=I,col=C,double=True)); return s
    def pectoral(s, x, zrel, L, W, ang=0.22, droop=0.08):
        out=[]
        for side in (1,-1):
            top,bot,w,zc=s.prof(x); z=zc+zrel*(top if zrel>0 else bot); y=w*0.92*side
            piv=np.array([x,y,z]); base=[]; D=[]; Ls=[]
            NS=14
            for i in range(NS):
                v=-1+2*i/(NS-1); base.append(piv+np.array([0,0,v*W*0.5]))
                d=np.array([-math.cos(ang), side*math.sin(ang), -droop+v*0.25]); D.append(d/np.linalg.norm(d)); Ls.append(L*(1-0.45*v*v)*(1.0+0.1*v))
            nm='pecL' if side>0 else 'pecR'
            s.fin(nm, np.array(base), np.array(D), np.array(Ls), NS=NS, NT=9, curl=0.04, color_part='pec', side=side)
            s.parts[-1]['pivot']=piv.tolist(); out.append(piv)
        return s
    def pelvic(s, x, L):
        top,bot,w,zc=s.prof(x)
        for side in (1,-1):
            piv=np.array([x, w*0.35*side, zc-bot*0.9]); base=[]; D=[]; Ls=[]
            for i in range(8):
                v=i/7; base.append(piv+np.array([-0.03*v,0,0])); d=np.array([-0.7, side*0.25, -1.0]); D.append(d/np.linalg.norm(d)); Ls.append(L*(1-0.6*v))
            s.fin('pelv', np.array(base), np.array(D), np.array(Ls), NS=8, NT=6, color_part='pelv')
        return s
    def eye(s, x, zrel, r, iris, pupil=(0.02,0.02,0.03), ring=None):
        n=getattr(s,'n',2.0); wm=s.sp.get('wmul',1.0)
        def S(xx, a):     # the body surface at (x, angle a) -- same formula as body()
            top,bot,w,zc=s.prof(xx); ca,sa=math.cos(a),math.sin(a)
            return np.array([xx, w*wm*np.sign(sa)*abs(sa)**(2/n)*(1-0.18*ca*ca), zc+(top if ca>0 else bot)*np.sign(ca)*abs(ca)**(2/n)])
        q=min(0.95,abs(zrel)); ca0=math.copysign(q**(n/2),zrel)
        for side in (1,-1):
            a=math.atan2(side*math.sqrt(max(1e-6,1-ca0*ca0)), ca0)
            p=S(x,a); dx=(S(x+0.004,a)-S(x-0.004,a)); da=(S(x,a+0.02)-S(x,a-0.02))
            nrm=np.cross(dx,da) if side>0 else np.cross(da,dx); nrm/=np.linalg.norm(nrm)
            if nrm[1]*side<0: nrm=-nrm
            t1=dx/np.linalg.norm(dx); t2=np.cross(nrm,t1)
            c=p-nrm*r*0.22; P=[]; C=[]; NU,NV=22,12; idx=[]   # a low wide dome: iris and pupil above the skin, the rim sunk in it
            for i in range(NV+1):
                th=(math.pi*0.42)*i/NV
                for j in range(NU):
                    ph=TAU*j/NU; d=nrm*math.cos(th)*0.42 + (t1*math.cos(ph)+t2*math.sin(ph))*math.sin(th)
                    P.append(c+d*r); ang=math.degrees(th)
                    if ang<22: col=pupil
                    elif ang<60: col=iris if (ring is None or ang<52) else ring
                    else: col=(0.10,0.09,0.08)
                    C.append(col)
            for i in range(NV):
                for j in range(NU):
                    a_=i*NU+j; b=i*NU+(j+1)%NU; idx+=[(a_,b,a_+NU),(b,b+NU,a_+NU)]
            ct=len(P); P.append(c+nrm*r*0.42); C.append(pupil)
            for j in range(NU): idx.append((ct, (j+1)%NU, j))
            P=np.array(P); I=np.array(idx)
            # winding so the cap faces out
            f0=I[len(I)//2]; fn=np.cross(P[f0[1]]-P[f0[0]],P[f0[2]]-P[f0[0]])
            if fn@nrm<0: I=I[:,::-1]
            s.parts.append(dict(name='eye', pos=P, idx=I, col=np.array(C)))
        return s
    def finish(s, prefix, res_note=''):
        out=[]; groups={}
        for p in s.parts:
            g=p['name']
            if g in ('dorsal','anal','caudal','pelv','dorsal2','fil'): g='fins'
            if g=='body': g='body'
            groups.setdefault(g,[]).append(p)
        meta={}
        for g,ps in groups.items():
            P=[];I=[];C=[];o=0; dbl=any(p.get('double') for p in ps)
            for p in ps: P.append(p['pos']); I.append(p['idx']+o); C.append(p['col']); o+=len(p['pos'])
            P=np.vstack(P); I=np.vstack(I).astype(np.int64); C=np.vstack(C); N=vnormals(P,I)
            out.append(dict(name=prefix+g, mat=prefix+g, pos=P, nrm=N, col=np.c_[np.clip(C,0,1),np.ones(len(C))], idx=I, double=dbl))
            if 'pivot' in ps[0]: meta[g]=ps[0]['pivot']
        return out, meta
