"""The Supermarket's produce and materials sheet (F, 2048 x 4096). v runs bottom to top in every cell.
Cabbage, cantaloupe, kiwi, pink apple: real skins from turntable photos (scan.py). The rest is painted by
numbers from store photos (GroceryStoreDataset, MIT) as reference."""
import numpy as np, cv2, os
SC='/home/claude/work/mk/scan/'; OUT='/home/claude/work/mk/atlas/'; os.makedirs(OUT,exist_ok=True)
def nz(h,w,fx,fy,seed,b=2.0):
    """periodic noise, features about 1/fx of the width and 1/fy of the height"""
    r=np.random.default_rng(seed); s=np.fft.rfft2(r.normal(size=(h,w))); ky=np.fft.fftfreq(h)*h/fy; kx=np.fft.rfftfreq(w)*w/fx; k=np.sqrt(kx[None]**2+ky[:,None]**2)
    f=(1+k**2)**(-b/1.0); a=np.fft.irfft2(s*f,(h,w)); a-=a.mean(); return a/a.std()
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): t=np.clip(t,0,1)[...,None]; return np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
def V(h,w): return np.repeat(np.linspace(1,0,h)[:,None],w,1)         # 1 at the top of the fruit
def dots(h,w,n,r0,r1,seed,vlo=0,vhi=1):
    """soft round specks, wrapped"""
    r=np.random.default_rng(seed); m=np.zeros((h,w+64),np.float32)
    for x,y,q,a in zip(r.uniform(0,w,n),r.uniform((1-vhi)*h,(1-vlo)*h,n),r.uniform(r0,r1,n),r.uniform(.5,1,n)):
        lat=max(.25,np.cos((y/h-.5)*np.pi)); cv2.ellipse(m,((float(x)+32,float(y)),(2*q/lat,2*q),0),float(a),-1,cv2.LINE_AA)
    m[:,32:64]=np.maximum(m[:,32:64],m[:,w+32:]); m[:,w:w+32]=np.maximum(m[:,w:w+32],m[:,:32]); return m[:,32:w+32]
def scan(n,h=512,w=1024,lo=0,hi=1):
    i=cv2.imread(SC+n+'.png')[...,::-1].astype(float)/255; H=i.shape[0]; i=i[int(lo*H):int(hi*H)]; return cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA)
def grade(i,gain=(1,1,1),con=1.0,sat=1.0,mid=None):
    m=i.mean((0,1)); i=(i-m)*con+(m if mid is None else np.array(mid)); g=i@[.3,.6,.1]; i=g[...,None]+(i-g[...,None])*sat; return np.clip(i*gain,0,1)
def apple_red(h=512,w=1024):
    v=V(h,w); a=nz(h,w,5,1.3,1); st=nz(h,w,210,2.2,2,1.4); st2=nz(h,w,70,1.6,3,1.6); sp=nz(h,w,90,60,4)
    c=mix([.47,.025,.05],[.70,.055,.075],.5+.33*a+.10*st); c=mix(c,[.30,.01,.035],.45*ss(.3,1.8,-a)+.22*ss(.4,2,st2))
    y=ss(.72,1.0,v)*ss(-.6,1.2,st*.6+st2*.7+a*.5); c=mix(c,[.80,.50,.17],.62*y); c=mix(c,[.62,.42,.14],.35*ss(.13,0,v)*ss(-.5,1,st2))
    d=dots(h,w,620,.9,2.0,5,.05,.95); c=mix(c,[.92,.62,.42],d*.55); return np.clip(c*(1+.025*sp[...,None]),0,1)
def apple_green(h=512,w=1024):
    v=V(h,w); a=nz(h,w,4,2,11); b=nz(h,w,26,14,12); c=mix([.42,.62,.10],[.62,.78,.22],.5+.36*a+.08*b); c=mix(c,[.74,.72,.26],.35*ss(.6,2.2,nz(h,w,3,2,13))); c=mix(c,[.34,.52,.10],.45*ss(.80,1,v))
    c=mix(c,[.90,.96,.64],dots(h,w,900,.8,1.7,14,.04,.96)*.62); return np.clip(c*(1+.02*nz(h,w,120,80,15)[...,None]),0,1)
