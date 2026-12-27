# what people left: bags, a shoe, a bottle, books, a neck pillow, things on the trays, clothes hung over seat backs, the tote on the divider;
# and the two sleepers under their blankets, with the legs and big sneakers that come out from under them
def shoe(pre,col,o3=(0,0,0)):
    O=[]; pr=[(0.25,0),(5.4,0),(6.6,.16),(7.5,.55),(7.5,.8),(0.0,.8),(0.0,.25)]
    o=pillow('sole',pr,-1.5,1.5,1.3,7,3); sm(o,pre,(244,244,238),.6); O.append(o)
    L=[]
    for k in range(34):
        x=.12+7.26*k/33; w=1.42*max(0,1-abs((x-3.75)/3.78)**3.2)**.5; h=float(np.interp(x,[0,.45,2.3,3.3,4.7,6.4,7.4],[2.5,3.15,3.15,2.7,2.05,1.62,1.0]))
        L.append([V((x,-w*math.cos(a),.72+(h-.72)*math.sin(a)**.75)) for a in [math.pi*j/14 for j in range(15)]])
    o=loft('upper',L); sm(o,pre,col,.7); c=lin(col); wh=lin((246,246,240)); paint(o,lambda p,q: wh if (p.x>5.7 and p.z<2.1) or p.z<1.08 or (p.x<.5 and p.z>1.6) else c); O.append(o)
    for k in range(4):
        x=3.0+.62*k; h=float(np.interp(x,[2.3,3.3,4.7],[3.15,2.7,2.05])); l=box('lace',(x,0,h-.02),(.16,.72,.1),.05,2); sm(l,pre,(250,250,246),.6); O.append(l)
    o=lathe('cuff',(1.35,0,3.0),[(1.02,-.5),(1.2,-.2),(1.2,.25),(1.0,.35)],18); sm(o,pre,(250,250,246),.7); O.append(o)
    for o in O: xf(o,o3)
    return O
def cloth(n,path,y0,y1,th,wr,colfn,name):
    P=spline([(a,0,b) for a,b in path],110); ny=max(2,int((y1-y0)/.16)); rows=[]
    for i,p in enumerate(P):
        a=P[max(0,i-1)]; b=P[min(len(P)-1,i+1)]; t=(b-a).normalized(); nn=V((-t.z,0,t.x)); s=i/(len(P)-1); row=[]
        for j in range(ny+1):
            y=y0+(y1-y0)*j/ny; d=wr*fb((s*9,y*.9,n.__hash__()%7),3)*min(1,s*3); row.append(p+nn*d+V((0,y+.12*fb((s*5,y,3.3),2),0)))
        rows.append(row)
    o=grid(n,rows); mod(o,'SOLIDIFY',thickness=th,offset=1); smooth(o); sm(o,name,(200,200,200),.9)
    S_=[i/(len(P)-1) for i in range(len(P))]; me=o.data
    # each corner's place along and across the cloth, for its pattern
    paint(o,lambda p,q: colfn(p)); return o
def hang(i,y0,y1,zend,name,colfn,th=.28,wr=.14):     # hung over a seat's top and down its front
    pth=[(xc(24.6)-1.55,24.6),(xc(26.5)-1.6,26.5),(.1,28.0),(.9,28.3),(3.4,28.3),(xc(27)+2.95,27.3),(xc(25)+3.0,25),(xc(23)+2.8,23),(xc(21.6)+1.95,21.6)]+[(xc(z)+1.9,z) for z in np.linspace(20,zend,6)]
    o=cloth('h'+name,pth,y0,y1,th,wr,colfn,name); return tocab([o],S.sc(i))
