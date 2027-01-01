"""THE CAROUSEL'S ANIMALS (v1286, Eric: "I want improved quality animals that are hand crafted wood. It's old and classic"). From Eric's own photos of the old machine: each figure's
outline traced by hand, blown up into a round solid part by part (body, near and far legs, mane and trappings raised), and the real antique paint laid on it from the same photo.
python3.13 carve.py [name] -> work/cs/out/an.pkl, tx_<name>.png"""
import sys,math,pickle,os,numpy as np,cv2
sys.path.insert(0,'/home/claude/super-fungo/tools/feast2'); from sdf import solid as SOL, smin
from scipy.ndimage import gaussian_filter as GF, map_coordinates as MC, distance_transform_edt as EDT
from PIL import Image,ImageOps
UP='/mnt/user-data/uploads/'; O='/home/claude/work/cs/out/'; FR=2576/1500
F_={'p3':'5f2c32a1-IMG_4705.jpeg','p7':'e425d5a1-IMG_4701.jpeg'}
def photo(k):
    if k=='p4':
        import glob; L=[f for f in sorted(glob.glob(UP+'*')) if f.lower().endswith(('jpg','jpeg'))]
        for f in L:
            if 'IMG_4704' in f or 'IMG_4703' in f: return np.array(ImageOps.exif_transpose(Image.open(f)).convert('RGB'))
    return np.array(ImageOps.exif_transpose(Image.open(UP+F_[k])).convert('RGB'))
def inflate(m):      # -lap u = 2 inside, 0 on the edge: sqrt(u) is a perfect half-round over any bar
    import scipy.sparse as sp; from scipy.sparse.linalg import spsolve
    h,w=m.shape; ix=-np.ones(m.shape,int); ys,xs=np.nonzero(m); ix[ys,xs]=np.arange(len(ys)); n=len(ys); R=[np.arange(n)];C=[np.arange(n)];V=[np.full(n,4.)]
    for dy,dx in((1,0),(-1,0),(0,1),(0,-1)): y,x=ys+dy,xs+dx; ok=(y>=0)&(y<h)&(x>=0)&(x<w); j=np.full(n,-1); j[ok]=ix[y[ok],x[ok]]; g=j>=0; R.append(np.arange(n)[g]); C.append(j[g]); V.append(np.full(g.sum(),-1.))
    u=np.zeros(m.shape); u[ys,xs]=spsolve(sp.csr_matrix((np.concatenate(V),(np.concatenate(R),np.concatenate(C))),shape=(n,n)).tocsc(),np.full(n,2.)); return u
ST=.05      # tiles per cell of the working picture
class Fig:
    def __init__(s,name,ph,x0,y0,gs,per,ext=(0,0,0,0)):
        s.n=name; s.ph,s.x0,s.y0,s.gs,s.per=ph,x0,y0,gs,per; s.parts=[]; s.rel=[]; s.ext=ext      # per: grid pixels to a tile
    def mask(s,poly,blur=1.2):
        P=np.array(poly,float)/s.per; W,H=s.W,s.H; im=np.zeros((H*4,W*4),np.uint8); q=((P-[s.ox,s.oy])/ST*4).astype(np.int32); cv2.fillPoly(im,[q],255); a=cv2.GaussianBlur(im,(0,0),blur*4); return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)>128
    def frame(s,allp): A=np.vstack([np.array(p,float) for p in allp])/s.per; s.ox,s.oy=A.min(0)-.35; s.x1,s.y1=A.max(0)+.35; s.W=int((s.x1-s.ox)/ST)+1; s.H=int((s.y1-s.oy)/ST)+1
