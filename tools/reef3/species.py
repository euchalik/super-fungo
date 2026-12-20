import numpy as np, math
from fishlib import Fish, ss, mix, cr
def C(*a): return np.array(a,float)
def fill(n,c): return np.tile(np.asarray(c,float),(n,1))
def band(x, c, w, soft=0.009): return ss(c-w-soft, c-w+soft, x)*(1-ss(c+w-soft, c+w+soft, x))
def edge_dark(C0, t, start=0.82, col=(0.03,0.03,0.04)): return mix(C0, np.tile(col,(len(t),1)), ss(start, start+0.08, t))

# ---------------- CLOWNFISH (Amphiprion ocellaris): orange, three white bands edged black, fins black-tipped
def clown_col(f, part, X, Z, A, B):
    O=C(1.0,0.42,0.04); W=C(0.98,0.97,0.94); K=C(0.04,0.03,0.03)
    n=len(X)
    if part=='body':
        c=fill(n,O)
        # band centers along x (head band curved: leans back at the bottom)
        xh=0.22-0.03*Z; xm=-0.02+0.02*Z; xt=-0.27
        for xc,w in ((xh,0.045),(xm,0.055),(xt,0.03)):
            bw=band(X,xc,w,0.008); bk=np.clip(band(X,xc,w+0.02,0.008)-bw,0,1)
            c=mix(c,np.tile(K,(n,1)),np.clip(bk,0,1)); c=mix(c,np.tile(W,(n,1)),bw)
        c=mix(c, np.tile(C(1.0,0.62,0.30),(n,1)), 0.25*ss(-0.2,-0.9,Z))  # paler belly
        c=mix(c, np.tile(C(0.85,0.25,0.06),(n,1)), 0.2*ss(0.3,0.9,Z))  # darker back
        return c
    if part=='pec': return mix(fill(n,O),fill(n,C(1,0.8,0.55)),0.35)
    if part in ('dorsal','anal','pelv'):
        c=fill(n,O); return edge_dark(c, B, 0.78)
    if part=='caudal':
        c=fill(n,O); c=mix(c,np.tile(W,(n,1)),0.35*ss(0.2,0.0,B)); return edge_dark(c, B, 0.80)
    return fill(n,O)
CLOWN=dict(wmul=1.1, gill=0.27, xp=-0.33, xn=0.5, prof=[(-0.35,0.07,0.07,0.035,0),(-0.25,0.13,0.12,0.05,0),(-0.05,0.19,0.17,0.085,0),(0.15,0.19,0.16,0.09,0.0),(0.32,0.15,0.12,0.08,-0.01),(0.44,0.09,0.07,0.06,-0.02),(0.49,0.05,0.04,0.04,-0.025),(0.5,0.02,0.02,0.02,-0.025)], color=clown_col)
def build_clown():
    f=Fish(CLOWN).body(84,36)
    f.dorsal(-0.24,0.24,[(0,0.04),(0.12,0.13),(0.35,0.10),(0.5,0.07),(0.62,0.15),(0.85,0.16),(1,0.05)],lean=0.35)
    f.dorsal(-0.25,0.0,[(0,0.04),(0.4,0.12),(0.8,0.10),(1,0.03)],lean=0.6,name='anal',below=True)
    f.caudal('round',0.19,0.07,0.15); f.pectoral(0.18,-0.25,0.15,0.08); f.pelvic(0.12,0.09)
    f.eye(0.36,0.24,0.052,C(0.95,0.45,0.08),ring=C(0.6,0.25,0.05))
    return f

