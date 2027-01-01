"""pictures -> data_po.js (python3 texpack.py)"""
import cv2,base64,json; O='/home/claude/work/po/'; X={}
def b(q,ql): return 'data:image/webp;base64,'+base64.b64encode(cv2.imencode('.webp',q,[cv2.IMWRITE_WEBP_QUALITY,ql])[1].tobytes()).decode()
for k,ql in dict(thatch=84,slab=82,dust=78,soil=80,litter=82,rock=76,ring=62).items(): X[k]=b(cv2.imread(O+'tx_'+k+'.png'),ql)
X['skin']=b(cv2.imread('/home/claude/work/ct/tx_skin.png'),60); X['bark']=b(cv2.imread('/home/claude/work/ct/tx_bark.png'),66); X['cards']=b(cv2.imread(O+'cards.png',-1),82); X['env']=b(cv2.imread(O+'po_env.png'),70)
X['back']='data:image/webp;base64,'+base64.b64encode(open(O+'po_back.webp','rb').read()).decode()
open('/home/claude/super-fungo/data_po.js','w').write('window.PO_TEX='+json.dumps(X)+';'); print({k:len(v)//1024 for k,v in X.items()})
