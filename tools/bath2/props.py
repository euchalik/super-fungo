# everything on and round the tub (white metal, glazed pots, wood), each made on its own spot
RU=-15.0; RD=22+.07*(-15.85+24.5)+1.0
def P_(n): return []
def bottle(x,rad,h,m,col,cap,capcol,seed,squareish=0):
    o=lathe('bt',(x,RD,RU),rprof([(0,.02,0),(rad*.93,.02,.10),(rad,h*.80,rad*.75),(rad*.40,h*.97,.10),(rad*.36,h*1.02,0)],7),56); lab=[]
    setm(o,m,col,.3); OBJ.append(o)
    c=lathe('cp',(x,RD,RU),rprof([(rad*.46,h*.985,0),(rad*.50,h*1.0,.04),(rad*.50,h*1.09,.05),(rad*.22,h*1.10,.03),(rad*.15,h*1.13,.02),(rad*.14,h*1.24,.02),(rad*.36,h*1.25,.04),(rad*.38,h*1.31,.05),(0,h*1.325,0)],5),40); setm(c,cap,capcol,.35); OBJ.append(c)
    a=.5+seed; d=V((math.cos(a),-math.sin(a)*.8,0)); s=tube('sp',spline([V((x,RD,RU+h*1.275)),V((x,RD,RU+h*1.28))+d*rad*.7,V((x,RD,RU+h*1.265))+d*rad*1.15,V((x,RD,RU+h*1.20))+d*rad*1.28],14),lambda t:.115-.02*t,12); setm(s,cap,capcol,.35); OBJ.append(s)
    # a paper label with a pressed edge, facing out
    rows=[]; hh=h*.34; z0=h*.24
    for i in range(9): rows.append([V((x+(rad*1.012)*math.sin(q),RD-(rad*1.012)*math.cos(q),RU+z0+hh*i/8)) for q in [(-.62+1.24*k/16) for k in range(17)]])
    l=grid('lb',rows); mod(l,'SOLIDIFY',thickness=.02,offset=1); setm(l,'b2_paper',(.86,.82,.74),.8); OBJ.append(l)
    for j,(w,zq) in enumerate(((.34,.72),(.22,.55),(.26,.26))):
        rows=[[V((x+(rad*1.045)*math.sin(q),RD-(rad*1.045)*math.cos(q),RU+z0+hh*(zq+dz))) for q in [(-w+2*w*k/8) for k in range(9)]] for dz in(-.035 if j else -.06,.035 if j else .06)]; r=grid('ln',rows); setm(r,'b2_ink',(.09,.10,.09),.6); OBJ.append(r)
def rolled(x,y,z,R,L,col,seed,turn=0):   # a rolled washcloth lying along y, its spiral showing
    N=150; rows=[]; 
    for j in range(15):
        yy=-L/2+L*j/14; row=[]
        for i in range(N): t=i/(N-1); a=t*2*math.pi*3.6; r=R*(.16+.84*t)*(1+.02*math.sin(a*2+seed)); e=.05*fb((a*.6,yy*.8,seed),2); row.append(V(((r+e)*math.cos(a),yy+.05*fb((a,seed,1),2),(r+e)*math.sin(a)*.94)))
        rows.append(row)
    o=grid('rl',rows); mod(o,'SOLIDIFY',thickness=R*.17,offset=0); o.location=(x,y,z+R*.95); o.rotation_euler=(0,random.Random(seed).uniform(0,6),turn); act(o); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); setm(o,'b2_terry',col,.95); OBJ.append(o)
def seasponge(x,y,z,R,seed):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1); r=random.Random(seed); pts=[]
    for i in range(130): u=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized(); pts.append((u,r.uniform(.05,.17)))
    alb=[]
    for v in bm.verts:
        n=v.co.normalized(); h=1+.16*fb(n*1.4+V((seed,0,0)),2)+.05*fb(n*7,3); pit=0
        for u,q in pts:
            dd=(n-u).length
            if dd<q: pit=max(pit,(1-(dd/q)**2)**.5*q*1.5)
        v.co=n*(h-pit); v.co.z*=.72
    me=bpy.data.meshes.new('ss'); bm.to_mesh(me); bm.free(); me.transform(Matrix.Translation((x,y,z+R*.62))@Matrix.Scale(R,4)); o=smooth(link(me,'ss')); setm(o,'b2_ssponge',(.62,.40,.17),.95); OBJ.append(o)
