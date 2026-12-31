"""sun and sky, traced (embree)"""
import numpy as np,trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
SUN=np.array([-.60,-.46,.655]); SUN/=np.linalg.norm(SUN); SC=np.array([1.,.855,.64])*2.35; rg=np.random.default_rng(4); hit=None
THIN={"spine","leafk","petal","grass","horn","wool"}
def setup(V,F):
    global hit; R=RayMeshIntersector(trimesh.Trimesh(V,F,process=False)); hit=lambda o,d:R.intersects_any(o,d)
def fr(n): a=np.where(np.abs(n[:,2:])<.9,np.array([0,0,1.]),np.array([1.,0,0])); s=np.cross(n,a); s/=np.linalg.norm(s,axis=1,keepdims=True); return s,np.cross(n,s)
def sky(d): z=d[:,2:]; up=np.array([.34,.50,.86]); ho=np.array([.80,.80,.80]); gd=np.array([.60,.47,.33]); s=np.clip(z,0,1)**.55; return np.where(z>0,ho*(1-s)+up*s,gd*.62)
def lit(P,N,thin,ns=6,na=22):
    n=len(P); s,b=fr(np.repeat(SUN[None],n,0)); sv=np.zeros(n); off=P+N*.03
    if thin: off=P+SUN*.05
    ndl=N@SUN; on=np.ones(n,bool) if thin else ndl>0
    for i in range(ns): a=rg.uniform(0,6.283,n)[:,None]; q=np.sqrt(rg.uniform(0,1,n))[:,None]*.030; d=SUN+s*np.cos(a)*q+b*np.sin(a)*q; h=np.ones(n,bool); h[on]=hit(off[on],d[on]); sv+=~h
    sv/=ns; amb=np.zeros((n,3)); s,b=fr(N)
    for i in range(na):
        if thin: d=rg.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); o=P+d*.06
        else: a=rg.uniform(0,6.283,n)[:,None]; u=((i+rg.uniform(0,1,n))/na)[:,None]; d=N*np.sqrt(1-u)+(s*np.cos(a)+b*np.sin(a))*np.sqrt(u); o=off
        h=hit(o,d); amb+=np.where(h[:,None],np.array([.115,.100,.075]),sky(d))
    f=(.62+.38*np.abs(ndl)) if thin else np.clip(ndl,0,1); return SC*(sv*f)[:,None]+amb/na*1.06
