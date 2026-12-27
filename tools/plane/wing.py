# the wing seen from beside its root, looking out along it to the winglet: he walks its top from the trailing edge (left) to the leading edge,
# then the pylon and the engine. From Eric's two wing photos: pale grey panels with dark gaps, flap fairings, raised spoilers, a blue winglet
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read())
sc=fresh(); WG=(196,201,208); DK=(58,62,70); BLUE=(34,66,160); X0=S.WTE; C=S.WCH; SPAN=330
def dih(y): t=max(0,y)/SPAN; return 26*t+20*t*t          # the wing climbs toward its tip
def chord(y): t=max(0,y)/SPAN; return C*(1-.74*t)
def te(y): t=max(0,y)/SPAN; return X0-62*t                # swept back: the far end trails to the left
def top(u,y): c=chord(y)/C; return dih(y)+S.WZ+(S.wing_top(X0+u*C)-S.WZ)*c
def bot(u,y): c=chord(y)/C; return dih(y)+S.WZ+(S.wing_bot(X0+u*C)-S.WZ)*c
def pt(u,y,up=True): return V((te(y)+u*chord(y),y,(top if up else bot)(u,y)))
us=[.5-.5*math.cos(math.pi*k/110) for k in range(111)]
ys=list(np.arange(-4,8,1.0))+list(np.arange(8,40,2.0))+list(np.arange(40,SPAN+1,6.0))
# ---------- the skin; panel gaps and rivets are drawn into its color, gaps cut a little into the light
SPC=[(.06,.2),(.24,.46)]
gapU=[.2,.47,.93]; ribs=[2+26*k for k in range(13)]
def skin(p):
    y=p.y; u=(p.x-te(y))/chord(y); c=np.array(lin(WG)); f=1+.05*fb((p.x*.05,y*.03,.7),3)
    pid=int(sum(u>g for g in gapU))*7+sum(y>r for r in ribs); f*=1+.035*math.sin(pid*12.9)
    if u>.93: f*=1.10
    return tuple(c*f)
rows=[[pt(u,y) for u in us]+[pt(u,y,False) for u in us[::-1][1:-1]] for y in ys]
o=grid('skin',rows,True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); smooth(o,60)
if min(o.data.polygons,key=lambda f:abs(f.center.x-(X0+50))+abs(f.center.y)+abs(f.center.z-30)).normal.z<0: o.data.flip_normals()
dice(o,1.25,'x'); sm(o,'wing_s',WG,.35,0); paint(o,lambda p,q: skin(p)); O=[o]
# near end of the wing: the skin rolls over into a rounded root, painted like the rest of the plane
r=rows[0]; mz=[(top(u,-4)+bot(u,-4))/2 for u in us]; mz=mz+mz[::-1][1:-1]; L=[]
for k in range(10):
    a=math.pi/2*k/9; q=1-.42*(1-math.cos(a)); L.append([V((v.x,-4-4.2*math.sin(a),mz[i]+(v.z-mz[i])*q)) for i,v in enumerate(r)])
n=len(us)
for m in (.42,.25,.1,0): L.append([V((v.x,-8.2-.25*(1-m/.58),mz[i]+(v.z-mz[i])*m)) for i,v in enumerate(r)])
o=grid('root',L,True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
if sum(f.normal.y*f.area for f in o.data.polygons)>0: o.data.flip_normals()
smooth(o); dice(o,1.6,'xz'); sm(o,'wing_s',WG,.35); cg=lin((190,196,205)); cb0=lin((34,66,160)); cs0=lin((226,230,236))
def rootc(p):
    u=min(1,max(0,(p.x-X0)/C)); k=(p.z-bot(u,-4))/max(.5,top(u,-4)-bot(u,-4)); return cb0 if .30<k<.52 else (cs0 if .24<k<.30 or .52<k<.56 else cg)
paint(o,lambda p,q: cg)
def line(n,pts,w,name='wing_p',col=DK): o=tube(n,pts,lambda t:w,6); sm(o,name,col,.6); return o
for g in gapU: line('gap',[pt(g,y)+V((0,0,.0)) for y in np.linspace(-4,SPAN*.97,60)],.13 if g!=.93 else .16)
for y in ribs[:9]: line('gapr',[pt(u,y) for u in np.linspace(.2,.93,60)],.09)
for y in (8,34,60): line('gapf',[pt(u,y) for u in np.linspace(.0,.2,20)],.11)
bm=bmesh.new()                                            # rivets along the gaps
for g in (.215,.455,.485,.915,.95):
    for y in np.arange(-3,46,1.5):
        p=pt(g,y); m=Matrix.Translation(p)@Matrix.Diagonal((.13,.13,.05,1)); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1,matrix=m)
