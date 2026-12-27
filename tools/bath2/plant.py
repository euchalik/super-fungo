# THE RUBBER PLANT (Ficus elastica). Every leaf hangs on one unbroken line: collar on the stem -> stalk -> midrib -> tip.
exec(open('/home/claude/super-fungo/tools/bath2/lib.py').read()) if 'fresh' not in globals() else None
def leaf(pre,base,node,dirv,L,Wd,seed,flat=False,droop=.18,roll=0.,front=.55):
    """base: where the blade starts; node: the point on the stem. dirv: the way it grows."""
    r=random.Random(seed); d=V(dirv).normalized(); NU,NK=22,9; base=V(base); side=d.cross(V((0,0,1))).normalized(); up=side.cross(d).normalized(); 
    if roll: R=Matrix.Rotation(roll,3,d); side=R@side; up=R@up
    cen=[];
    for i in range(NU+1):
        t=i/NU; p=base+d*L*t
        if flat: p.z=base.z-.05*max(0,(t-.86)/.14)**2*L*.3
        else: p+=V((0,0,-droop*L*t*t))+side*(.05*L*math.sin(t*2.6+seed))*.5
        cen.append(p)
    wv=r.uniform(0,6); top=[];
    for i,p in enumerate(cen):
        t=i/NU; w=Wd*(math.sin(math.pi*min(1,(t*.965+.02))**.82))**.72*(1-.10*t) if t<.93 else Wd*.40*(1-(t-.93)/.07)**1.3*(1-.10*t)*1.0
        T=(cen[min(NU,i+1)]-cen[max(0,i-1)]).normalized(); s=(side-T*side.dot(T)).normalized(); n=s.cross(T).normalized(); n=n if n.dot(up)>0 else -n; row=[]
        for k in range(NK):
            q=-1+2*k/(NK-1); a=abs(q); 
            if flat:   # he walks along the midrib: level there, the near half bends down to show its face
                nearer = (s*q).y<0; b=front if nearer else -.10; off=s*q*w*(1-.18*a*a*(1 if nearer else 0))+V((0,0,-b*w*a**1.7))
            else: off=s*q*w*(1-.10*a*a)+n*(.20*w*a**1.6*(1 if (seed%5) else -.35))
            off+=n*(.035*w*a*math.sin(t*15+wv+(2 if q>0 else 0)))
            row.append(p+off)
        top.append(row)
    uv=[(i/NU,k/(NK-1)) for i in range(NU+1) for k in range(NK)]
    bl=grid(pre+'_t',top,False,uv); mod(bl,'SUBSURF',levels=1); bm=bmesh.new(); bm.from_mesh(bl.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); ok=sum((f.normal.dot(up)*f.calc_area() for f in bm.faces)); 
    if ok<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(bl.data); bm.free(); un=bl.copy(); un.data=bl.data.copy(); bpy.context.scene.collection.objects.link(un); un.name=pre+'_u'
    act(bl); N=[v.normal.copy() for v in bl.data.vertices]
    q=np.zeros(len(bl.data.vertices)); li=np.zeros(len(bl.data.loops),int); bl.data.loops.foreach_get('vertex_index',li); u_=np.zeros(len(li)*2); bl.data.uv_layers[0].data.foreach_get('uv',u_); q[li]=u_[1::2]*2-1; e=np.zeros(len(q)); e[li]=u_[0::2]
    for v,nn,a,t in zip(un.data.vertices,N,q,e): v.co-=nn*(.012+.045*max(0,1-abs(a)**5)*max(0,1-t**12))
    un.data.flip_normals()
    # stalk and midrib: one tube
    node=V(node); out=V((d.x,d.y,0)).normalized(); P=spline([node,node+out*.30+V((0,0,.05)),node.lerp(base,.62)+V((0,0,-.10)),base+d*.02-up*.055],14)+[c-up*.045 for c in cen[1:-1]]
    n0=15/len(P); rib=tube(pre+'_r',P,lambda t:(.118-.040*min(1,t/n0*1.0)+.045*math.exp(-(t/.03)**2)) if t<n0 else .078*(1-(t-n0)/(1-n0))**.8+.014,10)
    ridge=tube(pre+'_m',[c+up*.012 for c in cen[:-1]],lambda t:.034*(1-t)**.7+.008,8)
    return dict(t=[bl],u=[un],r=[rib,ridge])
