import re,json,base64
F='/home/claude/super-fungo/index.html'; s=open('/home/claude/work/idx_v1223.html').read()
def R(a,b,lo=None,c=1):
    global s
    i0=0 if lo is None else s.index(lo); n=s[i0:].count(a); assert n>=1 and (lo or c==0 or n==c),(n,a[:110]); s=s[:i0]+(s[i0:].replace(a,b) if c==0 else s[i0:].replace(a,b,c))
BB='  function buildBath(){'
# ------------------------------------------------ the shaders
SH=r'''
  /* ---------- (v1224, Eric: "The bathtub level needs to be revamped, all models and quality") THE BATHROOM, SECOND BUILD
     (tools/bath2: scene.py, plant.py, props.py, toys.py, all made in Blender). The room is lit once, by morning sun through tall
     windows, and that light is baked into every surface; here it only gets its grain, its shine and the water's light. ---------- */
  const B2ENVU={value:null}, B2ENVON={value:0}, B2TOY={value:[]}, B2TOYC={value:[]};
  const B2_WV=`float wv(float x){ float k=x/32.0; return 32.0*(0.14*sin(k*0.18-uT*0.9)+0.10*sin(k*0.55-uT*1.6)+0.05*sin(k*1.3+uT*2.3)); }`;
  const B2_VS=`attribute vec3 acol; attribute float aao; attribute vec2 auv; varying vec3 vW, vN, vC, vO, vON; varying vec2 vUV; varying float vA, vPress; uniform vec4 uDent; uniform float uDentH;
    void main(){ vec3 p=position; vO=position; vON=normal; vPress=0.0;
      if(uDentH>0.0){ /* a sponge gives where he stands: a soft hollow under his feet, the sides bulging a little, the far end still */
        float r=(p.x-uDent.x)/uDent.w, g=exp(-r*r), h=clamp(1.0+p.y/uDentH,0.0,1.0); p.y-=uDent.z*g*h*h; p.z*=1.0+0.0045*uDent.z*g*(1.0-abs(2.0*h-1.0)); p.x+=0.10*uDent.z*r*g*(1.0-h*0.5); vPress=g*uDent.z; }
      vec4 w=modelMatrix*vec4(p,1.0); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); vC=acol; vA=aao; vUV=auv; gl_Position=projectionMatrix*viewMatrix*w; }`;
  const B2_FS=`
    varying vec3 vW, vN, vC, vO, vON; varying vec2 vUV; varying float vA, vPress;
    uniform vec3 uCol; uniform sampler2D uTex, uLM; uniform float uUseTex, uTri, uUVm, uObj, uLit, uNK, uSK, uRough, uSpec, uMetal, uSSS, uCaus, uWY, uT, uUseLM, uGain, uFoam, uTime, uWet, uLeaf;
    uniform vec4 uShP; uniform vec2 uShR; uniform float uShZ; uniform vec4 uSpi; uniform vec3 uSpiC; uniform float uSpiK, uSpiF; uniform vec4 uPour;
    ${BTH_ENV}
    ${BTH_CAUS}
    ${B2_WV}
    vec3 slope(vec3 t){ return vec3((t.xy-0.5)*2.0, t.z); }
    float vor(vec3 p, out vec3 g){ vec3 b=floor(p), f=fract(p); float d1=9.0, d2=9.0; vec3 o=vec3(0.0); for(int k=-1;k<=1;k++) for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec3 c=vec3(float(i),float(j),float(k)); vec3 h=fract(sin(vec3(dot(b+c,vec3(127.1,311.7,74.7)),dot(b+c,vec3(269.5,183.3,246.1)),dot(b+c,vec3(113.5,271.9,124.6))))*43758.5453); vec3 q=c+h-f; float d=dot(q,q); if(d<d1){ d2=d1; d1=d; o=q; } else if(d<d2) d2=d; } g=o; return sqrt(d2)-sqrt(d1); }
    void main(){
      vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; vec3 n0=n; vec3 V=normalize(cameraPosition-vW), L=normalize(vec3(-0.45,0.66,0.60)), sun=vec3(1.0,0.93,0.80);
      float sh=1.0;
      if(uUseTex>0.5){
        if(uUVm>0.5){ vec3 t=slope(texture2D(uTex,vUV*vec2(uTri,uUVm)).rgb); sh=t.z; vec3 dx=dFdx(vW), dy=dFdy(vW); vec2 du=dFdx(vUV), dv=dFdy(vUV); float det=du.x*dv.y-dv.x*du.y; vec3 T=(dx*dv.y-dy*du.y)*sign(det), Bt=(dy*du.x-dx*dv.x)*sign(det); T=normalize(T+vec3(1e-6)); Bt=normalize(Bt+vec3(1e-6)); n=normalize(n-(T*t.x+Bt*t.y)*uNK); }
        else { vec3 P=uObj>0.5 ? vO : vW, an=abs(uObj>0.5 ? vON : n)+0.001; an=an*an*an; an/=(an.x+an.y+an.z); vec3 tx=slope(texture2D(uTex,P.zy/uTri).rgb), ty=slope(texture2D(uTex,P.xz/uTri).rgb), tz=slope(texture2D(uTex,P.xy/uTri).rgb);
          sh=tx.z*an.x+ty.z*an.y+tz.z*an.z; n=normalize(n-uNK*(vec3(0.0,tx.y,tx.x)*an.x+vec3(ty.x,0.0,ty.y)*an.y+vec3(tz.x,tz.y,0.0)*an.z)); } }
      float ao=vA; vec3 irid=vec3(0.0);
      if(uFoam>0.0){ vec3 g; float e=vor(vO/uFoam, g), e2; vec3 g2; e2=vor(vO/(uFoam*0.42)+3.7, g2); vec3 bn=normalize(-g+vec3(1e-4)), bn2=normalize(-g2+vec3(1e-4)); float big=smoothstep(0.02,0.16,e); n=normalize(n*0.75+bn*0.55*big+bn2*0.28); sh*=mix(0.80,1.0,big)*mix(0.90,1.0,smoothstep(0.0,0.2,e2)); irid=(0.5+0.5*cos(6.2832*(vec3(0.0,0.33,0.67)+dot(n,V)*1.5+uTime*0.04)))-0.5; }
      vec3 base=uCol*vC*mix(1.0,sh,uSK);
      if(uSpiK>0.0 && (abs(n0.z)>0.55 || n0.y>0.55)){ vec3 sd=vW-uSpi.xyz; vec2 q=n0.y>0.55 ? vec2(sd.x,-sd.z) : sd.xy; float sr=length(q)/uSpi.w; if(sr<1.0){ float sa=atan(q.y,q.x)/6.2831853, sf=fract(sr*2.2-sa); float band=smoothstep(0.02,0.10,sf)*(1.0-smoothstep(0.34,0.44,sf))*(1.0-smoothstep(0.86,1.0,sr)); base=mix(base, uSpiC*mix(1.0,sh,uSK)*(1.0+0.35*uSpiF), band*uSpiK); } }
      if(uUseLM>0.5) base*=texture2D(uLM, vec2((vW.x/32.0+44.0)/256.0, (vW.y/32.0+32.0)/64.0)).rgb*vec3(1.13,1.11,1.075);
      /* wet: a toy is darker and shinier just over the water it bobs in */
      float wy=-uWY_()-wv(vW.x), ab=vW.y-wy, wet=uWet*(1.0-smoothstep(3.0,12.0,ab+1.1*sin(vW.x*0.13)+0.6*sin(vW.x*0.31+2.0)));
      float rough=mix(uRough, 0.12, wet), spec=mix(uSpec, max(uSpec,0.75)*(uNK*uUseTex>0.7 ? 0.22 : 1.0), wet); base*=1.0-0.22*wet;
      float ndv=max(dot(n,V),0.0), ndl=dot(n,L); vec3 col;
      if(uLit>0.5){ float wr=max(0.0,(ndl+uSSS*0.55)/(1.0+uSSS*0.55)); vec3 amb=mix(vec3(0.50,0.60,0.66), vec3(0.80,0.86,0.93), n.y*0.5+0.5); col=base*(amb*(0.30+0.70*ao)*0.80+sun*wr*mix(0.45,1.0,ao)*0.62); col+=base*base*uSSS*sun*(pow(1.0-ndv,2.0)*0.22+max(0.0,-ndl)*0.16); }
      else { col=base*uGain*(1.0+0.45*(dot(n,L)-dot(n0,L))); if(uLeaf>0.0) col+=vec3(0.10,0.16,0.03)*pow(max(0.0,dot(-L,n0)),1.0)*uLeaf*vC.g*2.0; }
      float fres=pow(1.0-ndv,5.0); vec3 rr=reflect(-V,n), e=benv(rr, rough); float occ=mix(0.35,1.0,ao)*(uLit>0.5 ? 1.0 : mix(1.0, smoothstep(0.05,0.5,max(vC.r,max(vC.g,vC.b))), 0.6));
      col=mix(col, e*uCol*mix(0.75,1.05,vC.g), uMetal);
      col+=e*(0.04+0.60*fres)*spec*(1.0-uMetal)*occ;
      float gl=pow(max(dot(n,normalize(L+V)),0.0), mix(420.0,18.0,sqrt(rough))); col+=sun*gl*spec*(1.0-rough*0.8)*1.25*occ;
      col+=irid*0.16*(0.4+fres);
      /* the water's light: the bright net on everything under it, and thrown up, faint and slow, on the wall just over it */
      if(uCaus>0.0){ float dd=-ab;
        if(dd>-150.0){ float c1=bcaus(vW.xy/vec2(230.0,150.0)+vec2(vW.z/310.0,0.0), uT*0.34), c2=bcaus(vW.xz/190.0+0.37, uT*0.42+2.0);
          if(dd>0.0){ float cz=mix(c1,c2,smoothstep(0.3,0.8,n0.y)*(1.0-uLit)); float k=smoothstep(0.0,10.0,dd); col+=vec3(0.80,1.0,0.94)*cz*uCaus*0.55*k*exp(-dd/260.0); col*=mix(vec3(1.0), vec3(0.30,0.80,0.86), k*(0.45+0.55*smoothstep(0.0,170.0,dd))); }
          else col+=sun*c1*uCaus*0.16*exp(dd/46.0)*(1.0-uMetal)*step(0.0,uWallL_()); } }
      if(uShP.w>0.0){ float dy=uShP.y-vW.y; float band=smoothstep(-6.0,-1.0,dy)*(1.0-smoothstep(10.0,22.0,dy)); vec2 q=vec2(vW.x-uShP.x, vW.z-uShZ)/(uShR*(1.0+uShP.z/220.0)); float s2=(1.0-smoothstep(0.25,1.0,length(q)))*band*uShP.w/(1.0+uShP.z/140.0); col*=1.0-0.48*s2; }
      gl_FragColor=vec4(col,1.0); }`.replace("uWY_()","uWYp").replace("uWallL_()","1.0").replace("uniform float uUseTex","uniform float uWYp; uniform float uUseTex");
  const B2_WVS=`uniform float uT, uWY, uTime; uniform vec4 uPour; varying vec3 vW; ${B2_WV}
    void main(){ vec4 w=modelMatrix*vec4(position,1.0); float d=-w.z/32.0, far=min(1.0, abs(d)/4.0), k=w.x/32.0;
      w.y=-uWY-wv(w.x)+32.0*far*(0.07*sin(d*0.45+k*0.12-uTime*0.8)+0.04*sin(d*1.1-k*0.3+uTime*1.3));
      if(uPour.z>0.0){ float r=length(vec2(k-uPour.x, d-uPour.y)); w.y+=32.0*uPour.z*(0.20*sin(r*1.5-uTime*8.0)*exp(-r*0.16)*smoothstep(0.6,2.0,r)+0.35*exp(-r*r*0.25)); }
      vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
  /* THE WATER'S TOP: clear blue-green, rolling in long smooth swells that break the window into glints; each toy leaves its color
     lying in it and a bright lip of water round itself; soap foam drifts in rafts of real bubbles, thick along the back */
  const B2_WFS=`varying vec3 vW; uniform float uT, uTime, uBack; uniform vec4 uPour; uniform vec4 uToy[5]; uniform vec3 uToyC[5];
    ${BTH_ENV}
    float h1(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } vec2 h2(vec2 p){ return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453); }
    float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*f*(f*(f*6.0-15.0)+10.0); return mix(mix(h1(i),h1(i+vec2(1.0,0.0)),f.x), mix(h1(i+vec2(0.0,1.0)),h1(i+vec2(1.0,1.0)),f.x), f.y); }
    float hgt(vec2 q){ vec2 w=vec2(vn(q*0.35+uTime*0.12),vn(q*0.35+7.0-uTime*0.10))*1.6; return vn(q*vec2(0.55,0.85)+w+vec2(uTime*0.22,-uTime*0.10))*1.0+vn(q*vec2(1.3,1.9)-w*0.6+vec2(-uTime*0.30,uTime*0.26))*0.42+vn(q*2.9+w+uTime*0.45)*0.05; }
    /* one layer of soap bubbles: rgb its look, a how much is there */
    vec4 bubs(vec2 q, float sz, float keep, vec3 V){ vec2 p=q/sz, b=floor(p), f=fract(p); vec4 o=vec4(0.0); float bd=9.0; vec2 bo=vec2(0.0); float br=1.0, bh=0.0;
      for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec2 g=vec2(float(i),float(j)), h=h2(b+g); float r=0.34+0.30*h.x; vec2 c=g+0.5+(h-0.5)*0.55-f; float d=length(c)/r; if(h.y<keep && d<bd){ bd=d; bo=-c/r; br=r; bh=h.x; } }
      if(bd<1.0){ float z=sqrt(max(0.0,1.0-bd*bd)); vec3 n=vec3(bo.x, z, -bo.y); float rim=pow(1.0-z,1.6); float gl=smoothstep(0.90,0.97,dot(n,normalize(vec3(-0.45,0.80,0.45)))), g2=smoothstep(0.93,0.98,dot(n,normalize(vec3(0.42,0.55,-0.5)))); vec3 ir=0.5+0.5*cos(6.2832*(vec3(0.0,0.33,0.67)+z*1.1+bh*2.0+uTime*0.06)); vec3 c=mix(vec3(0.80,0.93,0.95), vec3(1.0), rim)+(ir-0.5)*0.26*(1.0-z*0.5); c-=0.16*smoothstep(0.72,0.98,bd)*step(0.0,bo.y); o=vec4(c+gl*0.6+g2*0.25, 0.30+0.62*rim+gl*0.6); }
      return o; }
    void main(){ float k=vW.x/32.0, d=-vW.z/32.0; vec2 q=vec2(k,d); float e=0.05;
      float sl=0.14*0.18*cos(k*0.18-uT*0.9)+0.10*0.55*cos(k*0.55-uT*1.6)+0.05*1.3*cos(k*1.3+uT*2.3);
      float h0=hgt(q), hx=(hgt(q+vec2(e,0.0))-h0)/e, hz=(hgt(q+vec2(0.0,e))-h0)/e; vec3 n=normalize(vec3(sl-hx*0.115, 1.0, hz*0.115));
      float pr=length(q-uPour.xy), pfo=0.0;
      if(uPour.z>0.0){ vec2 dir=(q-uPour.xy)/max(pr,0.01); float slp=uPour.z*0.30*cos(pr*1.5-uTime*8.0)*exp(-pr*0.16)*smoothstep(0.6,2.0,pr); n=normalize(n+vec3(-dir.x*slp,0.0,dir.y*slp)*0.9); pfo=uPour.z*(1.0-smoothstep(1.5,6.0,pr+1.5*(vn(q*2.0+uTime*0.7)-0.5))); }
      vec3 V=normalize(cameraPosition-vW); float ndv=max(dot(n,V),0.0), fr=0.03+0.97*pow(1.0-ndv,3.6);
      vec3 R=reflect(-V,n); R.y=abs(R.y); vec3 L=normalize(vec3(-0.45,0.66,0.60));
      /* the body of it: deep teal toward you, clear turquoise over the shallows, lit from inside where a swell stands up */
      vec3 deep=vec3(0.015,0.42,0.50), clr=vec3(0.16,0.80,0.80); vec3 body=mix(deep, clr, smoothstep(0.55,1.15,h0)*0.75+0.25*smoothstep(4.0,20.0,d));
      vec3 sky=benv(R,0.02); sky=mix(sky, sky*vec3(0.62,1.0,1.02), 0.75);
      vec3 col=mix(body, sky*1.05, clamp(fr*0.72,0.0,0.62));
      float al=mix(0.60,0.92,fr);
      /* the toys: their color broken up in the water in front of them, a dark line and a bright lip where the water climbs them */
      for(int i=0;i<5;i++){ vec4 t=uToy[i]; if(t.w<=0.0) continue; vec2 c=vec2((k-t.x)/t.y, (d-t.z)/t.w); float r=length(vec2(pow(abs(c.x),2.6),pow(abs(c.y),2.6))); r=pow(r,1.0/2.6);
        float refl=smoothstep(1.0,0.75,abs(c.x+hx*0.10))*smoothstep(-2.7,-1.0,c.y+hz*0.25)*step(c.y,0.2); col=mix(col, uToyC[i]*0.86, refl*0.42*(0.6+0.4*sin(h0*9.0)));
        float edge=(r-1.0)*min(t.y,t.w); float lip=smoothstep(0.17,0.05,abs(edge-0.05-0.05*(h0-0.8))); col=mix(col, vec3(0.94,1.0,1.0), lip*0.75); al=max(al,lip*0.85); col*=1.0-0.30*smoothstep(0.75,0.1,edge)*step(0.0,edge)*(1.0-lip); }
      float s1=pow(max(dot(n,normalize(L+V)),0.0),900.0), s2=pow(max(dot(n,normalize(L+V)),0.0),90.0); col+=vec3(1.0,0.95,0.84)*(s1*3.2+s2*0.30);
      /* threads of light where two swells cross */
      float th=1.0-abs(2.0*fract(h0*3.0)-1.0); col+=vec3(0.55,1.0,0.95)*smoothstep(0.90,1.0,th)*0.10*(1.0-fr);
      /* foam: a raft's thick middle is packed small bubbles, its edges thin out to a few big ones */
      vec2 sq=q+vec2(uTime*0.05, sin(uTime*0.1+k*0.05)*0.3)+vec2(hx,hz)*0.03; float isl=vn(sq*vec2(0.22,0.40))*0.62+vn(sq*vec2(0.7,1.0)+3.1)*0.28+vn(sq*2.6)*0.10; float am=isl+0.34*smoothstep(uBack-6.0,uBack-0.4,d)-0.16*(1.0-smoothstep(1.5,3.8,abs(d-0.2)));
      float raft=smoothstep(0.60,0.74,am), fringe=smoothstep(0.52,0.64,am);
      if(fringe>0.0){ float lod=1.0-smoothstep(0.02,0.06,max(fwidth(sq.x),fwidth(sq.y)*0.5)); vec4 b1=bubs(sq,0.95,fringe*0.70,V), b2=bubs(sq+4.0,0.48,fringe*0.95,V), b3=bubs(sq+9.0,0.25,raft,V); b2.a*=mix(0.5,1.0,lod); b3.a*=lod; vec3 fc=vec3(0.90,0.965,0.975)*(0.90+0.10*vn(sq*5.0)); float fa=raft*0.86; col*=1.0-0.12*fringe*(1.0-raft);
        fc=mix(fc,b3.rgb,b3.a*0.8); fa=max(fa,b3.a*raft); fc=mix(fc,b2.rgb,b2.a); fa=max(fa,b2.a*fringe); fc=mix(fc,b1.rgb,b1.a*0.9); fa=max(fa,b1.a*fringe); col=mix(col,fc,fa); al=max(al,fa*0.97); }
      col=mix(col, vec3(0.96,0.99,1.0), pfo*0.85); al=max(al,pfo*0.9);
      gl_FragColor=vec4(col, clamp(al+s1,0.0,0.98)); }`;
  /* THE WATER SEEN THROUGH ITS CUT FACE: glassy, bright under the skin, going down to deep teal; shafts of sun sway through it,
     the net of light runs under the surface, small bubbles climb */
  const B2_CFS=`varying vec2 vQ; varying vec3 vW; uniform float uTime, uT;
    ${BTH_CAUS}
    float h1(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
    float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h1(i),h1(i+vec2(1.0,0.0)),f.x), mix(h1(i+vec2(0.0,1.0)),h1(i+vec2(1.0,1.0)),f.x), f.y); }
    void main(){ float d=max(0.0,vQ.y), x=vQ.x; float q=smoothstep(0.0,6.2,d);
      vec3 col=mix(vec3(0.22,0.86,0.84), vec3(0.015,0.40,0.52), pow(q,0.75)); col=mix(col, vec3(0.01,0.24,0.38), smoothstep(4.5,8.0,d)*0.8);
      float sx=x-d*0.62; float ray=vn(vec2(sx*0.42+uTime*0.06, uTime*0.10))*0.6+vn(vec2(sx*1.25-uTime*0.09, 4.0+uTime*0.16))*0.4; ray=smoothstep(0.50,0.82,ray); float fall=exp(-d*0.26)*smoothstep(0.0,0.5,d); col+=vec3(0.62,0.98,0.86)*ray*0.42*fall;
      float c=bcaus(vec2(x/7.6, d/4.2+uT*0.01), uT*0.40)*0.7+bcaus(vec2(x/4.4+0.3, d/2.6), uT*0.31+3.0)*0.35; col+=vec3(0.75,1.0,0.95)*c*0.34*exp(-d*0.75)*smoothstep(0.05,0.4,d);
      float bb=0.0; for(int i=0;i<3;i++){ float s=1.0+float(i)*0.9; vec2 p=vec2(x*s, d*s+uTime*(0.55+0.22*float(i))); vec2 id=floor(p); vec2 h=vec2(h1(id+float(i)*17.0),h1(id+31.0)); if(h.x>0.80){ vec2 o=fract(p)-0.5-0.28*(h-0.5)+vec2(0.10*sin(uTime*2.0+h.y*20.0),0.0); float r=0.05+0.08*h.y; float dd=length(o)/r; bb+=(smoothstep(1.0,0.86,dd)*0.30+smoothstep(0.86,0.96,dd)*smoothstep(1.06,0.98,dd)*0.6+smoothstep(0.45,0.1,length(o/r+vec2(0.35,0.35)))*0.8)*smoothstep(0.2,0.9,d)*(1.0-smoothstep(4.0,6.5,d)); } } col+=vec3(0.85,1.0,1.0)*bb*0.55;
      float skin=smoothstep(0.17,0.10,d)*smoothstep(0.0,0.03,d+0.02), under=smoothstep(0.17,0.22,d)*smoothstep(0.55,0.22,d); col=mix(col, vec3(0.90,1.0,0.99), skin*0.80); col=mix(col, vec3(0.02,0.40,0.46), under*0.40);
      gl_FragColor=vec4(col, clamp(0.40+0.42*q+ray*fall*0.22+skin*0.5+under*0.18+bb*0.4,0.0,0.94)); }`;
  let B2C=null;
  function b2Load(){ const MJ=(window.__models||{}).bth2_set; if(!MJ) { xmModel("bth2_set",{}); return null; } if(B2C) return B2C; for(let i=0;i<5;i++){ B2TOY.value.push(new T3.Vector4(0,0,0,0)); B2TOYC.value.push(new T3.Vector3(1,1,1)); } const g=xmModel("bth2_set",{default:new T3.MeshBasicMaterial()}); if(!g) return null; const G={}; g.children.forEach(m=>{ G[m.userData.mat]=m.geometry; if(!m.geometry.boundingBox) m.geometry.computeBoundingBox(); for(const k of ["position"]) { const a=m.geometry.attributes[k].array; for(let i=0;i<a.length;i++) a[i]*=TL; } m.geometry.computeBoundingBox(); m.geometry.computeBoundingSphere(); });
    const TX=MJ.json.extras.tex, T={}; for(const k in TX){ const sz={env:[512,768],env0:[512,768],lm:[2048,512],tile:[1024,1024],leaf:[1024,512],slate:[1024,1024]}[k]||[512,512], cv=document.createElement("canvas"); cv.width=sz[0]; cv.height=sz[1]; const x=cv.getContext("2d"); x.fillStyle=k==="env"||k==="env0" ? "#b9c0c2" : k==="lm" ? "#b4b8b6" : "rgb(128,128,235)"; x.fillRect(0,0,sz[0],sz[1]);
      const t=cvTex(cv); if(k==="env"||k==="env0"||k==="lm"){ t.wrapS=k==="lm" ? T3.ClampToEdgeWrapping : T3.RepeatWrapping; t.wrapT=T3.ClampToEdgeWrapping; t.generateMipmaps=false; t.minFilter=t.magFilter=T3.LinearFilter; } else { t.wrapS=t.wrapT=T3.RepeatWrapping; try{ t.anisotropy=Math.min(8, renderer.capabilities.getMaxAnisotropy()); }catch(e){} }
      const im=new Image(); im.onload=()=>{ x.drawImage(im,0,0,sz[0],sz[1]); t.needsUpdate=true; }; im.src=TX[k]; T[k]=t; }
    return (B2C={G,T}); }
'''
R(BB, SH+BB)
# ------------------------------------------------ building it
L="  function buildBath(){"
R("    const M={\n      porc:", r'''    const B2=b2Load(); if(B2){ B2ENVU.value=B2.T.env; B2ENVON.value=1; } else B2ENVON.value=0;
    const b2m=(o)=>new T3.ShaderMaterial({ vertexShader:B2_VS, fragmentShader:B2_FS, side:o.double?T3.DoubleSide:T3.FrontSide, extensions:{derivatives:true}, uniforms:{
      uCol:{value:new T3.Vector3(...(o.col||[1,1,1]))}, uTex:{value:o.tex||null}, uUseTex:{value:o.tex?1:0}, uTri:{value:o.uv ? o.uv[0] : (o.tri||4)*TL}, uUVm:{value:o.uv ? o.uv[1] : 0}, uObj:{value:o.obj?1:0}, uLit:{value:o.lit?1:0}, uNK:{value:o.nk==null?1:o.nk}, uSK:{value:o.sk==null?1:o.sk}, uGain:{value:o.gain||1.06},
      uRough:{value:o.rough==null?0.4:o.rough}, uSpec:{value:o.spec==null?1:o.spec}, uMetal:{value:o.metal||0}, uSSS:{value:o.sss||0}, uCaus:{value:o.caus||0}, uWYp:UWYP, uT:UT, uTime:FOGU.time, uUseLM:{value:o.lm?1:0}, uLM:{value:o.lm||null}, uFoam:{value:(o.foam||0)*TL}, uWet:{value:o.wet||0}, uLeaf:{value:o.leaf||0},
      uDent:{value:new T3.Vector4(0,0,0,1)}, uDentH:{value:o.dent||0}, uSpi:{value:new T3.Vector4(0,0,0,1)}, uSpiC:{value:new T3.Vector3(...(o.spiC||[0.9,0.96,1.0]))}, uSpiK:{value:o.spiK||0}, uSpiF:{value:0}, uPour:{value:new T3.Vector4(0,0,0,0)}, uWY:UWY, uShP:SHU.p, uShR:SHU.r, uShZ:SHU.z, uEnv:B2ENVU, uEnvOn:B2ENVON } });
    const M={
      porc:''', L)
