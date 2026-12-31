"""Pictures of food for the new packs: made and lit in Blender, cut out."""
import sys; sys.path.insert(0,'.'); from stage import *; import produce as P, bpy
O='/home/claude/work/mk/food/'; r=rng(7)
def U(a,b): return float(r.uniform(a,b))
def col(p,c): q=P.flat(p,'white'); q.C[:]=np.array(c)/.9; return q
def xf(d,M=np.eye(3),t=(0,0,0),s=1): return {k:p.xf(M=M,t=t,s=(s,s,s)) for k,p in d.items()}
def torus(R,a,n=26,m=12,sg=0,amp=0): 
    th=np.linspace(0,2*np.pi,n+1); return tube(np.c_[R*np.cos(th),R*np.sin(th),0*th],a,m,caps=False)
def bowl(c=(.95,.94,.9),R=3.2): p=revolve(densify([(0,-2.0),(1.2,-2.0),(1.3,-1.8),(2.4,-1.2),(3.1,-.1),(3.2,.35),(3.05,.36),(2.9,0),(0,-.2)],.12),64).xf(s=(R/3.2,)*3); return [('F_paint',col(p,c))]
def heap(fn,n,R,h,sd=1):
    global r; r=rng(sd); o=[]; k=0
    for lay in range(3):
        for i in range(n):
            a=i*2.39996+lay; q=R*math.sqrt((i+.5)/n)*(1-.26*lay); o+=[(m,p.xf(M=euler(U(0,6.3),U(-.9,.9),U(-.9,.9)),t=(q*math.cos(a),q*math.sin(a),lay*h+(1-(q/R)**2)*h*1.6+U(-.1,.1)))) for m,p in fn(k)]; k+=1
    return o
def milk(z=.05,R=2.95): p=revolve([(0,z),(R*.7,z),(R,z)],40); return [('F_wax',col(p,(.97,.95,.9)))]
def flake(k): 
    def f(u,v): x=(u-.5)*2;y=(v-.5)*2; q=np.maximum(np.abs(x),np.abs(y))/np.maximum(np.hypot(x,y),1e-6)*.62*(1+.14*np.sin(np.arctan2(y,x)*5+k)); return np.stack([x*q,y*q,.16*np.sin(x*3+k)+.12*np.cos(y*4+k*2)],-1)
    return [('F_matte',col(sheet(f,9,9,double=True),np.array((.90,.56,.18))*U(.85,1.1)))]
def loop(cs): return lambda k:[('F_matte',col(torus(.36,.17),cs[k%len(cs)]))]
def puff(cs): 
    def f(k): p=revolve(np.c_[np.sin(np.linspace(0,np.pi,12)),-np.cos(np.linspace(0,np.pi,12))],16); p.V*=(.36*(1+.1*smooth_noise(p.V,k,2)))[:,None]; return [('F_matte',col(p,np.array(cs[k%len(cs)])*U(.92,1.06)))]
    return f
def cookie(k,chip=(.16,.08,.045),base=(.78,.50,.24)):
    n=48; p=revolve(densify([(0,-.2),(1.5,-.2),(1.72,-.08),(1.72,.1),(1.5,.24),(.8,.33),(0,.36)],.12),n); p.V[:,2]+=smooth_noise(p.V,k,1.4)*.05; p.V[:,:2]*=(1+.025*smooth_noise(p.V,k+3,1))[:,None]; o=[('F_matte',col(p,np.array(base)*U(.94,1.05)))]
    for i in range(13): a=i*2.4+k; q=1.45*math.sqrt((i+.5)/13); c=revolve([(0,-.1),(.2,-.08),(.2,.05),(.1,.16),(0,.18)],10).xf(s=(U(.8,1.3),U(.8,1.3),1),t=(q*math.cos(a),q*math.sin(a),.34-.10*q*q/2)); o.append(('F_wax2',col(c,chip)))
    return o
