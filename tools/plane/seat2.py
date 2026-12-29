# seat2.py : the seat, its arms and its belts, made after Eric's own cabin photos (v1241: "update all objects starting with the cushions on the chairs and the
# belts. The belts need to tastefully connect to the chairs"). Blue leather in stitched channels, a brighter headrest pillow with slanting seams, dark side
# gussets with white double stitching, a waterfall front edge; the belts loop through steel hooks bolted into the gap at the cushion's back corners.
# Seat frame as before: x forward, y across (-1.5..9.3), z up; tocab() turns it to face us.
exec(open('/home/claude/super-fungo/tools/plane/hi.py').read())
def xc(z): return 3.45-2.0*(z-11)/17
def tocab(os_,cx,sx=1.14,dy=0):
    for o in os_: o.data.transform(Matrix.Translation((cx,8+dy,0))@Matrix.Diagonal((sx,1,1,1))@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Translation((0,-3.9,0))); o.data.update()
    return os_
LBL=(38,52,104); GUS=(38,43,60); HB=(38,74,166); THR=(206,212,226); SILV=(196,199,206)
MT_={}
def M_(k):
    if k in MT_: return MT_[k]
    MT_[k]={'shell':lambda:metal(k,(204,206,211),.42,0,.002),'steel':lambda:metal(k,(214,216,220),.20,1,.001),'brush':lambda:metal(k,(206,204,200),.34,1,.004,60),'alu':lambda:metal(k,(178,182,190),.38,1,.003),'dark':lambda:metal(k,(44,46,54),.42,0,.004),
      'pad':lambda:metal(k,(46,48,58),.40,0,.012,14),'black':lambda:metal(k,(24,25,30),.5,0,.002),'pouch':lambda:metal(k,(226,170,48),.7,0,.02,9),'label':lambda:metal(k,(236,238,240),.5,0,.0),'red':lambda:metal(k,(196,44,40),.4,0,.0)}[k](); return MT_[k]
def edge2(C,H,g,a,x0,al,seed):           # a gusset seam at |a|=x0: dark leather outside it, two rows of white stitches
    d=np.abs(a)-x0; m=np.clip(d/.02+.5,0,1)[:,:,None]; C[:]=C*(1-m)+C*m*np.array(GUS,np.float32)/np.array(LBL,np.float32); H+=seam(np.abs(d),al,seed,.35)
    stitch(C,d,al,THR,-.13,H=H); stitch(C,d,al+.1,THR,.15,H=H)
def back_():
    g=slab(5.4,8.1,1.7,.9,1.5); a,b=g['a'],g['b']; z=20.0+b; C,H=leather(g,LBL,11); zs=[12.2,14.1,15.95,17.7,19.25,20.55,21.6,22.45,23.15]; mk=np.clip((4.18-np.abs(a))/.22,0,1); mk=mk*mk*(3-2*mk)
    for i,zz in enumerate(zs): cur=zz+.10*(1-(a/4.4)**2); H+=mk*seam(np.abs(z-cur),a,20+i,1.0)
    f=np.zeros_like(z)
    for lo,hi in zip(zs[:-1],zs[1:]): t=np.clip((z-lo)/(hi-lo),0,1); f+=((z>=lo)&(z<hi))*np.clip(np.sin(math.pi*t),0,1)**.55*min(1,(hi-lo)/1.6)
    H+=.20*f*mk+.05*(1-mk)*(np.abs(a)<4.5); H+=.020*rn(g["h"],g["w"],110,80,31)*(np.abs(a)<4.4); edge2(C,H,g,a,4.52,z,40); C*=(1+.10*(f*mk-.5)*(np.abs(a)<4.5))[:,:,None]
    return sheet('back',g,H,lambda x,y,d:(xc(20+y)+1.28-d+.20*np.exp(-((20+y-15)/2.4)**2),3.9+x,20+y),pmat('lea_b',C,H-cv2.GaussianBlur(H,(0,0),5),.40,bump=1.4,coat=.12))
