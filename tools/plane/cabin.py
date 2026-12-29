# the cabin seen along its length: the row of seats faces us, side by side with their dividers, from the left wall to the right one with its window;
# more rows behind, bins overhead, the galley far back
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read()); exec(open('/home/claude/super-fungo/tools/plane/seat.py').read()); exec(open('/home/claude/super-fungo/tools/plane/seat2.py').read())
sc=fresh(); WHITE=(236,237,240); Y0,Y1=-42,86; ROWS=[0,21,42,63]; GOFF={}; PLACE={}
def flat(o,up=(0,0,1)):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if sum((f.normal.dot(V(up)))*f.area for f in o.data.polygons)<0: o.data.flip_normals()
    return o
def yw(z): return .8*math.sin(math.pi*min(z,38)/38)-(.3*(z-38) if z>38 else 0)
# ---------- carpet
xs=np.arange(-2,176,.75); ys=np.concatenate([np.arange(Y0,-10,2.),np.arange(-10,30,.75),np.arange(30,Y1+.1,2.)])
o=flat(grid('carpet',[[V((x,y,0)) for y in ys] for x in xs])); sm(o,'cab_k',(38,48,104),.95)
for b in S.B:
    for x in [b+S.P*k+1.0 for k in range(4)]: o=box('track',(x,20,.06),(.3,60,.08),.04,1); sm(o,'cab_p',(150,156,170),.35); dice(o,2,'y')
# ---------- the two walls with their windows
WY=[S.WINY+S.WINP*k for k in range(-3,7)]; WZC=sum(S.WINZ)/2
def inwin(y,z):
    for c in WY:
        dx=abs(y-c)-(4.0-2.5); dz=abs(z-WZC)-(5.5-2.5)
        if math.hypot(max(dx,0),max(dz,0))+min(max(dx,dz),0)<2.5: return True
    return False
NEWW=lambda sg,y: sg>0 and -15.01<=y<=24.01        # the wall at the end is made anew, finer, in end.py
def wall(x0,sg):
    ya=np.arange(Y0,Y1+.1,.5); za=np.arange(0,62.01,.5); K=len(za); vs=[(x0+sg*yw(z),y,z) for y in ya for z in za]; fs=[]
    for i in range(len(ya)-1):
        for k in range(K-1):
            if not inwin(ya[i]+.25,za[k]+.25) and not (NEWW(sg,ya[i]+.25) and za[k]<41.4): fs.append((i*K+k,(i+1)*K+k,(i+1)*K+k+1,i*K+k+1))
    o=flat(mesh('wall',vs,fs),(-sg,0,0)); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free(); sm(o,'cab_p',WHITE,.5)
    for c in WY:
        if NEWW(sg,c): continue
        L=[]
        for (h,v,r,d) in ((4.6,6.1,2.7,-.02),(4.3,5.8,2.6,-.22),(3.8,5.3,2.5,-.28),(3.45,4.95,2.4,.05),(3.05,4.55,2.2,1.1),(2.95,4.45,2.15,1.25)): L.append([V((x0+sg*(yw(z)+d),c+a,z)) for (a,z) in rrect(0,WZC,h,v,r,10)])
        o=flat(loft('rev',L,False),(-sg,0,0)); sm(o,'cab_p',(242,243,245),.4)
        o=prism('pull',[(c-1.1,WZC+3.6),(c+1.1,WZC+3.6),(c+1.1,WZC+4.0),(c-1.1,WZC+4.0)],0,.25,.08,2); o.data.transform(Matrix(((0,sg,0,x0+sg*(yw(WZC)+.75)),(1,0,0,0),(0,0,1,0),(0,0,0,1)))); o.data.update(); flat(o,(-sg,0,0)); sm(o,'cab_p',(206,208,213),.5)
        s_=prism('shade',[(c-3.1,WZC+3.9),(c+3.1,WZC+3.9),(c+3.1,WZC+4.9),(c-3.1,WZC+4.9)],0,.12,0); s_.data.transform(Matrix(((0,sg,0,x0+sg*(yw(WZC)+.95)),(1,0,0,0),(0,0,1,0),(0,0,0,1)))); s_.data.update(); sm(s_,'cab_p',(228,230,234),.5)
    for c in WY:
      if not NEWW(sg,c): o=tube('seam',[V((x0+sg*(yw(z)+.02),c+6.5,z)) for z in np.linspace(1,40,24)],lambda t:.09,6); sm(o,'cab_p',(178,181,189),.5)
    o=box('kick',(x0-sg*.05,20,3.4),(.22,62,3.3),.08,2); sm(o,'cab_p',(118,124,138),.5); dice(o,2,'y')
    for c in WY:
        if NEWW(sg,c): continue
        for k in range(5): o=box('slat',(x0-sg*.36,c,1.6+.85*k),(.12,3.0,.2),.05,1); sm(o,'cab_p',(168,173,184),.5)