def cracker(k,c=(.86,.58,.26)):
    def f(u,v,s=1): x=(u-.5)*3;y=(v-.5)*3; sc=.05*np.abs(np.sin(u*np.pi*9))*(np.minimum(v,1-v)<.03)+.05*np.abs(np.sin(v*np.pi*9))*(np.minimum(u,1-u)<.03); return np.stack([x*(1+sc),y*(1+sc),s*(.13+.05*np.sin(u*9+k)*np.sin(v*8)*(1))*np.minimum(1,np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))*14+.25)],-1)
    a=sheet(f,37,37); b=sheet(lambda u,v:f(u,v,-1),37,37); b.F=b.F[:,::-1]; p=join([a,b]); g=p.V[:,:2]; h=np.minimum.reduce([np.hypot(g[:,0]-x,g[:,1]-y) for x in(-.85,0,.85) for y in(-.85,0,.85)]); q=col(p,c); q.C*=(1-.5*np.exp(-(h/.09)**2))[:,None]*(1-.18*np.clip(np.abs(g).max(1)/1.5-.8,0,1)*5)[:,None]; return [('F_matte',q)]
def stack(fn,n,h,sd=3):
    global r; r=rng(sd); o=[]
    for i in range(n): o+=[(m,p.xf(M=euler(U(0,6.3),U(-.05,.05),U(-.05,.05)),t=(U(-.15,.15),U(-.15,.15),i*h))) for m,p in fn(i)]
    return o
def pancake(k): p=revolve(densify([(0,-.2),(1.7,-.2),(1.95,-.08),(1.95,.08),(1.7,.2),(0,.22)],.15),44); q=col(p,(.90,.66,.34)); rr=np.hypot(p.V[:,0],p.V[:,1]); q.C[:]=lerp((.72,.40,.14),(.95,.76,.46),sstep(1.72,1.92,rr)); q.V[:,2]+=smooth_noise(q.V,k,1)*.04; return [('F_wax2',q)]
def waffle(k):
    N=61
    def f(u,v,s=1): x=(u-.5)*3.6;y=(v-.5)*3.6; g=np.maximum(np.abs(np.sin(u*np.pi*6))**.5<.62,np.abs(np.sin(v*np.pi*6))**.5<.62); e=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))<.02; return np.stack([x,y,s*np.where(e,.05,np.where(g,.30,.08))],-1)
    a=sheet(f,N,N); b=sheet(lambda u,v:f(u,v,-1),N,N); b.F=b.F[:,::-1]; q=col(join([a,b]),(.92,.62,.24)); q.C[:]=lerp((.66,.36,.11),(.95,.68,.30),sstep(.1,.28,np.abs(q.V[:,2]))); return [('F_wax2',q)]
def chip(k,c=(.96,.76,.26)):
    def f(u,v): a=u*2*np.pi; q=v; x=q*np.cos(a)*1.25;y=q*np.sin(a); return np.stack([x,y,.34*(x*x-y*y)*.8+.05*np.sin(x*9)],-1)
    p=sheet(f,28,8,double=True); q=col(p,np.array(c)*U(.92,1.05)); q.C*=(1-.28*sstep(.8,1,p.v))[:,None]; return [('F_wax2',q)]
def tortilla(k): return [('F_matte',col(sheet(lambda u,v:np.stack([(u-.5)*2.6*(1-v),v*2.3-.9,.22*np.sin(u*3+k)*(1-v)+.2*np.sin(v*3+k)],-1),12,12,double=True),np.array((.93,.70,.28))*U(.9,1.05)))]
def pop(k):
    o=[]
    for i in range(6): p=revolve(np.c_[np.sin(np.linspace(0,np.pi,10)),-np.cos(np.linspace(0,np.pi,10))],14); d=np.array([U(-1,1),U(-1,1),U(-1,1)]); d/=np.linalg.norm(d); p.V=p.V*(.27*(1+.22*smooth_noise(p.V,k*9+i,2.2)))[:,None]+d*.27; o.append(p)
    q=col(join(o),(.98,.93,.76)); q.C[:]=lerp((.95,.74,.30),(1,.96,.84),sstep(.05,.4,np.linalg.norm(q.V,axis=1))); return [('F_matte',q)]
