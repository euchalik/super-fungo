import scene as S
from collections import defaultdict
t=defaultdict(dict)
for (n,m),d in S.scene().items(): t[n][m]=len(d['F'])
for n in t: print(n,sum(t[n].values()),sorted(((v//1000,k) for k,v in t[n].items() if v>4000),reverse=True))
print(sum(sum(v.values()) for v in t.values()))
