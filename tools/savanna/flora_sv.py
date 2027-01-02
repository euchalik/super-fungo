"""savanna plants: thick tussocks of red oat grass with nodding heads, umbrella thorn trees, cut thorn branches. Local tiles, u=0 the ground"""
import sys; sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); sys.argv=sys.argv[:1]+sys.argv[1:]; from palm import *
GOLD=((.34,.33,.10),(.90,.72,.34)); STRAWG=((.50,.40,.16),(1.0,.84,.48)); GRN=((.20,.30,.09),(.56,.60,.22))
def tuft(H=4.,n=40,sd=0,cols=GOLD,spread=.5,w=.105,base=.5,heads=0,segs=6):
    """long blades from one crown, each wide in the middle, bending over at the tip"""
    o=Dish(); r=rnd(sd); V=[];F=[];C=[];N=[]
    for i in range(n):
        a=i*GA+U(r,-.4,.4); q=math.sqrt((i+.5)/n); L=H*U(r,.55,1.05)*(1-.22*q); ln=spread*(.15+.85*q)*U(r,.7,1.25); g=w*U(r,.75,1.3); d=np.array([math.cos(a),math.sin(a),0]); x=np.array([-math.sin(a),math.cos(a),0]); tw=U(r,-.7,.7); x=nrm(x*math.cos(tw)+d*math.sin(tw)); b=d*base*q*U(r,.5,1.)-[0,0,.15]; c0=mix(cols[0],cols[1],.0); dry=r.uniform()
        for j in range(segs):
            t=j/(segs-1); p=b+d*L*(ln*t*.75+.75*ln*t**3)+np.array([0,0,L*(t-.34*ln*t**3)]); ww=g*(.55+1.1*t)*(1-t**2.4)*1.25+.006; k=len(V); V+=[p-x*ww,p+x*ww]; c=mix(cols[0],cols[1],min(1,t*1.25)*(.55+.45*dry))*(.84+.3*r.uniform() if j==0 else 1)*(.55+.45*min(1,t*2.2)); c=np.array(c)*(.88+.24*dry); C+=[c,c*1.06]; N+=[nrm(d*.35+[0,-.55,.75])]*2
            if j: F+=[[k-2,k-1,k+1],[k-2,k+1,k]]
    for i in range(heads):      # seed heads, held over the blades
        a=i*GA*1.3+1; L=H*U(r,1.0,1.3); ln=U(r,.12,.34); d=np.array([math.cos(a),math.sin(a),0]); P=[d*.2+d*L*(ln*t+.5*ln*t**3)+np.array([0,0,L*(t-.25*ln*t**4)]) for t in np.linspace(0,1,6)]; x=np.array([-d[1],d[0],0])
        for j,p in enumerate(P):
            k=len(V); V+=[p-x*.032,p+x*.032]; c=np.array(mix(cols[0],(.86,.64,.34),j/5)); C+=[c,c]; N+=[nrm(d*.3+[0,-.5,.8])]*2
            if j: F+=[[k-2,k-1,k+1],[k-2,k+1,k]]
        T=nrm(P[-1]-P[-2])
        for m in range(9):
            t=m/8; c=P[-2]*(1-t)+P[-1]*t+T*.0; e=nrm(d*U(r,.2,1.)+x*(1 if m%2 else -1)*U(r,.3,.9)+[0,0,U(r,-.9,.1)]); l=U(r,.34,.55)*(1-.3*t); s=nrm(np.cross(e,[0,-1,.2])); k=len(V); V+=[c,c+e*l*.45+s*.085,c+e*l,c+e*l*.45-s*.085]; cc=np.array(mix((.66,.46,.26),(.98,.84,.56),r.uniform())); C+=[cc*.8,cc,cc*1.1,cc]; N+=[nrm(d*.3+[0,-.5,.8])]*4; F+=[[k,k+1,k+2],[k,k+2,k+3]]
    o.put('grass',np.array(V),np.array(F),np.array(N),np.array(C)); return o
def limb(o,P,r0,r1,n=9,sd=0,cols=((.24,.19,.15),(.47,.40,.33))):
    P=np.asarray(P,float); k=len(P); s=tube(P,np.linspace(r0,r1,k)*(1+.05*np.sin(np.arange(k)*1.9+sd)),n,lambda a:1+.07*np.sin(a*3+sd)); o.put('bark',s.V,s.F,None,mix(cols[0],cols[1],np.clip(.5+.7*nz(s.V*[1,1,.45],sd,2.),0,1)))
