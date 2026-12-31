import food as FD
from collections import defaultdict
for n in ('setting','pie','carrots','vino','cornbread'):
    FD.LOD=.5; d=(getattr(FD,n)(1) if n=='setting' else getattr(FD,n)()).join(); print(n,{m:len(v[3]) for m,v in d.items()})
