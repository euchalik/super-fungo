# stuff2.py : what people brought, as real things: scans from Google's library (CC-BY 4.0) with makers' marks painted out, and pieces made here (v1242)
import cv2
GS='/home/claude/work/shoes/ref/mujoco_scanned_objects/models/'
def scan(nm,s,tint=None,mark=None,rot=0,smoothn=0):    # mark: boxes in the thing's own 0..1 space whose surface gets plain material; tint: rgb for the saturated part
    bpy.ops.wm.obj_import(filepath=GS+nm+'/model.obj',forward_axis='Y',up_axis='Z'); o=bpy.context.selected_objects[0]; me=o.data; N=len(me.vertices); P=np.zeros(N*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); lo,hi=P.min(0),P.max(0); u=(P-lo)/(hi-lo)
    T=cv2.imread(GS+nm+'/texture.png')[:,:,:3]; H,W_=T.shape[:2]; L=len(me.loops); uv=np.zeros(L*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); li=np.zeros(L,int); me.loops.foreach_get('vertex_index',li)
    for (a0,a1,b0,b1,c0,c1) in (mark or []):
        v=(u[:,0]>a0)&(u[:,0]<a1)&(u[:,1]>b0)&(u[:,1]<b1)&(u[:,2]>c0)&(u[:,2]<c1); m=np.zeros((H,W_),np.uint8); ring=np.zeros_like(m); v2=(u[:,0]>a0-.05)&(u[:,0]<a1+.05)&(u[:,1]>b0-.03)&(u[:,1]<b1+.05)&(u[:,2]>c0-.05)&(u[:,2]<c1+.05)
        for p in me.polygons:
            vs=list(p.vertices)
            if v2[vs].all(): q=uv[list(p.loop_indices)]*[W_,H]; q[:,1]=H-q[:,1]; cv2.fillConvexPoly(m if v[vs].all() else ring,np.round(q).astype(np.int32),255)
        px=T[ring>0]; px=px[(px.max(1).astype(int)-px.min(1))>70] if len(px) and ((px.max(1).astype(int)-px.min(1))>70).sum()>50 else px; med=np.median(px,0) if len(px) else np.median(T.reshape(-1,3),0); m=cv2.dilate(m,np.ones((5,5))); g=np.random.default_rng(3).normal(0,4,(H,W_,1)); w=(cv2.GaussianBlur(m,(0,0),1.5)/255.)[:,:,None]; T=(T*(1-w)+(med+cv2.GaussianBlur(g,(0,0),1.2)[:,:,None]*4)*w).clip(0,255).astype(np.uint8)
    if tint:
        f=T.astype(np.float32); sat=f.max(2)-f.min(2); w=np.clip((sat-22)/40,0,1)[:,:,None]; y=f.max(2); y0=np.median(y[sat>45]); f=f*(1-w)+w*np.array(tint[::-1],np.float32)*np.clip(y/y0,.2,1.7)[:,:,None]; T=f.clip(0,255).astype(np.uint8)
    c=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]); me.vertices.foreach_set('co',((P-c)*25*s).ravel()); me.update(); xf(o,(0,0,0),(0,0,rot))
    if smoothn: mod(o,'SMOOTH',factor=.5,iterations=smoothn)
    me=o.data; me.uv_layers[0].name='uv'; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',t); q=uv[t.reshape(-1,3)]; e1=q[:,1]-q[:,0]; e2=q[:,2]-q[:,0]; k=math.sqrt(sum(p.area for p in me.polygons)/max(1e-9,abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]).sum()/2)); o['sheet']=1; o['sw']=k; o['sh']=k
    im=bpy.data.images.new(nm+str(len(bpy.data.images)),W_,H); a=np.ones((H,W_,4),np.float32); a[:,:,:3]=T[::-1,:,::-1]/255.; im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
    m=bpy.data.materials.new('sc_'+nm); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.62; x=nt.nodes.new('ShaderNodeTexImage'); x.image=im; uvn=nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map='uv'; nt.links.new(uvn.outputs[0],x.inputs[0]); nt.links.new(x.outputs[0],b.inputs['Base Color']); return giv(smooth(o),m)
SOFT=('still','pack','fpack','case')
def own(L,grp,r,wt=1): # one loose or still thing for the 'stuff' picture
    for o in L: o['hi']='soft' if grp in SOFT else 'stuff'; o['grp']=grp; o['ref']=1; o['thin']=r; o['far']=0; o['wt']=wt
    return L
BAGMARK=[(.27,.57,-.02,.14,.45,.59)]
# ---------- cloth: a sheet laid over the seat's top, its folds started by hand, then dropped onto the seat in Blender's cloth simulation
def weave(w,h,cell,seed=0):               # over-two-under-two twill: 1 where the warp shows
    y,x=np.mgrid[:h,:w]; return ((np.floor(x/cell)+np.floor(y/cell)).astype(int)%4<2)
def tartan(W,L,D=110,seed=5):             # a real sett, thread by thread
    sett=[((150,22,26),26),((24,30,52),8),((150,22,26),5),((24,30,52),8),((150,22,26),26),((232,190,92),2),((22,62,46),20),((236,228,210),2),((22,62,46),20),((232,190,92),2)]; T=np.concatenate([np.tile(np.array(c,np.float32),(n,1)) for c,n in sett]); th=.020*D*1.0
    w,h=int(W*D),int(L*D); y,x=np.mgrid[:h,:w].astype(np.float32); wx=T[(x/th).astype(int)%len(T)]; wy=T[(y/th).astype(int)%len(T)]; m=cv2.GaussianBlur(weave(w,h,th).astype(np.float32),(0,0),.7)[:,:,None]; C=wx*m+wy*(1-m); f=.90+.10*rn(h,w,2.2,1.6,seed)+.05*rn(h,w,60,60,seed+1); H=.010*m[:,:,0]+.006*rn(h,w,2.5,2,seed+2); return C*np.clip(f,.6,1.3)[:,:,None],H
def knit(W,L,cols,D=110,cw=.19,ch=.155,seed=3): # stocking stitch: columns of little V's
    w,h=int(W*D),int(L*D); y,x=np.mgrid[:h,:w].astype(np.float32); y/=D; x/=D; u=(x/cw)%1-.5; sg=np.sign(u); a=np.abs(u)*2; v=(y/ch+a*.85)%1; row=np.floor(y/ch+a*.85); b=np.clip(1-((v-.5)/.50)**2,0,1)**.5*np.clip(1-((a-.52)/.52)**2,0,1)**.5
    C=np.array(cols,np.float32)[((row*ch/1.55).astype(int))%len(cols)]; f=.40+.66*b+.05*rn(h,w,3,2,seed)+.03*np.sin((v*2+a)*18); H=.055*b; return C*np.clip(f,.2,1.2)[:,:,None],H
def fleece(w,h,col,seed):                 # heathered jersey
    C=np.ones((h,w,3),np.float32)*np.array(col,np.float32); y,x=np.mgrid[:h,:w].astype(np.float32); n=rn(h,w,7,1.5,seed); r=.5+.5*np.cos(x*2*math.pi/3.6); return C*(1+.09*n+.05*r+.04*rn(h,w,70,70,seed+1))[:,:,None],.004*r+.004*n
def seatcol(i):                           # what the cloth lies on: this seat's leather
    P=[];F=[];n=0; dg=bpy.context.evaluated_depsgraph_get()
    for o in SEAT:
        if not o.name.startswith(('back','head','cush')): continue
        r,c=o['gr'],o['gc']; v=np.zeros(r*c*3); o.data.vertices.foreach_get('co',v); v=v.reshape(r,c,3)[::4,::4]; a,b=v.shape[:2]; P.append(v.reshape(-1,3)+[S.sc(i),0,0]); q=np.array([[k*b+j,k*b+j+1,(k+1)*b+j+1,(k+1)*b+j] for k in range(a-1) for j in range(b-1)])+n; F+=q.tolist(); n+=a*b
    o=mesh('col',np.vstack(P).tolist(),F); m=o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=.06; o.collision.cloth_friction=30; return o
