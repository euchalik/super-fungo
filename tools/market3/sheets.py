import re,base64,io; from PIL import Image
F='/home/claude/super-fungo/data_mk3.js'; s=open(F).read()
for k in 'BC':
    im=Image.open('/home/claude/work/mk/atlas/%s.png'%k).convert('RGB'); b=io.BytesIO(); im.save(b,'WEBP',quality=88,method=6); u='"%s":"data:image/webp;base64,%s"'%(k,base64.b64encode(b.getvalue()).decode()); print(k,len(b.getvalue())//1024,'KB')
    s=re.sub('"%s":"data:[^"]*"'%k,lambda m:u,s) if '"%s":"data:'%k in s else s.replace('window.MK_TEX3={','window.MK_TEX3={'+u+',',1)
open(F,'w').write(s)