R("    const UT={value:0}, UWY={value:-WYpx};","    const UT={value:0}, UWY={value:-WYpx}, UWYP={value:WYpx};",L)
R("    const B={}; const bat=(k)=>(B[k]||(B[k]=new Batch()));\n", r'''    const B={}; const bat=(k)=>(B[k]||(B[k]=new Batch()));
    if(B2){ const T=B2.T, S={ b2_tub:{rough:0.10, spec:0.95, caus:1, gain:1.06, col:[1.0,0.985,0.96]}, b2_out:{rough:0.30, spec:0.85, gain:1.20, col:[1.0,0.985,0.96]}, b2_chips:{rough:0.95, spec:0.08, gain:1.3}, b2_plaster:{rough:0.4, spec:0.4, gain:1.35}, b2_chrome:{metal:1, rough:0.04}, b2_chrome2:{metal:1, rough:0.12}, b2_brass:{metal:1, rough:0.18, col:[1.0,0.78,0.42]},
        b2_pot:{rough:0.75, spec:0.35, tex:T.foam, tri:3, nk:0.25, sk:0.3, gain:1.45}, b2_soil:{rough:0.95, spec:0.08, tex:T.sponge, tri:1.6, nk:0.6, sk:0.5, gain:1.35}, b2_bark:{rough:0.8, spec:0.35, tex:T.bark, uv:[1,14], nk:0.7, gain:1.25}, b2_sheath:{rough:0.30, spec:0.9, gain:1.2},
        b2_leaf:{rough:0.16, spec:1.15, tex:T.leaf, uv:[1,1], nk:0.32, sk:1, gain:1.42, leaf:1}, b2_leafu:{rough:0.5, spec:0.5, tex:T.leaf, uv:[1,1], nk:0.5, sk:1, gain:1.38, leaf:1}, b2_rib:{rough:0.35, spec:0.7, gain:1.30},
        b2_ceramicG:{rough:0.10, spec:1.0, gain:1.12}, b2_ceramicW:{rough:0.14, spec:1.0}, b2_ceramicB:{rough:0.10, spec:1.0, gain:1.12}, b2_ceramicC:{rough:0.5, spec:0.5}, b2_amber:{rough:0.05, spec:1.3, gain:1.25, leaf:0}, b2_glass:{rough:0.04, spec:1.5}, b2_cork:{rough:0.9, spec:0.1, tex:T.sponge, tri:0.8, nk:0.5}, b2_twine:{rough:0.9, spec:0.1}, b2_wax:{rough:0.45, spec:0.5, gain:1.15},
        b2_ink:{rough:0.35, spec:0.6}, b2_paper:{rough:0.85, spec:0.1}, b2_wood:{rough:0.38, spec:0.6, gain:1.1}, b2_teak:{rough:0.45, spec:0.5}, b2_bristle:{rough:0.9, spec:0.15}, b2_ssponge:{rough:0.95, spec:0.1, tex:T.sponge, tri:0.9, nk:0.8, sk:0.7, gain:1.25}, b2_rubber:{rough:0.3, spec:0.8, gain:1.2},
        b2_terry:{rough:0.95, spec:0.12, tex:T.terry, tri:2.2, nk:0.45, sk:0.55, gain:1.25} };
      for(const k in S){ if(!B2.G[k]) continue; const m=new T3.Mesh(B2.G[k], b2m(S[k])); m.userData.noGround=true; m.userData.b2=k; scene.add(m); }
      { const g=new T3.PlaneGeometry(420*TL, 122*TL); g.translate(84*TL, (ROOMU+61)*TL, -WALLD*TL); const n=g.attributes.position.count; g.setAttribute("acol", new T3.Float32BufferAttribute(new Array(n*3).fill(1),3)); g.setAttribute("aao", new T3.Float32BufferAttribute(new Array(n).fill(1),1)); g.setAttribute("auv", new T3.Float32BufferAttribute(new Array(n*2).fill(0),2));
        const m=new T3.Mesh(g, b2m({tex:T.foam, tri:2.6, nk:0.10, sk:0.10, rough:0.8, spec:0.12, lm:T.lm, gain:0.95})); m.userData.noGround=true; m.frustumCulled=false; scene.add(m); }
      if(B2.G.b2_floor){ const f=b2m({rough:0.35, spec:0.5}); f.fragmentShader=f.fragmentShader.replace("vec3 base=uCol*vC*mix(1.0,sh,uSK);","vec2 fq=vec2(vW.x+90.0,-vW.z-40.0)/(32.0*vec2(9.5,9.5)); fq.x+=floor(fq.y)*0.42; vec2 fi=floor(fq), fu=fract(fq), fe=min(fu,1.0-fu)*304.0; float fh=fract(sin(dot(fi,vec2(12.9,78.2)))*43758.5); vec2 fg=fh>0.5 ? fu : vec2(1.0-fu.x,fu.y); if(fract(fh*7.0)>0.5) fg.y=1.0-fg.y; vec3 st=texture2D(uLM, fg.yx*0.96+0.02).rgb; st=mix(vec3(dot(st,vec3(0.333))), st, 0.62); st=max(vec3(0.0), (st-0.245)*1.35+0.255); float lu=dot(st,vec2(0.333,0.334).xyy); vec3 base=mix(st*(0.90+0.20*fract(fh*3.0)), vec3(0.47,0.45,0.41), 1.0-smoothstep(0.7,1.8,min(fe.x,fe.y)))*(vC/vec3(0.30,0.295,0.285)); sh=lu*3.0;"); f.uniforms.uLM.value=T.slate; const m=new T3.Mesh(B2.G.b2_floor, f); m.userData.noGround=true; scene.add(m); }
      const lit=(o)=>b2m(Object.assign({lit:1, caus:0.8, wet:1},o));
      M.duck=lit({col:[1.0,0.80,0.06], rough:0.20, spec:0.85, sss:0.9}); M.bill=lit({col:[1.0,0.42,0.05], rough:0.24, spec:0.8, sss:0.6}); M.eye2=lit({col:[0.02,0.02,0.025], rough:0.03, spec:1.6, wet:0});
      const sp=(c)=>lit({col:c, tex:T.sponge, tri:1.5, obj:1, nk:0.95, sk:0.85, rough:0.92, spec:0.12, sss:0.7, dent:1.6*TL}); M.sponge=[sp([1.0,0.80,0.24]), sp([1.0,0.52,0.42]), sp([0.40,0.86,0.66])]; M.spongeMk=()=>lit({col:[0.10,0.42,1.0], tex:T.sponge, tri:1.5, obj:1, nk:0.95, sk:0.85, rough:0.9, spec:0.14, sss:0.5, dent:1.6*TL, spiK:0.95, spiC:[0.80,0.93,1.05]});
      M.soap=[lit({col:[1.0,0.70,0.76], rough:0.26, spec:0.9, sss:1.2}), lit({col:[0.78,0.72,1.0], rough:0.26, spec:0.9, sss:1.2})];
      M.foam=lit({col:[0.97,0.99,1.0], rough:0.28, spec:0.6, sss:1.0, foam:0.34, wet:0}); M.suds=lit({col:[0.97,0.99,1.0], rough:0.28, spec:0.6, sss:1.0, foam:0.30, wet:0});
      M.foamLetter=(c,pad)=>lit(Object.assign({col:c, tex:T.foam, tri:1.1, obj:1, nk:0.55, sk:1, rough:0.58, spec:0.42, sss:0.6, caus:0.5}, pad ? {spiK:0.92, spiC:[0.92,0.97,1.08]} : {})); }
''',L)
R("const TUBM=(()=>{ const MJ","const TUBM=B2 ? (()=>{ if(B2.T.env0){ BTH_ENVU.value=B2.T.env0; BTH_ENVON.value=1; } M.porc.uniforms.uFoot.value=0; M.porcG.uniforms.uFoot.value=0; return true; })() : (()=>{ const MJ",L)
# the cut face
i=s.index("const mat=new T3.ShaderMaterial({ transparent:true, depthWrite:false, side:T3.DoubleSide, uniforms:{ uT:UT, uWY:{value:WYpx}, uTime:FOGU.time },", s.index(L)); j=s.index("const m=new T3.Mesh(g, mat); m.renderOrder=3; m.frustumCulled=false;",i); s=s[:j]+"if(B2){ mat.fragmentShader=B2_CFS; }\n        "+s[j:]
# the room
R('    bthQuad(bat("wall"), [-200,WALLD,ROOMU]','    if(!B2){ bthQuad(bat("wall"), [-200,WALLD,ROOMU]',L)
i=s.index("/* THE FAUCET: a wide chrome blade",s.index(L)); s=s[:i].rstrip()+" }\n\n    "+s[i:]
R('const FAU=xmModel("bth_faucet", { default:M.chrome })','const FAU=B2 ? {scale:{setScalar(){}}, b2:1} : xmModel("bth_faucet", { default:M.chrome })',L); R("if(FAU){ FAU.scale.setScalar(TL); scene.add(FAU); }","if(FAU && !FAU.b2){ FAU.scale.setScalar(TL); scene.add(FAU); }",L)
R("M.chromeD }) : null;","B2 ? b2m({metal:1, rough:0.04, double:true}) : M.chromeD }) : null;",L)
R("    { const ox=cols-22, ou=GY+4.3","    if(!B2){ const ox=cols-22, ou=GY+4.3",L)
R('const TOW=xmModel("bth_towel"','const TOW=B2 ? {b2:1} : xmModel("bth_towel"',L); R("if(TOW){ TOW.scale.setScalar(TL)","if(TOW && !TOW.b2){ TOW.scale.setScalar(TL)",L)
R('    { const Bc=bat("chrome"), tu=RIMI+6.5;','    if(!B2){ const Bc=bat("chrome"), tu=RIMI+6.5;',L)
R("    { const ru=RIMTOP-0.02, rd=DB+0.07*(RIMI-(FLOOR+RB))+0.85;","    if(B2) TH.candle={x:86.07, d:23.6, u:RIMTOP+2.95}; else { const ru=RIMTOP-0.02, rd=DB+0.07*(RIMI-(FLOOR+RB))+0.85;",L)
R("const PLM=(()=>{ const MJ","const PLM=B2 ? null : (()=>{ const MJ",L); R("    if(PL1){ PL1.scale.setScalar(TL);","    if(B2){} else if(PL1){ PL1.scale.setScalar(TL);",L)
R('if(S.k==="caddy"){ const Bc=bat("chrome");','if(B2){ if(S.k==="shelf") TH.shelfDuck={x:x1-0.7, d:BD+0.35, u:top}; } else if(S.k==="caddy"){ const Bc=bat("chrome");',L)
# letters
R('        /* (v150) ITS SHADOW on the tub wall: the glyph',r'''        const bg=B2 && B2.G["foam_"+ch]; let g2=null; if(bg){ g2=new T3.BufferGeometry(); const a=bg.attributes.position.array, b=bg.attributes.normal.array, m=a.length/3, P2=new Float32Array(m*3), N2=new Float32Array(m*3); for(let i=0;i<m;i++){ P2[i*3]=a[i*3]; P2[i*3+1]=-a[i*3+2]; P2[i*3+2]=a[i*3+1]; N2[i*3]=b[i*3]; N2[i*3+1]=-b[i*3+2]; N2[i*3+2]=b[i*3+1]; }
          g2.setAttribute("position", new T3.BufferAttribute(P2,3)); g2.setAttribute("normal", new T3.BufferAttribute(N2,3)); for(const k of ["acol","aao","auv"]) g2.setAttribute(k, bg.attributes[k]); g2.setIndex(bg.index); }
        /* (v150) ITS SHADOW on the tub wall: the glyph''',L)
