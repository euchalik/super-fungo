"""the machine's own paint, flattened out of Eric's photos -> work/cs/out/*.png"""
import cv2,numpy as np,math
from PIL import Image,ImageOps
U='/mnt/user-data/uploads/'; O='/home/claude/work/cs/out/'; ld=lambda f:cv2.cvtColor(np.array(ImageOps.exif_transpose(Image.open(U+f)).convert('RGB')),cv2.COLOR_RGB2BGR)
A=ld('26cbd16d-IMG_4706.jpeg'); B=ld('d9806c9d-IMG_4702.jpeg'); C=ld('cea36bd9-IMG_4700.jpeg'); D=ld('5f2c32a1-IMG_4705.jpeg'); E=ld('a1a458f5-IMG_4704.jpeg'); G=ld('e425d5a1-IMG_4701.jpeg')
def warp(im,q,w,h,border=cv2.BORDER_REPLICATE): M=cv2.getPerspectiveTransform(np.float32(q),np.float32([[0,0],[w,0],[w,h],[0,h]])); return cv2.warpPerspective(im,M,(w,h),flags=cv2.INTER_AREA,borderMode=border),M
def lines(im,L,t):
    m=np.zeros(im.shape[:2],np.uint8); [cv2.line(m,a,b,255,t) for a,b in L]; return cv2.inpaint(im,m,5,cv2.INPAINT_TELEA)
# ---- a rounding board
w,h=1440,800; q=[(925,145),(2060,-149),(2060,566),(925,745)]; b,M=warp(A,q,w,h); pts=np.float32([(890,245),(925,222),(960,200),(1010,183),(1060,150),(1110,103),(1150,75),(1200,50),(1240,44),(1262,20),(1280,-2),(1340,-70),(1500,-70)]).reshape(-1,1,2); p=cv2.perspectiveTransform(pts,M)[:,0]; al=np.zeros((h,w),np.uint8); cx=w//2
pl=[(0,h)]+[(0,float(p[1][1]))]+[tuple(v) for v in p[1:]]+[(cx,0),(cx,h)]; cv2.fillPoly(al,[np.int32(pl)],255); al[:,cx:]=al[:,:cx][:,::-1]
mir=b[:,::-1].copy(); yy,xx=np.mgrid[0:h,0:w]; inv=cv2.perspectiveTransform(np.float32(np.stack([xx,yy],-1)).reshape(-1,1,2),np.linalg.inv(M)).reshape(h,w,2); use=((inv[...,1]<6)|((yy<h*.31)&(xx>cx))).astype(np.float32); use=np.where(xx>cx,use,0).astype(np.float32); use=cv2.GaussianBlur(use,(0,0),5)[...,None]; b=(b*(1-use)+mir*use).astype(np.uint8)
# the valance: cut along the pleats (below it, the dark of the ceiling): found by brightness
bl=cv2.GaussianBlur(b,(0,0),1.5).astype(int); br=bl.max(2); sat=bl.max(2)-bl.min(2)
for x in range(w):
    col=br[int(h*.80):,x]; bad=np.nonzero(col<118)[0]; y=int(h*.80)+(bad[0]-2 if len(bad) else len(col)); al[y:,x]=0
