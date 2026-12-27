# the seat (from Eric's photos: navy ribbed leather, a brighter blue headrest, a silver shell back with the tray and its latch,
# a black net pocket, silver armrest with a dark pad, silver struts and a bag bar underneath), its trays, belt and the oxygen mask
NAVY=(34,50,112); HEAD=(58,100,190); SHELL=(186,190,198); PAD=(46,48,54); WEB=(30,34,62); STRUT=(168,172,178); TRAYC=(216,218,222)
def xc(z): return 3.45-2.0*(z-11)/17
def strap(n,path,y0,y1,th=.1):
    L=[]; N=len(path)
    for i,(x,z) in enumerate(path):
        a=path[max(0,i-1)]; b=path[min(N-1,i+1)]; tx,tz=b[0]-a[0],b[1]-a[1]; l=math.hypot(tx,tz) or 1; nx,nz=-tz/l*th/2,tx/l*th/2
        L.append([V((x+nx,y0,z+nz)),V((x+nx,y1,z+nz)),V((x-nx,y1,z-nz)),V((x-nx,y0,z-nz))])
    return loft(n,L)
def seat():
    O=[]
    o=prism('shell',[(xc(9.4)-1.3,9.4),(xc(9.4)-.55,9.4),(xc(27.6)-.55,27.6),(xc(27.6)-1.3,27.6)],-1.42,9.22,.3,4); sm(o,'seat_p',SHELL,.45); O.append(o)
    zs=[12.4+15.55*k/100 for k in range(101)]
    prof=[(xc(z)+.35+.95*min(1,(28-z)/1.2)**.5+.17*(z<22.4)*abs(math.sin(math.pi*(z-12.4)/1.667))**.55+.22*math.exp(-((z-15.2)/2.2)**2),z) for z in zs]+[(xc(z)-.72,z) for z in zs[::-1]]
    o=pillow('back',prof,-1.5,9.3,.5,5,9); sm(o,'seat_l',NAVY,.38); O.append(o)
    for (dx,cc,w) in ((.42,(150,166,214),.055),(-.6,(24,34,78),.09)):
        o=tube('pipe',[V((xc(z)+dx,-1.5 if dx>0 else -1.46,z)) for z in np.linspace(12.9,27.2,40)],lambda t,w=w:w,6); sm(o,'seat_l',cc,.6); O.append(o)
    a=math.atan2(2,17); c=(xc(25.25)+1.95,25.3); R=[(c[0]+dx*math.cos(a)-dz*math.sin(a),c[1]+dx*math.sin(a)+dz*math.cos(a)) for (dx,dz) in [(p[0],p[1]) for p in rrect(0,0,.8,2.45,.7,8)]]
    o=pillow('head',R,-1.0,8.8,.95,6,7,.05); sm(o,'seat_l',HEAD,.36); O.append(o)
    o=pillow('cush',rrect(10,10.85,6.1,1.15,.8,7),-1.5,9.3,.65,5,9); sm(o,'seat_l',NAVY,.38); O.append(o)
    o=prism('pan',[(4.3,8.5),(15.5,8.5),(15.5,9.9),(4.3,9.9)],-1.25,9.05,.3); sm(o,'seat_p',SHELL,.45); O.append(o)
    for y in (1.3,8.3):
        for pr in ([(4.5,.3),(5.5,.3),(10.0,8.5),(9.0,8.5)],[(13.7,.3),(14.6,.3),(13.6,8.5),(12.7,8.5)],[(5.6,.9),(6.2,.6),(12.9,8.0),(12.3,8.3)]):
            o=prism('strut',pr,y-.22,y+.22,.1,2); sm(o,'seat_p',STRUT,.35); O.append(o)
        for x in (5.0,14.15): o=box('fit',(x,y,.28),(.75,.45,.28),.1,2); sm(o,'seat_p',(150,153,158),.35); O.append(o)
    for (x,z) in ((9.5,8.35),(13.15,8.35)): o=cyl('beam',(x,-.2,z),(x,9.0,z),.42,12); sm(o,'seat_p',STRUT,.35); O.append(o)
    o=tube('bagbar',spline([(13.7,1.3,1.9),(14.9,1.3,1.0),(15.6,1.9,.72),(15.6,4.8,.7),(15.6,7.7,.72),(14.9,8.3,1.0),(13.7,8.3,1.9)],40),lambda t:.22,10); sm(o,'seat_p',(222,224,226),.4); O.append(o)
    zs=[10.6+4.6*k/20 for k in range(21)]
    prof=[(xc(z)-1.3-.6*math.sin(math.pi*(z-10.6)/4.6)**.6-.05,z) for z in zs]+[(xc(z)-1.28,z) for z in zs[::-1]]
    o=pillow('pocket',prof,.3,7.5,.3,3,4); sm(o,'seat_c',(20,20,24),.9); O.append(o)
    o=prism('mag',[(xc(13)-1.72,13),(xc(13)-1.45,13),(xc(16.1)-1.45,16.1),(xc(16.1)-1.72,16.1)],1.0,6.4,.05,1); sm(o,'seat_p',(236,236,230),.6); paint(o,lambda p,q: lin((236,236,230)) if p.z<15.5 else lin((214,60,52))); O.append(o)
    o=prism('card',[(xc(13)-2.0,13),(xc(13)-1.78,13),(xc(15.6)-1.78,15.6),(xc(15.6)-2.0,15.6)],3.2,7.1,.05,1); sm(o,'seat_p',(245,206,70),.6); O.append(o)
    for o in O: dice(o,.9)
    return O