def head_():
    g=slab(4.75,2.15,1.0,.85,.9); a,b=g['a'],g['b']; C,H=leather(g,HB,51); H+=.42*np.clip(1-(b/2.3)**2,0,1)*np.clip(1-(a/5.2)**4,0,1)
    for s_ in (-1,1): d=(a*s_-(2.35+.20*(b+2)))/1.02; H+=seam(np.abs(d),b,60+s_,1.1); H+=.10*np.exp(-np.abs(d)/.5)*(1-np.exp(-(d/.2)**2)); 
    d=np.abs(a)-4.35; m=np.clip(d/.02+.5,0,1)[:,:,None]; C[:]=C*(1-m)+C*m*np.array(GUS,np.float32)/np.array(HB,np.float32); H+=seam(np.abs(d),b,66,.6); stitch(C,d,b,(22,30,60),.16,H=H)
    H+=.026*rn(g["h"],g["w"],110,90,71)
    return sheet('head',g,H,lambda x,y,d:(xc(25.35+y)+2.05-d,3.9+x,25.35+y),pmat('lea_h',C,H-cv2.GaussianBlur(H,(0,0),5),.38,bump=1.4,coat=.15))
def cush_():
    g=slab(5.4,6.35,.95,.75,2.2); a,b=g['a'],g['b']; x=9.75-b; C,H=leather(g,LBL,81,.12); d=np.abs(a)-4.92
    m=np.clip(d/.03+.5,0,1)[:,:,None]; C[:]=C*(1-m)+C*m*np.array(GUS,np.float32)/np.array(LBL,np.float32); H+=seam(np.abs(d),b,90,.7); H+=.13*np.exp(-((d-.17)/.10)**2); stitch(C,d,b,THR,-.15,H=H); stitch(C,d,b+.12,THR,.42,H=H)
    q=np.clip((np.abs(a)/4.9),0,1); H+=.10*np.sqrt(np.clip(1-q**2.5,0,1))-.10+.030*rn(g['h'],g['w'],150,120,93)*(q<.98)+.012*rn(g['h'],g['w'],26,60,94)*np.exp(-np.clip(x-3.6,0,99)/1.6)
    H+=.010*rn(g['h'],g['w'],70,14,95)*np.exp(-((x-15.2)/1.2)**2)                 # small creases over the front roll
    return sheet('cush',g,H,lambda u,v,dp:(9.75-v,3.9+u,np.maximum(12.0-dp-.75*np.clip((9.75-v-12.4)/3.7,0,1)**2,9.72)),pmat('lea_c',C,H-cv2.GaussianBlur(H,(0,0),5),.42,bump=1.4,coat=.10))
def bvh(o): return BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons])
def pr_(n,pf,y0,y1,b,m,seg=3): return giv(suv(prism(n,pf,y0,y1,b,seg)),M_(m))
def hook(at,lean,sd):                    # the fitting in the photo: a steel plate bolted down in the gap, its slotted head up, a bar the webbing goes round
    x,y,z=at; O=[]; pf=[(-.62,-1.0),(.42,-1.0),(.50,-.2),(.36,.55),(.02,.72),(-.42,.5),(-.62,-.2)]
    O.append(pr_('lug',pf,-.09,.09,.05,'steel')); o=giv(suv(cyl('bolt',(-.1,-.22*sd,-.30),(-.1,.22*sd,-.30),.27,6)),M_('alu')); O.append(o); O.append(giv(suv(cyl('wash',(-.1,-.13*sd,-.30),(-.1,.13*sd,-.30),.36,20)),M_('steel')))
    O.append(giv(suv(cyl('bar',(.02,-.10*sd,.30),(.02,1.12*sd,.30),.13,12)),M_('steel'))); O.append(pr_('lug2',[(p*.8,q*.8+.05) for p,q in pf[2:]+[(-.4,-.3)]],1.06*sd-.07,1.06*sd+.07,.04,'steel'))
    for o in O: o.data.transform(Matrix.Translation((x,y,z))@Matrix.Rotation(lean,4,'Y')); o.data.update()
    return O