# ---------------- BLUE TANG (Paracanthurus hepatus): royal blue, black palette, yellow tail
def tang_col(f, part, X, Z, A, B):
    Bl=C(0.10,0.32,0.92); K=C(0.03,0.03,0.08); Y=C(1.0,0.86,0.10); n=len(X)
    if part=='body':
        c=fill(n,Bl)
        # the palette: a black sweep from behind the eye back to the tail with a blue window in it (smooth edges)
        u=(X+0.30)/0.62
        zu=0.62-0.25*u; th=0.16+0.10*np.sin(np.clip(u,0,1)*math.pi)
        up=ss(th+0.04,th-0.02,np.abs(Z-zu))*ss(-0.02,0.08,u)*ss(1.02,0.9,u)
        zl=0.10+0.30*(u-0.5)**2; lo=ss(0.11,0.06,np.abs(Z-zl))*ss(0.30,0.45,u)*ss(1.0,0.85,u)
        win=ss(0.08,0.04,np.abs(Z-(zu-th-0.02)))*ss(0.35,0.45,u)*ss(0.75,0.65,u)
        k=np.clip(up+lo,0,1)*(1-win*0.95)
        c=mix(c,fill(n,K),k)
        tail=ss(-0.24,-0.30,X); c=mix(c, np.tile(Y,(n,1)), tail)
        c=mix(c, np.tile(C(0.30,0.55,1.0),(n,1)), 0.25*ss(-0.3,-0.95,Z))
        return c
    if part=='caudal': c=fill(n,Y); c=mix(c,np.tile(K,(n,1)),ss(0.75,0.95,np.abs(A))*ss(0.3,0.6,B)); return c
    if part=='pec': return mix(fill(n,Y), fill(n,Bl), ss(0.0,0.35,1-B))
    c=fill(n,Bl); return edge_dark(c,B,0.80)
TANG=dict(wmul=1.45, gill=0.26, xp=-0.30, xn=0.5, prof=[(-0.32,0.06,0.06,0.025,0),(-0.22,0.17,0.16,0.04,0),(0.0,0.30,0.27,0.07,0),(0.2,0.29,0.24,0.075,0.01),(0.36,0.20,0.15,0.06,-0.01),(0.46,0.09,0.06,0.04,-0.03),(0.5,0.02,0.02,0.02,-0.04)], color=tang_col)
def build_tang():
    f=Fish(TANG).body(84,36)
    f.dorsal(-0.24,0.30,[(0,0.03),(0.15,0.08),(0.7,0.10),(1,0.03)],lean=0.5)
    f.dorsal(-0.24,0.12,[(0,0.03),(0.2,0.08),(0.8,0.09),(1,0.02)],lean=0.5,name='anal',below=True)
    f.caudal('trunc',0.18,0.06,0.17); f.pectoral(0.22,-0.15,0.16,0.07); f.pelvic(0.18,0.07)
    f.eye(0.33,0.30,0.05,C(0.08,0.08,0.10),ring=C(0.25,0.35,0.7))
    return f

# ---------------- YELLOW TANG (Zebrasoma flavescens): tall yellow disc, tall fins, pointed snout, white spine
def ytang_col(f, part, X, Z, A, B):
    Y=C(1.0,0.86,0.08); n=len(X)
    if part=='body':
        c=fill(n,Y); c=mix(c,np.tile(C(1,1,1),(n,1)),band(X,-0.27,0.012)*ss(-0.3,0.0,-np.abs(Z)) )
        c=mix(c,np.tile(C(0.95,0.72,0.02),(n,1)),0.25*ss(0.2,0.9,Z)); return c
    return mix(fill(n,Y), fill(n,C(1.0,0.95,0.55)), 0.3*ss(0.7,1.0,B))
YTANG=dict(wmul=1.5, gill=0.24, xp=-0.28, xn=0.5, prof=[(-0.30,0.06,0.06,0.025,0),(-0.2,0.19,0.18,0.035,0),(0.0,0.30,0.29,0.055,0),(0.2,0.27,0.24,0.055,0.0),(0.33,0.17,0.13,0.045,-0.03),(0.44,0.06,0.04,0.025,-0.06),(0.5,0.015,0.015,0.015,-0.07)], color=ytang_col)
def build_ytang():
    f=Fish(YTANG).body(80,34)
    f.dorsal(-0.24,0.30,[(0,0.05),(0.3,0.20),(0.7,0.20),(1,0.04)],lean=0.55)
    f.dorsal(-0.24,0.16,[(0,0.05),(0.3,0.17),(0.75,0.16),(1,0.03)],lean=0.55,name='anal',below=True)
    f.caudal('trunc',0.17,0.06,0.16); f.pectoral(0.20,-0.10,0.14,0.07); f.pelvic(0.18,0.08)
    f.eye(0.30,0.32,0.045,C(0.15,0.10,0.05),ring=C(0.9,0.75,0.2))
    return f