def orange(h=512,w=1024,base=(.93,.43,.035),dk=(.80,.29,.015),lt=(.98,.56,.09),seed=21,pores=9000):
    a=nz(h,w,4,3,seed); b=nz(h,w,20,14,seed+1); c=mix(dk,lt,.5+.24*a+.10*b); c=mix(c,base,.5)
    p=dots(h,w,pores,1.5,2.9,seed+2); p=cv2.GaussianBlur(p,(0,0),.9); hl=np.roll(np.roll(p,2,0),1,1)
    c=c*(1-.20*p[...,None])+.055*np.clip(hl-p,0,1)[...,None]; v=V(h,w); g=ss(.95,1,v); c=mix(c,[.42,.44,.10],.7*g*ss(-.5,.9,nz(h,w,9,1,seed+4))); return np.clip(c,0,1)
def tomato(h=512,w=1024):
    v=V(h,w); a=nz(h,w,4,2,31); c=mix([.66,.045,.02],[.88,.13,.035],.5+.3*a); c=mix(c,[.93,.33,.07],.42*ss(.80,1,v)*ss(-1,1,nz(h,w,12,1,32)))
    c=c*(1+.03*nz(h,w,60,1.5,33,1.4)[...,None]); c=mix(c,[.97,.50,.22],dots(h,w,1500,.5,1.1,34)*.3); return np.clip(c,0,1)
def onion(red=False,h=512,w=1024):
    v=V(h,w); a=nz(h,w,4,1.6,41+red); f=nz(h,w,170,1.2,42+red,1.3); f2=nz(h,w,60,1.1,43+red,1.5)
    c=mix([.62,.31,.09],[.86,.55,.21],.5+.34*a+.12*f) if not red else mix([.34,.035,.13],[.58,.10,.25],.5+.34*a+.12*f)
    ln=ss(.55,1.7,f2); c=mix(c,[.42,.19,.055] if not red else [.20,.015,.08],.50*ln)
    pk=nz(h,w,3,2.4,44+red); e=np.exp(-((pk-.55)/.045)**2); c=mix(c,[.93,.72,.38] if not red else [.74,.30,.46],.55*ss(.55,.62,pk)*.55); c=mix(c,[.30,.13,.04],.55*e)      # a torn outer skin and its dark edge
    c=mix(c,[.46,.29,.12],.75*ss(.86,1,v)); c=mix(c,[.52,.42,.28],.7*ss(.07,0,v)); return np.clip(c*(1+.035*nz(h,w,120,40,46)[...,None]),0,1)
def potato(h=512,w=1024):
    a=nz(h,w,5,4,51); b=nz(h,w,34,24,52); c=mix([.60,.43,.23],[.80,.63,.38],.5+.28*a+.12*b); sc=ss(.7,2,nz(h,w,60,40,53)); c=mix(c,[.44,.30,.16],.5*sc)
    c=mix(c,[.34,.22,.11],dots(h,w,460,.8,2.4,54)*.55); ey=cv2.GaussianBlur(dots(h,w,16,7,12,55,.15,.85),(0,0),3); c=mix(c,[.38,.25,.13],ey*.85); return np.clip(c*(1+.05*nz(h,w,200,130,56)[...,None]),0,1)