def buckle(M,scale=1.):                  # the lift buckle in the photo: a satin plate, waisted and curled, between two bright cheeks, on its slotted frame. x along the belt, y across it, z up
    O=[]; rows=[]; uv=[]
    for i in range(33):
        t=i/32; hw=.66+.17*math.cos(2*math.pi*(t*.92+.04))+(.05 if t<.08 else 0); z=.30+.30*math.sin(math.pi*min(1,t*1.15))**.8-.16*t+(.10*max(0,(t-.86)/.14)**2); x=-1.0+2.0*t
        r=[V((x,-hw+2*hw*k/16,z+.07*(1-(2*k/16-1)**2)-(.10*max(0,abs(2*k/16-1)-.86)/.14))) for k in range(17)]; rows.append(r); uv+=[(k/16,t) for k in range(17)]
    o=grid('lift',rows,False,uv); mod(o,'SOLIDIFY',thickness=.10,offset=-1); O.append(giv(smooth(o,50),M_('brush')))
    for s_ in (-1,1):
        P=spline([(-1.12,s_*.80,.12),(-.7,s_*.86,.42),(0,s_*.62,.52),(.6,s_*.80,.40),(1.1,s_*.92,.10)],30); O.append(giv(suv(tube('chk',P,lambda t:.075,8,lambda t,a:1+.9*abs(math.sin(a)))),M_('steel'))); O.append(giv(suv(cyl('pin',(-.72,s_*.80,.32),(-.72,s_*.98,.32),.13,14)),M_('steel')))
    O.append(pr_('base',[(-1.15,.02),(1.2,.02),(1.2,.16),(-1.15,.16)],-.86,.86,.06,'steel')); O.append(giv(suv(cyl('sbar',(-1.12,-.80,.16),(-1.12,.80,.16),.10,12)),M_('steel'))); O.append(giv(suv(cyl('lbar',(1.18,-.86,.13),(1.18,.86,.13),.09,12)),M_('steel')))
    T=[pr_('ton',[(1.1,.10),(2.05,.10),(2.05,.19),(1.1,.19)],-.60,.60,.04,'steel')]; T.append(giv(suv(cyl('tbar',(2.0,-.66,.145),(2.0,.66,.145),.12,12)),M_('steel'))); O+=T
    for o in O: o.data.transform(M@Matrix.Scale(scale,4)); o.data.update()
    return O
WEBN=[0]
def web(P,W,wid,L=None,box_=(),th=.07):  # a length of webbing with its own picture; box_: places (tiles along) with a sewn box and cross
    P=[V(p) for p in P]; L=sum((b-a).length for a,b in zip(P,P[1:])); WEBN[0]+=1; C,H=web_tex(L,200+WEBN[0]); h,w=C.shape[:2]; y,x=np.mgrid[:h,:w].astype(np.float32); y=y/h*L; x=(x/w-.5)*1.1
    for (s0,l) in box_:
        yy=y-s0; ins=(yy>-.02)&(yy<l+.02)&(np.abs(x)<.42)
        for d,al in ((np.abs(yy),x),(np.abs(yy-l),x),(np.abs(np.abs(x)-.40),yy),(np.abs((x/.40)-(2*yy/l-1))*.3,yy),(np.abs((x/.40)+(2*yy/l-1))*.3,yy)): d=np.where(ins,d,9); stitch(C,d,al,(150,158,178),0,.022,.11,.15)
    return ribbon('web',P,W,wid,th,pmat(f'web{WEBN[0]}',C,H*.6,.72,bump=.8,sheen=.25))
def on(T,x,y,up,zt=20):                  # just over the leather
    h=T.ray_cast(V((x,y,zt)),V((0,0,-1)))[0]; return V((x,y,(h.z if h else 9.)+up))
def lie(T,pts,n,up=.07,wob=.03,seed=1):  # a path along the leather, with the little waves webbing keeps
    Q=spline([(a,b,0) for a,b in pts],n); return [on(T,q.x,q.y,up+wob*max(0,fb((i*.23,seed,0),2))) for i,q in enumerate(Q)]
def loopup(at,sd,first,n=8):              # round the hook's bar and off toward the first point on the cushion
    x,y,z=at; c=V((x+.02,y+.52*sd,z+.30)); out=[]
    for k in range(n+1): a=math.radians(200-190*k/n); out.append(c+V((.24*math.cos(a),0,.24*math.sin(a))))
    return out