R("return (GG[ch]={g, bot:p.bot, sg, st}); };","return (GG[ch]={g:g2||g, bot:p.bot, sg, st}); };",L)
R("if(!M[key]){ const n=parseInt(F.col.slice(1),16); M[key]=bm({","if(!M[key]){ const n=parseInt(F.col.slice(1),16); M[key]=B2 ? M.foamLetter([(n>>16&255)/255*1.02,(n>>8&255)/255*1.02,(n&255)/255*1.02]) : bm({",L)
R("if(F.pad){ const n=parseInt(F.col.slice(1),16);\n          m.material=bm({","if(F.pad){ const n=parseInt(F.col.slice(1),16);\n          m.material=B2 ? M.foamLetter([(n>>16&255)/255,(n>>8&255)/255,(n&255)/255],1) : bm({",L)
# the water's top
R("const mat=new T3.ShaderMaterial({ transparent:true, depthWrite:false, vertexShader:BTH_WVS, fragmentShader:BTH_WFS,","const mat=new T3.ShaderMaterial({ transparent:true, depthWrite:false, extensions:{derivatives:true}, vertexShader:B2 ? B2_WVS : BTH_WVS, fragmentShader:B2 ? B2_WFS : BTH_WFS,",L)
R("uPour:{value:new T3.Vector4(0,0,0,0)}, uEnv:BTH_ENVU, uEnvOn:BTH_ENVON } });\n      const m=new T3.Mesh(g, mat); m.position.set((x0+x1)/2*TL","uPour:{value:new T3.Vector4(0,0,0,0)}, uToy:B2TOY, uToyC:B2TOYC, uEnv:B2 ? B2ENVU : BTH_ENVU, uEnvOn:B2 ? B2ENVON : BTH_ENVON } });\n      const m=new T3.Mesh(g, mat); m.position.set((x0+x1)/2*TL",L)
# toys
R("    const duckG={}, boatG={}, padG={};","    const duckG={}, boatG={}, padG={}; TH.bath.b2=!!B2; const b2g=(n)=>B2 && B2.G[n];\n    if(B2) M.eye1=M.eye2; window.__bathScene=scene;",L)
R("const key=hw.toFixed(2); const g=duckG[key]||(duckG[key]=bthDuckS(hw));","const key=hw.toFixed(2); const g=duckG[key]||(duckG[key]=bthDuckS(hw)); if(b2g(\"duck_\"+key)){ g.body=b2g(\"duck_\"+key); g.bill=b2g(\"bill_\"+key); g.eye=b2g(\"eyes_\"+key)||g.eye; }",L)
R("{ const g=bthDuckS(2.1);\n","{ const g=bthDuckS(2.1); if(b2g(\"duck_2.10\")){ g.body=b2g(\"duck_2.10\"); g.bill=b2g(\"bill_2.10\"); g.eye=b2g(\"eyes_2.10\")||g.eye; }\n",L)
R("{ const g=bthDuckS(2.1), root=","{ const g=bthDuckS(2.1); if(b2g(\"duck_2.10\")){ g.body=b2g(\"duck_2.10\"); g.bill=b2g(\"bill_2.10\"); g.eye=b2g(\"eyes_2.10\")||g.eye; } const root=",L)
R("mk(g.gleam, M.gleam,","if(!B2) mk(g.gleam, M.gleam,",L,0)
R("mk(g.eye, M.eye, body);","mk(g.eye, M.eye1||M.eye, body);",L); R("mk(g.eye, M.eye, root);","mk(g.eye, M.eye1||M.eye, root);",L,0)
R("const sm = T.pad ? bm({","const sm = B2 ? (T.pad ? M.spongeMk() : (()=>{ const q=M.sponge[nS++%3], c=b2m({}); c.uniforms=Object.assign({}, q.uniforms, {uDent:{value:new T3.Vector4(0,0,0,1.1*TL)}}); return c; })()) : T.pad ? bm({",L)
R("const sMesh=mk(geoOf(Bq=>sqBox(Bq, V3(0,0,-H), hw, 1.15, H, 0.32)), sm, body);","const sMesh=mk(b2g(\"sponge_\"+hw.toFixed(2)) || geoOf(Bq=>sqBox(Bq, V3(0,0,-H), hw, 1.15, H, 0.32)), sm, body); if(B2){ sm.uniforms.uDent.value.w=(hw<1 ? 0.9 : 1.05)*TL; rec.dent=sm.uniforms.uDent.value; }",L)
R("mk(geoOf(Bq=>sqBox(Bq, V3(0,0,-0.45), hw, 0.82, 0.45, 0.62)), M.soap","mk(b2g(\"soap\") || geoOf(Bq=>sqBox(Bq, V3(0,0,-0.45), hw, 0.82, 0.45, 0.62)), M.soap",L)
R("const r=rng(900+i);\n        mk(geoOf(","const r=rng(900+i);\n        mk(b2g(\"foam\") || geoOf(",L)
R("mk(geoOf(Bq=>{ const n=5+Math.floor(r()*8);","if(B2){ const q=mk(B2.G[\"suds\"+(i%4)], M.suds, g); q.scale.setScalar(0.55+r()*0.5); q.position.y=0.30*TL; q.rotation.y=r()*6.28; } else mk(geoOf(Bq=>{ const n=5+Math.floor(r()*8);",L)
# ------------------------------------------------ how it moves
R('''      if(m.k==="sponge"){ const sq''',r'''      if(m.k==="sponge" && m.dent){ /* (v1224, Eric: "The sponges move odd when step on") it sits still in the water and gives only under his feet */
        const pr=Math.max(-3, Math.min(0.42*TL, dip)); m.root.position.y=-(y-dip); m.root.rotation.z=-Math.atan(tilt); m.dent.z=pr; if(toy && toy.rider) m.dent.x+=((toy.riderX-toy.x)-m.dent.x)*(pr<3 ? 1 : Math.min(1,dt*14)); }
      else if(m.k==="sponge"){ const sq''')