def build(ox=0,oy=0,main=True,seed=1):
    r=random.Random(seed); T=[];U=[];Rb=[];St=[];Sh=[]
    def stem(P,r0,r1,nm):
        C=spline(P,90); H=[0]
        for a,b in zip(C,C[1:]): H.append(H[-1]+(b-a).length)
        o=tube(nm,C,lambda t:(r0+(r1-r0)*t)*(1+.05*fb((t*30,seed,0)))*(1+.10*sum(math.exp(-((t*H[-1]-q)/.07)**2) for q in np.arange(1.2,H[-1]-.4,1.55))),18); St.append(o); return C
    def tipbud(C,l,rad):   # the new leaf, still rolled in its red sheath, growing straight out of the stem's end
        d=(C[-1]-C[-4]).normalized(); P=spline([C[-7],C[-1],C[-1]+d*l*.35+V((.05,-.03,0)),C[-1]+d*l*.75+V((.16,-.05,0)),C[-1]+d*l+V((.30,-.05,-.02))],26); Sh.append(tube('bud',P,lambda t:rad*(1.13+.10*math.sin(min(1,t/.45)*math.pi) if t<.30 else 1.20*(1-((t-.30)/.70)**1.5)+.012),14))
    def add(L): T.extend(L['t']); U.extend(L['u']); Rb.extend(L['r'])
    from scipy.spatial import cKDTree
    if main:   # two brown canes out of the soil, as his grows; the front one is the climb
        C=stem([(6.42,.62,-29.4),(6.56,.60,-24),(6.44,.60,-19.5),(6.56,.60,-14),(6.46,.60,-9.5),(6.54,.60,-6.6),(6.50,.62,-4.9)],.27,.15,'s0'); at=lambda z:min(C,key=lambda p:abs(p.z-z)); tipbud(C,2.0,.135)
        for i,(row,x0,x1,s) in enumerate([(9,5.75,.35,-1),(6,7.05,12.0,1),(12,7.05,12.0,1)]): z=-row-.03; n=at(z-.95); add(leaf(f'w{i}',(x0,0,z),n,(s,0,0),abs(x1-x0),1.95,11+i,flat=True))
        C2=stem([(5.35,1.75,-29.4),(4.9,2.3,-24.5),(4.0,2.9,-20),(3.5,3.2,-15.5),(2.8,3.4,-12.2)],.23,.13,'s1'); tipbud(C2,1.5,.115)
        sets=[(C,-23.6,-7.6,15,3.3),(C2,-24.2,-12.8,13,3.2)]; CS=[C,C2]
    else:
        C=stem([(ox,oy,-29.0),(ox+.4,oy,-20),(ox-.2,oy,-13),(ox+.5,oy,-6),(ox+.3,oy,-2)],.27,.15,'s0'); tipbud(C,1.8,.135); C2=stem([(ox-.6,oy-.4,-29.0),(ox-2.0,oy-.8,-19),(ox-2.7,oy-1,-12.5)],.22,.13,'s1'); tipbud(C2,1.5,.115); sets=[(C,-22,-3.4,15,4.0),(C2,-21,-13.5,9,3.7)]; CS=[C,C2]
    k=0; TR=[cKDTree(np.array([p[:] for p in c])) for c in CS]; done=[np.array([v.co[:] for v in o.data.vertices]) for o in T]
    for si,(Cx,z0,z1,n,L0) in enumerate(sets):
        for i in range(n):
            z=z0+(z1-z0)*i/(n-1); p=min(Cx,key=lambda q:abs(q.z-z)); best=None
            for tr in range(60):
                a=k*2.4+si*1.1+(0 if tr==0 else r.uniform(-1.9,1.9)); dv=V((math.cos(a),math.sin(a)*.75,0))
                if main and dv.y<-.10: dv.y=abs(dv.y)*.5
                dv.normalize(); dv.z=r.uniform(-.75,.30); L=L0*r.uniform(.85,1.12)*(1-.12*i/n); b=p+V((dv.x,dv.y,0)).normalized()*r.uniform(.45,.75)+V((0,0,r.uniform(.25,.50)))
                if main: b.y=max(b.y,1.05)
                Lf=leaf('t',b,p,dv,L,L*r.uniform(.25,.285),100*si+i+seed*7+tr*13,droop=r.uniform(.25,.60),roll=r.uniform(.50,1.20)*(1 if dv.x>0 else -1)); Q=np.array([v.co[:] for v in Lf['t'][0].data.vertices]); bad=0
                for ci,t_ in enumerate(TR): dd=t_.query(Q)[0]; bad+=max(0,.34-dd.min())*8     # no cane through a leaf
                for q_ in done: bad+=max(0,.22-cKDTree(q_).query(Q[::3])[0].min())*2         # nor leaf through leaf
                if main: xe=np.array([11.75+4.7*(.55*max(0,(-15.45-zz)/16.55)+.45*max(0,(-15.45-zz)/16.55)**1.8) if zz<-14.8 else 99 for zz in Q[:,2]]); bad+=max(0,(Q[:,0]-xe+.25).max())*3; bad+=max(0,(-27.0-Q[:,2]).max())*3; bad+=max(0,(.42-Q[:,1]).max())*2
                if best is None or bad<best[0]:
                    if best: [bpy.data.objects.remove(o) for g in best[1].values() for o in g]
                    best=(bad,Lf,Q)
                else: [bpy.data.objects.remove(o) for g in Lf.values() for o in g]
                if best[0]<=0: break
            if best[0]<1.2: add(best[1]); done.append(best[2])
            else: [bpy.data.objects.remove(o) for g in best[1].values() for o in g]
            k+=1
    print('leaves',len(T),flush=True)
    return dict(leafT=join(T,'leafT'),leafU=join(U,'leafU'),rib=join(Rb,'rib'),stem=join(St,'stem'),sheath=join(Sh,'sheath'))