def drape(n,i,cx,W,zend,mt,fold=.30,nf=3.2,seed=1,th=.10,back=3.0,fr=70,x0=None,dy=.25,bend=.8,res=.15,path=None,squeeze=.90,vg=None):
    # path in the seat's lean: (forward, up); from behind the top, over it, down the front to zend
    p=path or [(xc(27)-.6-1.2,28.0-back),(xc(27.4)-1.2,27.6),(xc(28)-.4,28.45),(xc(28)+.7,28.6),(xc(27.4)+2.45,27.9),(xc(25.5)+2.85,25.5),(xc(23)+2.5,23.0),(xc(20)+2.0,20)]+[(xc(z)+1.95,z) for z in np.linspace(18,zend,4)]
    Q=spline([(a,0,b) for a,b in p],260); s=np.r_[0,np.cumsum([(b-a).length for a,b in zip(Q,Q[1:])])]; L=s[-1]; nr=int(L/res); nc=int(W/res); rows=[]; uv=[]
    for r in range(nr+1):
        t=r/nr*L; k=min(len(Q)-2,int(np.searchsorted(s,t,'right')-1)); f=(t-s[k])/max(1e-6,s[k+1]-s[k]); P=Q[k].lerp(Q[k+1],f); T=(Q[k+1]-Q[k]).normalized(); N=V((T.z*-1,0,T.x)); g=min(1,max(0,(t-back*.8)/3.0)); row=[]
        for c in range(nc+1):
            u=c/nc-.5; d=dy+g*fold*(.5+.5*math.sin(u*nf*2*math.pi+seed+.8*fb((t*.12,seed,0),2)))+.05*fb((u*4,t*.5,seed),2); q=P+N*d; row.append(V((S.sc(i)+cx+u*W*(1-g*(1-squeeze)),8-q.x,q.z))); uv.append((c/nc,1-r/nr))
        rows.append(row)
    o=grid(n,rows,False,uv); giv(o,mt); vgp=o.vertex_groups.new(name='pin'); K_=nc+1; vgp.add([r*K_+c for r in range(int(back*.9/res)) for c in range(K_)],1.0,'REPLACE')
    m=o.modifiers.new('cl','CLOTH'); st=m.settings; st.quality=7; st.mass=.35; st.tension_stiffness=22; st.compression_stiffness=22; st.shear_stiffness=8; st.bending_stiffness=bend; st.tension_damping=8; st.compression_damping=8; st.bending_damping=.6; st.air_damping=3; st.vertex_group_mass='pin'; st.pin_stiffness=1; m.collision_settings.distance_min=.05; m.collision_settings.collision_quality=3; m.collision_settings.use_self_collision=False; m.point_cache.frame_end=fr
    CO=seatcol(i); bpy.context.view_layer.update()
    for f in range(1,fr+1): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); v=np.zeros(len(o.data.vertices)*3); e.data.vertices.foreach_get('co',v); o.modifiers.clear(); o.data.vertices.foreach_set('co',v); o.data.update(); bpy.data.objects.remove(CO); sc.frame_set(1); v=v.reshape(-1,3); print(n,'z',v[:,2].min().round(2),v[:,2].max().round(2),'front y',v[:,1].min().round(2),flush=True)
    o['ends']=[float(q) for q in v[-(nc+1):].ravel()]; mod(o,'SMOOTH',factor=.4,iterations=2); mod(o,'SUBSURF',levels=1); solid(o,th,0); smooth(o); o['sheet']=1; o['sw']=W; o['sh']=L; return o
def tubeuv(o,c,l):                         # a round thing keeps its picture in one piece: the last strip closes instead of running back over the whole of it
    u=o.data.uv_layers[0]; u.name='uv'; d=u.data
    for p in o.data.polygons:
        v=[d[i].uv[0] for i in p.loop_indices]
        if max(v)-min(v)>.5 and len(v)<6:
            for i in p.loop_indices:
                if d[i].uv[0]<.5: d[i].uv[0]+=1
    o['sheet']=1; o['sw']=c; o['sh']=l; o['ends']=[0.]; return o
def solid(o,th,off):                       # a thickness; the side nobody sees keeps only a corner of the picture, so it is not baked over the side we see
    n=len(o.data.polygons); mod(o,'SOLIDIFY',thickness=th,offset=off,use_rim=True); me=o.data; sc_=lambda P:sum((-p.normal.y+.6*p.normal.z)*p.area for p in P); A_=list(me.polygons); hid=A_[:n] if sc_(A_[:n])<sc_(A_[n:2*n]) else A_[n:2*n]; u=me.uv_layers[0].data
    for p in hid:
        for l in p.loop_indices: u[l].uv=u[l].uv*.03
    return o
def fringe(o,col,ln,every=1,r=.05,seed=2,knot=True): # tassels along the hanging edge
    P=np.array(o['ends']).reshape(-1,3); g=default_rng(seed); O=[]
    for k in range(0,len(P),every):
        p=V(P[k]); 
        for j in range(2):
            q=p+V((g.normal(0,.05),g.normal(0,.05)-.02,0)); e=[q+V((0,0,.12)),q+V((g.normal(0,.05),-.02,-ln*.35)),q+V((g.normal(0,.12),g.normal(0,.06),-ln*(.85+.25*g.random())))]; O.append(tube('fr',spline([tuple(v) for v in e],6),lambda t:r*(1.15-.45*t),5))
    o=join(O,'fringe'); return giv(suv(o),col if not isinstance(col,tuple) else metal('fr'+str(seed),col,.95,0,.01,30))
def ribs(C,H,y0,y1,D,col,k=.16):          # ribbed knit band between two heights (tiles from the picture's bottom)
    h,w=C.shape[:2]; y,x=np.mgrid[:h,:w].astype(np.float32); y/=D; x/=D; m=np.clip((y-y0)/.04,0,1)*np.clip((y1-y)/.04,0,1); r=.5+.5*np.cos(x*2*math.pi/k); C[:]=C*(1-m[:,:,None])+m[:,:,None]*np.array(col,np.float32)*(.66+.42*r)[:,:,None]; H[:]=H*(1-m)+m*(.05*r); H-=.05*np.exp(-((y-y1)/.05)**2)
def line(C,H,d,al,col=(90,96,108),dep=.035,w=.05): H-=dep*np.exp(-(d/w)**2); stitch(C,d,al,col,.10,.016,.09,.14)
def puff(n,cx,cz,hx,hz,yf,R,wall,mk,z=0,r=None,step=6,fat=.0): # a stuffed bag seen from the front: a slab facing us whose sides run back
    g=slab(hx,hz,r or R*1.1,R,wall); C,H=mk(g); return sheet(n,g,H,lambda u,v,d:(cx+u,yf+d-fat*np.clip(1-(u/hx)**2,0,1)*np.clip(1-(v/hz)**2,0,1),cz+v),pmat(n,C,H-cv2.GaussianBlur(H,(0,0),5),.80,bump=1.2,sheen=.15),step)
def canvas(g,col,seed,k=.05):
    h,w=g['h'],g['w']; y,x=np.mgrid[:h,:w].astype(np.float32); q=.5+.25*np.sin(x*2*math.pi/(k*D))+.25*np.sin(y*2*math.pi/(k*D)); m=((np.floor(x/(k*D/2))+np.floor(y/(k*D/2)))%2); C=np.ones((h,w,3),np.float32)*np.array(col,np.float32)*(.86+.18*m*q+.05*rn(h,w,40,40,seed)+.04*rn(h,w,3,3,seed+1))[:,:,None]; return C,.010*q*m
def strap3(P,wd,wid,m,th=.10): return suv(ribbon('strap',P,[wd]*len(P),wid,th,m))
def text(C,s,x,y,sc_,col,th=2,font=cv2.FONT_HERSHEY_DUPLEX,sp=None):
    (w,h),_=cv2.getTextSize(s,font,sc_,th); cv2.putText(C,s,(int(x-w/2),int(y+h/2)),font,sc_,col,th,cv2.LINE_AA); return C
def flipd(fn):                            # write on a picture whose first row is its bottom
    def f(C,*a,**k): q=np.ascontiguousarray(C[::-1].clip(0,255).astype(np.uint8)); fn(q,*a,**k); m=(q!=C[::-1].clip(0,255).astype(np.uint8)).any(2)[::-1]; C[m]=q[::-1][m]; return C
    return f
word=flipd(text)
def lp(P,n): return spline([tuple(p) for p in P],n)
PCS={}
def dt(k): return not ONLY or k in ONLY
ONLY=[a[5:] for a in sys.argv if a.startswith('only=')]
def hung():
    # seat 1: a hand-knitted scarf
    if dt('scarf'):
        C,H=knit(3.3,19.5,[(214,120,44)]*2+[(238,226,200)]*2+[(214,120,44)]*2+[(238,226,200)]*2+[(46,92,104)]*2+[(238,226,200)]*2); m=pmat('knit',C,H,.95,bump=1.6,sheen=.4); q=drape('scarf',1,0,3.3,14.4,m,fold=.35,nf=1.1,seed=2,th=.34,bend=3,res=.17,squeeze=.94); own([q],'still',.30,1.1); own([fringe(q,(226,196,140),1.25,1,.055,3)],'still',.5)
    # seat 5: a wool blanket, tartan woven thread by thread, fringed
    if dt('plaid'):
        C,H=tartan(8.4,18.0); m=pmat('tartan',C,H,.95,bump=1.5,sheen=.5); q=drape('blanket',5,-.1,8.4,15.0,m,fold=.62,nf=2.6,seed=9,th=.16,bend=.9,res=.17,squeeze=.86); own([q],'still',.32,1.15); own([fringe(q,(176,60,52),.95,1,.045,7)],'still',.5)