def melon(h=512,w=1024):
    v=V(h,w); u=np.repeat(np.arange(w)[None]/w,h,0); g=nz(h,w,7,5,61)*.012+nz(h,w,42,26,62)*.0065; n=11
    q=np.abs(((u+g)*n)%1-.5)*2                                              # 0 mid light band, 1 mid dark stripe
    wd=.47+.14*nz(h,w,14,7,63)*.6+.10*nz(h,w,60,34,64)*.5; dk=ss(wd-.07,wd+.09,q)
    lt=mix([.44,.58,.25],[.66,.75,.42],.5+.25*nz(h,w,30,20,65)); lt=mix(lt,[.20,.36,.13],.55*ss(.2,1.2,nz(h,w,90,60,66,1.4))); d=mix([.045,.135,.045],[.10,.23,.075],.5+.3*nz(h,w,26,18,67)); d=mix(d,[.17,.32,.12],.30*ss(.8,2,nz(h,w,110,70,68,1.4)))
    c=lt*(1-dk[...,None])+d*dk[...,None]; return np.clip(c*(1+.02*nz(h,w,200,120,69)[...,None]),0,1)
def banana(h=512,w=512):
    """u round it, v from the tip to the neck"""
    v=V(h,w); a=nz(h,w,3,5,71); c=mix([.87,.62,.06],[.97,.79,.17],.5+.28*a); u=np.repeat(np.arange(w)[None]/w,h,0); ed=np.abs((u*5)%1-.5)*2; c=mix(c,[.70,.50,.06],.34*ss(.88,1,ed)); fr=nz(h,w,60,3,72,1.4); c=mix(c,[.76,.54,.05],.18*ss(.5,2,fr))
    c=mix(c,[.42,.24,.06],dots(h,w,150,.8,2.6,73,.12,.86)*.75); c=mix(c,[.40,.23,.06],.6*ss(1.2,2.3,nz(h,w,9,14,74))*ss(.1,.3,v)); c=mix(c,[.62,.66,.16],.75*ss(.80,.94,v)); c=mix(c,[.12,.075,.04],ss(.045,.012,v)); c=mix(c,[.30,.20,.08],ss(.975,1,v)); return np.clip(c,0,1)
def pineapple(h=512,w=512):
    u,vv=np.meshgrid(np.arange(w)/w,np.linspace(1,0,h)); n=9; p=u*n+vv*n*.8; q=u*n-vv*n*.8; fx=(p%1)-.5; fy=(q%1)-.5; e=np.maximum(np.abs(fx),np.abs(fy)); r=np.hypot(fx,fy); pid=np.floor(p)*7+np.floor(q)*13; rr=np.modf(np.abs(np.sin(pid*12.9)*437.5))[0]
    c=mix([.70,.45,.10],[.86,.60,.16],rr); c=mix(c,[.42,.46,.13],ss(.35,1,vv+.2*rr-.1)*.7); c=mix(c,[.24,.17,.06],ss(.36,.48,e)); c=mix(c,[.86,.74,.42],.75*ss(.17,.06,np.hypot(fx+.05,fy+.05))); c=mix(c,[.26,.15,.05],ss(.055,.02,r)); return np.clip(c*(1+.06*nz(h,w,70,70,81)[...,None]),0,1)
def leaf(h=512,w=512):
    """a big soft leaf, the stalk at v=0"""
    u,v=np.meshgrid(np.linspace(-1,1,w),np.linspace(1,0,h)); a=nz(h,w,8,8,91); c=mix([.17,.38,.09],[.36,.60,.17],.5+.28*a); t=(v*7-np.abs(u)*3.4); ve=np.exp(-((np.abs((t%1)-.5)*2-0)/.10)**2)*ss(1,.2,np.abs(u)); c=mix(c,[.58,.75,.36],.45*ve); wd=.075*(1-v)+.008; c=mix(c,[.70,.80,.50],1-ss(wd*.5,wd,np.abs(u))); c=c*(1+.09*nz(h,w,46,46,92)[...,None]); return np.clip(c,0,1)
def oak(h=512,w=1024):
    """a board of white oak, its grain along u"""
    y=nz(h,w,1.6,7,101)*1.0; yy=np.repeat(np.arange(h)[:,None]/h,w,1); g=np.sin((yy*22+y*1.5)*2*np.pi); f=nz(h,w,5,190,102,1.2); f2=nz(h,w,12,320,103,1.1); c=mix([.63,.44,.26],[.80,.61,.40],.5+.16*g+.16*f); po=ss(1.5,2.4,nz(h,w,26,300,104,1.2)); c=mix(c,[.36,.22,.11],.55*po); return np.clip(c*(1+.035*f2[...,None]),0,1)
