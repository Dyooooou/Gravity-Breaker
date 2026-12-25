#pragma once
#include "game.h"
static const Color ink={7,11,23,255}, panel={15,23,41,255}, pale={242,245,248,255}, muted={154,176,200,255},
    cyan={94,249,225,255}, orange={255,133,75,255}, gold={255,210,102,255}, red={255,81,106,255},
    violet={182,142,255,255}, line={50,68,93,255}, blue={113,177,255,255};
static const Color rarity[]={{222,236,255,255},{101,247,176,255},{108,182,255,255},{205,140,255,255},{255,203,81,255},{255,88,108,255}};
static Font bold,mono,display;
static Texture2D sky;
static Vec mouse;
static float now;
static void txt(Font f,const char *s,float x,float y,float size,Color c){
    DrawTextEx(f,s,vec(roundf(x),roundf(y)),size,0,c);
}
static int fitTitle(Font f,int size){
#ifdef PLATFORM_WEB
    // The embedded monospace face is wider than the Windows title font.
    if(f.texture.id==bold.texture.id)return (int)(size*.82f);
#else
    (void)f;
#endif
    return size;
}
static void title(const char*s,int x,int y,int size,Color c){txt(bold,s,x,y,fitTitle(bold,size),c);}
static void tag(const char*s,int x,int y,int size,Color c){txt(mono,s,x,y,size,c);}
static void middle(Font f,const char*s,int x,int y,int size,Color c){
    size=fitTitle(f,size);
    txt(f,s,x-MeasureTextEx(f,s,size,0).x/2,y,size,c);
}
static void box(float x,float y,float w,float h,Color fill,Color edge){
    DrawRectangleRec((Rectangle){x,y,w,h},fill);
    DrawRectangleLinesEx((Rectangle){x,y,w,h},1,edge);
}
static void bar(int x,int y,int w,int h,float value,Color c){
    DrawRectangle(x,y,w,h,line);DrawRectangle(x,y,(int)(limit(value,0,1)*w),h,c);
}
static void glow(Vec p,float r,Color c,float opacity){
    DrawCircleGradient(p.x,p.y,r,Fade(c,opacity),Fade(c,0));
}
static void ring(Vec p,float r,float t,Color c){DrawRing(p,r-t,r,0,360,64,c);}
static void segment(Vec p,float r,float angle,float span,float width,Color c){
    DrawRing(p,r-width,r,angle,angle+span,32,c);
}
static void stroke(Vec p,Vec q,float w,Color c){DrawLineEx(p,q,w,c);}
static void tri(Vec a,Vec b,Vec c,Color color){
    if((b.x-a.x)*(c.y-a.y)>(b.y-a.y)*(c.x-a.x))DrawTriangle(a,c,b,color);
    else DrawTriangle(a,b,c,color);
}
static float hash(unsigned n){
    n^=n>>16;n*=0x7feb352du;n^=n>>15;n*=0x846ca68bu;n^=n>>16;
    return (n&65535)/65535.f;
}
static float noise(float x,float y){
    int ix=(int)floorf(x),iy=(int)floorf(y);
    float u=x-ix,v=y-iy;
    u=u*u*(3-2*u);v=v*v*(3-2*v);
    unsigned k=(unsigned)(ix+iy*7919);
    return (hash(k)*(1-u)+hash(k+1)*u)*(1-v)+(hash(k+7919)*(1-u)+hash(k+7920)*u)*v;
}
// A tilted disk, a second lensed arc and bands of hot gas around the shadow.
static Texture2D backdrop(void){
    Image img=GenImageColor(1280,720,ink);
    Color *pixels=img.data;
    for(int j=0;j<720;j++)for(int i=0;i<1280;i++){
        float x=i-919,y=j-333,u=x*.94f-y*.342f,v=x*.342f+y*.94f;
        float r=hypotf(u,v),a=atan2f(v,u),d=hypotf(u,5.8f*v);
        float cloud=0;
        for(int n=1;n<=32;n*=2)cloud+=(noise(x*n*.004f,y*n*.005f)-.44f)/sqrtf(n);
        float stars=hash(i+j*1280),light=stars>.9987f?(stars-.9987f)*125000:0;
        float dust=limit((cloud+.25f)*(1-r/870),0,1);
        float grain=stars*5,edge=fabsf(r-147);
        float heat=(16/(edge+4)+.24f)*(.55f+.55f*noise(12*a,r*.25f)+cloud*.2f);
        if(r<147) heat*=expf(-edge*.32f);
        if(r<140){dust=0;light=0;heat*=.1f;}
        float arc=hypotf(u,v*1.05f)-176;
        float band=3/(1+fabsf(arc)*.21f)*(.4f+noise(a*23,arc*.6f));
        if(v<0&&r>145)heat+=band;
        if((d>148&&v>0)||fabsf(u)>148){
            float gas=noise(u*.015f,d*.22f)+noise(u*.035f,d*.08f)+.5f*noise(u*.06f,d);
            heat+=limit((650-d)/380,0,1)*gas*(.5f+2*expf(-fabsf(d-202)/40));
        }
        heat+=expf(-fabsf(v-26)*.2f)*1.5f*limit(1-fabsf(u)/580,0,1);
        float fade=limit((i-320)/440.f,0,1)*limit((800-j)/180.f,0,1);
        float b=(light+grain)*(.28f+.72f*fade);
        float h=heat*fade;
        pixels[i+j*1280]=(Color){limit(6+b+fade*dust*64+152*h,0,255),
            limit(10+b+fade*dust*79+49*h+14*h*h,0,255),
            limit(22+b+fade*dust*148+20*h+10*h*h,0,255),255};
    }
    Texture2D t=LoadTextureFromImage(img);UnloadImage(img);return t;
}
static void ship(Vec p,Vec dir,float scale,int hero){
    Vec f=mul(dir,scale),s=vec(-f.y,f.x);
    Color color=hero==0?cyan:hero==1?gold:violet;
    #define PT(x,y) add(p,add(mul(f,(x)),mul(s,(y))))
    glow(p,scale*42,color,.22f);
    for(int i=-1;i<=1;i+=2){
        float w=hero==1?21:hero==2?12:16;
        tri(PT(-9,i*5),PT(-9,i*11),PT(-27-4*sinf(now*29),i*9),color);
        tri(PT(14,0),PT(-19,i*w),PT(-10,i*3),color);
        tri(PT(9,i*3),PT(-15,i*(w-3)),PT(-7,0),panel);
        tri(PT(6,i*6),PT(-14,i*w),PT(-10,i*(w-1)),pale);
        tri(PT(23,0),PT(-12,i*8),PT(-7,0),i>0?blue:pale);
        tri(PT(10,0),PT(-5,i*5),PT(-7,0),ink);
        tri(PT(5,0),PT(-4,i*3),PT(-6,0),color);
        if(hero==1)stroke(PT(-15,i*16),PT(8,i*9),scale*3,pale);
        if(hero==2)stroke(PT(-18,i*12),PT(15,i*6),scale*2,violet);
    }
    #undef PT
}
static void enemyArt(Enemy e){
    float r=e.r,a=g.elapsed*(e.kind%2?-1:1);
    Vec p=e.p;
    int k=e.kind;
    Color c=e.flash>0?pale:e.elite?gold:k==1||k==6?orange:k==4||k==7?violet:red;
    if(e.flash<=0&&!e.elite){
        if(k==FLANKER)c=(Color){255,105,202,255};
        if(k==SALVO)c=gold;
        if(k==SPLITTER)c=blue;
        if(k==MEDIC)c=(Color){101,247,176,255};
        if(k==KEPLER)c=orange;
        if(k==VESPER)c=violet;
        if(k==PULSAR)c=blue;
    }
    int sides=3+(k>=ARGUS?k-4:k)%5;
    if((k==2||k==6)&&e.fire<.65f)stroke(p,add(p,mul(e.aim,1100)),2,Fade(red,.55f));
    if(k==KEPLER&&e.fire<.75f){
        for(int j=0;j<14;j++)ring(add(p,polar(e.clock+e.fire+j*TAU/14,r+16+32*e.fire)),5,2,orange);
    }
    if(k==VESPER&&e.fire<=LOCK_TIME){
        Vec d=sub(e.aim,p);
        for(int j=-3;j<=3;j++)stroke(p,add(p,polar(atan2f(d.y,d.x)+j*.14f,len(d))),j?1:2,j?Fade(violet,.5f):red);
        ring(e.aim,14+32*e.fire,2,red);
        for(int j=0;j<4;j++)stroke(add(e.aim,polar(j*PI/2,9)),add(e.aim,polar(j*PI/2,22)),3,pale);
    }
    if(k==PULSAR&&e.fire<=1){
        for(int j=0;j<(e.volley%2?51:24);j++){
            Vec point=wallPoint(e,j);
            if(!nearPoint(point,e.aim,72)){
                ring(point,8,2,red);
                stroke(point,add(point,mul(e.v,10+34*(1-e.fire))),2,red);
            }
        }
        Vec side=vec(-e.v.y,e.v.x);
        for(int j=-1;j<=1;j+=2){
            Vec edge=add(e.aim,mul(side,j*55));
            stroke(edge,add(edge,mul(e.v,90)),3,cyan);
            stroke(edge,add(edge,mul(e.v,1400)),1,Fade(cyan,.4f));
        }
    }
    glow(p,r*2,c,.22f);
    if(e.elite||k>=ARGUS){
        for(int j=0;j<4;j++)segment(p,r+9,90*j+a*55,57,3,gold);
        ring(p,r+3,1,c);
    }
    if(k==5)ring(p,76,1,Fade(c,.45f));
    for(int j=0;j<sides;j++){
        float b=a+j*TAU/sides;
        Vec tip=add(p,polar(b,r*1.13f)),l=add(p,polar(b-.56f,r*.68f)),q=add(p,polar(b+.56f,r*.68f));
        tri(tip,l,q,c);tri(tip,p,l,Fade(ink,.62f));
    }
    DrawPoly(p,sides,r*.7f,a*RAD2DEG,ink);
    DrawPolyLinesEx(p,sides,r*.7f,a*RAD2DEG,1.7f,c);
    if(k==MEDIC){
        stroke(add(p,vec(-6,0)),add(p,vec(6,0)),4,c);
        stroke(add(p,vec(0,-6)),add(p,vec(0,6)),4,c);
    }else if(k==SPLITTER){
        for(int j=-1;j<=1;j+=2)DrawCircleV(add(p,polar(a,j*5)),3.5f,c);
    }else if(k==SALVO){
        for(int j=-1;j<=1;j++)DrawCircleV(add(p,polar(a+j*TAU/3,5)),2.5f,c);
    }else if(k==FLANKER){
        for(int j=-1;j<=1;j+=2)stroke(add(p,polar(a,5)),add(p,polar(a+j*2.3f,6)),3,c);
    }else{
        DrawCircleV(p,r*.29f,c);DrawCircleV(p,r*.13f,pale);
    }
    if(k>=ARGUS){
        for(int j=0;j<6;j++)segment(p,r*.51f,j*60-a*90,39,3,pale);
    }else if(e.hp<e.max)bar(p.x-r,p.y-r-8,2*r,2,e.hp/e.max,c);
}
static void floorArt(void){
    ClearBackground(ink);
    Color tint=g.sector==0?blue:g.sector==1?violet:orange;
    glow(vec(640,380),710,tint,.085f);
    for(int i=0;i<260;i++)DrawCircleV(vec(hash(i)*1280,hash(i+500)*720),1,Fade(pale,.32f*hash(2*i)));
    for(int x=40;x<1280;x+=40)DrawLine(x,82,x,656,Fade(tint,.065f));
    for(int y=90;y<655;y+=40)DrawLine(28,y,1252,y,Fade(tint,.065f));
    Vec center={640,369};
    for(int i=0;i<3;i++){
        ring(center,160+i*47,2,Fade(tint,.08f));
        for(int j=0;j<8;j++)segment(center,260,45*j+g.elapsed*2,24,5,Fade(tint,.07f));
    }
    for(int i=0;i<60;i++){
        float a=i*TAU/60;
        stroke(add(center,polar(a,215)),add(center,polar(a,220+(i%5==0?10:0))),2,Fade(tint,.14f));
    }
    middle(display,TextFormat("0%d",g.sector+1),640,277,145,Fade(tint,.065f));
    DrawRectangleLinesEx((Rectangle){28,82,1224,574},2,Fade(tint,.36f));
    for(int i=0;i<24;i++)for(int j=0;j<2;j++)DrawRectangle(38+i*51,78+j*579,24,3,Fade(tint,.48f));
    for(int i=0;i<4;i++){
        Vec p=vec(i%2?1252:28,i<2?82:656);
        stroke(p,add(p,vec(i%2?-50:50,0)),4,tint);
        stroke(p,add(p,vec(0,i<2?48:-48)),4,tint);
    }
}
static void world(void){
    floorArt();
    for(int j=0;j<g.field.count;j++){
        Vec p=g.field.center[j];
        float r=g.field.radius;
        glow(p,r,violet,.6f);ring(p,r,2,violet);
        for(int i=0;i<9;i++)segment(p,r*(1-fmodf(now*.6f+i/9.f,1)),now*160+i*120,116,2,Fade(violet,.65f));
        DrawCircleV(p,28,ink);ring(p,28,2,pale);segment(p,34,-90,180*g.charge,4,cyan);
    }
    for(int i=0;i<ENEMIES;i++)if(g.enemies[i].hp>0)enemyArt(g.enemies[i]);
    for(int i=0;i<SHOTS;i++){
        Bullet b=g.shots[i];if(b.life<=0)continue;
        Color c=b.red?red:cyan;Vec p=b.m.p;
        glow(p,b.r*3,c,.5f);
        stroke(p,sub(p,mul(unit(b.m.v),b.red?8:17)),b.r*1.3f,c);
        DrawCircleV(p,b.r,c);DrawCircleV(p,b.r*.53f,pale);
    }
    for(int i=0;i<FX;i++){
        Effect fx=g.fx[i];if(fx.life<=0)continue;
        float t=fx.life/fx.max;
        Color c=Fade(fx.type==1?orange:fx.type==2?violet:cyan,t);
        if(fx.type==4)stroke(fx.p,add(fx.p,fx.v),3,c);
        else if(fx.type==3){ring(fx.p,fx.size*(1-t*.9f),4*t,Fade(violet,t));glow(fx.p,fx.size,violet,t*.2f);}
        else DrawRectanglePro((Rectangle){fx.p.x,fx.p.y,fx.size*2,fx.size},vec(0,0),now*120,c);
    }
    ship(g.p,g.aim,1,g.hero);
    if(g.invuln>0||g.shield>0)ring(g.p,26,2,g.invuln>0?pale:blue);
    for(int i=0;i<satellites();i++)DrawCircleV(satellite(i),5,gold);
    if(g.hit>0)DrawRectangleLinesEx((Rectangle){0,0,1280,720},12,Fade(red,g.hit*2));
}
