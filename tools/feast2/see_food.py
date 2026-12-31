import sys; from lit import *; import food as FD, lit, time
KIND.update(glazed=(1,1,1,.3,0),roll=(1,1,1,.72,0),butter=(1,1,1,.4,0),wicker=(1,1,1,.7,0),linen=(1,1,1,.9,0),china=(1,1,1,.22,0),stone=(1,1,1,.35,0),jelly=(1,1,1,.22,0),berry=(1,1,1,.4,0),herb=(1,1,1,.6,0),stem=(1,1,1,.8,0),zest=(1,1,1,.5,0),mash=(1,1,1,.7,0),mash2=(1,1,1,.7,0),melt=(1,1,1,.12,0),skin=(1,1,1,.42,0),bone=(1,1,1,.6,0),crumb=(1,1,1,.85,0),twine=(1,1,1,.9,0),spud=(1,1,1,.6,0),fruit=(1,1,1,.4,0),silver=(1,1,1,.18,1),brass=(1,1,1,.25,1),wax=(1,1,1,.5,0),flame=(1,1,1,.5,0),meat=(1,1,1,.6,0),gravyt=(1,1,1,.25,0),gravy=(1,1,1,.3,0),pumpkin=(1,1,1,.45,0),corn=(1,1,1,.45,0),husk=(1,1,1,.8,0),fleaf=(1,1,1,.7,0),custard=(1,1,1,.45,0),board=(1,1,1,.6,0),wine=(1,1,1,.1,0),water=(1,1,1,.05,0),votive=(1,1,1,.3,0)); EMIT.update(flame=8.,votive=.9)
SSS=dict(jelly=(.35,(1,.12,.10)),mash=(.3,(1,.8,.5)),mash2=(.3,(1,.8,.5)),roll=(.12,(1,.6,.3)),butter=(.3,(1,.7,.2)),wax=(.4,(1,.6,.3)),fruit=(.15,(1,.4,.1)),corn=(.15,(1,.6,.1)),skin=(.08,(1,.4,.15)))
def go(want,out,row=16.,H=6.5):
    fresh(); x=0; r=0; L=[]
    for k in want:
        t0=time.time(); d=FD.DISH[k][0]() if k in FD.DISH else getattr(FD,k)(); j=d.join(); P=np.vstack([v[0] for v in j.values()]); a,b=P[:,0].min(),P[:,0].max(); n=sum(len(v[3]) for v in j.values()); print(k,'tris',n,'x',round(a,1),round(b,1),'top',round(P[:,2].max(),1),round(time.time()-t0),'s',flush=True)
        if x and x+b-a>row*2: x=0; r+=1
        L.append((k,j,x-a,r)); x+=b-a+1.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for k,j,dx,r in L:
        for m,(P,N,C,F) in j.items():
            q=Part(P+[dx,0,-r*(H+1.2)],F,C); o=ob(k+m,q,m,N); b=o.data.materials[0].node_tree.nodes['Principled BSDF']
            if m in SSS and b.inputs['Subsurface Weight'].default_value==0: b.inputs['Subsurface Weight'].default_value=SSS[m][0]; b.inputs['Subsurface Radius'].default_value=SSS[m][1]; b.inputs['Subsurface Scale'].default_value=.5
    for i in range(r+1): p=box(60,9,.05).xf(t=(20,5,-i*(H+1.2)-.05)); p.C[:]=(.90,.88,.85); ob('f%d'%i,p,'quartz')
    w=row*2.05; HH=(r+1)*(H+1.2); area(w*.2,-14,HH*.4+8,16,6,2600,(1,.86,.66),(.1,.8,-.6)); area(w*1.1,-16,4,6,18,900,(.55,.68,1),(-.7,1,0)); area(w*.5,16,8,30,3,1700,(1,.80,.52),(0,-1,-.35)); wd=bpy.data.worlds.new('W'); bpy.context.scene.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.8,.78,.8,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.28
    c=-(r*(H+1.2))/2+H*.42; cam((w/2,-60,c+4),(w/2,0,c),1500,int(1500*HH/w),2*math.degrees(math.atan(HH/2/60))); shot(out,40,0.)
if __name__=='__main__': go(sys.argv[2:],sys.argv[1])
