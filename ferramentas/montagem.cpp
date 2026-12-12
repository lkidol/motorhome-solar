// Montagem a 30 fps. Executar a partir de site/ via montagem.sh.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std;
constexpr int W=1600,H=900,S=4,A=W/S,B=H/S;
using Byte=unsigned char;
struct RGB {
    float r,g,b;
    RGB operator+(RGB c)const{return {r+c.r,g+c.g,b+c.b};}
    RGB operator*(float k)const{return {r*k,g*k,b*k};}
};
float sat(float x){return clamp(x,0.f,1.f);}
float ease(float x){x=sat(x);return x*x*(3-2*x);}
RGB mix(RGB a,RGB b,float t){return a*(1-t)+b*t;}
struct Source {
    int w,h;
    vector<Byte> pixels;
    Source(const char* file,int w,int h,int frames=1):w(w),h(h),pixels(w*h*3*frames){
        char cmd[256];
        snprintf(cmd,sizeof cmd,"ffmpeg -v error -i %s -pix_fmt rgb24 -f rawvideo -",file);
        FILE* f=popen(cmd,"r");
        if(!f || fread(pixels.data(),1,pixels.size(),f)!=pixels.size() || pclose(f)) exit(1);
    }
    RGB read(int i)const{
        auto p=pixels.data()+3*i;
        return {float(p[0]),float(p[1]),float(p[2])};
    }
    RGB sample(float x,float y,int frame)const{
        float u=sat(x)*(w-1.001f),v=sat(y)*(h-1.001f);
        int i=(frame*h+int(v))*w+int(u);
        float a=u-int(u);
        return mix(mix(read(i),read(i+1),a),mix(read(i+w),read(i+w+1),a),v-int(v));
    }
};
Source road("img/estrada.webp",1672,941),lamp("img/detalhe-0.webp",1024,512),
       tail("img/detalhe-2.webp",1024,512),drive("video/heroi.mp4",1280,720,435);
struct Shot {
    Source &src;
    float zoom,cx,cy,time=0;
    RGB render(float x,float y)const{
        float u=cx+(x-.5f)*W*src.h/(H*src.w*zoom),v=cy+(y-.5f)/zoom;
        RGB c=src.sample(u,v,int(time));
        if(&src==&drive){
            c=mix(c,src.sample(u,v,int(time)+1),time-int(time));
            // Contraluz fria, sombras abertas e extensão para a margem da tipografia.
            c={c.r*1.08f+2,c.g*1.12f+6,c.b*1.02f+7};
            c=mix({5,12,17},c,ease(u*9));
        }
        return c;
    }
};
// O primeiro plano atravessa o fim do arquivo para manter o movimento no loop.
Shot shot(int i,float t){
    float p=sat(t), ramp=.65f*p+.35f*p*p*p;
    switch(i){
        case 0:return {road,1.055f-.05f*p,.532f-.03f*p,.52f-.018f*p};
        case 1:return {lamp,1.21f+.19f*p,.412f-.05f*p,.49f};
        case 2:return {drive,1.05f+.11f*p,.375f+.07f*p,.45f,48+101*ramp};
        case 3:return {drive,1.12f,.45f,.52f,163+97*(1-powf(1-p,1.45f))};
        case 4:return {drive,1.045f,.344f-.022f*p,.473f,288+108*ramp};
        default:return {tail,1.16f-.13f*p,.455f+.018f*p,.475f+.017f*p};
    }
}
RGB frame[H*W],bright[A*B],tmp[A*B],glow[A*B],streak[A*B];
Byte out[W*H*3];
// Difusão das altas luzes em duas escalas, calculada a 1/4 da resolução.
void blur(RGB *src,RGB *dest,int rx,int ry){
    for(int y=0;y<B;y++)for(int x=0;x<A;x++){
        RGB c{};
        for(int i=-rx;i<=rx;i++) c=c+src[y*A+clamp(x+i,0,A-1)];
        tmp[y*A+x]=c*(1.f/(2*rx+1));
    }
    for(int y=0;y<B;y++)for(int x=0;x<A;x++){
        RGB c{};
        for(int i=-ry;i<=ry;i++) c=c+tmp[clamp(y+i,0,B-1)*A+x];
        dest[y*A+x]=c*(1.f/(2*ry+1));
    }
}
RGB light(RGB *map,int x,int y){
    int i=min(y/S,B-2)*A+min(x/S,A-2);
    float a=float(x%S)/S,b=float(y%S)/S;
    return mix(mix(map[i],map[i+1],a),mix(map[i+A],map[i+A+1],a),b);
}
Byte pack(float v){return min(255.f,max(0.f,v+.5f));}
int main(){
    const int cut[]={-21,58,95,168,221,288,339,418};
    const int fade[]={14,7,5,2,3,6,14};
    for(int f=0;f<360;f++){
        int k=0;
        while(f>=cut[k+1]+fade[k+1])k++;
        int d=f-cut[k+1], span=fade[k+1];
        float blend=ease(.5f+.5f*d/span);
        Shot a=shot(k%6,float(f-cut[k])/(cut[k+1]-cut[k]));
        Shot b=shot((k+1)%6,float(d)/(cut[k+2]-cut[k+1]));
        fill_n(bright,A*B,RGB{});
        for(int y=0;y<H;y++)for(int x=0;x<W;x++){
            float u=float(x)/W,v=float(y)/H;
            RGB c=a.render(u,v);
            if(blend>0)c=mix(c,b.render(u,v),blend);
            frame[y*W+x]=c;
            float strength=ease((max({c.r,c.g,c.b})-155)/95);
            auto &l=bright[y/S*A+x/S];
            l=l+c*(strength*strength/(S*S));
        }
        blur(bright,glow,6,6);blur(glow,glow,5,5);
        blur(bright,streak,31,1);blur(streak,streak,19,1);
        float sun=k==0||k==6?1-blend:(k==5?blend:0);
        float sweep=4*blend*(1-blend);
        RGB tint=k==2||k==3?RGB{55,95,130}:RGB{163,85,32};
        for(int y=0;y<H;y++)for(int x=0;x<W;x++){
            float u=float(x)/W,v=float(y)/H;
            float dx=u-1.12f+blend*.79f,dy=v-.38f;
            float leak=sweep/(1+27*dx*dx+3*dy*dy);
            float sx=u-.94f,sy=v-.264f;
            float flare=sun*(1+.5f*sinf(f*.05236f))/(1+70*sx*sx+190*sy*sy);
            float edge=1-.45f*((u-.56f)*(u-.56f)+(v-.5f)*(v-.5f));
            RGB c=frame[y*W+x]*edge+light(glow,x,y)*.38f+light(streak,x,y)*.27f+tint*leak+RGB{58,28,8}*flare;
            Byte *p=out+3*(y*W+x);
            p[0]=pack(c.r);p[1]=pack(c.g);p[2]=pack(c.b);
        }
        if(fwrite(out,1,sizeof out,stdout)!=sizeof out)return 1;
    }
}
