# the light the flowers, the vase and he himself stand in: the same evening
i=s.index('    if(t==="vase") return {\n'); j=s.index('};\n',i)+3
s=s[:i]+'''    if(t==="vase") return {   /* (v1272) lamps low over the table, dusk at the window, the strips glowing behind */
      fogLo:[0.30,0.25,0.21], fogHi:[0.33,0.30,0.30], skyLo:[0.30,0.26,0.23], skyHi:[0.30,0.29,0.31],
      sun:[1.06,0.94,0.78], sky:[0.72,0.72,0.82], skyL:[0.78,0.68,0.57], cloud:[1,1,1],
      sunD:[-0.12,0.72,0.66], rim:[1.0,0.80,0.52,0.55] };
'''+s[j:]
a_=s.index('  const BQ_FS=`'); b_=s.index('`;',a_); f_=s[a_:b_]
def r_(x,y):
    global f_; assert f_.count(x)==1,(f_.count(x),x); f_=f_.replace(x,y)
r_('vec3 L=normalize(vec3(0.42,0.78,0.46)), sun=vec3(1.0,0.96,0.88);','vec3 L=normalize(vec3(-0.12,0.72,0.66)), sun=vec3(1.10,0.96,0.76);')
r_('vec3 amb=mix(vec3(0.50,0.51,0.49), vec3(0.97,0.97,0.96), n.y*0.5+0.5);','vec3 amb=mix(vec3(0.44,0.38,0.31), vec3(0.60,0.66,0.86), n.y*0.5+0.5); amb+=vec3(0.34,0.24,0.13)*max(0.0,-n.z)+vec3(0.16,0.20,0.32)*max(0.0,-n.x*0.8+n.z*0.3);')
r_('col+=base*sss*(sun*max(0.0,-ndl)*0.55+0.14);','col+=base*sss*(sun*max(0.0,-ndl)*0.55+0.14); { float bk=max(0.0,dot(n,normalize(vec3(0.1,0.15,-1.0)))); col+=(base*0.7+vec3(0.06,0.045,0.02))*vec3(1.0,0.74,0.42)*(pow(1.0-ndv,2.6)*0.75+bk*0.35)*sss*1.3; }')
r_('vec3 env=mix(vec3(0.55,0.55,0.54), vec3(1.0,0.99,0.97), smoothstep(-0.25,0.5,R.y));','vec3 env=mix(vec3(0.34,0.26,0.19), vec3(0.72,0.76,0.95), smoothstep(-0.25,0.5,R.y));')
s=s[:a_]+f_+s[b_:]
R('window.MOOD_LOOKS = window.MOOD_LOOKS || { vaseOut:"moody, warm, candlelit", vaseIn:"ethereal, natural, dewy, soft green" };','window.MOOD_LOOKS = window.MOOD_LOOKS || { vaseIn:"ethereal, natural, dewy, soft green" };')
i=s.index('  vaseOut:{ exp:0.96'); j=s.index('\n',i); s=s[:i]+'vaseOut:{ exp:1.0, con:1.03, sat:1.04, shadow:[0.97,0.97,1.03], high:[1.02,1.0,0.96], thr:0.84, chroma:0.35, bloom:0.16, bloomR:1.7, bloomTint:[1.0,0.88,0.66], twinkle:0, dof:0, dofR:1.5, band:0.1, sun:0, vig:0.22 },'+s[j:]