# ---------------- MOORISH IDOL: white-yellow disc, two black bands, orange snout saddle, trailing white dorsal filament
def idol_col(f, part, X, Z, A, B):
    W=C(0.98,0.97,0.92); Y=C(1.0,0.86,0.25); K=C(0.03,0.03,0.04); O=C(1.0,0.55,0.15); n=len(X)
    if part=='body':
        c=mix(fill(n,W), fill(n,Y), ss(0.05,-0.2,X)*0.9)
        b1=band(X,0.22,0.075,0.006); c=mix(c,np.tile(K,(n,1)),b1)
        b2=band(X,-0.12,0.065,0.006); c=mix(c,np.tile(K,(n,1)),b2)
        c=mix(c,np.tile(O,(n,1)),ss(0.38,0.43,X)*ss(0.0,0.4,Z))
        c=mix(c,np.tile(K,(n,1)),ss(0.465,0.48,X)); return c
    if part=='caudal': c=fill(n,K); c=mix(c,fill(n,W),ss(0.15,0.0,B)); return mix(c,fill(n,W),ss(0.85,1.0,B))
    if part=='fil': return fill(n,W)
    if part in ('dorsal','anal'):
        c=fill(n,W); bk=(X>-0.20)&(X<-0.04); c[bk]=K; c=mix(c,fill(n,Y),0.3*ss(0.0,-0.25,X)); return c
    if part=='pec': return fill(n,C(0.92,0.9,0.82))
    return fill(n,K)
IDOL=dict(wmul=1.5, gill=0.25, xp=-0.27, xn=0.5, prof=[(-0.29,0.05,0.05,0.02,0),(-0.18,0.20,0.20,0.035,0),(0.02,0.32,0.30,0.05,0),(0.2,0.28,0.24,0.05,0.0),(0.33,0.13,0.10,0.035,-0.05),(0.45,0.045,0.035,0.022,-0.09),(0.5,0.012,0.012,0.012,-0.10)], color=idol_col)
def build_idol():
    f=Fish(IDOL).body(84,34)
    # the tall front dorsal, and from its tip a long white filament trailing back over the tail
    f.dorsal(-0.20,0.18,[(0,0.05),(0.45,0.16),(0.8,0.30),(1,0.12)],lean=1.1)
    top,bot,w,zc=f.prof(0.12); p0=np.array([0.12-0.30*0.74,0,zc+top+0.30*0.67]); base=[]; D=[]; L=[]
    for i in range(22):
        t=i/21; p=p0+np.array([-0.62*t, 0, 0.05*math.sin(t*math.pi)-0.18*t*t]); base.append(p); D.append(np.array([0,0,-1.0])); L.append(0.035*(1-t)+0.008)
    f.fin('fil',np.array(base),np.array(D),np.array(L),NS=22,NT=3,color_part='fil',rays=False)
    f.dorsal(-0.22,0.18,[(0,0.04),(0.6,0.22),(1,0.10)],lean=0.9,name='anal',below=True)
    f.caudal('trunc',0.14,0.05,0.12); f.pectoral(0.16,-0.15,0.12,0.06); f.pelvic(0.14,0.08)
    f.eye(0.30,0.30,0.04,C(0.9,0.75,0.25),ring=C(0.1,0.1,0.1))
    return f

# ---------------- COPPERBAND BUTTERFLYFISH: white, four orange bands edged black, long snout, eyespot
def cb_col(f, part, X, Z, A, B):
    W=C(0.97,0.96,0.92); O=C(1.0,0.55,0.12); K=C(0.04,0.04,0.05); n=len(X)
    if part=='body':
        c=fill(n,W)
        for xc,w in ((0.31,0.03),(0.15,0.045),(-0.03,0.045),(-0.21,0.035)):
            bk=band(X,xc,w+0.012,0.004); bo=band(X,xc,w,0.004); c=mix(c,fill(n,K),bk); c=mix(c,fill(n,O),bo)
        # eye-spot on the rear back
        return c
    if part=='caudal': c=fill(n,W); c=mix(c,fill(n,K),band(B,0.25,0.06)); return mix(c,fill(n,C(0.85,0.9,0.95)),ss(0.5,1.0,B))
    if part in ('dorsal','anal'):
        c=fill(n,W); c=mix(c,fill(n,O),np.clip(band(X,-0.03,0.05)+band(X,-0.21,0.04),0,1))
        if part=='dorsal':
            d=np.hypot((X+0.15)/0.035,(B-0.45)/0.25); c=mix(c,fill(n,K),ss(1.0,0.8,d)); c=mix(c,fill(n,W),ss(1.3,1.1,d)*(1-ss(1.0,0.8,d)))
        return mix(c,fill(n,K),ss(0.85,0.95,B))
    return fill(n,W)