def cable(i,c,c2,seed):                   # headphones left on the cushion's back, their braided cable up over the seat: thin, so he climbs it from the side
    pth=[(1.9,28.55),(xc(27)+2.9,27.75),(xc(24)+3.0,24),(xc(22)+2.35,21.8),(xc(18)+2.1,18),(xc(14)+2.3,14.2),(xc(12)+3.0,12.6)]; P=lp([(a,3.9+.22*math.sin(b*1.1),b) for a,b in pth]+[(xc(12)+3.0,3.1,12.28),(xc(12)+2.8,2.0,12.28),(xc(12)+2.5,1.35,12.6)],170); L=sum((b-a).length for a,b in zip(P,P[1:])); w,h=96,int(L*60); y,x=np.mgrid[:h,:w].astype(np.float32); u=x/w*8; v=y/60/.22; k=((np.floor(u+v)+np.floor(u-v))%2); e=np.minimum(np.abs((u+v)%1-.5),np.abs((u-v)%1-.5)); C=np.where(k[:,:,None]>0,np.array(c,np.float32),np.array(c2,np.float32))*(.55+.9*np.clip(.5-e,0,.5)*1.1+.25)[:,:,None]; o=tube('cable',P,lambda t:.25,16); giv(o,pmat(f'cab{i}',C.clip(0,255),.05*(.5-e),.7,bump=1.2)); tubeuv(o,1.6,L); tocab([o],S.sc(i)); return [o]
if ONLY or 1: hung()
if dt('cords'): own(cable(7,(222,84,52),(244,206,110),1),'still',.4); own(cable(8,(38,140,164),(232,238,240),2),'still',.4)
# ---------- on the seats and under them
GOFF.update(duffel=[S.SEATS[0]+7.5,0,12],bottle=[S.SEATS[2]+7.1,0,12],pillow=[S.SEATS[4]+8,0,12],books=[S.SEATS[5]+7.4,0,12],laptop=[S.SEATS[6]+8,0,12],pack=[S.SEATS[8]+7.5,0,12],fpack=[S.B[1]+7,0,0],fbottle=[S.SEATS[7]+7.1,0,0])
if dt('duffel'):
    x0=S.SEATS[0]+7.5; TE=(28,116,122); TA=(150,88,46)
    def mk(g):
        a,b=g['a'],g['b']; C,H=canvas(g,TE,61); H+=.10*rn(g['h'],g['w'],130,170,62)*np.clip(g['e']/.6,0,1); 
        lea,_=leather(g,TA,66); m=np.clip((-1.05+.10*np.cos(a*1.1)-b)/.03,0,1); m=np.maximum(m,0); C[:]=C*(1-m[:,:,None])+lea*m[:,:,None]; H+=.03*m; stitch(C,np.abs(b-(-1.05+.10*np.cos(a*1.1))),a,(236,214,170),.08,.018,.12,.18)
        for s_ in (-1,1):                 # webbing straps down the front, sewn boxes
            d=np.abs(a-s_*1.62); m=np.clip((.30-d)/.025,0,1)*(b<1.9); wv=.5+.5*np.cos((b+a)*2*math.pi/.09); C[:]=C*(1-m[:,:,None])+np.array((232,224,204),np.float32)*(.74+.26*wv)[:,:,None]*m[:,:,None]; H+=.06*m; stitch(C,np.abs(d-.24),b,(150,140,116),0,.014,.10,.15)
        zz=np.abs(b-2.55); C[(zz<.15)]=(38,40,46); t=((a/.11)%1<.55)&(zz<.075); C[t]=(214,178,96); H[t]+=.03; H-=.04*np.exp(-((zz-.17)/.04)**2)
        px=np.abs(np.maximum(np.abs(a)-1.05,np.abs(b-.05)-.72)); line(C,H,px,a+b,(230,224,206),.05); return C,H
    q=puff('duffel',x0,13.42,3.45,1.52,-2.45,1.25,4.6,mk,fat=.35); L=[q]
    for yy,lean in ((-1.35,-.5),(1.1,.35)):
        P=lp([(x0-1.62,yy-.1,14.75),(x0-1.6,yy+lean*.3,15.3),(x0-1.0,yy+lean*.9,15.85),(x0,yy+lean*1.1,16.0),(x0+1.0,yy+lean*.9,15.85),(x0+1.6,yy+lean*.3,15.3),(x0+1.62,yy-.1,14.75)],60); L.append(strap3(P,(0,1,.35),.52,pmat('dh'+str(yy),*[z for z in web_tex(6.5,71,(232,224,204),(214,204,180))],.85,bump=.8),.12))
    P=[(x0,-1.35+-.5*1.1+.0,16.0)]; L.append(giv(suv(cyl('grip',(x0-.62,-1.9,15.98),(x0+.62,-1.9,15.98),.24,16)),pmat('gripl',TA,None,.5)))
    for s_ in (-1,1): L.append(giv(suv(tube('dring',[V((x0+s_*3.62,-.9+.42*math.cos(a),14.0+.42*math.sin(a))) for a in np.linspace(0,2*math.pi,24)],lambda t:.07,8)),M_('brush')))
    L.append(giv(suv(box('zpull',(x0+2.55,-1.92,14.72),(.10,.05,.36),.04,3)),M_('brush'))); own(L,'duffel',.08,1.25)
def tubeuv_l(n,c,p,K): return tubeuv(lathe(n,c,p,K),6.0,3.4)
def flask(x0,y,z,nm):                     # a mineral-water bottle like the ones in the photo: clear, ribbed, blue cap, a paper label
    pf=lambda t: float(np.interp(t,[0,.012,.04,.10,.66,.74,.80,.84,.86,.885,.90,1],[.52,.80,.98,1,1,.86,.62,.44,.40,.50,.40,.40]))*(1+.028*math.sin(t*88)*(.42<t<.66)+.02*math.sin(t*60)*(.05<t<.14)); n=130
    m=bpy.data.materials.get('petg') or pmat('petg',(196,226,244),None,.06,0); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=.55; b.inputs['IOR'].default_value=1.33; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.05
    o=tube('flask',[V((5.0*k/n,0,1.0)) for k in range(n+1)],lambda t:pf(t),40); L=[tubeuv(giv(suv(o),m),6.0,5.0)]
    w,h=int(6.4*90),int(1.75*90); C=np.ones((h,w,3),np.float32)*np.array((244,247,250),np.float32); yy,xx=np.mgrid[:h,:w].astype(np.float32); xx/=90; yy/=90
    for k,(c,o_) in enumerate((((40,120,200),0),((22,72,156),.16),((90,176,226),-.14))): wv=.62+o_+.13*np.sin(xx*2.2+k*1.4); mm=(yy<wv)&(yy>wv-.15); C[mm]=c
    C=np.ascontiguousarray(C); 
    for xx_ in (1.1,3.2,5.3): word(C,'AIR SPRING',xx_*90,.52*90,.62,(22,72,156),2)
    C=np.rot90(C,1).copy(); Lb=grid('label',[[V((1.75+1.75*i/14*.98,1.035*math.cos(a),1.0+1.035*math.sin(a))) for a in np.linspace(.10,2*math.pi-.10,61)] for i in range(15)],False,[(k/60,i/14) for i in range(15) for k in range(61)]); Lb['sheet']=1; Lb['sw']=6.4; Lb['sh']=1.75; Lb['ends']=[0.]; L.append(giv(smooth(Lb),pmat('lab'+nm,np.rot90(C,-1).copy(),None,.5,coat=.3)))
    cp=tube('cap',[V((4.98+.95*k/24,0,1.0)) for k in range(25)],lambda t:.50*min(1,.86+4*t,.86+4*(1-t)),48,lambda t,a:1+.035*(math.cos(a*24)>0)*(.08<t<.92)); L.append(giv(suv(cp),metal('capb',(22,84,196),.35,0,.0))); 
    for q in L: xf(q,(x0,y,z))
    bm=0; return L
