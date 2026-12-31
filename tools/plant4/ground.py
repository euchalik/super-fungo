# the tiles under the food, read off the food itself (tools/plant4/heights.json, written by measure.js)
import os as _o, math as _m
if _o.path.exists(P4+'heights.json'):
    H_=_j.load(open(P4+'heights.json')); i=s.index('const LEVEL_VASE = ['); j=s.index('];',i); L_=_re.findall(r'"([^"]*)"',s[i:j]); assert len(L_)==124; g_=[list(l) for l in L_]; log_=[]
    for c_,h_ in H_.items():
        c_=int(c_); old=0
        while g_[111-old][c_] in '#=': old+=1
        for r_i in range(100,112):
            q=g_[r_i][c_]; up=112-r_i; 
            if up<=h_:
                if q=='o' and not (104<=c_<=108): 
                    k=112-h_-1; 
                    while g_[k][c_]!='.': k-=1
                    g_[k][c_]='o'
                if q in '.#=o' and not (q=='o' and 104<=c_<=108): g_[r_i][c_]='#'
            elif q in '#=' and up<=old: g_[r_i][c_]='.'
        if old!=h_: log_.append((c_,old,h_))
    for c_ in (39,179,182,205,207): g_[111][c_]='.' if g_[111][c_]=='#' else g_[111][c_]
    # the last tile of a flower stuck out past its petals
    for r_i,c_ in ((68,96),(68,83),(50,90),(50,47),(57,59),(57,97),(57,35),(40,47),(33,96)): assert g_[r_i][c_]=='=',(r_i,c_,g_[r_i][c_]); g_[r_i][c_]='.'
    print('ground',log_); body=',\n'.join('  "%s"'%''.join(l) for l in g_); s=s[:i]+'const LEVEL_VASE = [\n'+body+'\n'+s[j:]
    i=s.index('const FEAST_PARAMS = {'); j=s.index('\n',i); f=s[i:j]; assert f.count('"slipRow":107')==1; f=f.replace('"slipRow":107','"slipRow":106').replace('"c1":36,"row":109','"c1":36,"row":108').replace('"c1":176,"row":109','"c1":176,"row":108'); s=s[:i]+f+s[j:]