R("  t.dipV += (-t.dip*150 - t.dipV*8)*dt; t.dip += t.dipV*dt;",'''  /* (v1224) a sponge presses in and slowly fills back out; it does not bounce up and down */
  if(t.k==="sponge" && !t.pad){ const w=t.rider ? 0.26*TILE : 0; t.dipV += ((w-t.dip)*(t.rider ? 170 : 34) - t.dipV*(t.rider ? 22 : 13))*dt; } else t.dipV += (-t.dip*150 - t.dipV*8)*dt; t.dip += t.dipV*dt;''')
R("sponge: { tilt:0.06, k:70, c:10, ","sponge: { tilt:0.015, k:40, c:15, ")
# which toys lie in the water near him; far ones not drawn
R("    /* THE BUBBLES */\n    if(G){ const live=G.bubbles;",r'''    if(T.b2 && G){ const px=player.x+player.w/2, near=G.toys.map((q,i)=>[Math.abs(q.x-px),q,i]).filter(a=>!(a[1].gone>0)).sort((a,b)=>a[0]-b[0]).slice(0,5), HD={duck:0.62,boat:0.62,paddle:0.72,sponge:0,soap:0,foam:0}, HC={duck:[1.0,0.78,0.08],soap:[1,0.75,0.82],foam:[0.95,1,1]};
      for(let k=0;k<5;k++){ const v=B2TOY.value[k], c=B2TOYC.value[k]; if(!near[k]){ v.w=0; continue; } const q=near[k][1], i=near[k][2], hw=q.hw/TL, hd=q.k==="sponge" ? 1.16 : q.k==="soap" ? 0.84 : q.k==="foam" ? 0.95 : hw*HD[q.k]; v.set(q.x/TL, hw*(q.k==="sponge" || q.k==="soap" ? 1.01 : q.k==="duck" ? 1.14 : 1.16), q.k==="duck" ? 0.42 : 0, hd);
        if(!T.toyC) T.toyC={}; let a=HC[q.k]; if(!a){ const m=T.toys[i]; let u=null; m.body.traverse(o=>{ if(!u && o.material && o.material.uniforms && o.material.uniforms.uCol) u=o.material.uniforms.uCol.value; }); a=u ? [u.x,u.y,u.z] : [1,1,1]; } c.set(a[0],a[1],a[2]); }
      T.toys.forEach((m,i)=>{ if(m.k!=="foam") m.root.visible=Math.abs(G.toys[i].x-px)<26*TL; }); if(T.letters) T.letters.forEach(l=>{ const v=Math.abs(l.base.elements[12]-px)<30*TL; l.m.visible=v; l.sh.visible=v; }); T.suds.forEach(q=>{ q.g.visible=Math.abs(q.x*TL-px)<30*TL; }); }
    /* THE BUBBLES */
    if(G){ const live=G.bubbles;''')