def tocab(os_,cx,sx=1.14,dy=0):   # from the seat's own frame to the cabin: it faces us, its lane line at y=0
    for o in os_: o.data.transform(Matrix.Translation((cx,8+dy,0))@Matrix.Diagonal((sx,1,1,1))@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Translation((0,-3.9,0))); o.data.update()
    return os_
def arm(x):                        # a divider: silver, rounded front, dark pad on top, a panel down to the seat beam
    O=[]
    def pr(p,w,b,c,r=.45):
        o=prism('arm',p,-w,w,b,4); o.data.transform(Matrix.Translation((x,8,0))@Matrix.Rotation(-math.pi/2,4,'Z')); o.data.update(); sm(o,'arm_p',c,r); O.append(o)
    pr([(2.4,13.0),(12.6,13.0),(13.9,13.5),(14.3,14.0),(14.3,14.5),(2.4,14.5)],.8,.3,SHELL)
    pr([(3.4,14.4),(14.2,14.4),(14.35,14.7),(14.0,15.02),(3.4,15.02)],.74,.22,PAD,.6)
    pr([(3.0,8.3),(14.6,8.3),(14.9,9.2),(13.2,13.3),(3.0,13.3)],.5,.2,SHELL)
    o=cyl('pivot',(x-.86,8-4.2,13.7),(x+.86,8-4.2,13.7),.62,18); sm(o,'arm_p',STRUT,.35); O.append(o)
    for o in O: dice(o,.9)
    return O
def tray_up():
    O=[]; o=prism('tu',[(xc(15.9)-1.85,15.9),(xc(15.9)-1.3,15.9),(xc(23)-1.3,23),(xc(23)-1.85,23)],-.6,8.4,.18,3); sm(o,'seat_p',TRAYC,.4); O.append(o)
    o=prism('latch',[(xc(22.6)-2.05,22.6),(xc(22.6)-1.8,22.6),(xc(23.7)-1.5,23.7),(xc(23.7)-2.05,23.7)],3.35,4.45,.1,2); sm(o,'seat_p',(140,143,150),.35); O.append(o)
    o=prism('tarm',[(2.0,13.2),(2.8,13.2),(xc(22)-1.4,22),(xc(22)-2.0,22)],9.42,9.62,.06,1); sm(o,'seat_p',STRUT,.35); O.append(o)
    for o in O: dice(o,.9)
    return O
def tray_down():
    O=[]; o=prism('td',[(-8,16.45),(1.0,16.45),(1.0,17.0),(-8,17.0)],-.6,8.4,.2,3); sm(o,'trayd_p',TRAYC,.4); O.append(o)
    o=prism('tarm',[(2.0,13.3),(2.8,13.3),(-2.2,16.6),(-3.0,16.6)],9.42,9.62,.06,1); sm(o,'trayd_p',STRUT,.35); O.append(o)
    o=prism('latch',[(xc(22.6)-1.55,22.6),(xc(22.6)-1.3,22.6),(xc(23.7)-1.3,23.7),(xc(23.7)-1.55,23.7)],3.35,4.45,.1,2); sm(o,'trayd_p',(140,143,150),.35); O.append(o)
    for o in O: dice(o,.9)
    return O
def belt():
    O=[]; P=[(6+9.4*k/12,12.07) for k in range(13)]+[(15.35+.83*math.sin(a),11.24+.83*math.cos(a)) for a in [math.pi/2*k/8 for k in range(1,9)]]
    P+=[(16.18+.32*(1-math.cos(math.pi*k/8))/2,11.24-2.2*k/8) for k in range(1,9)]+[(16.5,9.04-7.7*k/14) for k in range(1,15)]
    o=strap('web',P,-.55,.55,.12); sm(o,'belt_c',WEB,.8); O.append(o)
    o=prism('tongue',[(16.36,.85),(16.64,.85),(16.64,2.1),(16.36,2.1)],-.5,.5,.1,2); sm(o,'belt_m',(210,212,216),.2,1); O.append(o)
    o=prism('web2',[(9.5,12.02),(10.6,12.02),(10.6,12.16),(9.5,12.16)],3.0,9.2,.04,1); sm(o,'belt_c',WEB,.8); O.append(o)
    o=prism('buckle',[(9.25,12.1),(10.85,12.1),(10.85,12.5),(9.25,12.5)],1.9,3.4,.14,3); sm(o,'belt_m',(210,212,216),.2,1); O.append(o)
    o=prism('flap',[(9.4,12.5),(10.7,12.5),(10.7,12.62),(9.4,12.62)],2.0,2.9,.05,1); sm(o,'belt_m',(190,192,198),.25,1); O.append(o)
    for o in O: dice(o,.9)
    return O
def cord(x0,x1,z0,z1,col,col2,sag=.7):     # somebody's braided headphone cord, strung from one seat top to the next (he walks on it)
    n=60; P=[V((x0+(x1-x0)*k/n,.05*math.sin(k*.7),z0+(z1-z0)*k/n-sag*4*(k/n)*(1-k/n))) for k in range(n+1)]
    o=tube('cord',P,lambda t:.24,10); a=lin(col); b=lin(col2); sm(o,'cord_c',col,.8); paint(o,lambda p,q: b if int((p.x*1.6+math.atan2(p.y,.1))//1)%3==0 else a); return [o]