def jar(x,rad,h,seed):
    g=lathe('jar',(x,RD,RU),rprof([(0,.03,0),(rad*.92,.03,.12),(rad,h*.78,.35),(rad*.80,h*.90,.10),(rad*.80,h,.04),(rad*.72,h,0)],7),56); setm(g,'b2_glass',(.70,.80,.80),.05); OBJ.append(g)
    c=lathe('ck',(x,RD,RU),rprof([(0,h*.94,0),(rad*.70,h*.94,.02),(rad*.78,h*1.20,.10),(0,h*1.21,0)],5),40); setm(c,'b2_cork',(.42,.25,.12),.9); OBJ.append(c)
    t=tube('tw',[V((x+rad*.83*math.cos(a),RD+rad*.83*math.sin(a),RU+h*.93+.05*math.sin(a*2))) for a in np.linspace(0,6.3,60)],lambda t:.055,8); setm(t,'b2_twine',(.50,.37,.20),.9); OBJ.append(t)
def candle(x,rad,h):
    g=lathe('cg',(x,RD,RU),rprof([(0,.02,0),(rad*.94,.02,.15),(rad,h,.05),(rad*.93,h,.03),(rad*.92,h*.62,0)],7),56); setm(g,'b2_ceramicC',(.60,.33,.24),.3); OBJ.append(g)
    w=lathe('cw',(x,RD,RU),[(rad*.93,h*.80),(rad*.70,h*.775),(rad*.35,h*.755),(0,h*.75)],48); setm(w,'b2_wax',(.88,.80,.66),.4); OBJ.append(w); k=tube('wk',spline([(x,RD,RU+h*.74),(x+.03,RD,RU+h*.88),(x+.07,RD,RU+h*.97)],6),lambda t:.05,8); setm(k,'b2_ink',(.05,.045,.04),.9); OBJ.append(k)
def brush(x0,x1,z):   # a wooden bath brush lying along the rim
    L=x1-x0; Pp=spline([(x0,RD-.1,z+.32),(x0+L*.3,RD-.15,z+.38),(x0+L*.62,RD-.1,z+.46),(x1-1.6,RD,z+.62),(x1,RD+.05,z+.66)],50)
    h=tube('bh',Pp,lambda t:(.22+.05*math.sin(t*9) if t<.66 else .22+.62*math.sin(min(1,(t-.66)/.30)*math.pi/1.12)**.7) *(1 if t<.985 else .5),20,lambda t,a:(1-.62*(max(0,min(1,(t-.62)/.14)))*abs(math.cos(a))**1.5)); setm(h,'b2_wood',(.40,.21,.09),.45); OBJ.append(h)
    r=random.Random(5); bs=[]
    for i in range(9):
        for j in range(5):
            X=x1-1.95+i*.21; Y=RD-.36+j*.18
            if ((i-4)/4.6)**2+((j-2)/2.6)**2>1: continue
            bs.append(tube('br',[V((X,Y,z+.50)),V((X+r.uniform(-.03,.03),Y+r.uniform(-.03,.03),z+.02))],lambda t:.062+.03*t,7))
    b=join(bs,'br'); setm(b,'b2_bristle',(.66,.52,.32),.9); OBJ.append(b)
def wire(P,r=.075,m='b2_chrome',K=10,n=40): o=tube('w',spline(P,n) if len(P)>2 else P,lambda t:r,K); setm(o,m,(.8,.8,.82),.1,1); OBJ.append(o); return o
def wallD(z): return 22+.07*(z+24.5)
def caddy(x0,x1,top):   # a chrome wire rack hung over the rim: one bent wire each side runs from the hook to the basket
    y0,y1=20.72,21.98; z=top-.075
    for y in(y0,y1): wire([(x0,y,z),(x1,y,z)],.085)
    for x in(x0,x1): wire([(x,y0,z),(x,y1,z)],.085)
    n=int((x1-x0)/.42)
    for i in range(1,n): X=x0+(x1-x0)*i/n; wire([(X,y0,z),(X,y1,z)],.05,K=8)
    zr=top+.95   # one rail, along the back only: its ends bend down into the tray, so nothing stands in his way at the sides
    wire([(x0+.04,y1,z),(x0+.04,y1,top+.45),(x0+.14,y1,zr-.16),(x0+.42,y1,zr),((x0+x1)/2,y1,zr),(x1-.42,y1,zr),(x1-.14,y1,zr-.16),(x1-.04,y1,top+.45),(x1-.04,y1,z)],.075,n=80)
    for x in(x0+1.2,x1-1.2):
        w=lambda q:wallD(q)-.16; P=[(x,y1,z)]+[(x,min(y1+.02,w(top+.6)),top+.6)]+[(x,w(q),q) for q in np.linspace(top+1.6,-16.2,6)]+[(x,wallD(-15.6)+.02,-15.25),(x,wallD(-15)+.55,-14.86),(x,wallD(-15)+1.3,-14.88),(x,wallD(-15)+1.85,-15.2),(x,wallD(-15)+1.95,-16.4)]; wire(P,.09,n=70)