for yy in (1.4,2.6,27.4,28.6):
    for u in np.arange(.22,.92,.014): bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1,matrix=Matrix.Translation(pt(u,yy))@Matrix.Diagonal((.13,.13,.05,1)))
me=bpy.data.meshes.new('riv'); bm.to_mesh(me); bm.free(); o=smooth(link(me,'riv')); sm(o,'wing_p',(150,155,164),.35)
for k in range(24):                                       # the little row of vortex tabs near the front
    p=pt(.80,-1.5+7*k); o=prism('vg',[(p.x-.9,p.z-.1),(p.x+.9,p.z-.1),(p.x-.6,p.z+.75)],p.y-.05,p.y+.05,0); xf(o,(-p.x,-p.y,0)); xf(o,(p.x,p.y,0),(0,0,.25)); sm(o,'wing_p',(170,174,182),.4)
# ---------- spoilers, up: panels hinged at the front, propped on struts, repeating out along the span
for (xr,xh,lift) in S.SPOIL:
    for k in range(6):
        ya=-2.6+28*k; yb=ya+26.4; sg=[]
        for y in np.linspace(ya,yb,14):
            u0=(xr-X0)/C; u1=(xh-X0)/C; a=pt(u0,y)+V((0,0,lift)); b=pt(u1,y)+V((0,0,.02)); t=.42
            sg.append([a+V((0,0,-t)),a+V((-.12,0,-t*.5)),a]+[a+(b-a)*q for q in np.linspace(.1,.9,9)]+[b]+[b+V((0,0,-.3))])
        o=loft('sp',sg); sm(o,'wing_s',(206,210,216),.35); dice(o,1.5,'x')
        for yq in (ya+4,yb-4): u=(xr+2.5-X0)/C; p=pt(u,yq); line('jack',[p,p+V((1.5,0,lift*.62))],.32,'wing_p',(130,136,146))
# ---------- flap track fairings under the trailing edge, pointing back (left)
for y in (22,78,136):
    c=chord(y)/C; b=pt(.10,y,False); L=[]
    for k in range(25):
        t=k/24; r=(math.sin(math.pi*min(1,t*1.02)**.7)**.75)*4.2*c+.05; L.append([V((b.x-20*c+52*c*t, y+r*.62*math.cos(a), b.z-2.4*c+4*c*t*.6+r*math.sin(a))) for a in [2*math.pi*j/20 for j in range(20)]])
    o=loft('fair',L); sm(o,'wing_s',(184,190,198),.4)
# ---------- winglet: the tip curls up and is painted blue
L=[]
for k in range(90):
    t=k/89; a=min(1,t/.35)*math.radians(76); s0=min(t,.35)/.35; R=26
    y=SPAN+(R*math.sin(a) if t<=.35 else R*math.sin(math.radians(76))+(t-.35)*70*math.cos(math.radians(76))); z=(R*(1-math.cos(a)) if t<=.35 else R*(1-math.cos(math.radians(76)))+(t-.35)*70*math.sin(math.radians(76)))
    ch=chord(SPAN)*(1-.62*t); xl=te(SPAN)-26*t; th=1.7*(1-.6*t); z0=(top(.5,SPAN)+bot(.5,SPAN))/2; lp=[]
    for j in range(24):
        g=2*math.pi*j/24; u=.5-.5*math.cos(g); w=math.sin(g)*th*(.35+u)*1.1; lp.append(V((xl+ch*u,y-w*math.sin(a),z0+z+w*math.cos(a))))
    L.append(lp)
o=loft('wlet',L); sm(o,'wing_s',WG,.3); zz=top(.5,SPAN)+17; cb=lin(BLUE); cw=lin((226,229,234)); paint(o,lambda p,q: cb if p.z>zz+.25*(p.x-te(SPAN)) else cw)
# ---------- engine and pylon
N=S.NAC; cy=0.6; K=56; prof=[]
for k in range(60):
    x=N['x0']+(N['x1']-N['x0'])*k/59; prof.append((x,(S.nac_top(x) if k<59 else S.nac_top(N['x1']-.01))-N['cz']))
lipx=N['x1']; rl=prof[-1][1]; prof+=[(lipx+.55,rl-.5),(lipx+.75,rl-1.1),(lipx+.45,rl-1.8),(lipx-.6,rl-2.3),(lipx-5,rl-2.7),(lipx-13,rl-2.6)]
def ring(n,pf,name,col,rough):
    o=grid(n,[[V((x,cy+r*math.cos(a),N['cz']+r*math.sin(a))) for a in [2*math.pi*j/K for j in range(K)]] for (x,r) in pf],True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); smooth(o,50)
    f=max(o.data.polygons,key=lambda f:f.center.z); 
    if f.normal.z<0: o.data.flip_normals()
    sm(o,name,col,rough); return o