def build(s,tris=15000,step=.085):
    s.frame([p['poly'] for p in s.parts]); T=[]
    for p in s.parts:
        m=s.mask(p['poly']); u=inflate(m); r=np.sqrt(np.maximum(u,0))*ST; k=p.get('k',.8); K=np.full(m.shape,k) if not callable(k) else k(*[a*1. for a in np.meshgrid((np.arange(s.W)*ST+s.ox)*s.per,(np.arange(s.H)*ST+s.oy)*s.per)]); K=GF(K,8); cap=p.get('cap',9.); t=r*K; t=cap*np.tanh(t/cap) if cap<8 else t
        out=-EDT(~m)*ST*.9; T.append((np.where(m,t,out),p.get('z',0.)))
    R=np.zeros((s.H,s.W))
    for poly,h,bl in s.rel: R+=h*GF(s.mask(poly).astype(float),bl)
    def f(P):
        x=(P[...,0]-s.ox)/ST; y=(-P[...,2]-s.oy)/ST; d=None; rl=MC(R,[y,x],order=1,mode='nearest')
        for t,z in T: tt=MC(t,[y,x],order=1,mode='nearest'); q=np.abs(P[...,1]-z); g=np.where(tt>0,(q*q-tt*tt)/np.maximum(q+tt,.12),np.hypot(q,-tt)); g=np.maximum(g,-1.); d=g if d is None else smin(d,g,.22)
        return (d-rl)*.75
    zz=max(t.max()+abs(z) for t,z in T)+.5; P,N,F=SOL(f,(s.ox-.1,-zz,-s.y1-.1),(s.x1+.1,zz,-s.oy+.1),step,tris)
    return P,N,F