O=[]
A=lin((236,120,40)); B_=lin((246,236,214)); O+=hang(1,2.4,5.4,13.4,'stuff_c',lambda p: A if int(p.z/1.5)%2 else B_)
G=lin((142,148,160)); G2=lin((112,118,132)); O+=hang(3,1.6,6.2,14.2,'stuff_c',lambda p: G2 if (p.z<15.2 or abs(p.y-3.9)<.13) else G)
for y in (2.1,5.7): q=tube('slv',spline([(1.2,y,27.9),(3.3,y,27.95),(xc(26)+2.85,y+(.35 if y>4 else -.35),26),(xc(22)+2.3,y+(.95 if y>4 else -.95),22),(xc(17)+2.1,y+(.8 if y>4 else -.8),16.8)],40),lambda t:(.80-.24*t)*min(1,.35+6*min(t,1-t)),14); sm(q,'stuff_c',(142,148,160),.9); O+=tocab([q],S.sc(3))
R1=lin((184,40,44)); R2=lin((96,22,30)); R3=lin((236,214,170)); R4=lin((140,30,36))
def plaid(p):
    a=(p.y%2.2)<.55; b=(p.z%2.2)<.55; c=abs((p.y%2.2)-1.4)<.11 or abs((p.z%2.2)-1.4)<.11; return R3 if c else (R2 if (a and b) else (R4 if (a or b) else R1))
O+=hang(5,.4,7.6,14.5,'stuff_c',plaid,.3,.2)
def cords(i,c,c2):                            # headphones resting on the seat top, their braided cord down the front
    pth=[(2.4,28.6),(xc(27)+3.1,27.6),(xc(24)+3.05,24),(xc(22)+2.3,21.8),(xc(18)+1.8,18),(xc(13)+2.2,13.2),(xc(12)+4.5,12.3)]
    P=[V((a,3.9+.22*math.sin(b*1.1),b)) for (a,_,b) in [tuple(q) for q in spline([(a,0,b) for a,b in pth],70)]]
    o=tube('cord',P,lambda t:.26,10); sm(o,'stuff_c',c,.8); a=lin(c); b=lin(c2); paint(o,lambda p,q: b if int(p.z*1.3+math.atan2(p.y-3.9,.2))%3==0 else a); return tocab([o],S.sc(i))
O+=cords(7,(236,96,60),(250,220,120)); O+=cords(8,(60,170,190),(240,244,246))
# ---------- on the cushions
def at(o,x,y,z,rz=0,sx=1): return xf(o,(x,y,z),(0,0,rz),(sx,sx,sx))
x=S.SEATS[0]+7.5; o=pillow('duffel',rrect(0,1.5,3.5,1.5,1.3,7),-2.2,3.4,1.1,6,4,.03); sm(o,'stuff_c',(36,150,150),.85); c1=lin((36,150,150)); c2=lin((238,238,232)); dice(o,.3,'x'); paint(o,lambda p,q: c2 if abs(abs(p.x)-1.7)<.36 else c1); O.append(at(o,x,0,12))
for s_ in (-1.7,1.7): q=tube('dst',spline([(s_,-2.2,1.4),(s_,-1.6,2.9),(s_*.4,-.9,3.5),(0,-.6,3.55)],20),lambda t:.2,8); sm(q,'stuff_c',(238,238,232),.8); O.append(at(q,x,0,12))
def bottle(x0,y,z):
    bt=tube('bottle',[V((5.9*k/50,0,1.0)) for k in range(51)],lambda t: float(np.interp(t,[0,.03,.08,.7,.8,.86,.99,1],[.5,.9,1,1,.75,.42,.42,.3]))*(1+.035*math.sin(t*60)*(t<.68)),20); sm(bt,'stuff_p',(176,214,238),.12)
    cw=lin((160,206,238)); cb=lin((30,84,206)); cl=lin((246,248,250)); paint(bt,lambda p,q: cb if p.x>5.0 else (cl if 1.6<p.x<3.4 else cw)); return at(bt,x0,y,z)
