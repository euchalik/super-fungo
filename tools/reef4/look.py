import sys; from kit import *; import lookb, cv2; from PIL import Image
def items(o,t=(0,0,0),M=np.eye(3)): return [(q['P']@M.T+np.array(t,float),q['N']@M.T,q['F'],q['C'],q['UV'],'cut' if m=='cut' else None,m) for m,l in o.items() for q in l]
K=[lambda:staghorn(1.9,1),lambda:table(2.6,2.,2.4,1),lambda:dome(1.7,1.4,1),lambda:dome(1.5,1.5,2,(.35,.72,.55),(.2,.3,.3),'star'),lambda:fingers(1.3,2.4,1),lambda:tubes(3.,1),lambda:barrel_(1.3,2.3,1),lambda:fan(3.4,0),lambda:soft(3.2,1),lambda:anemone(1.35,1),lambda:plates(1.8,1),lambda:leather(1.4,1.5,1),lambda:feather(1.5,1),lambda:weed(1.8,1),lambda:blades(1.8,1),lambda:star(1.,1),lambda:clam()['front']]
if __name__=='__main__':
    L=[]; 
    for i,f in enumerate(K):
        o=f(); print(i,sum(len(q['F']) for l in o.values() for q in l)); z=2.5 if i==1 else 0; L+=items(o,((i%6)*5.2,0,-(i//6)*5.0+z))
    # cut-outs need see-through: a material of their own
    import bpy; src=open('lookb.py').read().replace("me.materials.append(M)","t.links.new(T.outputs[1],b.inputs['Alpha']) if tex=='cut' else 0; me.materials.append(M)").replace("O+'sk_%s.png'%tex","(O+'cutw.png' if tex=='cut' else O+'sk_%s.png'%tex)"); q=cv2.imread('/home/claude/work/rf/cut.png',-1).astype(float); l=q[...,2:3]; cv2.imwrite('/home/claude/work/rf/cutw.png',np.dstack([l,l,l,q[...,3]]).astype(np.uint8)); ns={'__name__':'x'}; exec(src,ns); ns['go'](L,'/tmp/k.png',(13,-52,4),(13,0,-3.6),36,(1500,800),24)
