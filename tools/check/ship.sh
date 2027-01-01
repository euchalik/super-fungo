# ship.sh <commit> : run before every publish. Stops on any hole; then packs the models changed since that commit and prints the publish list
cd /home/claude/super-fungo; python3 tools/check/solid.py > /tmp/holes.txt || { echo "HOLES IN MODELS - do not publish"; tail -20 /tmp/holes.txt; exit 1; }; tail -1 /tmp/holes.txt
python3 - "$@" <<'P'
import subprocess,re,gzip,json,os,sys
s=open('index.html').read(); i=s.index('GZ=new Set(['); gz=set(re.findall(r'"models/(\w+)"',s[i:s.index(']',i)])); ch=subprocess.run(['git','diff','--name-only',sys.argv[1],'--','models'],capture_output=True,text=True).stdout.split(); o=[]; t=0
for f in ch:
    n=os.path.basename(f)[:-5]
    if not f.endswith('.json') or not os.path.exists(f) or not re.search(r'["/]%s["\.]'%n,s.replace('"models/%s"'%n,'',1)): print('not in the game:',n); continue
    if n in gz: q='models/%s.gz.wasm'%n; open(q,'wb').write(gzip.compress(open(f,'rb').read(),9,mtime=0))
    else: q=f
    t+=os.path.getsize(q); o.append({"as":q,"path":os.path.abspath(q)})
lz=sorted(set(re.findall(r'"(data_\w+)\.js',s[s.index('window.__LAZY={'):s.index('};',s.index('window.__LAZY={'))]))); cd=subprocess.run(['git','diff','--name-only',sys.argv[1],'--','data_*.js'],capture_output=True,text=True).stdout
for n in lz:      # the levels' picture files, packed ("all" as the second word packs every one)
    if len(sys.argv)>2 or n+'.js' in cd: q=n+'.gz.wasm'; open(q,'wb').write(gzip.compress(open(n+'.js','rb').read(),9,mtime=0)); t+=os.path.getsize(q); o.append({"as":q,"path":os.path.abspath(q)})
print(len(o),'files',t//1048576,'MB'); print(json.dumps(o))
P