O.append(bottle(S.SEATS[2]+4.1,0,12)); O.append(bottle(S.SEATS[7]+4.1,.4,0))
o=tube('npillow',[V((1.9*math.cos(a),1.7*math.sin(a)+.4,1.5)) for a in [math.radians(-50+280*k/48) for k in range(49)]],lambda t:1.45*min(1,.55+5*min(t,1-t))**.5,16); sm(o,'stuff_c',(150,140,196),.95); O.append(at(o,S.SEATS[4]+8,0,12))
for k,(a,b,c) in enumerate(((-3.4,3.2,(190,52,48)),(-3.1,3.3,(238,226,196)),(-3.3,3.0,(46,120,84)))):
    q=box('book',((a+b)/2,.3,.5+k),((b-a)/2,2.4-.15*k,.48),.07,2); sm(q,'stuff_p',c,.6); cc=lin(c); pg=lin((244,242,232)); paint(q,lambda p,n,cc=cc,pg=pg: pg if (p.y>-1.6 and abs(n.x)>.5) else cc); O.append(at(q,S.SEATS[5]+7.4,0,12))
x=S.SEATS[6]+8; q=box('lap',(0,.2,.35),(4,2.7,.32),.14,3); sm(q,'stuff_p',(176,180,188),.3); O.append(at(q,x,0,12)); q=box('dot',(0,.2,.7),(.6,.6,.03),0); sm(q,'stuff_p',(220,224,230),.2); O.append(at(q,x,0,12))
x=S.SEATS[8]+7.5
for (pr,ya,yb,r,c) in ((rrect(0,1.5,3.4,1.5,.8,5),-1.9,3.6,.8,(124,88,170)),(rrect(0,1.2,2.2,.8,.4,4),-2.5,-1.7,.35,(98,66,140))): q=pillow('dp',pr,ya,yb,r,5,4,.04); sm(q,'stuff_c',c,.85); O.append(at(q,x,0,12))
# ---------- on the floor
x=S.B[0]+7
for (pr,ya,yb,r,c) in ((rrect(0,1.5,3,1.5,.9,5),-1.9,4.2,.9,(214,84,48)),(rrect(0,1.2,1.9,.85,.45,4),-2.5,-1.7,.35,(170,60,36))): q=pillow('bp',pr,ya,yb,r,5,4,.04); sm(q,'stuff_c',c,.85); O.append(at(q,x,0,0))
# ---------- the carry-on standing in the first aisle
x=(S.CASE[0]+S.CASE[1])/2; h=S.CASE[2]; w=(S.CASE[1]-S.CASE[0])/2+.1
q=pillow('case',rrect(0,(h+.9)/2,w,(h-.9)/2,.8,6),-1.7,2.6,.7,6,3); sm(q,'stuff_p',(236,182,48),.35); O.append(at(q,x,0,0))
for k in range(5): q=box('rib',(-2.2+1.1*k,-1.74,h/2+.4),(.2,.12,h/2-1.7),.1,2); sm(q,'stuff_p',(226,170,40),.35); O.append(at(q,x,0,0))
for s_ in (-1,1):
    q=cyl('whl',(s_*(w-.7)-.3,.5,.6),(s_*(w-.7)+.3,.5,.6),.6,16); sm(q,'stuff_p',(40,42,48),.6); O.append(at(q,x,0,0))
    q=cyl('hr',(s_*1.5,2.9,h-1),(s_*1.5,2.9,h+7.5),.16,8); sm(q,'stuff_p',(176,180,188),.3); O.append(at(q,x,0,0))