al=cv2.medianBlur(al,9); _c=cv2.morphologyEx(al[int(h*.78):],cv2.MORPH_CLOSE,np.ones((1,61),np.uint8),borderType=cv2.BORDER_REPLICATE); al[int(h*.78):]=_c; al=cv2.medianBlur(al,7); i=cv2.distanceTransformWithLabels((al==0).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)[1]; lab=np.zeros(i.max()+1,int); zy,zx=np.nonzero(al>0); lab[i[zy,zx]]=zy*w+zx; f=b.reshape(-1,3)[lab[i]]; b=np.where((al>0)[...,None],b,f); cv2.imwrite(O+'board.png',np.dstack([b,cv2.GaussianBlur(al,(0,0),.8)]))
# ---- the shield
P=[(998,457),(1040,483),(1080,507),(1127,547),(1167,600),(1180,667),(1187,740),(1203,793),(1193,873),(1210,913),(1187,980),(1140,1013),(1120,1067),(1067,1095),(1020,1073),(980,1030),(960,967),(923,900),(910,820),(900,740),(917,687),(913,600),(940,567),(930,507),(947,470)]; m=np.zeros(B.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32(P)],255); m=cv2.erode(m,np.ones((5,5))); qs=[(880,500),(1222,385),(1222,1055),(880,1170)]; sh,_=warp(B,qs,500,670); m,_=warp(m,qs,500,670); s=np.dstack([sh,cv2.GaussianBlur(m,(0,0),1.5)]); cv2.imwrite(O+'shield.png',s)
# ---- the drum's panels: tiger, sailboat
t,_=warp(C,[(1026,388),(1268,392),(1268,738),(1026,738)],480,680); t=lines(t,[((412,0),(396,680))],22); d=lines(D,[((1998,400),(2240,792)),((1957,430),(1950,900))],13); v,_=warp(d,[(1942,432),(2226,436),(2232,800),(1940,800)],480,680)
cv2.imwrite(O+'drum.png',np.hstack([t,v])); lo,_=warp(d,[(1942,780),(2226,780),(2230,880),(1942,876)],480,160); cv2.imwrite(O+'drumlow.png',lo)
# ---- planks
k,_=warp(G,[(1560,1500),(2060,1500),(2060,1740),(1560,1740)],512,384); g=k.astype(np.float32); g=g/cv2.GaussianBlur(g,(0,0),70)*g.mean((0,1)); g=np.clip(g,0,255).astype(np.uint8); g=np.hstack([g,g[:,::-1]]); g=np.vstack([g,g[::-1]]); cv2.imwrite(O+'deck.png',g)
# ---- the daisy tub
u,_=warp(E,[(1372,962),(1712,966),(1700,1222),(1372,1224)],700,360); l,_=warp(E,[(1372,1236),(1635,1236),(1635,1440),(1372,1450)],700,300); u=np.vstack([u,l]); cv2.imwrite(O+'tub.png',np.hstack([u,u[:,::-1]]))
# ---- horses of other colors: the coat and mane repainted, the trappings turned, all the old shine kept
import sys; sys.path.insert(0,'.')
hb=cv2.imread(O+'tx_horse.png'); H,W=hb.shape[:2]
from carve import horse,ST
s=horse(); s.frame([p['poly'] for p in s.parts]); kx=W/(s.x1-s.ox); ky=H/(s.y1-s.oy); px=lambda P:np.int32((np.array(P,float)/s.per-[s.ox,s.oy])*[kx,ky]); tr=np.zeros((H,W),np.uint8)
for pl_ in [s.rel[0][0],s.rel[1][0],s.rel[2][0],[(1105,135),(1160,120),(1195,150),(1190,190),(1350,290),(1325,328),(1260,290),(1190,235),(1170,210),(1160,290),(1200,350),(1180,345),(1140,270),(1145,190)]]: cv2.fillPoly(tr,[px(pl_)],255)
mn=np.zeros((H,W),np.uint8); cv2.fillPoly(mn,[px(s.rel[3][0])],255); cv2.fillPoly(mn,[px([(1183,95),(1188,70),(1215,50),(1258,58),(1300,87),(1306,112),(1260,80),(1225,110),(1215,165),(1185,120)])],255); cv2.fillPoly(mn,[px(s.parts[5]['poly'])],255)
hsv=cv2.cvtColor(hb,cv2.COLOR_BGR2HSV).astype(np.float32); V=hsv[...,2]/255; S=hsv[...,1]/255; ta=cv2.GaussianBlur(tr,(0,0),1.5)/255.; ma=cv2.GaussianBlur(mn,(0,0),1.5)/255.*np.clip((.62-V)/.2,0,1); ct=(1-ta)*(1-ma)*np.clip((.34-S)/.12,0,1); ct=cv2.GaussianBlur(ct.astype(np.float32),(0,0),1.); hoof=np.clip((.60-V)/.1,0,1)
kp=np.zeros((H,W),np.uint8)
for p_ in ([(262,735),(300,676),(600,690),(790,662),(895,630),(885,662),(840,672),(792,694),(770,740),(700,722),(640,737),(560,782),(480,794),(385,784),(300,770)],s.rel[1][0],[(360,770),(330,815),(355,850),(300,900),(205,960),(190,930),(240,870),(330,790)]): cv2.fillPoly(kp,[px(p_)],255)
ka=1-cv2.GaussianBlur(kp,(0,0),1.5)/255.
for n,co,mc,dh in(('palomino',(.86,.62,.33),(.93,.86,.70),174),('bay',(.52,.24,.13),(.13,.10,.09),144),('black',(.17,.165,.19),(.30,.28,.30),0)):
    L=np.clip(V/.80,0,1.25); sp=np.clip((V-.86)/.12,0,1)[...,None]; coat=np.array(co[::-1])*((L**1.5)[...,None]); coat=coat*(1-sp*.55)+sp*.55*np.array([.9,.93,1.]); Lm=np.clip(V/.42,0,1.6)[...,None]; mane=np.array(mc[::-1])*(.25+.75*Lm); q=hsv.copy(); q[...,0]=(q[...,0]+dh/2)%180; q[...,1]*=.80 if dh else 1; tp=cv2.cvtColor(q.astype(np.uint8),cv2.COLOR_HSV2BGR)/255.; base=hb/255.; brown=((hsv[...,0]<14)&(S>.25)&(V<.75)); 
    k=(ta*ka)[...,None]; o=base*(1-k)+tp*k; o=o*(1-ct[...,None])+coat*ct[...,None]; o=o*(1-ma[...,None])+mane*ma[...,None]; cv2.imwrite(O+f'tx_horse_{n}.png',(np.clip(o,0,1)*255).astype(np.uint8))
