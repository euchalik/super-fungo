# what stands in the aisles; the bags, books and clothes are in stuff2.py (v1243)
# ---------- belts let down in the aisles from a hook on each outer arm, and one off the very first cushion (he climbs these) (v1241)
bl=[]
for k,xb in enumerate(S.BELTS): bl+=hang_belt(xb+.5, xb+2-.74 if (xb+1) in S.B else xb-1+.74, seed=k*1.7)
bl+=tocab(front_belt(CUT),S.sc(0)); tag(bl,'belts')
for q in bl: q['hi']='seat'
exec(open('/home/claude/super-fungo/tools/plane/stuff2.py').read())