def pretzel(k):
    t=np.linspace(0,1,70); a=-math.pi/2+.35+t*(2*math.pi-.7)*1; 
    pts=[]; 
    for s in np.linspace(-1,1,90): 
        th=s*math.pi*1.18; x=1.5*math.sin(th)*(1-.0*abs(s)); y=1.15*math.cos(th); 
        if abs(s)>.72: e=(abs(s)-.72)/.28; x=x*(1-e)+math.copysign(-.95,s)*e*1; y=y*(1-e)+1.0*(e-.5)*1.4*e
        pts.append([x,y,.16*math.sin(s*14)*(abs(s)>.55)])
    p=tube(pts,.27,14); q=col(p,(.52,.25,.09)); o=[('F_wax',q)]
    N=normals(p); idx=np.where(N[:,2]>.55)[0]; R=rng(k); 
    for i in R.choice(idx,70): b=box(.045,.045,.04).xf(M=euler(U(0,3),U(-.5,.5),0),t=p.V[i]+N[i]*.03); o.append(('F_matte',col(b,(1,1,.97))))
    return o
def bean(c): return lambda k:[('F_wax',col(tube([[-.42,0,0],[-.22,.10,0],[0,.14,0],[.22,.10,0],[.42,0,0]],[.10,.25,.28,.25,.10],14),np.array(c)*U(.85,1.1)))]
def pea(k): return [('F_wax',col(puff([(1,1,1)])(k)[0][1],np.array((.42,.66,.16))*U(.85,1.1)))]
def corn(k): return [('F_wax',col(P.body(k,1,[(0,-.4),(.16,-.36),(.26,0),(.32,.3),(.2,.42),(0,.44)],'lemon',.06),np.array((.99,.80,.16))*U(.92,1.05)))]
def noodle(sd=5):
    R=rng(sd); o=[]
    for i in range(70):
        a=R.uniform(0,6.28); q=R.uniform(.6,2.5); t=np.linspace(0,R.uniform(1.2,3.4),20); z0=R.uniform(0,.9)*(1-(q/2.8)**2)+.05; o.append(tube(np.c_[q*np.cos(a+t)*(1+.1*np.sin(t*5)),q*np.sin(a+t)*(1+.1*np.cos(t*4)),z0+.12*np.sin(t*6+i)],.10,7))
    return [('F_wax2',col(join(o),(.97,.82,.46)))]
def bow(k): return [('F_matte',col(sheet(lambda u,v:np.stack([(u-.5)*1.9,(v-.5)*1.1*(.30+.70*np.abs(u-.5)*2),.22*np.cos((v-.5)*12)*np.exp(-((u-.5)/.12)**2)+.10*np.sin(u*9)],-1),22,14,double=True),np.array((.95,.76,.36))*U(.95,1.05)))]
def bear(c):
    def f(k):
        o=[]
        for (x,y,z,s) in ((0,0,0,.5),(0,.62,.05,.36),(-.27,.92,.05,.14),(.27,.92,.05,.14),(-.42,.18,.22,.17),(.42,.18,.22,.17),(-.27,-.46,.2,.22),(.27,-.46,.2,.22),(0,.52,.36,.13)):
            p=revolve(np.c_[np.sin(np.linspace(0,np.pi,12)),-np.cos(np.linspace(0,np.pi,12))],16); p.V=p.V*s+[x,y,z]; o.append(p)
        return [('F_wax',col(join(o),c[k%len(c)]))]
    return f