q=box('hh',(0,2.9,h+7.6),(1.9,.35,.35),.2,3); sm(q,'stuff_p',(40,42,48),.6); O.append(at(q,x,0,0))
q=box('tg',(1.6,-1.95,h-3.2),(.7,.06,1.1),.05,2); sm(q,'stuff_p',(220,60,52),.6); O.append(at(q,x,0,0))
# ---------- the drinks cart parked in the second aisle
x=(S.CART[0]+S.CART[1])/2; w=(S.CART[1]-S.CART[0])/2; h=S.CART[2]
def cb(n,c,hh,col,r=.35,b=.12): q=box(n,c,hh,b,3); sm(q,'stuff_p',col,r); dice(q,1.5); O.append(at(q,x,0,0))
cb('cart',(0,4,(h+1.2)/2),(w,6.6,(h-1.2)/2-.25),(196,200,208)); cb('ctop',(0,4,h-.35),(w+.12,6.8,.36),(120,126,138),.4)
cb('door',(0,-2.68,12.6),(w-.5,.12,10.2),(212,215,221)); cb('cstripe',(0,-2.84,19.2),(w-.5,.04,.9),(48,84,180)); cb('clat',(w-1.4,-2.95,16.4),(.5,.2,1.0),(206,64,56)); cb('chan',(0,-3.05,21.8),(w-1.6,.22,.35),(110,116,128))
for (a,b) in ((-w+1,-1.6),(w-1,-1.6),(-w+1,9),(w-1,9)): q=cyl('cw',(a-.35,b,.75),(a+.35,b,.75),.75,16); sm(q,'stuff_p',(40,42,48),.6); O.append(at(q,x,0,0))
def cup(a,b,z=h): q=lathe('cup',(a,b,z),[(0,0),(.75,0),(1.0,2.6),(.92,2.6),(.7,.15),(0,.15)],16); sm(q,'stuff_p',(244,245,242),.3); O.append(q)
for k in range(3): cup(x-4.4+2.2*k,8.6)
def box2(a,b,c,c2): q=box('juice',(a,b,h+2.6),(1.1,1.1,2.6),.1,2); sm(q,'stuff_p',c,.4); u=lin(c); v=lin(c2); dice(q,.9,'z'); paint(q,lambda p,n: v if abs(p.z-h-2.6)<.95 else u); O.append(q); q=cyl('cap',(a,b,h+5.2),(a,b,h+5.7),.4,12); sm(q,'stuff_p',(250,250,248),.4); O.append(q)
box2(x+2.6,8.8,(246,150,36),(255,236,200)); box2(x+.4+4.4-0.2,9.2,(196,44,60),(255,226,226))
tag(O,'stuff')
for o in O: 
    if len(o.data.vertices)<900: dice(o,.8)
# ---------- belts off the outer sides, down to the floor (he climbs these)
bl=[]
for k,xb in enumerate(S.BELTS):
    q=strap('web',[(-.9,15.12),(0,15.1),(.35,14.9),(.5,14.4),(.5,9),(.5,5),(.5,1.6)],-.55,.55,.12); sg=1 if k%2 else -1; xf(q,(xb+(.0 if sg>0 else 1.0),0,0),(0,0,0),(sg,1,1)); flat(q); sm(q,'stuff_c',WEB,.8); dice(q,.9,'z'); bl.append(q)
    q=prism('tng',[(.36,.7),(.64,.7),(.64,2.1),(.36,2.1)],-.55,.55,.1,2); xf(q,(xb+(.0 if sg>0 else 1.0),0,0),(0,0,0),(sg,1,1)); flat(q); sm(q,'stuff_m',(210,212,216),.2,1); bl.append(q)
tag(bl,'stuff')
# ---------- a big sneaker with its shin, toe toward us, from the row behind (the game slides it in and out)
F=shoe('shoe_c',(206,44,48)); q=tube('shin',[V((1.35,0,3.0)),V((.9,0,6)),V((-1.6,0,13))],lambda t:1.12+.4*t,18); sm(q,'shoe_c',(70,98,152),.9); F.append(q)
for o in F: o.data.transform(Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Translation((-7.5,0,0))@Matrix.Diagonal((1,1.12,1,1))); o.data.update()   # toe at y=0
fx=S.sc(S.FEET[2]); 
for o in F: o.location=(fx,2.5,0)
tag(F,'shoe'); GOFF['shoe']=[fx,2.5,0]
for i in S.FEET:
    for dx in (-2.6,2.6):
        pass