o=ring('nac',prof,'wing_s',BLUE,.25); cb=lin(BLUE); cs=lin((222,226,232)); cm=lin((206,210,216)); cd=lin((40,42,48)); xl=lipx-4.2
paint(o,lambda p,q: cd if (p.x<lipx-.3 and math.hypot(p.y-cy,p.z-N['cz'])<rl-2) else (cm if p.x>xl else (cs if abs(p.x-(lipx-20))<1.2 else cb)))
line('ngap',[V((xl,cy+(S.nac_top(xl)-N['cz'])*math.cos(a),N['cz']+(S.nac_top(xl)-N['cz'])*math.sin(a))) for a in np.linspace(-.5,3.7,60)],.12)
line('ngap',[V((N['x0']+24,cy+(S.nac_top(N['x0']+24)-N['cz'])*math.cos(a),N['cz']+(S.nac_top(N['x0']+24)-N['cz'])*math.sin(a))) for a in np.linspace(-.5,3.7,60)],.1)
o=ring('core',[(N['x0']-13,4.4),(N['x0']-6,6.6),(N['x0']+3,8.2)],'wing_p',(120,112,106),.35)
o=ring('plug',[(N['x0']-20,.1),(N['x0']-13,2.6),(N['x0']-8,3.2)],'wing_p',(96,90,86),.35)
for k in range(22):                                       # fan blades, just inside the lip
    a=2*math.pi*k/22; L=[]
    for q in range(6): r=2.6+(rl-5.6)*q/5; tw=.5+.09*q; L.append([V((lipx-8+1.6*math.cos(tw)*s_,cy+r*math.cos(a+.16*math.sin(tw)*s_),N['cz']+r*math.sin(a+.16*math.sin(tw)*s_))) for s_ in (-1,1)])
    o=grid('fan',L); sm(o,'fan_p',(104,110,122),.3)
sp=lathe('spin',(0,0,0),[(0,4.2),(1.2,3.2),(2.3,1.4),(2.7,0),(2.7,-1)],24); sm(sp,'fan_p',(70,74,84),.3); xf(sp,(lipx-8,cy,N['cz']),(0,math.pi/2,0))
L=[]                                                      # the pylon: from inside the wing's front down onto the engine
x0=X0+C-14
for x in np.linspace(x0,S.PYL[1]+3,40):
    if x<X0+C-2: zt=S.wing_top(x)-.25
    else: k=min(1,(x-(X0+C-2))/(S.PYL[1]-(X0+C-2))); zt=S.wing_top(X0+C-2.5)*(1-k)+(S.nac_top(S.PYL[1]))*k-(max(0,x-S.PYL[1])*.35)
    zb=min(zt-.3,(S.nac_top(x) or 0)-2.5); w=3.3*(1-.55*max(0,(x-x0-14)/(S.PYL[1]-x0-12))); L.append([V((x,cy+w,zb)),V((x,cy+w,zt-1.0)),V((x,cy+w*.72,zt-.25)),V((x,cy+w*.3,zt)),V((x,cy-w*.3,zt)),V((x,cy-w*.72,zt-.25)),V((x,cy-w,zt-1.0)),V((x,cy-w,zb))])
o=loft('pyl',L); sm(o,'wing_s',(208,212,218),.35); dice(o,1.2,'z'); smooth(o,35)
# ---------- sun from the right and ahead, bright sky, light thrown up off the clouds
l=bpy.data.lights.new('sun','SUN'); l.energy=4.4; l.angle=.02; l.color=(1,.93,.80); lo=bpy.data.objects.new('sun',l); sc.collection.objects.link(lo); lo.rotation_euler=V((-.62,-.18,-.62)).to_track_quat('-Z','Y').to_euler()
sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; nt=sc.world.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cr=nt.nodes.new('ShaderNodeValToRGB'); mp=nt.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-1; nt.links.new(tc.outputs['Generated'],sx.inputs[0]); nt.links.new(sx.outputs[2],mp.inputs[0]); nt.links.new(mp.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs[0])
cr.color_ramp.elements[0].color=(.80,.84,.90,1); cr.color_ramp.elements[1].color=(.10,.28,.70,1); e=cr.color_ramp.elements.new(.5); e.color=(.72,.84,.98,1); bg.inputs[1].default_value=1.0
for o in sc.objects: 
    if o.type=='MESH': o['grp']='fan' if o.data.materials[0].name=='fan_p' else 'wing'; o['ref']=1
bpy.ops.wm.save_as_mainfile(filepath=W+'wing.blend'); print('verts',sum(len(o.data.vertices) for o in sc.objects if o.type=='MESH'))
if 'prev' in sys.argv:
    preview(W+'w_a.jpg',(262,-44,42),(262,0,32),(960,860),28,24,0); preview(W+'w_b.jpg',(318,-44,26),(318,0,15),(960,860),28,28,0)