def multi(l): return [(m,p) for d,M,t,s in l for m,p in xf(d,M,t,s).items()]
I=np.eye(3); CR=[(.90,.20,.18),(.98,.66,.12),(.36,.68,.26),(.30,.52,.88),(.68,.34,.74),(.97,.86,.30)]
def tilt(o,a): return [(m,p.xf(M=rot_x(a))) for m,p in o]
SC=dict(
 flakes=bowl()+milk()+heap(flake,34,2.3,.35),loops=bowl((.2,.36,.7))+milk()+heap(loop(CR),40,2.45,.32),puffs=bowl()+milk()+heap(puff([(.96,.80,.42)]),42,2.4,.32),choco=bowl()+milk()+heap(puff([(.30,.15,.07),(.38,.20,.10)]),42,2.4,.32),
 cookies=stack(cookie,4,.52)+[(m,p.xf(M=rot_x(1.15)@rot_z(.4),t=(1.5,-1.75,.75))) for m,p in cookie(9)],crackers=stack(cracker,5,.32)+[(m,p.xf(M=rot_x(1.2)@rot_z(.2),t=(-.9,-1.75,1.0))) for m,p in cracker(8)],graham=stack(lambda k:cracker(k,(.66,.38,.15)),5,.32)+[(m,p.xf(M=rot_x(1.2)@rot_z(-.2),t=(.9,-1.75,1.0))) for m,p in cracker(8,(.66,.38,.15))],
 pancakes=stack(pancake,5,.42)+[('F_wax',col(box(.42,.42,.2,.05).xf(t=(0,0,2.1)),(.99,.86,.40)))]+[('F_wax',col(revolve([(0,1.93),(1.0,1.92),(1.35,1.86)],30,lambda th,t,R,z:1+.2*np.cos(th*3+1)+.12*np.cos(th*5)),(.48,.20,.04)))],waffles=stack(waffle,3,.55)+multi([(P.lump(3,1,[(0,-1),(.5,-.8),(.8,-.1),(.7,.4),(.3,.6),(0,.6)],None,'red','F_wax'),I,(.3,.1,2.0),.55)]),
 chips=heap(chip,16,2.3,.45),tortillas=heap(tortilla,14,2.2,.5),popcorn=heap(pop,30,2.5,.6),pretzels=tilt(pretzel(1),.9)+[(m,p.xf(M=rot_z(.5)@rot_x(.35),t=(.9,1.5,-1.3))) for m,p in pretzel(2)]+[(m,p.xf(M=rot_z(-.6)@rot_x(.3),t=(-1.2,1.6,-1.3))) for m,p in pretzel(3)],
 beans=bowl((.80,.24,.14))+heap(bean((.46,.14,.07)),44,2.5,.3),peas=heap(pea,50,2.4,.45),corn=heap(corn,60,2.3,.4),chili=bowl((.16,.16,.18))+[('F_wax',col(revolve([(0,.12),(2.9,.05)],30),(.55,.10,.03)))]+heap(bean((.60,.16,.07)),22,2.3,.16),noodles=bowl((.14,.32,.52))+[('F_wax',col(revolve([(0,.0),(2.9,.0)],30),(.80,.50,.14)))]+noodle(),pasta=heap(bow,26,2.4,.5),
 mac=bowl((.95,.72,.16))+heap(lambda k:[('F_wax2',col(tube([[.4*math.cos(t),.4*math.sin(t),0] for t in np.linspace(0,2.6,9)],.17,10),(.98,.68,.12)))],36,2.4,.32),gummy=heap(bear(CR),16,2.1,.6),rice=bowl((.55,.12,.10))+heap(lambda k:[('F_wax2',col(tube([[-.2,0,0],[0,0,0],[.2,0,0]],[.03,.075,.03],7),(.97,.95,.88)))],260,2.6,.5),
 tea=[('F_paint',col(revolve(densify([(0,-1.5),(1.1,-1.5),(1.2,-1.3),(1.7,-.2),(1.85,.7),(1.75,.72),(1.6,-.1),(0,-.1)],.1),44),(.93,.92,.88)))]+[('F_wax',col(revolve([(0,.42),(1.72,.42)],30),(.60,.24,.05)))]+[('F_paint',col(tube([[1.7,0,.3],[2.4,0,.35],[2.6,0,-.3],[2.2,0,-.9],[1.5,0,-.9]],.16,10),(.93,.92,.88)))],
 apple=multi([(P.apple(1,2),I,(0,0,0),1.5),(P.apple(5,2,'green'),I,(1.6,1.6,-.1),1.4)]),orange=multi([(P.orange(1,2),I,(-.9,.6,0),1.5),(P.halfcut('orange'),rot_x(1.25),(1.0,-.9,-.2),1.5)]),lemon=multi([(P.orange(1,2,'lemon'),rot_y(1.2),(-.7,.7,0),1.5),(P.halfcut('lemon'),rot_x(1.25),(1.1,-.9,-.2),1.4)]),lime=multi([(P.orange(1,2,'lime'),I,(-.8,.6,0),1.8),(P.halfcut('lime'),rot_x(1.25),(1.0,-.9,-.2),1.5)]),
 melon=multi([(P.watermelon(1,2,2.6,2.0),I,(0,1.2,-2),1),(P.halfcut('melon',1,1.6),rot_x(1.2),(.6,-1.6,-.5),1)]),tomato=multi([(P.tomato(1,2),I,(-1,0,0),1.4),(P.tomato(2,2),I,(1.2,.8,0),1.4),(P.tomato(3,2),rot_x(.5),(.5,-1.6,-.4),1.1)]),peach=multi([(P.apple(4,2,'pink'),I,(0,0,0),1.7)]),pineapple=multi([(P.pineapple(1,2),I,(0,0,-2.6),1)]),
 grapes=[(m,p.xf(t=(U(-.12,.12)+q*math.cos(a),q*math.sin(a),z),s=(1.45,)*3)) for i in range(60) for (z,a) in [(1.6-i*.058,i*2.4)] for q in [1.5*(1-i/62)**.7] for m,p in [('F_wax',col(puff([(1,1,1)])(i)[0][1],np.array((.30,.07,.30))*U(.8,1.2)))]],
 berries=multi([(P.lump(i,2,[(0,-1),(.5,-.8),(.85,-.1),(.75,.4),(.3,.62),(0,.6)],None,'red','F_wax'),euler(i,.5*i,.3),((i-1)*1.7,(i%2)*.9,0),1.15) for i in range(3)]),carrots=multi([(P.carrot(i,2),rot_y(.25*(i-1))@rot_z(i),((i-1)*1.0,.3*i,0),.8) for i in range(3)]),
 pepper=multi([(P.pepper(1,2,'pepr'),I,(-1.2,.3,0),1.5),(P.pepper(2,2,'pepy'),I,(1.3,.6,0),1.4),(P.pepper(3,2,'pepg'),rot_x(.4),(.2,-1.4,-.6),1.2)]),cabbage=multi([(P.lettuceish(1,2),I,(0,0,0),1.2)]),potato=multi([(P.potato(i,2),euler(i,.2,0),((i-1)*1.6,(i%2)*1.2,(i%2)*.7),1) for i in range(3)]),banana=multi([(P.bunch(1,(5,3),lod=2),rot_z(0),(0,0,2.4),1.1)]))
if __name__=='__main__':
    want=sys.argv[1:] or list(SC)
    for n in want:
        fresh(); G={}
        for m,p in SC[n]: G.setdefault(m,[]).append(p)
        for m,l in G.items(): ob(m,join(l),m)
        world((.8,.85,.95),.55); area(-5,-7,9,6,4,1100,(1,.95,.86),(.8,0,-.6)); area(7,-3,5,3,6,420,(.8,.9,1),(1.0,0,1.1)); area(0,6,5,8,3,700,(1,1,1),(-1.1,0,0)); bpy.context.scene.render.film_transparent=True
        V=np.vstack([p.V for m,p in SC[n]]); c=(V.max(0)+V.min(0))/2; d=np.array([0,-1,.62 if n not in('pineapple','banana','grapes','carrots') else .22]); d/=np.linalg.norm(d); R=np.linalg.norm(V-c,axis=1).max(); render(O+n+'.png',tuple(c+d*R*4.4),tuple(c),640,640,26,40,'Standard')
