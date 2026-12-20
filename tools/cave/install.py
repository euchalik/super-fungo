import json,re
p='/home/claude/super-fungo/index.html'; s=open(p).read()
G=json.load(open('/home/claude/cave/grid.json')); W=len(G[0])
def repl_arr(s, head, rows):
    a=s.index(head); b=s.index('];',a)
    return s[:a]+head+'\n'+',\n'.join('  "%s"'%r for r in rows)+'\n'+s[b:]
s=repl_arr(s,'const LEVEL_REEF = [',G)
a=s.index('const LEVEL_REEF_BACK = ['); b=s.index('];',a)
old=re.findall(r'"([^"]*)"', s[a:b]); back=[r+'.'*(W-len(r)) if len(r)<W else r[:W] for r in old]
s=repl_arr(s,'const LEVEL_REEF_BACK = [',back)
H=json.load(open('/home/claude/cave/heads.json'))
a=s.index('const CAVE_HEADS=['); b=s.index('];',a)
s=s[:a]+'const CAVE_HEADS='+json.dumps(H,separators=(',',':'))[:-1]+s[b:]
M=json.load(open('/home/claude/cave/cave_meta.json'))
holes=[[round(h['x'],2),round(h['u'],2),round(h['d'],2),h['dx'],h['du'],h['kind']] for h in M['holes']]
a=s.index('CAVE.holes=['); b=s.index('];',a)
s=s[:a]+'CAVE.holes='+json.dumps(holes,separators=(',',':'))[:-1]+s[b:]
open(p,'w').write(s); print('W',W,'back rows',len(back),'heads',len(H),'holes',len(holes))
