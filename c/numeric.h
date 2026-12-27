#pragma once
#include <math.h>
#include <stdbool.h>
#include "raylib.h"

typedef Vector2 Vec;
typedef struct { Vec p,v; } Motion;
typedef struct { Vec center[2]; int count; float radius,k; } Field;
static inline Vec vec(float x,float y){return (Vec){x,y};}
static inline Vec add(Vec a,Vec b){return vec(a.x+b.x,a.y+b.y);}
static inline Vec sub(Vec a,Vec b){return vec(a.x-b.x,a.y-b.y);}
static inline Vec mul(Vec a,float s){return vec(a.x*s,a.y*s);}
static inline float dot(Vec a,Vec b){return a.x*b.x+a.y*b.y;}
static inline float len(Vec a){return sqrtf(dot(a,a));}
static inline Vec unit(Vec a){float l=len(a); return l>0.001f?mul(a,1/l):vec(1,0);}
static inline Vec polar(float a,float r){return vec(cosf(a)*r,sinf(a)*r);}
static inline float limit(float x,float a,float b){return fmaxf(a,fminf(x,b));}

static Vec pull(Vec p,Field f){
    Vec a={0};
    for(int i=0;i<f.count;i++){
        Vec r=sub(f.center[i],p);
        if(dot(r,r)<=f.radius*f.radius) a=add(a,mul(r,f.k));
    }
    return a;
}

static Motion advance(Motion y, Motion slope, float h){
    return (Motion){add(y.p,mul(slope.p,h)),add(y.v,mul(slope.v,h))};
}

static Motion slope(Motion y,Field f){return (Motion){y.v,pull(y.p,f)};}

static Motion integrate(Motion y, Field f, float h, bool rk4){
    Motion a=slope(y,f);
    if(!rk4) return advance(y,a,h);
    Motion b=slope(advance(y,a,h/2),f);
    Motion c=slope(advance(y,b,h/2),f);
    Motion d=slope(advance(y,c,h),f);
    Motion sum={add(add(a.p,d.p),mul(add(b.p,c.p),2)),
                add(add(a.v,d.v),mul(add(b.v,c.v),2))};
    return advance(y,sum,h/6);
}

static double energy(double duration, int intervals, bool simpson){
    double h=duration/intervals,sum=0;
    for(int i=0;i<=intervals;i++){
        double t=i*h;
        int w=(i==0||i==intervals)?1:((simpson&&i%2)?4:2);
        sum+=w*(8+6*t*t);
    }
    return h*sum/(simpson?3:2);
}

// Cancel the leading O(h^2) error of the composite trapezoid rule.
static inline double richardsonEnergy(double duration,int n){
    return (4*energy(duration,2*n,false)-energy(duration,n,false))/3;
}
static inline float implicitDecay(float rate,float h){return 1/(1+rate*h);}
static inline float smoothFraction(float t){return t*t*(3-2*t);}

static Motion trial(int steps,bool rk4){
    Motion y={{50,0},{0,0}};
    Field f={.count=1,.radius=180,.k=16};
    for(int i=0;i<steps;i++) y=integrate(y,f,1.f/steps,rk4);
    return y;
}
