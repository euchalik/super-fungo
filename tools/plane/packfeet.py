# feet.npy + the shoes' pictures -> models/pl_feet.json
import sys,json,numpy as np,cv2,base64,gzip; sys.path.insert(0,'/home/claude/super-fungo/tools/oak'); import glwq
W='/home/claude/work/shoes/'; f='/home/claude/super-fungo/models/pl_feet.json'; P=list(np.load(W+'feet.npy',allow_pickle=True)); glwq.write(f,P); T={}
for k in ('boot','loafer','canvas','combat','oxford'): cv2.imwrite(W+k+'.webp',cv2.imread(W+f't_{k}.png')[::1],[cv2.IMWRITE_WEBP_QUALITY,84]); T[k]='data:image/webp;base64,'+base64.b64encode(open(W+k+'.webp','rb').read()).decode()
j=json.load(open(f)); j['extras']=dict(tex=T,credit='Shoes: Google Scanned Objects by Google Research, CC-BY 4.0, changed. Legs: MakeHuman base mesh, CC0.'); json.dump(j,open(f,'w'),separators=(',',':')); d=open(f,'rb').read(); print('KB',len(d)//1024,'gz',len(gzip.compress(d,9))//1024)
