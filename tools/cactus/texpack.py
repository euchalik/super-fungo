"""pictures -> data_ct.js (python3 texpack.py)"""
import cv2,base64,json; O='/home/claude/work/ct/'; X={}
def b(q,ql): return 'data:image/webp;base64,'+base64.b64encode(cv2.imencode('.webp',q,[cv2.IMWRITE_WEBP_QUALITY,ql])[1].tobytes()).decode()
for k,ql in dict(rock=80,sand=80,scrub=82,bark=70,skin=65,agave=84).items(): X[k]=b(cv2.imread(O+'tx_'+k+'.png'),ql)
X['cards']=b(cv2.imread(O+'cards.png',-1),86)
for k in('sky','mtn'): X[k]='data:image/webp;base64,'+base64.b64encode(open(O+'ct_%s.webp'%k,'rb').read()).decode()
open('/home/claude/super-fungo/data_ct.js','w').write('window.CT_TEX='+json.dumps(X)+';'); print({k:len(v)//1024 for k,v in X.items()})