if dt('bottle'): own(flask(S.SEATS[2]+4.1,0,12,'a'),'bottle',.30,1.5); own(flask(S.SEATS[7]+4.1,.4,0,'b'),'fbottle',.30,1.5)
if dt('pillow'):                          # the neck pillow: velour over foam, a corded seam round its middle, a toggle strap
    x0=S.SEATS[4]+8; A=[math.radians(-52+284*k/90) for k in range(91)]; Pp=[V((x0+2.0*math.cos(a),1.75*math.sin(a)+.3,13.5)) for a in A]; rf=lambda t:1.5*min(1,.50+4.2*min(t,1-t))**.45*(1-.10*math.sin(math.pi*t)); K=56
    m=metal('velour',(92,84,150),.95,0,.035,5); m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.35
    o=tube('npil',Pp,rf,K,lambda t,a:1+.035*fb((math.cos(a),math.sin(a),t*9),2)-.05*math.exp(-(math.sin(a)/.10)**2)+(.03*abs(math.sin(t*38))*math.exp(-(math.sin(a)/.22)**2)),up=(0,0,1)); mod(o,'SMOOTH',factor=.5,iterations=1); L=[tubeuv(giv(suv(o),m),8.6,9.9)]
    for sg in (-1,1):                     # corded seams, outside and in
        Q=[]
        for k,p in enumerate(Pp): t=k/90; T_=(Pp[min(90,k+1)]-Pp[max(0,k-1)]).normalized(); Q.append(p+T_.cross(V((0,0,1)))*sg*rf(t)*.965)
        L.append(giv(suv(tube('cord',Q,lambda t:.085,8)),metal('pcord',(70,62,122),.8,0,.01,40)))
    e=Pp[-1]; L.append(strap3(lp([(x0+1.15,-1.45,13.9),(x0+.5,-2.0,13.6),(x0-.15,-1.9,13.5)],24),(0,0,1),.42,pmat('pst',*web_tex(2,85,(70,64,112),(54,50,90)),.85),.08)); L.append(giv(suv(box('tog',(x0-.1,-1.95,13.5),(.34,.16,.26),.10,4)),M_('dark'))); own(L,'pillow',.16)
if dt('books'):                           # three hardbacks, spines toward us: cloth and paper, rounded backs, headbands, a ribbon (all titles made up)
    x0=S.SEATS[5]+7.4; z=12.0; L=[]
    for k,(w,d,t,col,ink,ttl,aut,rz) in enumerate(((6.7,4.5,1.04,(150,38,40),(240,212,140),'THE NIGHT FLIGHT','M. ARDEN',.02),(6.3,4.7,.92,(232,220,190),(40,58,96),'CLOUDS & HOW TO NAME THEM','P. OKAFOR',-.045),(6.5,4.4,1.02,(30,92,74),(236,224,186),'A SMALL HERO GOES FAR','J. LINDQVIST',.035))):
        D_=130; Q=[]; M=Matrix.Translation((x0+(-.1,.15,-.05)[k],.2,z))@Matrix.Rotation(rz,4,'Z')
        # case: a flat U round the pages, spine bowed toward us; its picture runs round it: bottom board, spine, top board
        n=22; th=.10; y0=-d/2; prof=[(d/2,0),(y0+.35,0)]+[(y0+.35-.42*math.sin(math.pi*j/n)**.8,t*j/n) for j in range(1,n)]+[(y0+.35,t),(d/2,t)]; s=np.r_[0,np.cumsum([math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(prof,prof[1:])])]; Lp=s[-1]; W=int(w*D_); Hh=int(Lp*D_); C=np.ones((Hh,W,3),np.float32)*np.array(col,np.float32); yy,xx=np.mgrid[:Hh,:W].astype(np.float32); wv=((np.floor(xx/2.6)+np.floor(yy/2.6))%2); C*=(.90+.12*wv+.05*rn(Hh,W,60,60,90+k)+.03*rn(Hh,W,3,3,95+k))[:,:,None]; ed=np.minimum(np.minimum(xx,W-xx),40)/D_; C=C*(1-.0)+(C*.0); wear=np.exp(-ed/.05)*np.clip(rn(Hh,W,12,12,99+k)*.5+.5,0,1); C=C*(1-.5*wear[:,:,None])+np.array((222,212,196),np.float32)*.5*wear[:,:,None]
        s1=(s[1]+.0)*D_; s2=s[-2]*D_; mid=(s1+s2)/2; C=np.ascontiguousarray(C); word(C,ttl,W*.44,Hh-mid,min(1.05,.052*W/ max(1,len(ttl))*1.18/1.0) if 1 else 1,ink,2); word(C,aut,W*.885,Hh-mid,.44,ink,1)
        for xx_ in (.035,.05,.80,.965,.95): a=int(W*xx_); C[int(s1+6):int(s2-6),a:a+3]=ink
        q=np.ascontiguousarray(C[int(s2)+30:].clip(0,255).astype(np.uint8)); cv2.rectangle(q,(40,20),(W-40,q.shape[0]-40),ink,3); cv2.circle(q,(W//2,q.shape[0]//2),70,ink,4); cv2.line(q,(W//2-160,q.shape[0]//2),(W//2+160,q.shape[0]//2),ink,3); C[int(s2)+30:]=q
        rows=[[V((-w/2+w*c/30,p[0],p[1])) for c in range(31)] for p in prof]; uv=[(c/30,sv/Lp) for sv in s for c in range(31)]; o=grid('case',rows,False,uv); solid(o,th,1); o['sheet']=1; o['sw']=w; o['sh']=Lp; mod(o,'BEVEL',width=.03,segments=2,limit_method='ANGLE'); Q.append(giv(smooth(o,40),pmat(f'book{k}',C.clip(0,255),.010*wv,.62,bump=1)))
        P_=np.ones((int(t*400),int(w*60),3),np.float32)*np.array((238,230,208),np.float32); P_*=(.80+.20*rn(P_.shape[0],P_.shape[1],1.6,90,110+k).clip(-1,1)*.5+.08)[:,:,None]; pg=box('pages',(0,.12,t/2),(w/2-.14,d/2-.12,t/2-.06),.02,1); Q.append(giv(suv(pg),pmat(f'pg{k}',(236,228,206),None,.9)))
        if k==1: Q.append(strap3(lp([(1.6,-d/2+.1,t*.6),(1.62,-d/2-.42,t*.55),(1.7,-d/2-.55,-.3),(1.62,-d/2-.6,-1.0)],20),(1,0,0),.22,pmat('ribbon',(196,40,48),None,.6),.03))
        for o in Q: o.data.transform(M); o.data.update()
        L+=Q; z+=t+.005
    own(L,'books',.5,1.35)
if dt('laptop'):
    x0=S.SEATS[6]+8; w,h=int(8*100),int(5.4*100); C=np.ones((h,w,3),np.float32)*np.array((188,192,200),np.float32); C*=(1+.012*rn(h,w,1.5,60,120))[:,:,None]; C=np.ascontiguousarray(C)
    def stk(C):                            # stickers from its travels
        cv2.circle(C,(190,170),74,(246,240,226),-1,cv2.LINE_AA); cv2.circle(C,(190,170),64,(226,92,58),-1,cv2.LINE_AA); cv2.fillPoly(C,[np.array([[140,200],[180,130],[205,165],[222,146],[244,200]])],(250,236,200),cv2.LINE_AA); cv2.rectangle(C,(520,90),(700,190),(34,78,140),-1); text(C,'WINDOW SEAT',610,140,.62,(250,250,246),2); cv2.ellipse(C,(600,380),(92,52),-8,0,360,(250,206,70),-1,cv2.LINE_AA); text(C,'hello',600,378,1.1,(40,40,48),2,cv2.FONT_HERSHEY_SCRIPT_COMPLEX); cv2.fillPoly(C,[np.array([[330,330],[372,420],[288,420]])],(70,160,120),cv2.LINE_AA)
    flipd(stk)(C); lid=slab(4.0,2.7,.32,.10,.10); T=cv2.resize(C,(lid['w'],lid['h'])); q=sheet('lid',lid,np.zeros((lid['h'],lid['w']),np.float32),lambda u,v,d:(x0+u,.2+v,12.98-d),pmat('lid',T,None,.32,.75,coat=.1),8); L=[q,giv(suv(prism('base',[(p-0,q_) for p,q_ in rrect(0,.0,2.7,.24,.2,6)],-4,4,.12,3)),metal('lbase',(176,180,188),.35,.7,.001))]; L[1].data.transform(Matrix.Translation((x0,.2,12.46))@Matrix.Rotation(math.pi/2,4,'Z')); L[1].data.update()
    g=giv(suv(box('gap',(x0,.2,12.74),(3.92,2.62,.05),.0)),M_('black')); L.append(g)
    for a,b in ((-2.9,.34),(-2.2,.22),(-1.6,.34),(2.6,.30)): L.append(giv(suv(box('port',(x0+a,-2.52,12.46),(b,.02,.07),.02,2)),M_('black')))
    for a in (-3.3,3.3): L.append(giv(suv(cyl('foot',(x0+a,-2.0,12.0),(x0+a,-2.0,12.25),.3,16)),M_('dark')))
    own(L,'laptop',.45,1.1)
if dt('pack'):                            # a school backpack lying on its back
    x0=S.SEATS[8]+7.5; q=scan('Jansport_School_Backpack_Blue_Streak',1,(104,62,128),BAGMARK); P=np.array([v.co[:] for v in q.data.vertices]); lo,hi=P.min(0),P.max(0); c=(lo+hi)/2
    q.data.transform(Matrix.Translation((x0,.6,13.52))@Matrix.Diagonal((7.0/(hi[2]-lo[2]),5.6/(hi[0]-lo[0]),3.05/(hi[1]-lo[1]),1))@Matrix(((0,0,1,0),(1,0,0,0),(0,-1,0,0),(0,0,0,1)))@Matrix.Translation(tuple(-c))); q.data.update(); flat_=1; bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(q.data); bm.free(); own([q],'pack',.16)
if dt('fpack'):
    x0=S.B[1]+7; q=scan('Embark_Lunch_Cooler_Blue',1,(222,96,56),[(.74,.83,-.02,.16,.24,.43)]); P=np.array([v.co[:] for v in q.data.vertices]); lo,hi=P.min(0),P.max(0); c=(lo+hi)/2; print('cooler',(hi-lo).round(2)); q.data.transform(Matrix.Translation((x0,.6,1.5))@Matrix.Diagonal((6.1/(hi[0]-lo[0]),5.0/(hi[1]-lo[1]),3.02/(hi[2]-lo[2]),1))@Matrix.Translation(tuple(-c))); q.data.update(); own([q],'fpack',.2)
if dt('bag0'): q=scan('Jansport_School_Backpack_Blue_Streak',.86,(206,74,52),BAGMARK,rot=.16); xf(q,(S.sc(0)+.5,10.6,0)); own([q],'aisle',.16); q['hi']='aisle'      # (Eric: "put a backpack or bag here instead to make the first set of moving feet a surprise")
if dt('plush'): q=scan('Sootheze_Cold_Therapy_Elephant',.95,None,None,rot=-.35); xf(q,(S.sc(3)+2.4,9.6,0)); own([q],'aisle',.09); q['hi']='aisle'
if dt('phones'):
    for i,dx,t_ in ((7,3.9,(220,120,70)),(8,4.6,(60,150,170))): q=scan('Razer_Kraken_Pro_headset_Full_size_Black',.72,t_,None,rot=.5); P=np.array([v.co[:] for v in q.data.vertices]); zz=P[:,2].max(); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<zz*.40],context='VERTS'); bm.to_mesh(q.data); bm.free(); q.data.transform(Matrix.Translation((S.sc(i)-dx,2.7,11.95))@Matrix.Rotation(-.34,4,'X')@Matrix.Translation((0,0,-zz*.40))); q.data.update(); own([q],'aisle',.10); q['hi']='aisle'