CB=dict(wmul=1.5, gill=0.21, xp=-0.28, xn=0.5, prof=[(-0.30,0.05,0.05,0.022,0),(-0.18,0.20,0.19,0.04,0),(0.02,0.28,0.26,0.055,0),(0.2,0.22,0.19,0.05,-0.01),(0.30,0.10,0.08,0.035,-0.02),(0.36,0.035,0.03,0.022,-0.02),(0.5,0.012,0.012,0.012,-0.02)], color=cb_col)
def build_cb():
    f=Fish(CB).body(88,34)
    f.dorsal(-0.24,0.24,[(0,0.05),(0.25,0.13),(0.7,0.12),(1,0.03)],lean=0.6)
    f.dorsal(-0.24,0.10,[(0,0.05),(0.3,0.12),(0.8,0.10),(1,0.02)],lean=0.6,name='anal',below=True)
    f.caudal('trunc',0.13,0.05,0.11); f.pectoral(0.18,-0.2,0.12,0.06); f.pelvic(0.15,0.07)
    f.eye(0.27,0.18,0.035,C(0.1,0.1,0.1),ring=C(0.9,0.5,0.1))
    return f

# ---------------- EMPEROR ANGELFISH: blue with curving yellow stripes, black mask, yellow tail
def emp_col(f, part, X, Z, A, B):
    Bl=C(0.10,0.22,0.70); Y=C(1.0,0.86,0.15); K=C(0.03,0.03,0.07); LB=C(0.55,0.80,1.0); n=len(X)
    if part=='body':
        c=fill(n,Bl)
        s=np.sin((Z*3.6 + (X-0.1)*2.0 + 0.5*np.sin(X*6))*math.pi)
        st=ss(0.30,0.60,s); c=mix(c,fill(n,Y),st*ss(0.22,0.14,X))
        dm=np.hypot((X-0.29)/0.07,(Z-0.28)/0.42); c=mix(c,fill(n,LB),ss(1.25,1.1,dm)); c=mix(c,fill(n,K),ss(1.05,0.95,dm))
        c=mix(c,fill(n,C(0.75,0.85,0.95)),ss(0.37,0.44,X))   # pale face
        c=mix(c,fill(n,K),ss(0.17,0.2,X)*(1-ss(0.2,0.23,X))*ss(-0.6,-0.1,Z))  # dark gill bar low
        return c
    if part=='caudal': return mix(fill(n,Y),fill(n,C(1,0.7,0.1)),0.3*B)
    if part in ('dorsal','anal'):
        c=fill(n,Bl); s=np.sin(B*18); c=mix(c,fill(n,LB),ss(0.6,0.9,s)*0.5); return c
    if part=='pec': return mix(fill(n,Bl),fill(n,LB),0.3)
    return fill(n,Bl)
EMP=dict(wmul=1.45, gill=0.2, xp=-0.28, xn=0.5, prof=[(-0.30,0.06,0.06,0.025,0),(-0.18,0.22,0.20,0.045,0),(0.02,0.30,0.27,0.065,0),(0.22,0.25,0.21,0.06,0),(0.36,0.14,0.11,0.045,-0.02),(0.46,0.05,0.04,0.025,-0.04),(0.5,0.015,0.015,0.015,-0.04)], color=emp_col)
def build_emp():
    f=Fish(EMP).body(86,34)
    f.dorsal(-0.24,0.26,[(0,0.03),(0.3,0.10),(0.8,0.17),(1,0.04)],lean=0.9)
    f.dorsal(-0.24,0.14,[(0,0.03),(0.3,0.09),(0.8,0.15),(1,0.03)],lean=0.9,name='anal',below=True)
    f.caudal('round',0.15,0.06,0.13); f.pectoral(0.2,-0.15,0.13,0.07); f.pelvic(0.18,0.08)
    f.eye(0.30,0.28,0.04,C(0.1,0.1,0.15),ring=C(0.4,0.6,1.0))
    return f

