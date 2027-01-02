import sys; A=sys.argv[:]; sys.argv=['x']; sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); import look; from look import *; from flora_sv import *
S=Dish(); x=0; H=0
for e in A[1].split(';'):
    o=eval(e); Q=np.vstack([q['P'] for l in o.values() for q in l]); a,b=Q[:,0].min(),Q[:,0].max(); print(e,sum(len(q['F']) for l in o.values() for q in l),round(b-a,1),round(Q[:,2].max(),1)); S.add(o,np.eye(3),(x-a,0,0)); x+=b-a+1; H=max(H,Q[:,2].max())
asp=max(.4,min(1.3,(H+1)/x)); W=max(x,(H+1)/asp); draw(S,A[2],0,0,(x/2,-70,H*.5+float(A[3]) if len(A)>3 else H*.5+6),(x/2,0,H*.48),2*math.degrees(math.atan(W*.52/70)),(1500,int(1500*asp)))