# ------------------------------------------------ files
R('GZ=new Set(["models/bd_bubble"','GZ=new Set(["models/bth2_set","models/bd_bubble"'); R('const NMS=["bd_bubble",','const NMS=["bth2_set","bd_bubble",')
i=s.index("  const GROUPS={ oak:["); j=s.index("window.__modelGroups=GROUPS",i); g=s[i:j]; m=re.search(r'\bbath:\[[^\]]*\]',g); print(m.group(0)); g=g.replace(m.group(0),'bath:["bth2_set","bth_lever","bd_bubble"]'); s=s[:i]+g+s[j:]
for n in('"bth_plant",','"bth_tub",','"bth_faucet",','"bth_towel",'): i=s.index("const NMS=["); j=s.index("]",i); k=s[i:j].replace(n,''); s=s[:i]+k+s[j:]
R("v1223 · models","v1226 · models")

# ================================================ (v1225) his photo: the pot with real soil, the tub's outside, the caddy
i=s.index("const LEVEL_BATH = ["); j=s.index("];",i); rows=re.findall(r'"([^"\n]*)"',s[i:j]); assert len(rows)==34; import math
def outx(u): t=max(0,min(1,(-15.45-u)/16.55)); f=max(0,(t-.86)/.14); return 11.8+4.7*(.55*t+.45*t**1.8)+1.75*(1-math.sqrt(max(0,1-f*f)))
for r in range(17,32):
    q=list(rows[r]); c0=math.ceil(outx(-(r+1))-1e-6)
    for c in range(12,24):
        if q[c]=='#' and c<c0: q[c]='.'
    if r>=29: q[3]='.'
    rows[r]=''.join(q)
