# tattoo.py : (v1252, Eric: "Add a ankle tattoo of the name Monica but the M is a skull") blackletter ink, the skull standing in as the M: two round lobes with a dip between
# them are its arches, cheekbones and jaw its legs. -> work/tat/tat.webp (ink in alpha; shader puts it on the front of one ankle)
import numpy as np,cv2,base64
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
W='/home/claude/work/tat/'; f=TTFont(W+'pk/package/files/pirata-one-latin-400-normal.woff2'); f.flavor=None; f.save(W+'p.ttf')
S=4; w,h=640*S,232*S; im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im)
fo=ImageFont.truetype(W+'p.ttf',212*S); base=182*S; x0=186*S; d.text((x0,base),'onica',font=fo,fill=255,anchor='ls'); print('text ends',d.textbbox((x0,base),'onica',font=fo,anchor='ls')[2]/S)
# the skull-M, drawn in a 170 x 170 box
def P(pts): return [((x+8)*S,(y+16)*S) for x,y in pts]
def bez(ps,n=24):
    out=[]
    for i in range(0,len(ps)-1,3):
        a,b,c,e=[np.array(q,float) for q in ps[i:i+4]]
        for t in np.linspace(0,1,n,endpoint=False): out.append(tuple(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+e*t**3))
    return out
def cr(ps,n=10):
    out=[]
    for i in range(len(ps)-1):
        a,b,c,e=[np.array(ps[min(len(ps)-1,max(0,k))],float) for k in (i-1,i,i+1,i+2)]
        for t in np.linspace(0,1,n,endpoint=False): out.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3)))
    return out
half=[(85,34),(76,16),(60,4),(40,1),(20,9),(7,26),(3,48),(7,68),(14,82),(12,96),(16,108),(27,115)]; leg=[(27,115),(26,135),(20,152),(6,170)]; leg2=[(6,170),(24,169),(40,163),(50,150)]
L=cr(half)+cr(leg)+cr(leg2)+[(52,140),(58,148),(85,150)]; R=[(170-x,y) for x,y in L][::-1]; d.polygon(P(L+[(85,150)]+R),fill=255)
def cut(pts): d.polygon(P(pts),fill=0)
def ink(pts): d.polygon(P(pts),fill=255)
# hollowed: bone is bare skin inside a heavy line; the sockets, the nose and the gaps between the teeth are ink, and the two legs of the M stay solid
from PIL import ImageFilter
inner=cr([(85,54),(76,33),(60,18),(41,15),(25,22),(17,34),(14,50),(17,68),(25,84),(24,97),(30,106),(44,112),(54,118),(56,134),(66,139),(85,140)])
cut(inner+[(170-x,y) for x,y in inner][::-1])
eye=cr([(29,62),(33,48),(46,43),(61,48),(73,60),(75,72),(67,83),(51,87),(36,81),(29,62)]); ink(eye); ink([(170-x,y) for x,y in eye])
nose=cr([(83,78),(77,88),(73,97),(77,102),(83,98),(83,78)]); ink(nose); ink([(170-x,y) for x,y in nose])
for x in (62,71,80,90,99,108): d.line(P([(x,116),(x,140)]),fill=255,width=int(4.2*S))
d.line(P([(52,116),(70,120),(85,121),(100,120),(118,116)]),fill=255,width=int(4.6*S)); d.line(P([(56,129),(114,129)]),fill=255,width=int(2.6*S))
d.line(P([(85,40),(81,52),(88,58),(84,68)]),fill=255,width=int(4*S))
for k in (0,1,2): d.line(P([(20+3*k,70-9*k),(27+3*k,72-10*k)]),fill=255,width=int(2.6*S)); d.line(P([(150-3*k,70-9*k),(143-3*k,72-10*k)]),fill=255,width=int(2.6*S))
# a swash under it, thin
sw=bez([(170,204),(270,190),(380,214),(560,194)],60); d.line([(x*S,y*S) for x,y in sw],fill=230,width=int(3.4*S))
a=np.array(im).astype(np.float32); a=cv2.GaussianBlur(a,(0,0),2.2); a=cv2.resize(a,(640,232),interpolation=cv2.INTER_AREA)/255
rng=np.random.default_rng(4); n=cv2.GaussianBlur(rng.normal(0,1,a.shape).astype(np.float32),(0,0),5); n/=n.std(); a=a*(.90+.05*n).clip(.72,1)
o=np.zeros((232,640,4),np.uint8); o[...,:3]=(74,52,40); o[...,3]=(a*255).clip(0,255); cv2.imwrite(W+'tat.png',o); cv2.imwrite(W+'tat.webp',o,[cv2.IMWRITE_WEBP_QUALITY,90])
sk=np.full((232,640,3),(150,178,226),np.float32); al=o[...,3:]/255.; cv2.imwrite('/tmp/tat.jpg',(sk*(1-al)+np.array([74,52,40.])*al).repeat(2,0).repeat(2,1))