def texture(s,size,fix=None):
    """the photo, cut to the figure, its colors run out past the edge so nothing behind shows; uv = (x,y) in the frame"""
    im=photo(s.ph) if isinstance(s.ph,str) else s.ph; fr=im.shape[1]/1500; sc=s.per/s.gs*fr      # photo px per tile
    W=int((s.x1-s.ox)*sc); H=int((s.y1-s.oy)*sc); M=np.array([[1,0,-(s.x0*fr+s.ox*sc)],[0,1,-(s.y0*fr+s.oy*sc)]],float); a=cv2.warpAffine(im,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    px=lambda poly:((np.array(poly,float)/s.per-[s.ox,s.oy])*sc).astype(np.int32)
    s.px=px; s.sc=sc; ms=np.zeros((H,W),np.uint8); [cv2.fillPoly(ms,[px(p['poly'])],255) for p in s.parts if not p.get('notex')]
    if fix is not None: a,ms=fix(s,a,ms)
    e=cv2.erode(ms,np.ones((3,3),np.uint8),iterations=max(1,int(sc*.030))); i=EDT(e==0,return_indices=True,return_distances=False); b=a[i[0],i[1]]; bb=cv2.GaussianBlur(b,(0,0),sc*.03); g=cv2.GaussianBlur((e>0).astype(np.float32),(0,0),1.2)[...,None]; b=(b*g+bb*(1-g)).astype(np.uint8)
    k=size/max(W,H); return cv2.resize(b,(int(W*k),int(H*k)),interpolation=cv2.INTER_AREA),cv2.resize(e,(int(W*k),int(H*k)))
def horse():
    s=Fig('horse','p3',330,150,2.2,172.)
    body=[(1082,57),(1110,78),(1140,97),(1183,95),(1188,75),(1215,55),(1258,61),(1292,87),(1303,117),(1330,152),(1380,202),(1430,237),(1468,252),(1492,282),(1494,318),(1482,349),(1440,357),(1412,345),(1392,372),(1392,392),(1383,412),(1350,412),(1322,388),(1302,363),(1250,357),(1207,354),(1207,372),(1226,440),(1256,530),(1291,610),(1306,680),(1330,722),(1337,765),(1337,830),(1300,900),(1250,1020),(1180,1070),(1140,1067),(1085,1033),(1000,1058),(940,1069),(800,1069),(640,1067),(480,1063),(430,1090),(330,1120),(200,1110),(130,1048),(103,970),(98,900),(118,842),(152,803),(212,768),(268,742),(272,733),(280,702),(300,685),(350,685),(450,695),(600,701),(720,693),(790,673),(850,645),(890,638),(925,632),(945,605),(925,562),(918,480),(918,400),(928,350),(918,300),(937,240),(933,190),(947,147),(980,121),(1050,115),(1108,127),(1118,118),(1100,95)]
    nf=[(1180,905),(1255,885),(1590,883),(1622,897),(1629,920),(1617,960),(1577,1008),(1537,1080),(1507,1150),(1477,1198),(1418,1257),(1380,1287),(1287,1309),(1281,1298),(1303,1240),(1325,1165),(1380,1168),(1402,1175),(1422,1150),(1443,1090),(1493,1010),(1500,988),(1440,998),(1350,1022),(1250,1047),(1180,1072),(1120,1040),(1110,960)]
    ff=[(1180,905),(1335,826),(1400,803),(1500,768),(1588,743),(1622,748),(1642,782),(1657,850),(1697,930),(1737,990),(1745,1040),(1732,1090),(1725,1135),(1680,1208),(1653,1162),(1615,1078),(1650,1062),(1668,1042),(1640,1002),(1625,972),(1628,915),(1595,863),(1560,858),(1450,882),(1330,920),(1200,1000)]
    nh=[(130,980),(250,930),(400,960),(470,1060),(450,1072),(440,1130),(425,1210),(390,1290),(350,1360),(330,1418),(326,1450),(370,1498),(430,1548),(490,1598),(535,1633),(570,1680),(588,1720),(602,1765),(588,1776),(540,1768),(482,1743),(467,1718),(468,1690),(477,1672),(440,1668),(412,1628),(342,1558),(272,1508),(217,1483),(198,1463),(203,1435),(233,1390),(248,1330),(243,1240),(223,1180),(183,1110),(133,1050),(110,1000)]
    fh=[(x+243,y-88) for x,y in nh if y>1040]; fh=[(470,960),(600,960)]+fh+[(440,1000)]
    tail=[(100,905),(133,1050),(185,1120),(238,1230),(246,1330),(228,1398),(203,1440),(213,1490),(240,1520),(234,1600),(224,1700),(206,1800),(130,1828),(72,1788),(54,1700),(44,1500),(49,1300),(58,1050),(82,930)]
    K=lambda X,Y:np.where((Y<380)&(X>1060),.60,np.where(Y<620,.56,.74))
    s.parts=[dict(poly=body,k=K),dict(poly=nf,z=-.52,k=.80,cap=.62),dict(poly=ff,z=.55,k=.8,cap=.6),dict(poly=nh,z=-.50,k=.80,cap=.78),dict(poly=fh,z=.52,k=.8,cap=.75,notex=1),dict(poly=tail,z=0,k=.62)]
    sad=[(272,735),(300,683),(600,698),(790,670),(890,638),(930,740),(970,840),(985,930),(960,962),(912,968),(870,1000),(700,1025),(640,1010),(560,1015),(370,995),(350,980),(395,870),(410,790),(360,770)]
    s.rel=[(sad,.075,1.2),([(770,690),(800,670),(905,985),(1000,1062),(910,1060),(860,980),(800,900)],.05,1),([(890,640),(1100,660),(1290,700),(1362,755),(1335,800),(1200,770),(1100,770),(940,720)],.06,1),([(925,632),(918,400),(937,240),(947,147),(1050,115),(1110,127),(1040,170),(1070,210),(1090,260),(1060,250),(1110,340),(1040,330),(970,380),(995,470),(1020,600),(985,632),(940,560)],.085,1.2)]
    def fix(s,a,ms):      # the far hind foot is behind the stirrup in the photo: painted from the near one
        d=(np.array([243,-88])/s.per*s.sc).astype(int); m=np.zeros(ms.shape,np.uint8); cv2.fillPoly(m,[s.px(fh)],255); near=np.zeros(ms.shape,np.uint8); cv2.fillPoly(near,[s.px(nh)],255); body_=np.zeros(ms.shape,np.uint8); cv2.fillPoly(body_,[s.px(body)],255); cv2.fillPoly(body_,[s.px(nh)],255); sh=np.roll(a,(d[1],d[0]),(0,1)); nsh=np.roll(near,(d[1],d[0]),(0,1)); q=(m>0)&(body_==0); a=a.copy(); a[q]=(sh[q]*.80).astype(np.uint8); ms=ms.copy(); ms[q&(nsh>0)]=255; return a,ms
    s.fix=fix; s.seat=(300,880); return s
def dragon():
    s=Fig('dragon','p7',240,145,1.8,155.)
    out=[(258,590),(268,558),(300,538),(350,531),(470,538),(600,548),(740,533),(860,508),(950,493),(968,503),(1000,493),(1060,458),(1110,418),(1160,378),(1200,323),(1250,273),(1320,213),(1400,168),(1440,142),(1432,106),(1385,108),(1340,92),(1329,58),(1347,34),(1380,25),(1408,37),(1410,58),(1395,73),(1440,78),(1490,63),(1500,48),(1560,38),(1620,53),(1660,43),(1720,31),(1742,38),(1747,80),(1732,110),(1722,148),(1700,153),(1670,190),(1665,240),(1690,290),(1722,300),(1727,323),(1690,339),(1620,318),(1560,308),(1500,338),(1470,398),(1422,440),(1438,480),(1395,540),(1380,628),(1355,640),(1338,670),(1350,760),(1340,850),(1240,930),(1030,945),(1000,957),(900,982),(760,997),(640,1012),(560,1042),(512,1042),(472,1018),(380,1028),(330,1058),(272,1108),(248,1175),(252,1270),(287,1338),(352,1386),(366,1360),(290,1335),(302,1250),(328,1236),(302,1212),(322,1150),(370,1117),(405,1066),(440,1082),(540,1092),(620,1107),(678,1160),(712,1230),(715,1300),(688,1390),(620,1467),(530,1527),(420,1557),(310,1547),(220,1507),(170,1467),(102,1398),(58,1310),(43,1250),(25,1170),(28,1090),(43,1020),(83,950),(113,890),(183,812),(242,763),(332,713),(440,683),(455,660),(465,620),(440,592),(420,578),(350,575),(315,610),(285,622),(262,608)]
    nl=[(1040,640),(1200,632),(1330,682),(1368,760),(1368,800),(1520,770),(1600,730),(1650,683),(1700,673),(1760,683),(1802,712),(1802,750),(1789,782),(1755,760),(1700,772),(1692,797),(1725,828),(1660,832),(1640,858),(1540,882),(1420,912),(1330,967),(1230,982),(1180,1012),(1130,1062),(1080,1057),(1052,1008),(1032,900)]
    fl=[(1200,800),(1370,783),(1480,752),(1540,692),(1580,653),(1640,648),(1678,670),(1650,692),(1590,742),(1500,800),(1300,880)]
    K=lambda X,Y:np.where((X>1420)&(Y<400),.62,np.where((Y>1040)&(X<760),.72,np.where(X<800,.66,.72)))
    s.parts=[dict(poly=out,k=K,cap=1.55),dict(poly=nl,z=-.62,k=.62,cap=.72),dict(poly=fl,z=.62,k=.7,cap=.6)]
    s.rel=[([(470,545),(700,600),(930,510),(965,545),(950,650),(1060,820),(1060,870),(1010,880),(1000,820),(900,830),(880,910),(800,860),(700,925),(640,870),(540,920),(450,870),(330,865),(430,790),(400,755),(465,660),(440,580)],.10,1.2),([(258,590),(268,558),(350,531),(600,548),(860,508),(965,500),(900,545),(700,602),(470,590),(350,572),(315,610),(285,622)],.10,1.),([(405,1066),(540,1092),(640,1150),(560,1210),(615,1290),(630,1370),(560,1420),(500,1470),(390,1485),(360,1360),(290,1335),(328,1236)],.09,1.5)]
    s.fix=None; s.seat=(330,900); return s
def giraffe():
    s=Fig('giraffe','p4',335,85,1.8,113.)
    out=[(197,862),(212,803),(232,792),(300,796),(400,816),(480,803),(520,788),(560,753),(598,741),(640,728),(692,682),(723,620),(773,520),(813,420),(853,342),(838,322),(852,314),(872,280),(907,190),(932,150),(908,100),(903,62),(920,53),(950,72),(975,112),(979,127),(996,122),(992,80),(979,45),(987,31),(1008,33),(1013,50),(1017,92),(1026,112),(1036,104),(1028,70),(1032,50),(1046,46),(1058,66),(1056,100),(1066,113),(1098,147),(1128,187),(1158,240),(1182,290),(1182,328),(1163,372),(1130,375),(1080,348),(1020,328),(992,358),(983,428),(968,440),(962,500),(942,560),(927,640),(897,720),(877,790),(853,860),(862,915),(866,958),(838,998),(820,1040),(760,1080),(600,1107),(560,1125),(480,1125),(400,1112),(300,1095),(200,1120),(100,1100),(68,1040),(80,970),(108,917)]
    nh=[(108,917),(80,970),(66,1040),(69,1120),(79,1190),(74,1250),(54,1310),(32,1347),(32,1375),(36,1450),(29,1550),(43,1590),(39,1638),(62,1662),(108,1657),(122,1635),(108,1606),(78,1580),(75,1500),(89,1390),(108,1320),(148,1270),(198,1200),(238,1120),(260,1000),(200,920)]
    nf=[(612,960),(609,1060),(623,1170),(633,1290),(638,1380),(643,1480),(643,1600),(643,1660),(667,1738),(659,1763),(700,1779),(737,1775),(747,1745),(714,1706),(692,1650),(699,1480),(706,1380),(738,1280),(766,1180),(796,1100),(820,980),(720,940)]
    ff=[(690,1000),(740,930),(800,900),(842,960),(838,1005),(797,1095),(772,1200),(748,1300),(733,1400),(728,1560),(748,1640),(777,1680),(775,1712),(740,1715),(715,1690),(698,1640),(693,1500),(703,1380),(722,1280)]
    fh=[(240,1040),(395,1090),(397,1180),(377,1260),(363,1320),(363,1370),(383,1480),(407,1555),(447,1615),(443,1638),(400,1642),(368,1630),(368,1600),(353,1560),(343,1480),(318,1390),(302,1340),(304,1290),(293,1200),(265,1130)]
    K=lambda X,Y:np.where(Y<420,.66,np.where(Y<740,.62,.66))
    s.parts=[dict(poly=out,k=K,cap=1.6),dict(poly=nh,z=-.55,k=.72,cap=.66),dict(poly=nf,z=-.50,k=.78,cap=.62),dict(poly=ff,z=.5,k=.78,cap=.55),dict(poly=fh,z=.55,k=.78,cap=.55)]
    s.rel=[([(200,862),(212,803),(300,796),(480,803),(598,741),(610,960),(600,1085),(520,1060),(400,1090),(230,1060),(185,1010),(240,930)],.09,1.2),([(580,770),(600,745),(860,905),(866,958),(838,1000),(700,920)],.07,1.),([(838,322),(870,360),(985,370),(983,428),(905,440),(890,590),(865,700),(780,680),(720,640),(720,590),(850,420)],.09,1.2)]
    s.fix=None; s.seat=(240,520); return s
def rooster():
    s=Fig('rooster','p7',410,0,2.6,165.)
    out=[(468,537),(420,508),(330,496),(240,513),(162,553),(103,612),(63,692),(45,780),(53,880),(93,978),(153,1057),(232,1117),(325,1139),(348,1118),(400,1122),(440,1137),(480,1137),(540,1107),(590,1060),(650,1075),(760,1100),(900,1105),(1050,1085),(1180,1030),(1290,930),(1370,810),(1403,700),(1415,600),(1418,480),(1420,400),(1440,303),(1468,298),(1487,273),(1502,200),(1585,188),(1576,162),(1532,132),(1532,82),(1522,53),(1480,24),(1380,14),(1320,34),(1262,30),(1259,60),(1293,108),(1333,127),(1273,230),(1203,370),(1123,470),(1022,562),(1010,573),(920,593),(800,608),(700,611),(620,593),(540,553),(480,535)]
    leg=lambda dx:[(690+dx,1040),(880+dx,1040),(852+dx,1120),(815+dx,1170),(796+dx,1230),(792+dx,1330),(806+dx,1385),(900+dx,1422),(965+dx,1448),(960+dx,1470),(880+dx,1468),(800+dx,1462),(730+dx,1472),(650+dx,1468),(652+dx,1448),(732+dx,1415),(748+dx,1330),(744+dx,1230),(728+dx,1160),(702+dx,1110)]
    K=lambda X,Y:np.where((Y<380)&(X>1100),.62,np.where(X<560,.40,.72))
    s.parts=[dict(poly=out,k=K,cap=1.6),dict(poly=leg(0),z=-.55,k=.85,cap=.5),dict(poly=leg(70),z=.55,k=.85,cap=.5)]
    s.rel=[([(465,540),(620,593),(800,608),(1010,573),(1130,580),(1190,650),(1160,750),(1010,775),(920,740),(760,690),(660,710),(470,600)],.08,1.1),([(480,585),(620,650),(660,720),(600,880),(520,1000),(370,1060),(440,960),(250,985),(330,900),(200,890),(230,800),(160,745),(290,610)],.07,1.2)]
    def fix(s,a,ms):
        a=a.copy(); X=lambda p:s.px([p])[0]; (x0,y0),(x1,y1)=X((905,540)),X((1022,1110)); w=x1-x0; dx=int(w*1.03)
        ys=X((905,770))[1]; rr=np.random.default_rng(1); rx=X((1040,600))[0]
        L0=cv2.GaussianBlur(a[:,x0-14:x0-2].mean(1).astype(np.float32)[:,None],(1,9),0); R0=cv2.GaussianBlur(a[:,rx:rx+12].mean(1).astype(np.float32)[:,None],(1,9),0)
        for x in range(x0,rx+4):
            t=(x-x0)/(rx+4-x0); sm=L0[:,0]*(1-t)+R0[:,0]*t; fe=a[:,max(0,x0-3-(x-x0))].astype(float); k=min(1,max(0,(t-.78)/.22)); fe=fe*(1-k)+a[:,rx+4].astype(float)*k; w2=np.clip((np.arange(a.shape[0])-ys)/10.,0,1)[:,None]; v=sm*(1-w2)+fe*w2; a[y0:y1,x]=np.clip(v[y0:y1],0,255).astype(np.uint8)      # the pole that crossed him
        # his breast, hidden behind the dragon's neck: his own feathers carried on
        hid=np.zeros(ms.shape,np.uint8); cv2.fillPoly(hid,[s.px([(1000,985),(1110,992),(1190,905),(1290,828),(1375,752),(1420,690),(1420,900),(1200,1120),(600,1120),(590,1030),(650,1035),(760,1045),(860,1018)])],255); src=a[X((700,930))[1]:X((700,1015))[1],X((690,930))[0]:X((900,930))[0]].copy(); H,W=hid.shape; yy,xx=np.nonzero(hid); h_,w_=src.shape[:2]; ty=np.abs((yy%(2*h_-2))-(h_-1)); tx=np.abs((xx%(2*w_-2))-(w_-1)); m=cv2.GaussianBlur(hid,(0,0),4)[...,None]/255.; f=a.copy(); f[yy,xx]=src[ty,tx]; gy=np.clip((np.arange(H)-X((0,960))[1])/(X((0,1110))[1]-X((0,960))[1]),0,1)[:,None,None]; a=(a*(1-m)+f*m*(1-.45*gy)).astype(np.uint8)
        l=np.zeros(ms.shape,np.uint8); [cv2.fillPoly(l,[s.px(leg(d))],255) for d in(0,70)]; bd=np.zeros(ms.shape,np.uint8); cv2.fillPoly(bd,[s.px(out)],255); q=(l>0)&(bd==0); r=np.random.default_rng(3); H,W=ms.shape; yy=np.arange(H)[:,None]/s.sc; n=GF(r.normal(0,1,(H,W)),(3,12)); n/=n.std(); sc_=.5+.5*np.cos(yy*2*math.pi*6.5+.8*np.sin(np.arange(W)[None]/s.sc*5)); base=np.array([196,140,52.])*(1+.05*n[...,None])*(.90+.13*sc_[...,None]); a[q]=np.clip(base,0,255).astype(np.uint8)[q]; ms=ms.copy(); ms[l>0]=255; return a,ms
    s.fix=fix; s.seat=(480,1120); return s
if __name__=='__main__':
    A=pickle.load(open(O+'an.pkl','rb')) if os.path.exists(O+'an.pkl') else {}
    for n in (sys.argv[1:] or ['horse','dragon','giraffe','rooster']):
        s=globals()[n](); P,N,F=build(s,15000); t,m=texture(s,1100,s.fix); cv2.imwrite(O+f'tx_{n}.png',t[...,::-1]); cv2.imwrite(O+f'ms_{n}.png',m); uv=np.c_[(P[:,0]-s.ox)/(s.x1-s.ox),(-P[:,2]-s.oy)/(s.y1-s.oy)]
        # the top of its back, where he stands: read off the solid itself down the middle
        import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI; R=RMI(trimesh.Trimesh(P*10,F,process=False)); xs=np.arange(s.ox,s.x1,.1); o=np.c_[xs,0*xs,0*xs+50]; best=np.full(len(xs),np.nan)
        for dy in(-.25,0,.25): oo=(o+[0,dy,0])*10; l,i,_=R.intersects_location(oo,np.tile([0,0,-1.],(len(xs),1)),multiple_hits=False); v=np.full(len(xs),np.nan); v[i]=l[:,2]/10; best=np.fmax(best,v)
        A[n]=dict(P=P,N=N,F=F,uv=uv,top=best,x0=s.ox,dx=.1,seat=tuple(v/s.per for v in s.seat),lo=float(P[:,2].min()),hi=float(P[:,2].max())); print(n,len(F),'tris','x',P[:,0].min().round(2),P[:,0].max().round(2),'z',P[:,2].min().round(2),P[:,2].max().round(2),'thick',np.ptp(P[:,1]).round(2),t.shape)
    pickle.dump(A,open(O+'an.pkl','wb'))