# ---------------- ANTHIAS (Pseudanthias squamipinnis): slim orange-gold, lyre tail, violet streak under the eye
def anth_col(f, part, X, Z, A, B):
    O=C(1.0,0.42,0.12); P=C(1.0,0.30,0.45); V=C(0.65,0.30,1.0); n=len(X)
    if part=='body':
        c=mix(fill(n,O),fill(n,C(1.0,0.75,0.50)),ss(-0.2,-0.9,Z)); c=mix(c,fill(n,P),0.25*ss(0.2,0.9,Z))
        c=mix(c,fill(n,V),band(Z,-0.15+0.0*X,0.05)*ss(0.34,0.40,X)*(1-ss(0.18,0.30,0.5-X)) ); return c
    if part=='caudal': return mix(fill(n,O),fill(n,P),ss(0.6,1.0,np.abs(A)))
    return mix(fill(n,C(1,0.65,0.3)),fill(n,P),0.4*B)
ANTH=dict(wmul=1.15, gill=0.31, xp=-0.32, xn=0.5, prof=[(-0.34,0.04,0.04,0.025,0),(-0.22,0.09,0.09,0.045,0),(0.0,0.13,0.12,0.06,0),(0.2,0.13,0.11,0.06,0),(0.36,0.09,0.07,0.05,-0.01),(0.46,0.04,0.03,0.03,-0.01),(0.5,0.012,0.012,0.012,-0.01)], color=anth_col)
def build_anth():
    f=Fish(ANTH).body(48,18)
    f.dorsal(-0.24,0.24,[(0,0.03),(0.2,0.09),(0.5,0.07),(1,0.03)],lean=0.6,NS=14)
    f.dorsal(-0.24,0.02,[(0,0.03),(0.4,0.07),(1,0.02)],lean=0.6,name='anal',below=True,NS=10)
    f.caudal('lyre',0.20,0.04,0.11,NS=17,NT=7); f.pectoral(0.2,-0.2,0.10,0.04)
    f.eye(0.38,0.20,0.03,C(0.9,0.6,0.2))
    return f

# ---------------- PARROTFISH (steephead): teal-green, pink-edged scales, pale beak, lunate tail
def parr_col(f, part, X, Z, A, B):
    G=C(0.18,0.72,0.62); P=C(1.0,0.55,0.70); n=len(X)
    if part=='body':
        c=fill(n,G)
        sc=0.5+0.5*np.sin(X*95)*np.sin(Z*20+X*30); c=mix(c,fill(n,P),0.35*ss(0.6,1.0,sc))
        c=mix(c,fill(n,C(0.95,0.9,0.75)),ss(0.465,0.49,X))   # the beak
        c=mix(c,fill(n,C(0.25,0.45,0.9)),0.3*ss(0.3,0.9,Z)); 
        c=mix(c,fill(n,P),band(Z,0.05,0.04)*ss(0.36,0.43,X))
        return c
    if part=='caudal': c=mix(fill(n,G),fill(n,P),ss(0.7,1.0,np.abs(A))); return c
    return mix(fill(n,C(0.3,0.75,0.9)),fill(n,P),0.5*ss(0.7,1.0,B))
PARR=dict(gill=0.32, xp=-0.30, xn=0.5, prof=[(-0.32,0.06,0.06,0.035,0),(-0.2,0.14,0.14,0.07,0),(0.0,0.19,0.18,0.095,0),(0.22,0.19,0.16,0.09,0.0),(0.38,0.15,0.10,0.07,0.0),(0.47,0.08,0.05,0.045,-0.02),(0.5,0.03,0.03,0.025,-0.03)], color=parr_col)
def build_parr():
    f=Fish(PARR).body(86,36)
    f.dorsal(-0.24,0.30,[(0,0.03),(0.2,0.07),(0.9,0.07),(1,0.02)],lean=0.5)
    f.dorsal(-0.24,0.06,[(0,0.03),(0.3,0.07),(1,0.02)],lean=0.5,name='anal',below=True)
    f.caudal('lunate',0.22,0.06,0.20); f.pectoral(0.22,-0.05,0.14,0.07); f.pelvic(0.18,0.07)
    f.eye(0.40,0.35,0.03,C(0.9,0.6,0.2))
    return f