s=s[:i]+"const LEVEL_BATH = [\n"+",\n".join('"'+r+'"' for r in rows)+"\n"+s[j:]
i=s.index("const LEVEL_BATH_BACK = ["); j=s.index("];",i); b=s[i:j]; k=re.findall(r'"([^"\n]*)"',b)[21]; assert k[26:32]=='######'; b=b.replace('"'+k+'"','"'+k[:26]+'......'+k[32:]+'"'); s=s[:i]+b+s[j:]
# the caddy is one walking surface with the letters: level wire, easing over its last bit into the top of the R as that gives under him
R("  if(x<Ls[0].x0-1e-6 || x>Ls[Ls.length-1].x1+1e-6) return null;","""  /* (v1225, Eric: "Walking onto this is glitchy") the wire caddy was a solid block beside the squashy R: pressed down a hair he ran into its side */
  if(x>=25.7 && x<Ls[0].x0){ const k=Math.max(0, Math.min(1, (x-(Ls[0].x0-0.6))/0.6)); return (21*(1-k)-letTopU(Ls[0], Ls[0].x0)*k)*TILE; }
  if(x<Ls[0].x0-1e-6 || x>Ls[Ls.length-1].x1+1e-6) return null;""")
R("{ const _tick=themedTick;\n  themedTick=function(dt){\n    if(!BATHY() || !BATH.on)",r"""/* (v1225, Eric: "The pot should have dirt. Similar to the sand bucket Fungo should be able to sink into it and not float. The side of the
   tub is blue and walkthrough able.") THE TUB'S OUTSIDE leans in toward its foot, and it is solid exactly where it is drawn */
function bathOutX(y){ const t=Math.max(0,Math.min(1,(y-15.45)/16.55)), f=Math.max(0,(t-0.86)/0.14); return 11.8+4.7*(0.55*t+0.45*Math.pow(t,1.8))+1.75*(1-Math.sqrt(Math.max(0,1-f*f))); }
/* THE POT: he can hop in and out over its lip, but doesn't walk through it */
const BPOT={ x:6.5, r:2.42, top:29, dip:0, dv:0, idle:0, was:false, vy:0, step:0, trk:0 }; window.BPOT=BPOT;
function bathSolid(dt){ if(player.plane!==0 || player.onVine) return; const T=TILE, w=player.w;
  const y=player.y/T, mx=(player.x+w/2)/T, st=bathSlideTop(mx*T), top=mx<12 ? 0 : (st!==null ? st/T : 15);
  /* (v1226, Eric: "The edge is glitchy on the tub when trying to enter") on the rim or on the slide he is in the tub, not against its outside */
  if(mx<18 && y>14.6 && (player.y+player.h)/T>top+2){ const lim=Math.min(bathOutX(y+0.12), bathOutX((player.y+player.h)/T-0.05))-0.06; if((player.x+w)/T>lim){ player.x=lim*T-w; if(player.vx>0) player.vx=0; if(player.rolling>0 && player.rollDir>0) endRoll(); } }
  /* THE POT (v1226, Eric: "The walls of the pot are glitchy and you can walk through"): once he is in the dirt the wall is a wall, at any
     speed; only a jump takes him over the lip. Landing on the lip he tips in, or off it if he is mostly outside */
  const P=BPOT, foot=(player.y+player.h)/T, M=P.r-0.98; let d=(player.x+w/2)/T-P.x; const onTop=player.grounded && Math.abs(foot-P.top)<0.15 && Math.abs(d)<P.r+0.75;
  if(!onTop){ P.on=false;   // beside it on the floor: room for his arm, so it doesn't go into the pot
    if(foot>P.top+0.3 && Math.abs(d)<P.r+0.70){ const sg=Math.sign(d); player.x=(P.x+sg*(P.r+0.70))*T-w/2; if(player.vx*sg<0) player.vx=0; if(player.rolling>0) endRoll(); } return; }
  if(P.on || Math.abs(d)<=M){ P.on=true; if(Math.abs(d)>M){ const sg=Math.sign(d); player.x=(P.x+sg*M)*T-w/2; if(player.vx*sg>0) player.vx=0; if(player.rolling>0) endRoll(); } return; }
  const sg=Math.sign(d), out=Math.abs(d)>P.r+0.1; player.vx=0; if(player.rolling>0) endRoll(); player.x+=(out ? sg : -sg)*Math.min(5*dt, out ? 9 : Math.abs(d)-M+0.001)*T; }
{ const _tick=themedTick;
  themedTick=function(dt){
        if(!BATHY() || !BATH.on)""")
