import cv2,base64,json,glob,os; F='/home/claude/work/fe/'
def u(p,ext,q): return 'data:image/%s;base64,'%ext+base64.b64encode(cv2.imencode('.'+ext,cv2.imread(F+p),[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes()).decode()
o=dict(L=u('labels.png','webp',86),R=u('reflect.png','webp',85),LC=u('lf_c.jpg','webp',84),LN=u('lf_n.jpg','webp',82),ST=u('stem.jpg','webp',84))
for f in sorted(glob.glob(F+'dt_*.png')): o['d_'+os.path.basename(f)[3:-4]]=u(os.path.basename(f),'webp',82)
t='/* Bouquet: labels, the kitchen as the table sees it, leaves and stems, close-ups of every stuff (tools/feast2, tools/plant4) */\nwindow.BQ3_TEX='+json.dumps(o,separators=(',',':'))+';\n'; open('/home/claude/super-fungo/data_bq3.js','w').write(t); print(len(t)//1024,'KB')