wall(S.WR+.2,1); wall(S.WL-.2,-1)
# ---------- (v1251) the roof: over the front row the bins are roof.py's; from there back they are shut, over each side block and a double one over the middle
def ext(n,prof,step=1.75,y0=13.4):
    P_=[tuple(q) for q in spline([(a,0,b) for a,b in prof],44)]; ya=np.arange(y0,Y1+.1,step); return grid(n,[[V((p[0],y,p[2])) for p in P_] for y in ya]),P_
sb=[(-1.7,38.3),(4,38.08),(26,37.95),(31.5,38.10),(33.8,38.7),(34.9,40.2),(35.3,42.6),(35.2,44.8),(34.4,46.9),(33.2,48.6)]
mx=(S.B[1]+S.BW/2); sd=[(mx-25+10-10+0*a,b) for a,b in ()]; rr=[(a-10.0,b) for a,b in sb[2:]]; mb=[(mx-a,b) for a,b in rr][::-1]+[(mx,37.92)]+[(mx+a,b) for a,b in rr]
for nm,pf in (('bin',sb and [(S.WL+a-.0,b) for a,b in [(q[0]-2+2,q[1]) for q in sb]]),('binm',mb),('binr',[(S.WR+2-a,b) for a,b in sb])):
    o,P_=ext(nm,pf); flat(o,(0,0,-1)); sm(o,'cab_p',(238,240,243),.4)
    q_=[(p[0],p[2]) for p in P_]; q_=q_+([] if nm=='binm' else [(q_[0][0],48.6)]); o=prism('bcap',q_,13.50,13.75,0); sm(o,'cab_p',(226,229,236),.45)
    for y in np.arange(23.9,Y1,10.5):      # the gaps between the lids, their latches
        o=tube('lid',[V((p[0],y,p[2]-.02)) for p in P_ if p[2]>38.4],lambda t:.10,6) if nm!='binm' else None
        if o: sm(o,'cab_p',(150,156,170),.5)
        else:
            for sg in (-1,1): o=tube('lid',[V((p[0],y,p[2]-.02)) for p in P_ if p[2]>38.4 and (p[0]-mx)*sg>0],lambda t:.10,6); sm(o,'cab_p',(150,156,170),.5)
for y in np.arange(18.6,Y1,10.5):
    for x in (S.WL+34.9,mx-25+.1-.1,mx+25,S.WR+2-34.9): o=box('ltch',(x,y,40.3),(.22,1.1,.34),.08,2); sm(o,'cab_p',(70,76,92),.4)
o=grid('ceil',[[V((x,y,48.45+.55*math.sin(math.pi*min(1,max(0,(x-2)/160))))) for y in np.arange(1.2,Y1+.1,3.)] for x in np.arange(-8,176,2.)]); flat(o,(0,0,-1)); sm(o,'cab_p',(226,232,246),.6)
o=box('crown',(82,1.6,56),(96,.35,7.35),.12,2); sm(o,'cab_p',(40,52,96),.8); dice(o,3,'xz'); o=box('crownt',(82,1.15,48.85),(96,.16,.22),.08,2); sm(o,'cab_p',(196,200,210),.35); dice(o,3,'x')
for k in range(1,4):
    y=8.6+21*k
    for x in S.PX:
        o=box('psu',(x,y,37.9),(4.6,1.9,.09),.05,1); sm(o,'cab_p',(172,178,192),.4)
        for dx in (-2.6,-.9,.9,2.6): o=lathe('noz',(x+dx,y,37.8),[(0,-.25),(.5,-.25),(.7,0),(0,0)],12); sm(o,'cab_p',(250,240,214) if abs(dx)<1 else (70,74,88),.4)
    if k<3:
        for q in (1,4,7): x=S.PX[q]; o=box('sign',(x,y+4,36.85),(3.95,.36,1.12),.12,2); sm(o,'cab_p',(48,52,64),.5)