def kraft(h=512,w=512): c=mix([.60,.43,.26],[.70,.52,.33],.5+.18*nz(h,w,4,5,111)+.14*nz(h,w,90,240,112,1.2)); return np.clip(mix(c,[.46,.31,.17],.35*ss(1.5,2.6,nz(h,w,120,150,113,1.2))),0,1)
def terrazzo(h=512,w=512):
    r=np.random.default_rng(121); c=np.ones((h,w,3),np.float32)*[.60,.585,.565]; pal=[(.86,.84,.80),(.34,.33,.33),(.72,.58,.44),(.50,.52,.54),(.92,.90,.87),(.20,.20,.21),(.66,.42,.31)]
    for k in range(900):
        x,y=r.integers(0,w),r.integers(0,h); s=r.uniform(2,9)*(1 if r.random()<.75 else 1.9); n=r.integers(4,7); a=np.sort(r.uniform(0,6.283,n)); P=np.c_[np.cos(a)*s*r.uniform(.6,1.2,n),np.sin(a)*s*r.uniform(.6,1.2,n)]; col=np.array(pal[r.integers(len(pal))])*r.uniform(.9,1.1)
        for ox in (-w,0,w):
            for oy in (-h,0,h): cv2.fillPoly(c,[np.round((P+[x+ox,y+oy])*16).astype(np.int32)],col.tolist(),cv2.LINE_AA,4)
    return np.clip(c*(1+.02*nz(h,w,150,150,122)[...,None]),0,1)
def disc(kind,h=512,w=512):
    """a cut face: 'orange' or 'melon' or 'lemon'"""
    y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]; r=np.hypot(x,y); a=np.arctan2(y,x)
    if kind=='melon':
        c=mix([.88,.16,.17],[.95,.30,.27],.5+.25*nz(h,w,14,14,131)); c=mix(c,[.97,.62,.52],.5*ss(.76,.86,r)); c=mix(c,[.90,.94,.78],ss(.85,.90,r)); c=mix(c,[.30,.48,.20],ss(.955,.975,r)); R=np.random.default_rng(132)
        for k in range(64):
            q=R.uniform(.28,.72); t=k*2.39996+R.uniform(-.2,.2); d=np.array([np.cos(t),np.sin(t)]); X=x-q*d[0]; Y=y-q*d[1]; l=X*d[0]+Y*d[1]; m=-X*d[1]+Y*d[0]; c=mix(c,[.06,.035,.03],ss(1.15,.85,np.hypot(l/.045,m/.022)))
        return np.clip(c,0,1)
    F=dict(orange=([.95,.45,.05],[1,.66,.16],[.97,.86,.62],[.93,.45,.04]),lemon=([.93,.80,.20],[.99,.92,.45],[.97,.95,.80],[.95,.78,.10]),lime=([.62,.76,.20],[.80,.88,.42],[.90,.94,.74],[.34,.55,.10]))[kind]
    n=10; t=(a/(2*np.pi)*n)%1; e=np.minimum(t,1-t)*2*np.pi*r/n; ju=nz(h,w,60,60,133); st=np.sin(a*90+nz(h,w,20,20,134)*2)*.5+.5; c=mix(F[0],F[1],.45+.22*ju+.25*st*ss(.1,.8,r)); c=mix(c,F[2],ss(.030,.012,e)); c=mix(c,F[2],ss(.10,.06,r)); c=mix(c,F[2],ss(.84,.88,r)); c=mix(c,F[3],ss(.93,.96,r)); return np.clip(c,0,1)
