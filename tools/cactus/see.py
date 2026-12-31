"""python3.13 see.py name:args,... out H : a look at the plants, side by side, in the level's own sun"""
import sys; from flora import *; import bpy, mathutils; from lit import ob,cam,shot
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True)
def sunny(sc=1.):
    w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.50,.66,1.0,1); b.inputs[1].default_value=.62*sc
    l=bpy.data.lights.new('S','SUN'); l.energy=4.3*sc; l.color=(1,.84,.62); l.angle=math.radians(1.2); o=bpy.data.objects.new('S',l); o.rotation_euler=mathutils.Vector((.62,.42,-.62)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
SUN=nrm(np.array([-.62,-.42,.62]))
def toward(m,N):      # thin things glow with the light that goes through them: they take it as if they faced it
    return nrm(N*.35+SUN*.65+[0,0,.12]) if m in('spine','leafk','petal','grass','horn') else N
def dish(o,name,t=(0,0,0)):
    n=0
    for m,l in o.items():
        for i,q in enumerate(l):
            pass
        P=[];F=[];N=[];C=[];b=0
        for q in l: P.append(q['P']+np.array(t));F.append(q['F']+b);N.append(q['N']);C.append(q['C']); b+=len(q['P'])
        P,F,N,C=map(np.vstack,(P,F,N,C)); N=toward(m,N); n+=len(F); ob(name+m,Part(P,F,C),'wall',N)
    return n
if __name__=='__main__':
    fresh(); x=0.; H=0
    for e in sys.argv[1].split(';'):
        o=eval(e); o=o[0] if isinstance(o,tuple) else o; Q=np.vstack([q['P'] for l in o.values() for q in l]); w=Q[:,0].min(),Q[:,0].max(); n=dish(o,e[:20],(x-w[0],0,0)); print(e,'tris',n,'w',round(w[1]-w[0],1),'h',round(Q[:,2].max(),1)); x+=w[1]-w[0]+.8; H=max(H,Q[:,2].max())
    g=Part([[-80,-60,0],[200,-60,0],[200,90,0],[-80,90,0]],[[0,1,2],[0,2,3]],np.tile([.66,.58,.46],(4,1))); ob('g',g,'wall',np.tile([0,0,1.],(4,1))); sunny(); W=max(x,H*1.0); cam((x/2,-60,H*.5+9),(x/2,0,H*.46),1500,int(1500*max(.45,min(1.1,(H+1.5)/x))),2*math.degrees(math.atan(max((H+1.5)/2,x/2*max(.45,min(1.1,(H+1.5)/x)))/61))); shot(sys.argv[2],24)