# sinking into the soil: the beach pail's own code, in dirt
i=s.index("const B2PAIL={"); j=s.index("{ const _sd=window.__studDip;",i); q=s[i:j]
sp=q[q.index("function b2PailSpray("):q.index("function b2Pail(")]; tk=q[q.index("function b2Pail("):]
sp=sp.replace("b2PailSpray","bathPotSpray").replace("B2PAIL","BPOT"); tk=tk.replace("b2PailSpray","bathPotSpray").replace("b2Pail(S, t, dt)","bathPotTick(root, dt)").replace("B2PAIL","BPOT")
def Q(x,a,b): assert a in x,a; return x.replace(a,b)
sp=Q(sp,"g.y=-41.2; g.z=-0.5+Math.sin(a)*r*0.8;","g.y=-28.95; g.z=0.2+Math.sin(a)*r*0.8;"); sp=Q(sp,"color:0xe8cfa0","color:0x4a3322"); sp=Q(sp,"0.95*c, 0.83*c, 0.62*c","0.30*c*c, 0.19*c*c, 0.115*c*c"); sp=Q(sp,"color:0xe9d6ae","color:0x6b4e36"); sp=Q(sp,"p.y=-41.3; p.z=-0.3+","p.y=-29.0; p.z=0.2+"); sp=Q(sp,"p.k=0.5+0.35","p.k=0.4+0.25"); sp=Q(sp,"const c=0.82+Math.random()*0.18;","const c=0.75+Math.random()*0.55;")
a=tk.index("  if(!Q.root){"); b=tk.index("const cv=document",a); tk=tk[:a]+"  if(Q.scn!==root){ Q.scn=root; Q.grains=[]; Q.puffs=[]; Q.root=root; Q.dip=Q.dv=Q.idle=0; Q.was=false;\n    "+tk[b:]
a=tk.index("  const fx="); b=tk.index("\n",a); tk=tk[:a]+"  const fx=(pl.x+pl.w/2)/TL, foot=(pl.y+pl.h)/TL, inP = pl.plane===0 && !pl.onVine && !!Q.on && pl.grounded;"+tk[b:]
tk=Q(tk,"window.__pailDeep||1.7","1.72"); tk=Q(tk,"Math.hypot(g.x-42, (g.z+0.5)/0.9)<1.9; const floor=inside ? -41.35 : -44.27;","Math.hypot(g.x-BPOT.x, g.z-0.75)<2.15; const floor=inside ? -28.97 : -31.95;"); tk=re.sub(r"  /\* \(v1151, Eric.*?\*/\n","",tk,flags=re.S)
tk=tk.replace("sand","soil")
tk=tk.rstrip()+"\nwindow.bathPotTick=bathPotTick;\n"
s=s[:j]+"/* (v1225) the bathroom's plant pot: the same sinking as the beach pail's, in potting soil */\n"+sp+tk+"{ const _sd=window.__studDip; window.__studDip=function(cx, foot, pl){ if(typeof BATHY===\"function\" && BATHY() && pl===0 && BPOT.on && BPOT.dip>0) return BPOT.dip*TL; return _sd ? _sd(cx, foot, pl) : 0; }; }\n"+s[j:]
R("    /* THE BUBBLES */\n    if(G){ const live=G.bubbles;","    if(T.b2 && window.__bathScene){ try{ bathPotTick(window.__bathScene, Math.min(0.05,dt)); }catch(e){ window.__potErr=String(e&&e.stack||e); } }\n    /* THE BUBBLES */\n    if(G){ const live=G.bubbles;")
R('const inBoat = (typeof BATH!=="undefined" && BATH.on && BATH.ride','const inBoat = (typeof BPOT!=="undefined" && typeof BATHY==="function" && BATHY() && BATH.on && player.plane===0 && (BPOT.dip>0.02 || BPOT.on)) || (typeof BATH!=="undefined" && BATH.on && BATH.ride')
R("    _tick(dt);\n    BATH.t+=dt;","    _tick(dt); bathSolid(dt);\n    BATH.t+=dt;")
R("SHU.p.value.set(FT ? FT.x : cx, on ? -vis : 0, hgt, on ? Math.max(0, 1-hgt/420) : 0);","SHU.p.value.set(FT ? FT.x : cx, on ? -vis : 0, hgt, on && !(typeof BPOT!==\"undefined\" && (BPOT.on || BATH.sliding) && BATHY()) ? Math.max(0, 1-hgt/420) : 0);   /* (v1226) in the pot's dirt he throws none: it fell on the pot's front as a smudge */")
exec(open('/home/claude/super-fungo/tools/bath2/dirt.py').read())
exec(open('/home/claude/super-fungo/tools/bath2/coal.py').read())
open(F,'w').write(s)
# the old reflection map goes along for the boats, so they stay exactly as they were
f='/home/claude/super-fungo/models/bth2_set.json'; q=json.load(open(f)); q['extras']['tex']['env0']=json.load(open('/home/claude/super-fungo/models/bth_tub.json'))['extras']['tex']['env']; json.dump(q,open(f,'w'),separators=(',',':'))
