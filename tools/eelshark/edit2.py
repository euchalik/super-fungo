s=open('moray.py').read()
a=s.index("# ---- body: rings;"); b=s.index("# ---- teeth:")
NEW=open('body_block.txt').read()
s=s[:a]+NEW+s[b:]
s=s.replace("UTE=(TV[:NUT],[f for f in TF if f[0]<NUT],np.array(TC[:NUT]))\nJTE=(TV[NUT:]-0,[tuple(i-NUT for i in f) for f in TF if f[0]>=NUT],np.array(TC[NUT:]))",
"UTE=(TV[:NUT],[f for f in TF if f[0]<NUT],np.array(TC[:NUT]),np.zeros(NUT))\nJTE=(TV[NUT:],[tuple(i-NUT for i in f) for f in TF if f[0]>=NUT],np.array(TC[NUT:]),np.ones(len(TV)-NUT))")
s=s.replace("JT.append((np.array([x+0.004,mz-0.002,s*w*0.95]),[0.15,1,0],0.0016,L*0.9))","JT.append((np.array([x+0.004,mz-0.004,s*w*0.86]),[0.15,1,0],0.0016,L*0.85))")
s=s.replace("UT.append((np.array([x,mz+0.003,s*w]),[0.15,-1,0],0.0018,L))","UT.append((np.array([x,mz+0.004,s*w*0.9]),[0.15,-1,0],0.0018,L*0.85))")
s=s.replace("NOS=(np.array(NV),NF,np.array(NC))","NOS=(np.array(NV),NF,np.array(NC),np.zeros(len(NV)))")
s=s.replace("def mk(name,V,F,C):","def mk(name,V,F,C,W=None):")
s=s.replace("    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)",
"""    if W is not None:
        uvl=me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices: uvl.data[li].uv=(W[me.loops[li].vertex_index],0)
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)""")
s=s.replace("""def join(parts):
    V=[];F=[];C=[];o=0
    for v,f,c in parts: V.append(np.asarray(v)); F+=[tuple(i+o for i in ff) for ff in f]; C.append(np.asarray(c)); o+=len(v)
    return np.vstack(V),F,np.vstack(C)""","""def join(parts):
    V=[];F=[];C=[];Wt=[];o=0
    for p in parts:
        v,f,c=p[:3]; w=p[3] if len(p)>3 else np.zeros(len(v))
        V.append(np.asarray(v)); F+=[tuple(i+o for i in ff) for ff in f]; C.append(np.asarray(c)); Wt.append(np.asarray(w)); o+=len(v)
    return np.vstack(V),F,np.vstack(C),np.concatenate(Wt)""")
s=s.replace("obs={'body':mk(SP+'_body',*join([BODY,UTE,NOS])),'jaw':mk(SP+'_jaw',*join([JAW,JTE])),","obs={'body':mk(SP+'_body',*join([BODY,UTE,JTE,NOS])),")
s=s.replace("""    out[k]=dict(pos=P.tolist(),nrm=N.tolist(),col=C.tolist(),idx=I.tolist())""","""    W_=np.zeros(len(P))
    if me.uv_layers:
        for l in me.loops: W_[l.vertex_index]=me.uv_layers[0].data[l.index].uv[0]
    out[k]=dict(pos=P.tolist(),nrm=N.tolist(),col=C.tolist(),idx=I.tolist(),w=W_.tolist())""")
open('moray.py','w').write(s); print('jaw' in s and "JAW" in s)