exec(open('/home/claude/super-fungo/tools/plane/roof.py').read(),dict(globals(),lp=lambda P,n: spline([tuple(p) for p in P],n)))
# ---------- far end: a blue divider with a silver frame over each block, galley lockers in the middle, soft curtains in the aisles
for i,b in enumerate(S.B):
    o=box('fdiv',(b+22,80,24),(22,.8,24),.3,3); sm(o,'cab_p',(56,82,158),.5); dice(o,3)
    o=box('ftrim',(b+22,79.1,47.6),(22.2,.2,.6),.1,2); sm(o,'cab_p',(200,204,212),.3)
    for q in range(3): o=box('fscr',(b+8+14*q,79.0,33),(4.6,.2,3.1),.12,2); sm(o,'cab_p',(30,34,48),.2)
for x in (53,111):
    for k in range(9): o=cyl('curt',(x-6+1.5*k,82,0),(x-6+1.5*k,82,50),1.0,10); sm(o,'cab_p',(96,124,190),.9); dice(o,3,'z')
# ---------- the seats
o=tocab(seat(),0); tag(o,'seat'); SEAT=o
for q in o: q['hi']='seat'
for k,o in enumerate(o): o.location=(S.sc(4),0,0)
GOFF['seat']=[S.sc(4),0,0]; PLACE['seat']=[[S.sc(i),d,0] for d in ROWS for i in range(9)]
for (x,d,_) in PLACE['seat']:
    if (x,d)!=(S.sc(4),0):
        for q in SEAT: c=q.copy(); sc.collection.objects.link(c); c.location=(x,d,0); c['grp']='x'; c['ref']=0
AR=tag(arm(0),'arm'); PLACE['arm']=[[b+14*k+1.0,d,0] for d in ROWS for b in S.B for k in range(4)]; a0=[S.B[1]+15.0,0,0]; GOFF['arm']=a0
for q in AR: q.location=a0; q['hi']='seat'
for p in PLACE['arm']:
    if p!=a0:
        if p==[161.0,0,0]: continue      # the last one: end.py
        for q in AR: c=q.copy(); sc.collection.objects.link(c); c.location=p; c['grp']='x'; c['ref']=0
exec(open('/home/claude/super-fungo/tools/plane/stuff.py').read())
exec(open('/home/claude/super-fungo/tools/plane/end.py').read())
bpy.context.view_layer.update()      # (v1245, Eric: "no abnormal space between chair and armrest") every armrest stands tight against its seat, or this stops
for p in PLACE['arm']:
    q=[(o.matrix_world@V(c)).x for o in sc.objects if o.type=='MESH' and o.name.startswith('arm') and abs(o.matrix_world.translation.y-p[1])<.1 for c in o.bound_box if abs((o.matrix_world@V(o.bound_box[0])).x-p[0])<1.6]
    assert q and abs((min(q)+max(q))/2-p[0])<.25,('armrest off its place',p,q[:2])
json.dump(dict(goff=GOFF,place=PLACE),open(W+'goff.json','w'))
# ---------- light: sun low through the right-hand windows, sky from both sides, soft light overhead
l=bpy.data.lights.new('sun','SUN'); l.energy=8; l.angle=.03; l.color=(1,.94,.84); lo=bpy.data.objects.new('sun',l); sc.collection.objects.link(lo); lo.rotation_euler=V((-.78,.22,-.52)).to_track_quat('-Z','Y').to_euler()
sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.60,.77,1,1); bg.inputs[1].default_value=4.2
for (n,c,h) in (('top',(86,22,60),(96,66,.3)),('front',(86,Y0-.5,28),(96,.3,34)),('rear',(86,Y1+.5,28),(96,.3,34)),('under',(86,22,-.6),(96,66,.3))): o=box(n,c,h,0); sm(o,'x_blk',(214,214,212),.8)
for (n,loc,sx,sy,e,rot,col) in (('aisle',(86,-22,54),170,30,95000,(math.radians(18),0,0),(1,.97,.93)),('washL',(46,34,47.6),8,60,15000,(0,0,0),(.84,.91,1)),('washR',(118,34,47.6),8,60,15000,(0,0,0),(.84,.91,1))):
    a=bpy.data.lights.new(n,'AREA'); a.shape='RECTANGLE'; a.size=sx; a.size_y=sy; a.energy=e; a.color=col; ao=bpy.data.objects.new(n,a); sc.collection.objects.link(ao); ao.location=loc; ao.rotation_euler=rot
bpy.ops.wm.save_as_mainfile(filepath=W+'cabin.blend'); print('objects',len(sc.objects),'verts',sum(len(o.data.vertices) for o in sc.objects if o.type=='MESH' and o.get('ref',1)))