# ---------------- HUMPHEAD WRASSE: green-blue, forehead hump, thick lips, maze lines behind the eye
def hump_col(f, part, X, Z, A, B):
    G=C(0.20,0.55,0.50); Bl=C(0.25,0.45,0.70); n=len(X)
    if part=='body':
        c=mix(fill(n,G),fill(n,Bl),0.4*ss(-0.1,0.6,Z))
        ln=np.abs(np.sin(X*80+np.sin(Z*12)*1.5))<0.18; c[ln & (X>-0.25)]*=0.75
        mz=np.abs(np.sin(X*140+Z*30+np.sin(Z*25+X*60)*2.0))<0.22; mm=mz&(X>0.28)&(X<0.44); c[mm]=C(0.95,0.85,0.55)
        c=mix(c,fill(n,C(0.75,0.72,0.55)),ss(0.465,0.49,X))   # lips
        return c
    if part=='caudal': return mix(fill(n,G),fill(n,C(0.4,0.8,0.7)),0.5*ss(0.8,1.0,B))
    return mix(fill(n,G),fill(n,C(0.6,0.85,0.75)),0.4*ss(0.6,1.0,B))
HUMP=dict(gill=0.31, xp=-0.30, xn=0.5, prof=[(-0.32,0.07,0.07,0.04,0),(-0.2,0.16,0.16,0.08,0),(0.0,0.22,0.20,0.11,0),(0.20,0.23,0.18,0.105,0.01),(0.32,0.25,0.12,0.09,0.03),(0.42,0.17,0.08,0.07,-0.01),(0.48,0.08,0.06,0.06,-0.04),(0.5,0.05,0.05,0.05,-0.05)], color=hump_col)
def build_hump():
    f=Fish(HUMP).body(90,40)
    f.dorsal(-0.24,0.24,[(0,0.04),(0.2,0.08),(0.85,0.12),(1,0.03)],lean=0.5)
    f.dorsal(-0.24,0.05,[(0,0.04),(0.5,0.10),(1,0.02)],lean=0.6,name='anal',below=True)
    f.caudal('round',0.18,0.07,0.16); f.pectoral(0.20,-0.10,0.15,0.08); f.pelvic(0.16,0.08)
    f.eye(0.39,0.30,0.025,C(0.9,0.55,0.15),ring=C(0.2,0.2,0.1))
    return f

SPECIES={'clown':build_clown,'tang':build_tang,'ytang':build_ytang,'idol':build_idol,'cbutter':build_cb,'emperor':build_emp,'anth':build_anth,'parrot':build_parr,'hump':build_hump}

# ---- whale shark (Rhincodon): broad flat head, wide mouth at the front, ridges down the back,
#      dark blue-grey with white spots and pale bars, white belly; a tall crescent tail, the top lobe longer ----
def whale_col(f, part, X, Z, A, B):
    n=len(X); D=C(0.20,0.28,0.36); Wh=C(0.88,0.90,0.88)
    if part=='body':
        c=mix(fill(n,D),fill(n,C(0.80,0.83,0.82)),ss(0.01,-0.04,Z))          # countershaded belly
        sp=(np.sin(X*150)*np.sin(Z*150+X*35))>0.82                              # the white spots
        bars=(np.abs(np.sin(X*52))<0.10)&(X<0.30)                               # pale bars across the back
        up=Z>0.0; c[sp&up]=Wh; c[bars&up&~sp]=mix(c[bars&up&~sp],fill((bars&up&~sp).sum(),Wh),0.55)
        ridge=(np.abs(np.abs(Z)-0.105)<0.006)&(X<0.25)&(X>-0.35); c[ridge]*=1.25
        gill=(np.abs(np.sin((X-0.30)*260))<0.25)&(X>0.27)&(X<0.38)&(np.abs(Z)<0.08); c[gill]*=0.55
        c=mix(c,fill(n,C(0.10,0.12,0.15)),ss(0.485,0.5,X)*ss(0.0,-0.02,Z))      # the wide mouth line
        return c
    base=fill(n,D)
    if part=='caudal' or part=='dorsal':
        sp=(np.sin(X*170)*np.sin(Z*170))>0.85; base[sp]=Wh
    return base
WHALE=dict(gill=0.32, xp=-0.42, xn=0.5,
    prof=[(-0.44,0.026,0.026,0.016,0.0),(-0.39,0.034,0.032,0.030,0.0),(-0.32,0.056,0.052,0.056,0.0),(-0.16,0.100,0.085,0.090,0.0),(0.0,0.128,0.105,0.112,0.0),
          (0.15,0.135,0.108,0.122,-0.003),(0.30,0.115,0.090,0.130,-0.006),(0.42,0.078,0.062,0.128,-0.012),(0.48,0.048,0.040,0.110,-0.016),(0.5,0.030,0.030,0.085,-0.018)],
    color=whale_col)