def acacia(H=24.,Wd=15.,sd=0,leaves=9000,lobes=3):
    """Vachellia tortilis: a bare leaning trunk that forks low, arms fanning up into one wide flat crown, sky showing between its plates"""
    o=Dish(); r=rnd(sd); f=H*U(r,.20,.30); ln=U(r,-.10,.10); base=np.array([0,0,-.5]); fk=np.array([ln*H,0,f]); R=H*.034; flare=np.array([[0,0,-.5],[ln*H*.2,0,f*.25],[ln*H*.6,.2,f*.65],fk]); limb(o,spl(flare,9),R*1.5,R*.98,12,sd); tips=[]; top=H*.93
    def grow(p,d,rad,z,lev,pd):
        L=U(r,.24,.36)*H*(.82**lev); e=p+d*L; e[2]=min(e[2],top-U(r,0,.06)*H); m=(p+e)/2+np.array([0,0,-.05*L])+r.normal(0,.03*L,3); P_=spl([p-pd*rad*1.6,p,p+(pd*.45+d*.55)*L*.20,m,e],10); k_=np.linspace(0,1,10); s_=tube(P_,rad*(1.-.42*k_**.8),9 if lev<2 else 5,lambda a:1+.05*np.sin(a*3+sd)); o.put('bark',s_.V,s_.F,None,mix((.24,.19,.15),(.47,.40,.33),np.clip(.5+.7*nz(s_.V*[1,1,.45],sd,2.),0,1)))
        if lev>=3 or rad<.07: tips.append(e); return
        for i in range(2 if lev else 3): a=U(r,0,TAU); out=np.array([math.cos(a),math.sin(a)*.8,0]); dd=nrm(d*.75+out*.75+[0,0,.05+.15*(lev<1)]); grow(e,dd,rad*(.56 if i else .575),z+i+1,lev+1,nrm(e-m))
    for i in range(3): a=i*TAU/3+U(r,-.4,.4); grow(fk.copy(),nrm(np.array([math.cos(a)*.62,math.sin(a)*.5,1.])),R*(.96 if i==0 else .84),i,0,nrm(flare[3]-flare[2]))
    T=np.array(tips); c=T.mean(0); V=[];F=[];C=[];N=[]; pl=[(T[i]+[0,0,.02*H],U(r,.14,.24)*Wd*.9) for i in range(len(T))]; tw=sum(p[1]**2 for p in pl)
    for p,q in pl:
        n=int(leaves*q*q/tw); a=r.uniform(0,TAU,n); rr=np.sqrt(r.uniform(0,1,n)); h=r.normal(0,1,n); cl=np.sin(a*3+p[0])*np.sin(rr*9+p[1]); x=p[0]+np.cos(a)*rr*q*(1+.16*cl); y=p[1]+np.sin(a)*rr*q*(1+.16*cl); z=p[2]+(1-rr**2)*q*.20+h*.045*q-rr*.03*q; sz=r.uniform(.12,.24,n)*H/24; th=r.uniform(0,TAU,n); ti=r.normal(0,.5,(n,2)); u=np.stack([np.cos(th),np.sin(th),ti[:,0]],1); v=np.stack([-np.sin(th),np.cos(th),ti[:,1]],1); P=np.stack([x,y,z],1); b=len(V)*0
        k=sum(len(t) for t in V); V.append(np.stack([P-u*sz[:,None],P-v*sz[:,None]*.5,P+u*sz[:,None],P+v*sz[:,None]*.5],1).reshape(-1,3)); i=np.arange(n)[:,None]*4+k; F+=[i+[0,1,2],i+[0,2,3]]; t=np.clip(.45+h*.28+.25*(1-rr)+r.normal(0,.1,n),0,1); cc=mix((.13,.19,.055),(.46,.50,.17),t); C.append(np.repeat(cc,4,0)); N.append(np.repeat(nrm(np.stack([np.cos(a)*rr*.5,np.sin(a)*rr*.5-.2,.9+h*.2],1)),4,0))
    o.put('leafk',np.vstack(V),np.vstack(F),np.vstack(N),np.vstack(C)); return o
def thorn(L=4.5,sd=0):
    """a cut acacia branch, gray, its long white thorns standing out in pairs"""
    o=Dish(); r=rnd(sd)
    def br(p,d,l,rad,lev):
        n=6; P=[p]; q=p.copy()
        for i in range(n): d=nrm(d+r.normal(0,.20,3)+[0,0,(.06 if q[2]<.5 else -.10)]); q=q+d*l/n; q[2]=max(q[2],.22); P.append(q.copy())
        P=spl(P,8); limb(o,P,rad,rad*.45,7 if lev==0 else 5,sd+lev,((.34,.28,.23),(.62,.55,.47))); T=nrm(np.gradient(P,axis=0))
        for i in range(1,len(P)-1):
            for g in (0,1): a=U(r,0,TAU); s=nrm(np.cross(T[i],[math.cos(a),math.sin(a),.3])); s=s*(1 if g else -1); s[2]=abs(s[2])*.9+.15; X,Fq,Nn,Cc=spikes([P[i]],[nrm(s+T[i]*.2)],U(r,.7,1.15)*(1-.2*lev),.065,(.66,.56,.44),(.98,.94,.84),5); o.put('horn',X,Fq,Nn,Cc)
        if lev<2:
            for i in (2,4,6) if lev==0 else (3,5): a=U(r,-1.2,1.2); dd=nrm(T[i]*.7+np.array([-T[i][1],T[i][0],0])*math.sin(a)+[0,0,.45]); br(P[i].copy(),dd,l*.52,rad*.6,lev+1)
    br(np.array([-L/2,0,.35]),np.array([1.,.1,.05]),L,.20,0); return o