def smoothP(P,k=2):
    P=[V(p) for p in P]
    for _ in range(k): P=[P[0]]+[(P[i-1]+P[i]*2+P[i+1])/4 for i in range(1,len(P)-1)]+[P[-1]]
    return P
def widths(P,W0,flat=8):                 # the width runs level, square to the path; at the hook it runs along its bar
    out=[]
    for i in range(len(P)):
        t=(P[min(len(P)-1,i+1)]-P[max(0,i-1)]); t.normalize(); w=V((0,0,1)).cross(t); w=w.normalized() if w.length>1e-3 else V(W0); w=w if w.dot(V(W0))>0 else -w; k=min(1,i/flat); out.append((V(W0)*(1-k)+w*k).normalized())
    return out
def seat_belt(T):
    O=[]; A=(4.55,-1.02,12.55); B_=(4.55,8.82,12.55); O+=hook(A,.25,1)+hook(B_,.25,-1); bc=on(T,11.55,3.75,.05); up=T.ray_cast(V((11.55,3.75,20)),V((0,0,-1)))[1]
    p=lie(T,[(5.3,-.45),(7.3,-.15),(9.6,.65),(11.0,1.9),(11.5,2.75)],46,.08,.05,3); P=smoothP(loopup(A,1,p[0])+p); O.append(web(P,widths(P,(0,1,0)),1.02,box_=((.75,.95),)))
    p=lie(T,[(5.3,8.25),(7.4,8.0),(9.7,7.2),(11.1,6.2),(11.55,5.55)],46,.08,.05,7); P=smoothP(loopup(B_,-1,p[0])+p); O.append(web(P,widths(P,(0,1,0)),1.02,box_=((.75,.95),)))
    M=Matrix.Translation(bc)@Matrix.Rotation(math.radians(6),4,'Z')@Matrix.Rotation(math.radians(14),4,'Y')@Matrix.Rotation(math.pi/2,4,'Z'); O+=buckle(M,.95)
    # the pull end: out of the adjuster, over the front edge
    p=lie(T,[(11.7,5.1),(12.6,5.55),(13.9,5.75),(15.2,5.8)],26,.16,.05,9); x,y,z=p[-1]; q=[V((x+.62,y,z-.32)),V((x+.98,y,z-.95)),V((x+1.03,y,z-1.6)),V((x+1.02,y,z-2.2)),V((x+1.0,y,z-2.75))]; P=[(a+(b-a)*k/6) for a,b in zip(p[:-1]+q[:0],p[1:]) for k in range(6)]; P=spline([tuple(v) for v in p[::3]]+[tuple(v) for v in q],70); O.append(web(P,[(-.25*max(0,1-i/30),1,0) for i in range(len(P))],1.0,box_=((14,.0001),))); return O
def frame_():
    O=[]; 
    O.append(pr_('shell',[(xc(10.5)-1.0,10.5),(xc(10.5)-.35,10.5),(xc(27.3)-.35,27.3),(xc(27.3)-1.0,27.3)],-1.62,9.42,.3,'shell',4))
    O.append(pr_('pan',[(6.2,8.9),(15.0,8.9),(15.75,9.25),(15.9,9.7),(15.6,10.0),(6.2,10.0)],-.95,8.75,.16,'shell',3)); O.append(pr_('lip',[(15.2,8.62),(15.7,8.62),(15.7,8.92),(15.2,8.92)],-.7,8.5,.08,'alu'))
    for y in np.linspace(-.5,8.3,7): O.append(giv(suv(cyl('riv',(15.8,y,9.55),(15.94,y,9.55),.09,10)),M_('alu')))
    O.append(pr_('plc',[(15.86,9.3),(15.93,9.3),(15.93,9.78),(15.86,9.78)],2.6,5.2,.02,'label',1))
    # (v1244, Eric: "no clipping") no legs here any more: they stand under the armrests, in arm(), clear of the feet that step and kick below the seat (tools/plane/clip.py checks it)
    for (x,z,r) in ((12.9,8.75,.30),(11.2,8.75,.30)): O.append(giv(suv(cyl('beam',(x,-1.2,z),(x,9.0,z),r,18)),M_('alu')))
    P=spline([(14.1,-1.86,1.7),(15.0,-1.80,1.1),(15.6,-1.2,.80),(15.6,3.9,.78),(15.6,9.4,.80),(15.0,10.06,1.1),(14.1,10.12,1.7)],70); O.append(giv(suv(tube('bagbar',P,lambda t:.19,14)),M_('alu')))
    # (v1244) the life-vest pouch is gone: lifted shoes went through it
    return O