def build_whale():
    f=Fish(WHALE).body(110,44)
    f.dorsal(-0.06,0.12,[(0,0.03),(0.25,0.10),(0.6,0.15),(0.85,0.11),(1,0.02)],lean=0.55)
    f.dorsal(-0.33,-0.25,[(0,0.02),(0.5,0.05),(1,0.01)],lean=0.6,name='dorsal2')
    f.dorsal(-0.34,-0.27,[(0,0.02),(0.5,0.04),(1,0.01)],lean=0.6,name='anal',below=True)
    f.caudal('lunate',0.26,0.030,0.24)
    cd=f.parts[-1]; P=cd['pos']; xp=WHALE['xp']+0.012; zc=0.0
    up=P[:,2]>zc; k=np.where(up,1.30,0.78)                                       # the top lobe longer, the lower shorter
    P[:,0]=xp-(xp-P[:,0])*k; P[:,2]=np.where(up,P[:,2]*1.05,P[:,2]*0.80); cd['pos']=P
    for side in (1,-1):   # shark pectorals: flat wings, swept back, the leading edge longest
        NS=16; base=[]; D=[]; L=[]
        for i in range(NS):
            t=i/(NS-1); x=0.28-0.16*t; top,bot,w,zc=f.prof(x)
            base.append((x, w*0.80*side, zc-bot*0.55)); d=np.array([-0.55-0.25*t, side*1.0, -0.40]); D.append(d/np.linalg.norm(d)); L.append(0.27*(1-0.82*t)**0.7)
        nm='pecL' if side>0 else 'pecR'
        f.fin(nm, np.array(base), np.array(D), np.array(L), NS=NS, NT=9, color_part='pec', side=side); f.parts[-1]['pivot']=list(base[0])
    f.pelvic(-0.14,0.06)
    f.eye(0.455,0.05,0.008,C(0.15,0.15,0.15))
    return f
SPECIES['whale']=build_whale

# ---- moray eels: long, laterally flattened, one fin from behind the head round the tail, no pectorals; a big head and jaw ----
def moray_col(f, part, X, Z, A, B):
    n=len(X); kind=f.sp.get('kind','spot')
    if kind=='green':
        c=fill(n,C(0.36,0.52,0.18)); c=mix(c,fill(n,C(0.55,0.66,0.26)),ss(0.0,-0.03,Z))
        if part=='body': c=mix(c,fill(n,C(0.08,0.10,0.04)),ss(0.37,0.41,X)*(np.abs(Z+0.004)<0.006))
        return c
    # the brown one: chocolate back, paler underneath, pale lips
    c=fill(n,C(0.30,0.20,0.12)); c=mix(c,fill(n,C(0.62,0.50,0.34)),ss(0.0,-0.035,Z))
    if part=='body': c=mix(c,fill(n,C(0.08,0.05,0.03)),ss(0.37,0.41,X)*(np.abs(Z+0.004)<0.006))
    return c
def build_moray(kind):
    sp=dict(kind=kind, xp=-0.5, xn=0.5, gill=None,
        prof=[(-0.5,0.012,0.012,0.010,0.0),(-0.4,0.030,0.028,0.022,0.0),(-0.2,0.045,0.040,0.030,0.0),(0.0,0.050,0.045,0.032,0.0),
              (0.2,0.052,0.046,0.034,0.0),(0.34,0.060,0.050,0.036,0.0),(0.42,0.062,0.050,0.034,-0.004),(0.47,0.050,0.042,0.028,-0.006),(0.5,0.026,0.022,0.016,-0.008)],
        color=moray_col)
    f=Fish(sp).body(150,40)
    f.dorsal(-0.49,0.33,[(0,0.010),(0.2,0.028),(0.7,0.030),(1,0.012)],lean=0.25,NS=70)
    f.dorsal(-0.49,0.05,[(0,0.010),(0.3,0.020),(1,0.008)],lean=0.25,name='anal',below=True,NS=40)
    f.eye(0.455,0.45,0.011,C(0.85,0.70,0.20) if kind=='spot' else C(0.55,0.60,0.20))
    return f
SPECIES['moray']=lambda: build_moray('spot')
SPECIES['gmoray']=lambda: build_moray('green')