# ---------- the carry-on standing in the first aisle: a ribbed hard shell with its zip, lock, spinner wheels, drawn handle and tag
if dt('case'):
    x0=(S.CASE[0]+S.CASE[1])/2; h_=S.CASE[2]; YE=(232,176,44); GOFF['case']=[x0,0,0]
    def mk(g):
        a,b=g['a'],g['b']; h,w=g['h'],g['w']; y,x=np.mgrid[:h,:w].astype(np.float32); C=np.ones((h,w,3),np.float32)*np.array(YE,np.float32)*(1+.02*rn(h,w,90,90,140))[:,:,None]; H=.0022*np.sin((x+y)*.8)*np.sin((x-y)*.8); m=np.clip((2.45-np.abs(a))/.12,0,1)*np.clip((5.35-np.abs(b))/.25,0,1); rb=np.clip(np.cos(a*2*math.pi/.82)*2.2,-1,1); H+=.10*m*rb
        for k in range(26): g_=default_rng(150+k); cx_,cy_,an,ln=g_.uniform(-2.6,2.6),g_.uniform(-5.6,5.6),g_.uniform(-.6,.6),g_.uniform(.2,1.0); dx=(a-cx_)*math.cos(an)+(b-cy_)*math.sin(an); dy=-(a-cx_)*math.sin(an)+(b-cy_)*math.cos(an); q=(np.abs(dx)<ln/2)&(np.abs(dy)<.012); C[q]=np.array(YE)*.80     # travel scuffs
        return C,H
    q=puff('shell_c',x0,(h_+1.15)/2+.05,3.05,(h_-1.15)/2,-1.75,.75,2.0,mk); q.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.33; L=[q]
    def mk2(g): return np.ones((g['h'],g['w'],3),np.float32)*np.array((206,150,34),np.float32),np.zeros((g['h'],g['w']),np.float32)
    q=puff('shell_b',x0,(h_+1.15)/2+.05,3.05,(h_-1.15)/2,-2.62,.75,2.0,mk,step=8); q.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.33
    for v in q.data.vertices: v.co.y=-v.co.y      # (v1246, Eric: "The back edge of the suitcase shouldn't be square") the back shell is the front one turned round
    q.data.flip_normals(); q.data.update(); L.append(q)
    for q_,sg in ((L[0],1),(L[1],-1)):      # each half stops at the zip: where they ran over each other the picture came out speckled black
        bm=bmesh.new(); bm.from_mesh(q_.data); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,.36+.02*sg,0),plane_no=(0,sg,0),clear_outer=True); bm.to_mesh(q_.data); bm.free(); print('shell',q_.name,[round(f([v.co.y for v in q_.data.vertices]),2) for f in (min,max)])
    P=[(x0+a,.36,(h_+1.15)/2+.05+b) for a,b in rrect(0,0,3.06,(h_-1.15)/2,.75,10)]; P.append(P[0]); L.append(giv(suv(tube('zip',[V(p) for p in P],lambda t:.13,8)),M_('black'))); L.append(giv(suv(box('lock',(x0+3.08,.36,9.2),(.12,.42,.8),.08,3)),M_('dark')))
    for a in (-1,1):
        L.append(giv(suv(cyl('tele',(x0+a*1.35,1.9,h_-1),(x0+a*1.35,1.9,h_+7.2),.17,14)),M_('alu')))
        for y_ in (-.95,1.7): L.append(giv(suv(box('hous',(x0+a*2.35,y_,1.05),(.42,.42,.32),.14,3)),M_('dark'))); [L.append(giv(suv(cyl('whl',(x0+a*2.35+e*.12,y_,.46),(x0+a*2.35+e*.40,y_,.46),.46,24)),M_('pad'))) for e in (-1,1)]
    L.append(giv(suv(box('teleh',(x0,1.9,h_+7.4),(1.75,.34,.32),.2,4)),M_('dark'))); L.append(giv(suv(box('btn',(x0,1.85,h_+7.72),(.42,.18,.06),.05,2)),M_('red')))
    P=lp([(x0-1.05,.3,h_-.05),(x0-.85,.3,h_+.38),(x0,.3,h_+.46),(x0+.85,.3,h_+.38),(x0+1.05,.3,h_-.05)],30); L.append(giv(suv(tube('toph',P,lambda t:.17,10,lambda t,a:1+.5*abs(math.cos(a)))),M_('dark')))
    T=np.ones((230,150,3),np.float32)*np.array((206,66,48),np.float32); T=flipd(lambda C:(cv2.rectangle(C,(16,70),(134,206),(244,240,230),-1),cv2.putText(C,'IF LOST',(24,104),cv2.FONT_HERSHEY_DUPLEX,.62,(40,50,80),1,cv2.LINE_AA),cv2.putText(C,'CALL HOME',(20,136),cv2.FONT_HERSHEY_DUPLEX,.50,(40,50,80),1,cv2.LINE_AA),cv2.line(C,(26,164),(124,164),(120,130,150),2),cv2.line(C,(26,186),(100,186),(120,130,150),2),cv2.circle(C,(75,34),14,(60,60,66),-1)))(T)
    q=grid('tag',[[V((x0+1.35+(k/6-.5)*1.05,-1.98-.10*math.sin(r/8*2.6),h_-3.9+r/8*1.7)) for k in range(7)] for r in range(9)],False,[(k/6,r/8) for r in range(9) for k in range(7)]); mod(q,'SOLIDIFY',thickness=.06,offset=0); L.append(giv(smooth(q),pmat('tag',T,None,.5))); L.append(giv(suv(tube('tstr',lp([(x0+1.35,-1.95,h_-2.4),(x0+1.2,-1.6,h_-.9),(x0+.95,-.3,h_+.30)],20),lambda t:.05,6)),M_('dark')))
    own(L,'case',.10,.85)
