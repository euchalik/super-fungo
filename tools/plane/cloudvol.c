// cloudvol.c : cumulus clouds as real volumes, ray marched. For each: how much sun reaches every spot from the right, from the left and from behind and above (three
// pictures in one, R G B), and how much of the background it hides (A). The game mixes them by where its sun stands. (v1239)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define W 640
#define H 384
static unsigned pm[512];
static inline float fd(float t){return t*t*t*(t*(t*6-15)+10);} static inline float gr(int h,float x,float y,float z){h&=15;float u=h<8?x:y,v=h<4?y:(h==12||h==14?x:z);return((h&1)?-u:u)+((h&2)?-v:v);}
static float pn(float x,float y,float z){int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z);x-=X;y-=Y;z-=Z;X&=255;Y&=255;Z&=255;float u=fd(x),v=fd(y),w=fd(z);int A=pm[X]+Y,B=pm[X+1]+Y;
#define P(i) pm[(i)&511]
 int AA=P(A)+Z,AB=P(A+1)+Z,BA=P(B)+Z,BB=P(B+1)+Z;
#define L(a,b,t) ((a)+(t)*((b)-(a)))
 return L(L(L(gr(P(AA),x,y,z),gr(P(BA),x-1,y,z),u),L(gr(P(AB),x,y-1,z),gr(P(BB),x-1,y-1,z),u),v),L(L(gr(P(AA+1),x,y,z-1),gr(P(BA+1),x-1,y,z-1),u),L(gr(P(AB+1),x,y-1,z-1),gr(P(BB+1),x-1,y-1,z-1),u),v),w);}
static float fbm(float x,float y,float z,int o){float s=0,a=.5;for(int i=0;i<o;i++){s+=a*pn(x,y,z);x=x*2.03f+3.1f;y=y*2.03f+7.7f;z=z*2.03f+1.3f;a*=.5f;}return s;}
static float bil(float x,float y,float z,int o){float s=0,a=.5;for(int i=0;i<o;i++){s+=a*(fabsf(pn(x,y,z))*2-0.45f);x=x*2.1f+1.7f;y=y*2.1f+4.2f;z=z*2.1f+9.1f;a*=.52f;}return s;}
static int nb; static float b[80][4]; static float ox;
static float dens(float x,float y,float z,int o){ // y up; soft union of puffs, eaten into by billows, flat dark foot
 float wx=x+.22f*fbm(x*1.1f+ox,y*1.1f,z*1.1f,2), wy=y+.18f*fbm(x*1.1f+9,y*1.1f+ox,z*1.1f,2), m=0; for(int i=0;i<nb;i++){float dx=wx-b[i][0],dy=wy-b[i][1],dz=z-b[i][2],r=b[i][3],q=1-(dx*dx+dy*dy+dz*dz)/(r*r); if(q>0) m+=q*q;}
 if(m<=0) return 0; if(m>1.5f) m=1.5f; float e=bil(x*2.3f+ox,y*2.3f-ox*.3f,z*2.3f,o)*1.15f; float d=m*1.15f-.18f-e*(1.05f-.35f*(m>1?1:m)); float ft=(y+.02f)/.22f; if(ft<1) d-= (1-(ft<0?0:ft))*.9f; if(d<=0) return 0; d*=3.2f; return d>1?1:d; }
int main(int ac,char**av){ int seed=atoi(av[1]); float hw=atof(av[2]), ht=atof(av[3]); srand(seed*77+5); for(int i=0;i<256;i++) pm[i]=i; for(int i=255;i>0;i--){int j=rand()%(i+1);unsigned t=pm[i];pm[i]=pm[j];pm[j]=t;} for(int i=0;i<256;i++) pm[256+i]=pm[i]; ox=seed*3.7f;
#define RN (rand()/(float)RAND_MAX)
 nb=0; int n=44; for(int i=0;i<n;i++){ float u=(RN+RN+RN)/1.5f-1, x=u*hw, e=ht*exp(-pow(u/.55,2))*(0.55+.6*RN); int k=1+(int)(e/.42f); for(int j=0;j<k&&nb<78;j++){ float t=(j+.4f*RN)/k; b[nb][0]=x+(RN-.5)*.35; b[nb][1]=.12f+t*e; b[nb][2]=(RN-.5)*.9f*(1-.4f*t); b[nb][3]=(.36f+.30f*RN)*(1-.32f*t)*(1-.35f*fabsf(u)); nb++; } }
 float *o=malloc(W*H*16); float S[3][3]={{.86f,.42f,.30f},{-.86f,.42f,.30f},{.0f,.50f,-.87f}}; float X0=2.0f,sc=2*X0/W; 
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<H;j++) for(int i=0;i<W;i++){ float x=(i+.5f)*sc-X0,y=(H-j-.5f)*sc-.42f,T=1,c[3]={0,0,0}; float jt=fmodf(sinf(i*12.9898f+j*78.233f)*43758.5f,1.f); jt=fabsf(jt); float st=.030f; 
  for(float z=1.15f-jt*st;z>-1.15f&&T>.012f;z-=st){ float d=dens(x,y,z,5); if(d<=.004f) continue; float dt=d*st*13.f,a=1-expf(-dt); for(int l=0;l<3;l++){ float od=0,s=.05f+.03f*jt; for(int q=0;q<9;q++){ float X=x+S[l][0]*s,Y=y+S[l][1]*s,Z=z+S[l][2]*s; od+=dens(X,Y,Z,q<4?4:2)*(.05f+q*.022f); s+=.05f+q*.022f; } float be=expf(-od*7.5f)*.80f+expf(-od*1.7f)*.20f; c[l]+=T*a*be; } T*=1-a; }
  float A=1-T,*p=o+(j*W+i)*4; for(int l=0;l<3;l++) p[l]=A>.002f?c[l]/A:0; p[3]=A; }
 fwrite(o,16,W*H,stdout); return 0; }
