import sys; sys.path.insert(0,'.'); from lights import *; import world as W
fresh(); o=W.build([n for n in W.ALL if n not in('items','scale')])
for (m,k),p in o.items():
    k=k.split('__')[-1].replace('w_',''); 
    if k in('fglass','glassd'): continue
    k={'floor':'F_floor'}.get(k,k); ob(m+k,p,k)
rig(); V=dict(apples=(14,-42.5),oranges=(38,-38.5),bananas=(79,-29),melons=(113,-40.5),veg=(140,-42.5),veg2=(163,-38.5),freezer=(196,-45.5),dino=(214,-45.5),belt=(262,-42.5),bag=(309,-42.5),pyr=(47,-34.5),gap=(97,-38))
for n in sys.argv[1:]: x,u=V[n]; render('/tmp/w_%s.png'%n,(x,-24.26,u),(x,0,u),393,800,30,40,'Standard')
