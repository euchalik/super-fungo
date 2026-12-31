"""more label food: eggs, peanuts, a donut (python3.13 food_belt.py)"""
import sys; sys.path.insert(0,'.'); from foods import *; import foods as FO
def egg(c): t=np.linspace(0,np.pi,30); z=-np.cos(t); return [('F_wax2',col(revolve(np.c_[np.sin(t)*(1-.13*z),z*1.30],44),c))]
def nut(k):
    def f(th,t,R,z): return 1+.035*np.cos(9*th)+.03*np.sin(z*16)*np.cos(4*th)
    z=np.linspace(-1.62,1.62,60); a=np.sqrt(np.clip(.62**2-(z+.95)**2*.86,0,1)); b=np.sqrt(np.clip(.70**2-(z-.86)**2*.86,0,1)); r=np.maximum(np.maximum(a,b),.46*np.exp(-(z/.7)**4)); r=np.convolve(np.pad(r,4,'edge'),np.ones(9)/9,'valid'); r[0]=r[-1]=0; return [('F_matte',col(revolve(np.c_[r,z],40,f),np.array((.86,.60,.30))*U(.95,1.05)))]
FO.SC.update(eggs=[(m,p.xf(M=M,t=t)) for c,M,t in (((.90,.68,.48),euler(0,.12,.10),(-1.5,.5,0)),((.97,.93,.85),euler(0,.1,-.08),(1.35,.7,.02)),((.80,.54,.36),euler(.3,1.35,.5),(0,-1.5,-.35))) for m,p in egg(c)],
 peanuts=[(m,p.xf(M=M,t=t)) for k,M,t in ((0,rot_y(.55),(-1.0,.9,.1)),(1,rot_y(-.6),(.95,.7,.1)),(2,rot_y(1.35),(0,-.5,-.75))) for m,p in nut(k)])
if __name__=='__main__':
    for n in ('eggs','peanuts'):
        fresh(); G={}
        for m,p in FO.SC[n]: G.setdefault(m,[]).append(p)
        for m,l in G.items(): ob(m,join(l),m)
        world((.8,.85,.95),.55); area(-5,-7,9,6,4,900,(1,.95,.86),(.8,0,-.6)); area(7,-3,5,3,6,420,(.8,.9,1),(1.0,0,1.1)); area(0,6,5,8,3,700,(1,1,1),(-1.1,0,0)); bpy.context.scene.render.film_transparent=True
        V=np.vstack([p.V for m,p in FO.SC[n]]); c=(V.max(0)+V.min(0))/2; d=np.array([0,-1,.45]); d/=np.linalg.norm(d); R=np.linalg.norm(V-c,axis=1).max(); render(O+n+'.png',tuple(c+d*R*4.2),tuple(c),640,640,26,48,'Standard')