def seat():
    global CUT
    c=cush_(); CUT=bvh(c); A=[back_(),head_(),c]; F=frame_(); B=seat_belt(CUT); hi_(A,1.7,.020,.0045); hi_(F,.30,.13,.03); hi_(B,.95,.17,.02)
    for o,n in zip(A,((40,56,9,14),(22,26,7,7),(44,46,9,11))): o['lo']=n      # leather keeps a regular net, near and far: thinning tore its edges
    return [suv(o) for o in A+F+B]
def hi_(L,wt,r,r2,far=1):                 # how much of the picture it gets, how far it is thinned near and far
    for o in L:
        n=len(o.data.polygons); o['wt']=wt*(1.35 if o.name.startswith(('lift','chk')) else .5 if o.name.startswith('shell') else 1); o['thin']=min(1,max(r,24/n)); o['thin2']=0 if (r2 and n*r2<14 and not o.name.startswith(('back','head','cush'))) else r2; o['far']=far
    return L
def arm(x):                              # after the third photo: a slim silver arm, bowed underneath, a dark pad set in its top, a round pivot, a full side panel under it
    O=[]
    def pr(p,w,b,m,seg=4): O.append(pr_('arm',p,-w,w,b,m,seg))
    top=lambda u:14.55+.18*math.sin(math.pi*u); bt=lambda u:13.15+.32*math.sin(math.pi*u)
    U=np.linspace(0,1,14); body=[(2.9+10.9*u,bt(u)) for u in U]+[(14.35,13.35),(14.62,13.85),(14.45,14.3)]+[(2.9+10.9*u,top(u)-.12) for u in U[::-1]]; pr(body,.72,.22,'shell')
    pad=[(3.4+10.5*u,top(.05+.9*u)-.35) for u in U]+[(14.42,14.35),(14.36,14.72),(14.0,14.98)]+[(3.4+10.5*u,top(.05+.9*u)+.36) for u in U[::-1]]; pr(pad,.79,.26,'pad',6)
    pr([(3.2,8.6),(13.4,8.6),(14.5,9.2),(14.7,10.2),(13.9,12.4),(12.8,13.3),(3.2,13.3)],.46,.2,'shell')
    for s_ in (-1,1): O.append(giv(suv(cyl('pivot',(3.7,s_*.60,13.85),(3.7,s_*.90,13.85),.92,36)),M_('shell'))); O.append(giv(suv(cyl('pv2',(3.7,s_*.88,13.85),(3.7,s_*.95,13.85),.52,24)),M_('alu')))
    O.append(giv(suv(cyl('btn',(14.35,0,13.72),(14.78,0,13.72),.30,24)),M_('alu'))); O.append(giv(suv(cyl('bt2',(14.35,0,13.72),(14.70,0,13.72),.40,24)),M_('dark')))
    o=pr_('sm',[(13.9,10.9),(14.62,10.6),(14.35,11.8),(13.9,11.8)],-.3,.3,.05,'dark'); O.append(o)
    for y in (0.0,):                  # the cast legs on their floor fittings, one set under each armrest
        for pf,w in (([(12.4,8.7),(13.9,8.7),(13.5,6.2),(13.9,3.0),(14.7,.55),(13.6,.55),(12.9,3.0),(12.6,6.0)],.24),([(5.0,8.7),(6.6,8.7),(6.0,6.0),(5.6,3.0),(5.5,.55),(4.5,.55),(4.7,3.2),(4.9,6.2)],.24),([(5.6,1.2),(6.3,.95),(12.9,7.9),(12.2,8.3)],.15)): O.append(pr_('leg',pf,y-w,y+w,.12,'alu'))
        for fx in (5.0,14.1): O.append(giv(suv(box('fit',(fx,y,.30),(.85,.42,.24),.1,3)),M_('dark'))); O.append(giv(suv(cyl('fb',(fx,y,.5),(fx,y,.72),.22,6)),M_('steel')))
    for o in O: o.data.transform(Matrix.Translation((x,8,0))@Matrix.Rotation(-math.pi/2,4,'Z')); o.data.update(); suv(o)
    return hi_(O,.62,.30,.06)