def colors(G):
    setm(G['leafT'],'b2_leaf',rough=.25); uv=np.zeros(len(G['leafT'].data.loops)*2); G['leafT'].data.uv_layers[0].data.foreach_get('uv',uv)
    paint(G['leafT'],lambda c,n:tuple(np.array((.040,.066,.026))*(1+.45*fb(c,2,.35))+np.array((.05,.004,.004))*max(0,fb(c,2,.2))))
    setm(G['leafU'],'b2_leafu',rough=.5); paint(G['leafU'],lambda c,n:tuple(np.array((.070,.048,.020))*(1+.35*fb(c,2,.4))))
    setm(G['rib'],'b2_rib',rough=.4); paint(G['rib'],lambda c,n:tuple(np.array((.20,.17,.06))*(1+.3*fb(c,2,1))+np.array((.10,-.03,.0))*max(0,fb(c,2,.5))))
    setm(G['stem'],'b2_bark',rough=.8)
    def bark(c,n): t=min(1,max(0,(c.z+15)/8)); g=1+.55*fb((c.x*6,c.y*6,c.z*1.6),4); return tuple((np.array((.105,.062,.038))*(1-t)+np.array((.125,.105,.045))*t)*max(.35,g))
    paint(G['stem'],bark); setm(G['sheath'],'b2_sheath',rough=.35); paint(G['sheath'],lambda c,n:tuple(np.array((.50,.085,.075))*(1+.25*fb(c,2,1.4))+np.array((.05,.10,.02))*max(0,-fb(c,2,.8)))); return G