def dish(x0,x1,top):   # a glazed soap dish: a shallow tray with a rolled lip, ribs in its floor, on two rubber suction cups
    xc=(x0+x1)/2; hw=(x1-x0)/2+.12; o=box('ds',(xc,21.35,top-.30),(hw,.95,.30),.26,8,24)
    for v in o.data.vertices:
        if v.co.z>top-.06: pass
    lip=tube('lp',[V((xc+hw*.96*(abs(math.cos(a))**.35)*math.copysign(1,math.cos(a)),21.35+.90*(abs(math.sin(a))**.35)*math.copysign(1,math.sin(a)),top-.03)) for a in np.linspace(0,2*math.pi,120)],lambda t:.12,12)
    for q in(o,lip): setm(q,'b2_ceramicG',(.23,.42,.33),.2); OBJ.append(q)
    for i in range(9): r=box('rb',(xc-hw*.8+i*hw*.2,21.35,top-.005),(.07,.62,.03),.028,3); setm(r,'b2_ceramicG',(.23,.42,.33),.2); OBJ.append(r)
    for x in(x0+1.0,x1-1.0):
        zc=top-.95; yw=wallD(zc); c=lathe('sc',(0,0,0),rprof([(0,.0,0),(.86,.0,.03),(.70,.16,.1),(.30,.42,.1),(.26,.75,.06),(0,.78,0)],6),40); c.data.transform(Matrix.Translation((x,yw-.02,zc))@Matrix.Rotation(math.pi/2,4,'X')); setm(c,'b2_rubber',(.62,.66,.64),.35); OBJ.append(c); wire([(x,yw-.75,zc),(x,yw-.85,top-.45)],.10)
def shelf(x0,x1,top):   # a slatted teak shelf on two bent brass-dark brackets
    n=5
    for i in range(n):
        y=20.62+i*.40; b=box('sl',((x0+x1)/2+random.Random(i).uniform(-.05,.05),y,top-.13),((x1-x0)/2+.15,.165,.13),.045,3,20); setm(b,'b2_teak',(.36,.19,.085),.5); OBJ.append(b)
    for x in(x0+.7,x1-.7): b=box('sb',(x,21.42,top-.36),(.14,.98,.10),.04,3,4); setm(b,'b2_teak',(.30,.15,.07),.5); OBJ.append(b); wire([(x,20.7,top-.48),(x,21.6,top-.62),(x,22.1,top-1.2),(x,wallD(top-1.9)-.06,top-1.9)],.085)
def drain(x,y,z):
    o=lathe('dr',(x,y,z),rprof([(0,.10,0),(.55,.10,.05),(1.05,.16,.06),(1.25,.05,.04),(1.28,0,0)],5),48); setm(o,'b2_chrome',(.8,.8,.8),.1,1); OBJ.append(o)
    pg=lathe('pg',(x+2.7,y-1.2,z),rprof([(0,.02,0),(.72,.02,.05),(.86,.42,.08),(.5,.5,.08),(.16,.55,.03),(0,.62,0)],5),40); setm(pg,'b2_ink',(.05,.05,.055),.6); OBJ.append(pg)
    bs=[]; C=spline([(x+2.7,y-1.2,z+.62),(x+3.6,y-1.6,z+.16),(x+5.6,y-.6,z+.14),(x+7.2,y+1.4,z+.14),(x+6.6,y+4,z+.14),(x+8.2,y+7,z+.2)],80)
    for c in C[::2]: bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.13); me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); me.transform(Matrix.Translation(c)); bs.append(smooth(link(me,'b')))
    b=join(bs,'bs'); setm(b,'b2_chrome',(.8,.8,.8),.1,1); OBJ.append(b)