# plain colors: each a flat patch, by name (sRGB)
SW=dict(black=(.055,.057,.062),char=(.12,.122,.13),gray=(.36,.37,.385),steel=(.66,.68,.70),chrome=(.80,.82,.84),white=(.90,.90,.885),cream=(.90,.855,.76),red=(.70,.07,.065),green=(.10,.30,.17),stem=(.36,.25,.13),stemg=(.33,.44,.15),navy=(.06,.12,.25),teal=(.05,.34,.38),mustard=(.86,.60,.12),orng=(.90,.36,.06),brass=(.78,.56,.26),ice=(.80,.88,.95),cold=(.88,.94,1.0),warm=(1.0,.86,.62),screen=(.32,.62,.86),pink=(.90,.42,.46),netred=(.72,.06,.05),brick=(.34,.20,.16),concrete=(.42,.415,.41),leafd=(.13,.30,.08),leafl=(.48,.66,.22),purple=(.26,.08,.26),eggp=(.115,.035,.10),yellow=(.97,.76,.10),pepr=(.72,.045,.035),pepy=(.96,.62,.05),pepo=(.93,.34,.03),pepg=(.14,.33,.07),beet=(.30,.03,.09),radish=(.78,.08,.20),mush=(.86,.80,.70),carrot=(.90,.40,.09),pear=(.70,.68,.24),plum=(.22,.05,.14),belt=(.10,.10,.108))
W_,H_=2048,4096; CELL={}
def build():
    A=np.zeros((H_,W_,3),np.float32)
    def put(n,img,x,y): h,w=img.shape[:2]; A[y:y+h,x:x+w]=img; CELL[n]=(x,y,w,h)
    cab=grade(scan('cabbage_white_1',lo=.03,hi=.95),con=1.12,sat=1.25,mid=(.52,.68,.33)); can=grade(scan('Cantaloupe_3',lo=.05,hi=.96),con=1.05,sat=.95,mid=(.74,.64,.42)); pk=grade(scan('apple_pink_lady_1',lo=.0,hi=.86),con=1.05,sat=1.15,mid=(.76,.30,.17)); L=pk.max(2); pk=pk*(1-.55*ss(.8,1,pk.min(2)))[...,None]
    for k,(n,i) in enumerate([('apple_red',apple_red()),('apple_green',apple_green()),('apple_pink',pk),('orange',orange()),('tomato',tomato()),('onion_y',onion()),('onion_r',onion(True)),('potato',potato()),('cabbage',cab),('melon',melon()),('cantaloupe',can)]): put(n,i,(k%2)*1024,(k//2)*512)
    put('lemon',orange(512,512,(.95,.74,.07),(.90,.62,.03),(.99,.84,.22),141,3600),1024,2560); put('banana',banana(),1536,2560); put('oak',oak(),0,3072); put('kraft',kraft(),1024,3072); put('terrazzo',terrazzo(),1536,3072)
    put('pineapple',pineapple(),0,3584); put('leaf',leaf(),512,3584)
    for k,n in enumerate(('orange','melon','lemon','lime')): put('cut_'+n,cv2.resize(disc(n),(256,256),interpolation=cv2.INTER_AREA),1024+(k%2)*256,3584+(k//2)*256)
    put('kiwi',grade(scan('Kiwi_3',256,256,.1,.9),mid=(.45,.30,.15)),1536,3584); put('lime',cv2.resize(orange(512,512,(.33,.55,.06),(.22,.42,.03),(.50,.68,.14),151,3600),(256,256),interpolation=cv2.INTER_AREA),1792,3584)
    k=0
    for n,c in SW.items(): x,y=1536+(k%8)*32,3840+(k//8)*32; A[y:y+32,x:x+32]=c; CELL[n]=(x+8,y+8,16,16); k+=1
    A[3840:4096,1792:]=mix(np.array(SW['char']),np.array(SW['black']),.5+.3*nz(256,256,60,60,161)); CELL['mat']=(1792,3840,256,256)
    cv2.imwrite(OUT+'F.png',np.round(A*255).astype(np.uint8)[...,::-1]); import json; json.dump(CELL,open(OUT+'F.json','w')); print(len(SW),'colors',k)
if __name__=='__main__': build()