# ---------- the drinks cart in the second aisle: battered aluminum, two doors with their paddles and louvers, brakes, and what stands on it
if dt('cart'):
    x0=(S.CART[0]+S.CART[1])/2; w_=(S.CART[1]-S.CART[0])/2; h_=S.CART[2]; L=[]; yf=-2.55
    def brushed(h,w,col,seed,ver=True): C=np.ones((h,w,3),np.float32)*np.array(col,np.float32); C*=(1+.035*(rn(h,w,260,1.6,seed) if ver else rn(h,w,1.6,260,seed))+.025*rn(h,w,120,120,seed+1))[:,:,None]; return C
    def panel(n,cx,cz,hx,hz,y,R,wall,col,fn=None,rough=.38,step=8):
        def mk(g):
            C=brushed(g['h'],g['w'],col,abs(hash(n))%900 if 0 else int(cx*7+cz*3)%900); H=np.zeros((g['h'],g['w']),np.float32); 
            if fn: fn(C,H,g['a'],g['b'])
            return C,H
        q=puff(n,cx,cz,hx,hz,y,R,wall,mk,step=step); b=q.data.materials[0].node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=.55; b.inputs['Sheen Weight'].default_value=0; return q
    L.append(panel('body',x0,(h_+1.3)/2,w_,(h_-1.3)/2-.3,yf,.35,9.5,(186,190,198)))
    def door(C,H,a,b):
        m=np.abs(b-7.4)<.95; C[m]=C[m]*0+np.array((34,72,170),np.float32); m2=np.abs(b-7.4+1.22)<.10; C[m2]=(214,60,52)
        d=np.abs(np.maximum(np.abs(a)-2.05,np.abs(b+1.6)-4.6)); H-=.05*np.exp(-(d/.07)**2); H-=.05*((np.maximum(np.abs(a)-2.05,np.abs(b+1.6)-4.6))<0)
        for k in range(5): e=(b-3.9+k*.42); q=(np.abs(a)<1.5); H+=q*(.10*np.exp(-(e/.10)**2)); C[(np.abs(e+.13)<.05)&q]*=.35
        g_=default_rng(77)
        for k in range(18): cx_,cy_,an,ln=g_.uniform(-2.6,2.6),g_.uniform(-9,9),g_.uniform(-.8,.8),g_.uniform(.2,1.3); dx=(a-cx_)*math.cos(an)+(b-cy_)*math.sin(an); dy=-(a-cx_)*math.sin(an)+(b-cy_)*math.cos(an); q=(np.abs(dx)<ln/2)&(np.abs(dy)<.014); C[q]*=.72
    for sx in (-1,1):
        cx_=x0+sx*(w_/2-.05); L.append(panel('door',cx_,12.2,w_/2-.28,9.9,yf-.22,.22,.25,(202,206,213),door,.36,6)); 
        hx_=x0+sx*.62; L.append(giv(suv(box('padp',(hx_,yf-.34,13.4),(.42,.10,1.25),.10,3)),M_('dark'))); L.append(giv(suv(box('padl',(hx_,yf-.52,13.25),(.28,.12,.85),.10,3)),M_('red')))
        for z_ in (4.4,20.0): L.append(giv(suv(cyl('hng',(x0+sx*(w_-.18),yf-.30,z_-.6),(x0+sx*(w_-.18),yf-.30,z_+.6),.15,12)),M_('steel')))
    P=lp([(x0-w_+1.2,yf-.25,22.9),(x0-w_+1.2,yf-.95,22.95),(x0-w_+1.7,yf-1.05,22.95),(x0,yf-1.05,22.95),(x0+w_-1.7,yf-1.05,22.95),(x0+w_-1.2,yf-.95,22.95),(x0+w_-1.2,yf-.25,22.9)],90); L.append(giv(suv(tube('bar',P,lambda t:.24,16)),M_('steel')))
    top=slab(w_+.12,6.85,.8,.18,.55); Ct=brushed(top['h'],top['w'],(176,180,190),321,False); Ht=np.zeros((top['h'],top['w']),np.float32); e_=np.maximum(np.abs(top['a'])-(w_-.35),np.abs(top['b'])-6.35); Ht+=.0*e_; Ct[(np.abs(e_)<.05)]*=.6; q=sheet('topp',top,Ht,lambda u,v,d:(x0+u,4.05+v,h_-d),pmat('topp',Ct,Ht,.42,.5),10); L.append(q)
    for (a,b,c) in ((-w_+1.1,-1.6,'red'),(w_-1.1,-1.6,'dark'),(-w_+1.1,9.2,'dark'),(w_-1.1,9.2,'dark')): L.append(giv(suv(cyl('cast',(x0+a-.32,b,.72),(x0+a+.32,b,.72),.72,28)),M_('pad'))); L.append(giv(suv(cyl('hub',(x0+a-.36,b,.72),(x0+a+.36,b,.72),.32,16)),M_('alu'))); L.append(giv(suv(box('fork',(x0+a,b,1.25),(.46,.40,.36),.08,2)),M_('alu')))
    for k,c in ((-1.0,'red'),(1.0,'label')): L.append(giv(suv(box('ped',(x0+k,yf-.55,1.55),(.62,.42,.10),.06,2)),M_(c if c=='red' else 'steel')))
    own(L,'aisle',.10); [o.__setitem__('hi','aisle') for o in L]; L=[]; GOFF['cups']=[x0,0,h_]
    # on top: paper cups, juice and tomato, a steel pot, cans, napkins
    def cup(a,b,z,n=1):
        for k in range(n):
            q=tubeuv_l('cupp',(a,b,z+k*.34),[(0,.12),(.66,.12),(.70,0),(.76,.02),(.99,2.42),(1.06,2.48),(1.04,2.60),(.95,2.56),(.90,2.42),(.68,.2),(0,.2)],44); h,w=300,900; C=np.ones((h,w,3),np.float32)*np.array((246,245,240),np.float32); u=np.mgrid[:h,:w][1]/w; v=np.mgrid[:h,:w][0]/h; t=.42+.09*np.sin(u*2*math.pi*4); C[(np.abs(v-t)<.035)]=(54,120,196); C[(np.abs(v-t-.07)<.014)]=(222,92,60); L.append(giv(q,pmat('cupm'+str(len(L)),C,.002*rn(h,w,3,3,9),.6)))
    for k in range(2): cup(x0-4.6+2.35*k,8.4,h_)
    cup(x0+.15,8.9,h_,3)
    def carton(a,b,ttl,col,c2,fr):
        W,Hh=1.25,5.0; h,w=int(Hh*110),int(W*2*110); C=np.ones((h,w,3),np.float32)*np.array((250,248,240),np.float32); v=np.mgrid[:h,:w][0]/110.; uu=np.mgrid[:h,:w][1]/110.-W; C[v<1.5+.18*np.sin(uu*2.4)]=col; C[v>4.25]=col
        def art(Q):
            y0=int(h-2.55*110)+0; cv2.circle(Q,(w//2,y0),92,c2,-1,cv2.LINE_AA); cv2.circle(Q,(w//2,y0),80,fr,-1,cv2.LINE_AA)
            for k in range(8): t=k*math.pi/4; cv2.line(Q,(w//2,y0),(int(w//2+78*math.cos(t)),int(y0+78*math.sin(t))),c2,5,cv2.LINE_AA)
            text(Q,ttl,w//2,int(h-3.85*110),1.35,(40,44,60),3); text(Q,'100% JUICE',w//2,int(h-.75*110),.62,(255,255,250),2)
        flipd(art)(C); g=slab(W,Hh/2,.14,.10,2.3); C=cv2.resize(C,(int(W*2*D),int(Hh*D))); F=np.ones((g['h'],g['w'],3),np.float32)*np.array(col,np.float32); oy=(g['h']-C.shape[0])//2; ox=(g['w']-C.shape[1])//2; F[oy:oy+C.shape[0],ox:ox+C.shape[1]]=C
        for s_ in (0,1): F[oy:oy+C.shape[0],(0 if s_==0 else ox+C.shape[1]):(ox if s_==0 else g['w'])]=C[:,(0 if s_==0 else -1)][:,None]
        L.append(sheet('cart_n',g,np.zeros((g['h'],g['w']),np.float32),lambda p,q,d:(a+p,b-1.2+d,h_+Hh/2+q),pmat('jc'+ttl,F,None,.42,coat=.25),8)); L.append(giv(suv(cyl('jcap',(a+.35,b,h_+Hh-.02),(a+.35,b,h_+Hh+.45),.46,30)),metal('jcapm'+ttl,c2,.4,0,0)))
    carton(x0+2.75,8.9,'ORANGE',(238,132,28),(250,214,120),(244,150,36)); carton(x0+5.05-.6,9.3,'TOMATO',(186,36,40),(248,190,170),(212,54,48)) if 0 else None
    q=scan('Aroma_Stainless_Steel_Milk_Frother_2_Cup',1.05,None,[(.05,.75,-.02,.40,.02,.44)],rot=.35); xf(q,(x0+4.75,8.7,h_)); own([q],'cups',.14)
    for k,(cx_,c1) in enumerate(((-2.4,(246,196,60)),(-.95,(96,60,132)))):
        h,w=260,760; C=np.ones((h,w,3),np.float32)*np.array(c1,np.float32); u=np.mgrid[:h,:w][1]/w; v=np.mgrid[:h,:w][0]/h; C[(np.abs(v-.5)<.17)]=(250,248,240); C[(((u*18)%1-.5)**2*(w/18/90.)**2*4+((v-.5)*h/90.)**2*4)<.62]=(c1[0]*.8,c1[1]*.8,c1[2]*.8); q=tubeuv_l('can',(x0+cx_,5.9+.4*k,h_),[(0,.1),(.62,.1),(.70,0),(.82,.22),(.82,2.35),(.72,2.62),(.68,2.70),(.64,2.62),(0,2.6)],40); L.append(giv(q,pmat(f'can{k}',C,None,.26,.6)))
    for k in range(9): L.append(giv(suv(box('nap',(x0-4.3,5.6,h_+.06+.10*k),(1.15,1.15,.045),.03,1)),metal('nap',(240,240,236),.9,0,.004)))
    own(L,'cups',.14,1.35)
# ---------- the hoodie (Eric: "In no world is there a hoodie that looks like this lol"): cut and sewn like one. Front and back are the same flat pattern, body and sleeves
# in one piece with real shoulders, joined round the edge; it hangs by its neck and hood over the seat's top and falls by itself in the cloth simulation
def hoodie(i):
    from scipy.spatial import Delaunay; from matplotlib.path import Path
    c0=S.sc(i); Zt=27.5; DD=90; hp=lambda q,m=1:[(m*a,b) for a,b in q]
    R_=[(2.35,0),(3.9,-.42),(5.35,-1.05),(6.35,-1.8),(7.75,-3.5),(8.95,-6.1),(9.8,-9.1),(10.25,-11.9),(10.45,-13.3),(8.35,-13.85),(8.05,-12.4),(7.45,-10.2),(6.72,-7.9),(6.28,-6.95),(5.98,-6.45),(5.74,-6.28),(5.56,-6.5),(5.60,-7.4),(5.72,-10.2),(5.70,-12.75),(5.45,-14.0)]
    def dens(q,st=.24):
        o=[]; 
        for a,b in zip(q,q[1:]): n=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/st)); o+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(n)]
        return o+[q[-1]]
    side=dens(R_); hem=dens([(5.45,-14.0),(0,-14.12),(-5.45,-14.0)])[1:-1]; left=[(-a,b) for a,b in side][::-1]
    def layer(dip):
        nk=dens([(-2.35,0),(-1.7,-.55*dip),(-.8,-1.25*dip),(0,-1.5*dip),(.8,-1.25*dip),(1.7,-.55*dip),(2.35,0)],.2)[1:-1]; loop=side+hem+left+nk; P_=Path(loop); g=[]
        for r,y in enumerate(np.arange(-14.0,.0,.215)):
            for x in np.arange(-10.6,10.6,.25): g.append((x+(r%2)*.125,y))
        g=np.array(g); ins=P_.contains_points(g,radius=-.0); g=g[ins]; B_=np.array(loop); dd=np.array([np.min(np.hypot(*(B_-q).T)) for q in g]); g=g[dd>.14]; A=np.vstack([B_,g]); T=Delaunay(A).simplices; cen=A[T].mean(1); T=T[P_.contains_points(cen)]; e=np.max([np.hypot(*(A[T[:,a]]-A[T[:,b]]).T) for a,b in ((0,1),(1,2),(2,0))],0); return A,T[e<.75],len(side)+len(hem)+len(left)
    FA,FT,nb=layer(1.0); BA,BT,_=layer(.25); L=bvh_leather(i)
    def ys(x,z): h=L.ray_cast(V((c0+max(-5.9,min(5.9,x)),-8,min(27.0,z))),V((0,1,0)))[0]; return h.y if h else 3.6
    def place(A,off,amp):
        o=[]
        for x,y in A:
            X=abs(x); sg=1 if x>0 else -1; ss=lambda v:(lambda u:u*u*(3-2*u))(max(0,min(1,v)))      # empty sleeves: swung down and in, hanging in front of the body's sides
            w=ss((X-(5.0+.5*ss((-y-1)/4.8)))/1.5) if y>-6.1 else ((lambda b_:b_+(1-b_)*ss((-6.1-y)/2.6))(ss((X-5.5)/1.5)) if X>5.68+(-6.0-y)*.30 else 0.); a=math.radians(-23)*w; px,py=X-5.9,y+2.6; X2=5.9+px*math.cos(a)-py*math.sin(a); y2=-2.6+py*math.cos(a)+px*math.sin(a)
            x,yy=sg*X2,y2; z=Zt+yy; o.append((c0+x*.985,ys(x,z)-off-1.25*w-amp*(.5+.5*math.sin(x*1.55+.9*math.sin(z*.5)))-.10*fb((x*.8,z*.5,off),2),z))
        return o
    vb=place(BA,.22,.0); vf=place(FA,.62,.28); n=len(vb); idx=np.arange(len(vf)); idx[nb:]+=n-nb; vs=vb+vf[nb:]      # the two share their outer edge, seams sewn
    for q in range(nb): vs[q]=tuple((np.array(vb[q])+np.array(vf[q]))/2)
    F=[tuple(int(k) for k in t[::1]) for t in BT]+[tuple(int(idx[k]) for k in t[::1]) for t in FT]; uvx=np.vstack([BA,FA[nb:]]); uv=np.c_[(uvx[:,0]+10.7)/21.4,(uvx[:,1]+14.6)/14.9]; o=mesh('hoodie_b',vs,F,uv); nbk=len(BT)
    # front faces look at us, back faces at the seat
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if sum(p.normal.y*p.area for p in list(o.data.polygons)[nbk:])>0: o.data.flip_normals()
    for p in list(o.data.polygons)[:nbk]:
        for l in p.loop_indices: uv_=o.data.uv_layers[0].data[l].uv; o.data.uv_layers[0].data[l].uv=(1.03+uv_[0]*.40,uv_[1]*.40)      # the back layer: a corner of the picture
    vg=o.vertex_groups.new(name='pin'); 
    for q,(x,y) in enumerate(uvx):
        w=max(0,1-max(0,abs(x)-2.4)/1.4)*max(0,1-abs(y)/.8) if abs(x)<3.8 else 0
        if w>0: vg.add([q],min(1,w*1.3),'REPLACE')
    CO=seatcol(i); arms=[]
    for ax in (-7,7): b_=box('acol',(c0+ax*1.0,0,14.2),(.85,5.6,.86),.1,2); b_.modifiers.new('c','COLLISION'); b_.collision.cloth_friction=20; arms.append(b_)
    m=o.modifiers.new('cl','CLOTH'); st=m.settings; st.quality=9; st.mass=.32; st.tension_stiffness=18; st.compression_stiffness=14; st.shear_stiffness=5; st.bending_stiffness=.55; st.tension_damping=6; st.compression_damping=6; st.bending_damping=.5; st.air_damping=2.5; st.vertex_group_mass='pin'; st.pin_stiffness=1; st.use_pressure=True; st.uniform_pressure_force=.55; st.shrink_min=-.035; cs=m.collision_settings; cs.distance_min=.07; cs.collision_quality=4; cs.use_self_collision=True; cs.self_distance_min=.06; cs.self_friction=8; m.point_cache.frame_end=80; bpy.context.view_layer.update()
    for f in range(1,81): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); v=np.zeros(len(o.data.vertices)*3); e.data.vertices.foreach_get('co',v); o.modifiers.clear(); o.data.vertices.foreach_set('co',v); o.data.update(); [bpy.data.objects.remove(q) for q in [CO]+arms]; sc.frame_set(1); v=v.reshape(-1,3); print('hoodie x',(v[:,0].min()-c0).round(2),(v[:,0].max()-c0).round(2),'z',v[:,2].min().round(2),v[:,2].max().round(2),'y',v[:,1].min().round(2),flush=True)
    mod(o,'SMOOTH',factor=.35,iterations=2); mod(o,'SUBSURF',levels=1)
    # what is sewn and printed on it
    w,h=int(21.4*DD),int(14.9*DD); GY=(138,142,152); RB=(112,116,128); y,x=np.mgrid[:h,:w].astype(np.float32); y=y/DD-14.6; x=x/DD-10.7; ml=rn(h,w,5,1.2,301); C=np.ones((h,w,3),np.float32)*np.array(GY,np.float32)*(1+.055*ml+.03*rn(h,w,2,2,302)+.025*rn(h,w,120,90,303))[:,:,None]; H=.0025*ml
    def rib(m,ph): r=.5+.5*np.cos(ph*2*math.pi/.15); C[:]=C*(1-m[:,:,None])+m[:,:,None]*np.array(RB,np.float32)*(.70+.38*r)[:,:,None]; H[:]=H*(1-m)+m*.035*r
    m=np.clip((-12.75-y)/.04,0,1)*(np.abs(x)<6.0); rib(m,x); H-=.05*np.exp(-((y+12.72)/.05)**2)*(np.abs(x)<5.9)
    X=np.abs(x); ux,uy=.222,-.975                    # the sleeve runs this way at the cuff
    al=(X-9.12)*ux+(y+12.45)*uy; ac=(X-9.12)*-uy+(y+12.45)*ux; slv=(X>7.0)&(y<-9); m=np.clip((al-.12)/.04,0,1)*slv; rib(m,ac); H-=.05*np.exp(-((al-.09)/.05)**2)*slv
    sx=5.05+.55*np.clip((-y-1.0)/4.8,0,1)**1.5-.42*np.sin(np.clip((-y-1.0)/4.8,0,1)*math.pi); d=np.abs(X-sx)+9*((y>-.95)|(y<-6.0)); line(C,H,d,y,(104,108,120),.05,.06)      # armholes
    zp=np.abs(x); line(C,H,np.abs(zp-.34)+9*(y<-14.1),y,(104,108,120)); z_=(zp<.12); tooth=((y/.085)%1<.55); C[z_&tooth]=(196,200,206); C[z_&~tooth]=(62,66,76); H[z_]+=.03*tooth[z_]; e_=(zp>.12)&(zp<.20); C[e_]*=.72
    Y=y+12.7; t1=(X>.40)&(X<3.9)
    for dd,al_ in ((np.abs(Y-4.1)+9*((X<.40)|(X>2.0)),x),(np.abs(X-3.9)+9*((Y<0)|(Y>1.55)),y)): line(C,H,dd,al_,(104,108,120),.03)
    sl=np.abs((X-2.0)*.802-(4.1-Y)*.597*1.0)+9*((X<2.0)|(X>3.9)|(Y<1.5)|(Y>4.15)); line(C,H,sl,y,(104,108,120),.10,.07); H+=.03*(t1&(Y>0)&(Y<4.1)); C*=(1-.22*np.exp(-(sl/.16)**2))[:,:,None]
    q=(np.abs(x-3.05)<.32)&(np.abs(y+11.35)<.20); C[q]=(196,66,50); H[q]+=.02
    giv(o,pmat('jersey',C.clip(0,255),H,.93,bump=1.3,sheen=.25)); o['sheet']=1; o['sw']=21.4; o['sh']=14.9; out=[o]; BV=bvh(o); fy=lambda X_,Z:(lambda r:r[0].y if r[0] else 3.0)(BV.ray_cast(V((X_,-8,Z)),V((0,1,0))))
    # the hood (v1245, Eric: "The hoody shouldn't have this strange cut in on the hood"): one soft collar of doubled jersey. It crosses over at the zip, climbs both sides of the neck, thick and
    # rolled, and goes back over the seat top; between the two sides the inside of the hood, one unbroken piece of cloth lying on the seat, with its neck tape and label
    P=lp([(c0-1.9,10.4,26.6),(c0-2.35,8.4,27.62),(c0-2.65,6.2,27.80),(c0-2.92,4.1,27.62),(c0-2.86,2.8,26.85),(c0-2.05,1.95,26.0),(c0-1.0,1.55,25.45),(c0+.10,1.35,25.12)],84); h2,w2=700,420; ml=rn(h2,w2,6,1.4,311); C2=np.ones((h2,w2,3),np.float32)*np.array(GY,np.float32)*(1+.055*ml+.03*rn(h2,w2,2,2,312))[:,:,None]
    yy,xx=np.mgrid[:h2,:w2].astype(np.float32); H2=.0025*ml
    for u0 in (.17,.205,.62,.655): dd=np.abs(xx/w2-u0)*4.6; q_=(yy%9)<5.5; C2*=(1-.30*np.exp(-(dd/.03)**2)*q_-.10*np.exp(-(dd/.07)**2))[:,:,None]; H2-=.02*np.exp(-(dd/.05)**2)      # twin rows of stitching along the hood's edge
    for sg in (-1,1):
        Q=[V((c0+(p.x-c0)*(1 if sg<0 else -1),p.y-(.16 if sg>0 else 0)*max(0,min(1,(t/84-.8)/.12)),p.z)) for t,p in enumerate(P)]; sm_1=lambda a,b,t:(lambda u:u*u*(3-2*u))(max(0,min(1,(t-a)/(b-a)))); rf=lambda t:(.56+.30*sm_1(.40,.66,t))*(1-.50*sm_1(.72,1.0,t)); o=tube('hroll',Q,rf,44,lambda t,a:(.66+.34*abs(math.cos(a-.5-.7*t)))*(1+.13*math.sin(a*2+t*5+sg)*sm_1(.3,.6,t)+(.06+.14*sm_1(.35,.6,t))*fb((math.cos(a)*1.1,math.sin(a)*1.1,t*5+sg*3),3))); mod(o,'SMOOTH',factor=.45,iterations=4); out.append(tubeuv(giv(smooth(suv(o)),pmat('hr'+str(sg),C2,H2,.93,bump=1.3,sheen=.25)),4.6,10.5))
        D_=lp([(c0+sg*.95,.86,25.55),(c0+sg*.98,.42,25.35),(c0+sg*.98,.42,24.85),(c0+sg*.94,min(.9,fy(c0+sg*.9,23.6)-.12),23.7),(c0+sg*.92,fy(c0+sg*.9,22.8)-.12,22.9),(c0+sg*.80,fy(c0+sg*.8,21.4)-.12,21.5-(sg>0)*.6)],40); out.append(giv(suv(tube('dstr',D_,lambda t:.095,9)),metal('dstr',(226,226,220),.9,0,.02,50))); e=D_[-1]; out.append(giv(suv(cyl('dtip',tuple(e),(e.x,e.y,e.z-.42),.105,10)),M_('steel'))); out.append(giv(suv(tube('eye',[V((c0+sg*.95+.15*math.cos(a),.80,25.55+.15*math.sin(a))) for a in np.linspace(0,2*math.pi,18)],lambda t:.045,6)),M_('steel')))
    def seatz(X_,Y): h=L.ray_cast(V((c0+X_,Y,34)),V((0,0,-1)))[0]; return h.z if h else 27.6
    NR,NC=46,34; path=[]                       # the lining: up the front of the headrest, over the top, down behind
    for r in range(NR):
        t=r/(NR-1); row=[]
        for k in range(NC):
            q_=k/(NC-1)*2-1; X_=q_*((2.95-.35*min(1,max(0,(t-.55)/.3))) if t>.35 else 1.0+1.95*(t/.35)**.7); sag=.10*math.sin(q_*5+t*6)*(1-q_*q_)+.05*fb((q_*3,t*5,1.),2)
            if t<.62: z=24.55+t/.62*2.95; y=ys(X_*.98,min(z,26.9))-.24-.50*(1-min(1,t/.55))**.5-.5*max(0,abs(q_)-.55)**2-sag*.5
            else:
                u=(t-.62)/.38; y0=ys(X_*.98,26.9)-.24; y=y0+u*5.2; zt=seatz(X_,max(y,4.4)); z=27.5+(max(zt+.16,27.5)-27.5)*min(1,u*3.2) if y<4.6 else zt+.16; z=min(z,28.12)-.10*q_**6
            row.append(V((c0+X_,y,z)))
        path.append(row)
    o=grid('lining',path,False,[(k/(NC-1),r/(NR-1)) for r in range(NR) for k in range(NC)]); mod(o,'SMOOTH',factor=.5,iterations=6); h3,w3=1100,760; ml=rn(h3,w3,6,1.4,331); C3=np.ones((h3,w3,3),np.float32)*np.array((112,116,127),np.float32)*(1+.05*ml+.03*rn(h3,w3,2,2,332))[:,:,None]; yy,xx=np.mgrid[:h3,:w3].astype(np.float32); vv=yy/h3; uu=xx/w3; H3=.0025*ml
    tp=np.abs(vv-(.50+.05*(2*uu-1)**2)); m=np.clip((.018-tp)/.002,0,1)[:,:,None]; hb_=(((xx+np.abs((yy%26)-13)*1.0)%18)<9)[:,:,None]; C3=C3*(1-m)+m*np.where(hb_,(86,90,102),(70,74,86)); H3+=.03*m[:,:,0]
    m=((np.abs(uu-.5)<.085)&(np.abs(vv-.435)<.036)); C3[m]=(236,236,230); q_=((np.abs(uu-.5)<.055)&(np.abs(vv-.445)<.004))|((np.abs(uu-.5)<.035)&(np.abs(vv-.425)<.003)); C3[q_]=(196,66,50); H3[m]+=.02
    out.append(giv(smooth(suv(o)),pmat('hl',C3.clip(0,255),H3,.94,bump=1.2,sheen=.2))); o['sheet']=1; o['sw']=5.9; o['sh']=8.2
    z=22.4; out.append(giv(suv(box('zpl',(c0,fy(c0,z)-.09,z),(.13,.05,.20),.04,3)),M_('steel'))); out.append(giv(suv(box('zpl2',(c0,fy(c0,z-.45)-.10,z-.45),(.08,.03,.30),.03,3)),M_('steel'))); return out
def bvh_leather(i): o=seatcol(i); b=BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons]); bpy.data.objects.remove(o); return b
if dt('hoodie'):
    q=hoodie(3); own(q,'hood',.4); q[0]['thin']=.10
    for o in q: o['hi']='hood'
W='/home/claude/work/pl/'
