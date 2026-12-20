import json
G=json.load(open('grid.json')); H=len(G); W=len(G[0])
solid=lambda r,c: c<0 or c>=W or r>=H or (r>=0 and G[r][c]=='#')
plat=lambda r,c: 0<=r<H and 0<=c<W and G[r][c]=='='
def stand(r,c): return not solid(r,c) and not solid(r-1,c) and (solid(r+1,c) or plat(r+1,c))
JH=4
start=[(r,c) for r in range(H) for c in range(W) if G[r][c]=='P'][0]
from collections import deque
seen={start}; q=deque([start])
def clear_col(c,r0,r1):  # rows r1..r0 (r1<r0) free (head too)
    return all(not solid(r,c) and not solid(r-1,c) for r in range(r1,r0+1))
while q:
    r,c=q.popleft()
    # jumps: up to JH up, across up to 5, then fall
    for dc in range(-5,6):
        for up in range(0,JH+1):
            tc=c+dc; peak=r-up
            if not clear_col(c,r,peak): break
            ok=True; step=1 if dc>0 else -1
            for cc in range(c+step, tc+step, step) if dc!=0 else []:
                if solid(peak,cc) or solid(peak-1,cc): ok=False; break
            if not ok: continue
            # fall from peak at tc
            rr=peak
            while rr<H-1 and not stand(rr,tc):
                if solid(rr+1,tc) and not stand(rr,tc): break
                rr+=1
                if solid(rr,tc): rr=None; break
            if rr is None or not stand(rr,tc): continue
            if (rr,tc) not in seen: seen.add((rr,tc)); q.append((rr,tc))
    # special: vent / bounce / kelp / clam lift high
    ch=G[r][c]
    if ch in 'V^K|':
        for rr in range(r-1, max(0,r-16), -1):
            if solid(rr,c) or solid(rr-1,c): break
            for dc in (-3,-2,-1,0,1,2,3):
                tc=c+dc
                if 0<=tc<W and stand(rr,tc) and (rr,tc) not in seen: seen.add((rr,tc)); q.append((rr,tc))
F=[(r,c) for r in range(H) for c in range(W) if G[r][c]=='F'][0]
print('portal reachable', F in seen)
orbs=[(r,c) for r in range(H) for c in range(W) if G[r][c]=='o']
def near(o): return any(abs(o[0]-s[0])<=4 and abs(o[1]-s[1])<=2 for s in seen)
miss=[o for o in orbs if not near(o)]; print('orbs',len(orbs),'unreachable-ish',miss)
lets=[(r,c,G[r][c]) for r in range(H) for c in range(W) if G[r][c] in '12345']; print('letters',[(l, any(abs(l[0]-s[0])<=4 and abs(l[1]-s[1])<=2 for s in seen)) for l in lets])
print('roof spot reachable', (17,163) in seen, 'chest', (35,166) in seen, 'platform', (20,137) in seen)
