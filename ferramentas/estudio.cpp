// Estúdio virtual com traçado de raios. Interface C da biblioteca Embree 4.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <vector>
using namespace std;
struct V{
 float x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float t)const{return {x*t,y*t,z*t};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
};
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
V unit(V a){return a*(1/sqrtf(max(.0000001f,dot(a,a))));}
V mix(V a,V b,float t){return a+(b-a)*t;}
float sq(float t){return t*t;}
float smooth(float x){x=clamp(x,0.f,1.f);return x*x*(3-2*x);}
float glow(float x){return 1/(1+x*x);}
struct Vertex{V p,n;};
struct Tri{Vertex v[3];V color;float metal,rough,opacity;V emission;};
struct alignas(16) RayHit{
 V o; float near;V d;float time;float far;unsigned mask,id,flags;
 V ng;float u,v;unsigned prim,geom,inst[16];
};
extern "C" {
 void* rtcNewDevice(const char*);
 void* rtcNewScene(void*);
 void* rtcNewGeometry(void*,int);
 void* rtcSetNewGeometryBuffer(void*,int,unsigned,int,size_t,size_t);
 void rtcCommitGeometry(void*);
 unsigned rtcAttachGeometry(void*,void*);
 void rtcCommitScene(void*);
 void rtcIntersect1(void*,RayHit*,void*);
}
void *scene;
vector<Tri> mesh;
void load(const char *file){
 auto f=fopen(file,"rb");if(!f)exit(1);
 Tri t;while(fread(&t,sizeof t,1,f))if(t.v[0].p.y>.006f||t.rough<.99f)mesh.push_back(t);
 auto dev=rtcNewDevice(nullptr);scene=rtcNewScene(dev);
 auto g=rtcNewGeometry(dev,0);
 auto pos=(V*)rtcSetNewGeometryBuffer(g,1,0,0x9003,12,mesh.size()*3);
 auto idx=(unsigned*)rtcSetNewGeometryBuffer(g,0,0,0x5003,12,mesh.size());
 if(!pos||!idx)exit(2);
 for(unsigned i=0;i<mesh.size()*3;i++){pos[i]=mesh[i/3].v[i%3].p;idx[i]=i;}
 rtcCommitGeometry(g);rtcAttachGeometry(scene,g);rtcCommitScene(scene);
}
const V cold{.6,.81,1}, gold{1,.48,.19},white{1,1,1};
float phase;
int shot;
V studio(V p,V d,float r){
 // Reflexos de painéis luminosos sobre o verniz.
 V q=p+d*6;
 float band=q.y-.15f*q.x;
 float a=glow((q.x-phase*12+6)/(1+r))*smooth((band-1)*2);
 float b=glow((band-4.4f)/(r+.16f))*smooth(q.y);
 float c=glow((q.z+3.4f-phase*5)/(.35f+r))*smooth((q.y-2)*2);
 return cold*(.008f+.084f*smooth(d.y)+a*3+b*5)+gold*(c*3+.04f*glow(band-2));
}
V trace(V o,V d,int depth){
 RayHit ray;
 ray.o=o;ray.d=d;ray.near=.00008;ray.time=0;ray.far=80;ray.mask=~0u;ray.flags=ray.id=0;ray.geom=~0u;
 rtcIntersect1(scene,&ray,nullptr);
 if(ray.geom==~0u){
  float side=shot==5?-1.f:1.f;
  float halo=glow((d.x*side-.7f)*4)*glow(d.y*8);
  float stripe=d.y-.02f;
  V horizon=cold*(.002f+.066f*glow(stripe*10))+gold*(halo*.34f+.004f);
  horizon=horizon+gold*(glow((d.y-.011f)*155)*(.13f+halo*.9f));
  if(depth)return cold*.006f;
  if(d.y>=0||depth)return horizon;
  V p=o+d*(-o.y/d.y);
  float shadow=smooth((fabs(p.z)-.77f)*.88f)+smooth((fabs(p.x)-3.1f)*.65f);
  float a=min(shadow,1.f);
  float dist=glow(.12f*p.x)*glow(.25f*p.z);
  V mirror=trace(p,{d.x,-d.y,d.z},1);
  return mix(horizon,cold*(.006f+.018f*a)+mirror*(.047f+.04f*a)+gold*(.046f*a*halo),smooth(dist*4))*(1-.93f*(1-a));
 }
 auto &m=mesh[ray.prim];auto v=m.v;
 V p=o+d*ray.far,n=unit(v[0].n*(1-ray.u-ray.v)+v[1].n*ray.u+v[2].n*ray.v);
 if(dot(n,d)>0)n=n*(-1);
 V refl=d-n*(2*dot(n,d));
 float fresnel=sq(sq(1+dot(n,d)));
 V base=m.color,e=m.emission;
 bool paint=base.x>.99f&&m.metal>.44f&&m.metal<.46f;
 if(paint)base={.009,.096,.128};
 if(m.opacity<.99f){
  if(m.opacity<.4f&&depth<3)return trace(p,d,depth+1)*.85f+studio(p,refl,.1f)*.028f;
  base={.004,.009,.014};
 }
 bool solar=p.y>2.38f&&m.metal==.25f;
 if(solar){
  const float a=fabsf(remainderf(p.x-.56f,.178f)),b=fabsf(remainderf(p.z,.17f));
  base={.006,.021,.061};
  if(a<.002f||b<.002f)base={.19,.24,.28};
  else if(fabsf(remainderf(p.z,.0425f))<.0009f)base=base*2.8f;
 }
 float top=.19f+.44f*n.y;
 float key=glow((p.x+5-10*phase)*.62f);
 float light=max(.04f,top+(.26f+1.03f*key)*fabs(n.z)-.22f*n.x);
 V color=base*light*(.34f+.66f*smooth(p.y*1.65f));
 float spec=(.024f+m.metal*.134f+.36f*fresnel)*sq(1-m.rough);
 if(m.opacity<1)spec=.033f+.15f*fresnel;
 color=color+studio(p,refl,m.rough)*spec;
 if(e.x>.2f&&e.y<.01f)color={3.8f,.006f,.002f};
 if(e.x>.7f&&e.y>.8f&&p.x<-3)color=cold*(shot==1?(.1f+5*smooth(phase*4-fabs(p.z)*1.5f)):4);
 if(e.x>.9f&&e.y<.3f)color=gold*.54f;
 if(paint&&p.y>.3f&&fabsf(p.z)>1.05f&&fabsf(p.y-.51f)<.011f)color=gold*.68f;
 if(paint||m.opacity<1){
  float line=p.y-.07f*p.x+.22f*refl.y;
  float beam=glow((p.x+6-12*phase-.7f*p.y)*1.75f);
  float strip=glow((line-1.76f-.55f*phase)*27);
  color=color+cold*((.038f*beam+.4f*strip)*(.25f+fresnel)+.075f*glow((line-1.15f)*5)*key);
  color=color+gold*(.26f*glow((line-.76f)*48)*fabs(n.z)*(.3f+fresnel));
 }
 if(p.y<.17f)color=color*(.12f+.88f*smooth(p.y*6));
 return color;
}
struct Camera{V from,to;float angle;};
Camera camera(float t){
 switch(shot){
 case 0:return {{-9.2f+2*t,1.22f+.8f*t,-4-3*t},{-.66f,.59f,0},32};
 case 1:return {{-5.9f+.7f*t,1.1f+.25f*t,.35f-2*t},{-3.3f,1.09f,-.37f-.16f*t},19};
 case 2:return {{-3.9f+2.6f*t,.34f+.4f*t,-2.7f},{-2.3f,.34f,-.93f},31};
 case 3:return {{-4+6*t,6.5f,-3.4f},{-.6f+1.8f*t,2.16f,0},39};
 case 4:return {{5.5f,1.54f+.66f*t,-2.3f+1.9f*t},{3.5f,1.52f,-.54f+.35f*t},25};
 case 5:return {{7.6f-4*t,1.05f+.82f*t,-7.7f-2*t},{.28f,.53f,0},32};
 default:return {{-1.6f-5*t,1.3f,-11.8f+4*t},{-.42f,.51f,0},30};
 }
}
unsigned char grade(float x){
 x=max(0.f,x);return 255*sqrtf(x*x/(x*x+.55f*x+.018f));
}
int main(int argc,char**argv){
 if(argc<5)return 1;
 load(argv[1]);
 int w=atoi(argv[2]),h=w*9/16;
 vector<unsigned char> img(w*h*3);
 const int cuts[]={-26,42,70,95,129,156,191,214,282};
 for(int f=atoi(argv[3]);f<atoi(argv[4]);f+=argc>5?atoi(argv[5]):1){
  shot=0;while(f>=cuts[shot+1])shot++;
  float t=float(f-cuts[shot])/(cuts[shot+1]-cuts[shot]);shot%=7;
  phase=.6f*t+.4f*smooth(t);
  auto cam=camera(phase);
  V front=unit(cam.to-cam.from),right=unit(cross(front,{0,1,0})),up=cross(right,front);
  float zoom=2*tanf(cam.angle*.008726646f);
  #pragma omp parallel for schedule(dynamic,8) num_threads(2)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){
   float u=(x+.5f-w*.5f)/h,v=.5f-(y+.5f)/h;
   V c=trace(cam.from,unit(front+(right*u+up*v)*zoom),0)*(.64f-.43f*(u*u+v*v));
   // Difusão óptica das luzes no sensor, em coordenadas da câmera.
   if(shot==0||shot==1||shot==6||shot==4||shot==5){
    bool rear=shot==4||shot==5;
    for(float side:{-1.f,1.f}){
     V src=(rear?V{3.49f,1.76f,.89f*side}:V{-3.37f,1.05f,.68f*side})-cam.from;
     float z=dot(src,front)*zoom;
     float a=u-dot(src,right)/z,b=v-dot(src,up)/z;
     float amp=rear?.24f:(shot==1?smooth(phase*4-1.25f):.74f);
     if((shot==5||shot==6)&&side>0)amp=0;
     if(shot==6)amp*=phase;
     float radius=rear?.15f:.08f;
     float halo=1/(1+(a*a+b*b)*z*z/sq(radius));
     c=c+(rear?V{1,.015,.004}:cold)*(amp*(halo*.75f+.19f*glow(b*240)*glow(a*8)));
    }
   }
   auto q=img.data()+(y*w+x)*3;
   q[0]=grade(c.x);q[1]=grade(c.y);q[2]=grade(c.z);
  }
  fwrite(img.data(),1,img.size(),stdout);
 }
}