def hang_belt(xw,xa,z0=14.0,z1=1.9,seed=1): # a belt let down in the aisle: a steel hook bolted to the arm's side (at x=xa), its bar out over x=xw, the webbing sewn round it and hanging to its buckle
    O=[]; sg=1 if xw>xa else -1; y=0.0
    o=giv(suv(box('plate',(xa+sg*.05,y+.1,z0-.15),(.07,.62,.95),.06,3)),M_('steel')); O.append(o)
    for dz in (-.62,.42): O.append(giv(suv(cyl('blt',(xa+sg*.05,y+.1,z0-.15+dz),(xa+sg*.24,y+.1,z0-.15+dz),.17,6)),M_('alu')))
    w=abs(xw-xa)+.62; O.append(giv(suv(cyl('bar',(xa,y,z0),(xa+sg*w,y,z0),.13,16)),M_('steel'))); O.append(giv(suv(sphere('knb',(xa+sg*w,y,z0),.2)),M_('steel')))
    wd=(1,0,0); r=.20; f=lambda z:y-.03+.10*math.sin((z0-z)*.55+seed)*min(1,(z0-z)/4)
    P=[V((xw,y+.10,z0-2.5)),V((xw,y+.16,z0-1.6)),V((xw,y+.20,z0-.7))]+[V((xw,y+r*math.cos(a),z0+r*math.sin(a))) for a in np.linspace(0,math.pi,10)]+[V((xw,f(z)-r*max(0,1-(z0-z)/1.6),z)) for z in np.linspace(z0-.4,z1+1.2,60)]
    O.append(web(P,[wd]*len(P),1.0,box_=((3.35,1.25),(8.9,.0001))))
    zc=(z0+z1)/2+1.2; O.append(giv(suv(box('adj',(xw,f(zc)-.08,zc),(.68,.09,.34),.06,3)),M_('steel'))); O.append(giv(suv(cyl('adb',(xw-.6,f(zc)-.17,zc),(xw+.6,f(zc)-.17,zc),.10,10)),M_('alu')))
    zb=z1+.35; M=Matrix.Translation((xw,f(zb)-.02,zb))@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Rotation(math.pi/2,4,'Z'); O+=[q for q in buckle(M,.82)]
    return hi_([suv(q) for q in O],.72,.25,0,0)
def front_belt(T,yw=8.62):               # seat frame: off the back corner hook, along the cushion, over the front edge, down to the floor with its tongue
    O=[]; A=(4.35,9.1,12.5); p=lie(T,[(5.2,yw),(8,yw+.02),(11,yw-.02),(14.6,yw)],50,.10,.04,5); x,y,z=p[-1]; q=[V((x+.8,yw,z-.10)),V((x+1.45,yw,z-.55)),V((x+1.80,yw,z-1.3))]; P=smoothP(loopup(A,-1,p[0])+p,2)+q+[V((x+1.86+.10*math.sin(k*.35),yw,z-2.2-(z-2.2-2.7)*k/24)) for k in range(25)]
    P=spline([tuple(v) for v in P[::2]]+[tuple(P[-1])],130); O+=hook(A,.25,-1); O.append(web(P,[(0,1,0)]*len(P),.90,box_=((.75,.95),)))
    M=Matrix.Translation((P[-1].x+.02,yw,2.3))@Matrix.Rotation(math.pi/2,4,'Y'); O+=buckle(M,.80); return hi_([suv(o) for o in O],.72,.25,0,0)
