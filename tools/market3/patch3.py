# (v1271) the checkout belt: new groceries, and they are bodies (belt.py, beltphys.js)
i=s.index('"items":[["soda",1.8,3.2]'); j=s.index(']]',i)+2
s=s[:i]+'"items":'+'[["can",1.9,2.7],["donuts",4.2,1.75],["soda",1.8,3.0],["eggs",4.4,2.7],["ketchup",1.5,3.2],["bread",4.1,2.5],["can",1.9,2.7],["cheese",3.9,2.2],["soda",1.8,3.0],["sixpack",3.6,2.0],["milk",1.6,3.2],["netbag",3.3,2.35],["can",1.9,2.7],["jam",2.15,2.95],["chips",2.6,3.1],["tub",2.8,2.35],["soda",1.8,3.0],["tpack",3.4,3.2],["pbjar",2.05,2.5],["pizza",3.1,3.2],["can",1.9,2.7],["pine",2.1,2.2],["cereal",2.5,3.3]]'+s[j:]
i=s.index('"items":[["can",1.9'); k=s.rindex('"gap":[7.5,10.5]',0,i); s=s[:k]+'"gap":[3.4,5.6]'+s[k+len('"gap":[7.5,10.5]'):]
R('if(lead-bx0 > MK.nextGap+TILE){','if(lead-bx0 > MK.nextGap+TILE*(1+B.items[MK.seq%B.items.length][1])){')
i=s.index('      let on=null;\n      for(const it of MK.items){\n        if(it.bag>0){'); e_='      MK.items=MK.items.filter(it=>it.bag<1);\n'; j=s.index(e_,i)+len(e_); s=s[:i]+'      const on=beltTick(dt, P, onPath, foot);\n'+s[j:]
R('/* MKTOSS_BEGIN */\n',open(M3+'beltphys.js').read()+'/* MKTOSS_BEGIN */\n')
i=s.index('      const B=MK_PARAMS.belt, by=B.row*TL;\n      for(const it of G.items){'); j=s.index('      /* the scanner */',i); s=s[:i]+open(M3+'beltdraw.js').read()+s[j:]
s=s.replace('["mk3_items","mk3_bits"]','["mk3_items","mk3_bits","mk3_belt"]').replace('"mk3_items","mk3_bits","mk3_scale"','"mk3_items","mk3_bits","mk3_belt","mk3_scale"').replace('"models/mk3_bits",','"models/mk3_bits","models/mk3_belt",').replace('data_mk3.js?v=1270','data_mk3.js?v=1271')
R('matte:[0,0.22,0.85,0.05],','matte:[0,0.22,0.85,0.05], cheese:[0,0.34,0.58,0.03],')
s=s.replace('v1270 · models','v1271 · models')
