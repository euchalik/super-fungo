import sys,pickle; sys.path.insert(0,'/home/claude/super-fungo/tools/reef4'); import lookb as L; from lookb import *
B=pickle.load(open('/home/claude/work/bc/sea.pkl','rb')); L.O='/home/claude/work/bc/'
def it(k,S=None,UP=(0,0,1)):
    R=[]; l=B[k][0]['L']
    for q in B[k]:
        P,N=q['P'],q['N']
        if S is not None: P,N=spine(P,N,np.array(S,float),UP,*l)
        R.append((P,N,q['F'],q['C'],np.c_[q['UV'][:,0],q['UV'][:,1]],'whale' if (k=='whale' and q['m']=='skin') else None,q['m']))
    return R
w=sys.argv[1]
if w=='fluke': z=np.linspace(0,50.4,14); S=np.c_[0*z,-.02*(50-z)*0+np.where(z<14,-.02*(14-z)**2,0),20-z]; go(it('whale',S,(0,1,0)),'/tmp/s0.png',(6,-60,9),(0,0,10),30)
if w=='body': go(it('whale'),'/tmp/s1.png',(38,-62,16),(0,0,0),44)
if w=='under': go(it('whale'),'/tmp/s2.png',(40,-46,-26),(3,0,0),50)
if w=='dol': x=np.linspace(-5,4.7,9); go(it('dolphin',np.c_[x,0*x,1.2-.09*(x-.5)**2]),'/tmp/s3.png',(5,-15,2.6),(0,0,.3),36)
