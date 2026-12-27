#pragma once
#include "numeric.h"
#include "content.h"
#include <stdio.h>
#include <string.h>
#include <stdint.h>

#define ENEMIES 96
#define SHOTS 768
#define FX 640
#define DT (1.f/60)
#define WAVE 75
#define MIDBOSS 5
#define LOCK_TIME .65f
#define LANCE_SPEED 460
#define TAU (2*PI)
enum {HOME,LOADOUT,PLAY,CHOICE,SHOP,EVENT,PAUSE,CODEX,LAB,REPORT,LOST,WON};
typedef struct {int best,kills; uint64_t seen; unsigned evolutions;} Profile;
typedef struct {bool rk4,fine,simpson; int n;} Settings;
typedef struct {
    Vec p,v,aim,velocity;
    float hp,max,r,clock,fire,flash,slow;
    int kind,volley;
    bool elite;
} Enemy;
typedef struct {Motion m; float life,dmg,r; int pierce,last; bool red,seek,bomb,bounced; Vec anchor;} Bullet;
typedef struct {Vec p,v; float life,max,size; int type;} Effect;
typedef struct {Vec dir,mouse; bool shoot,hold,dash;} Input;
typedef struct {
    int mode,back,hero,gun,sector,wave,kills,level,coins,offer[3],stack[COUNT],dash;
    unsigned seed;
    bool evo[8],charging,spent,elite,autoFire;
    float hp,max,shield,invuln,xp,time,elapsed,spawn,fire,dashTime,refill,cool,charge,orbit,shake;
    float comboTime,hit,toastTime,lastEnergy,lastDamage;
    int combo,peak,captured,fxIndex,sounds,rerolls,squad;
    const char *toast;
    Vec p,aim,travel,velocity;
    Field field;
    Enemy enemies[ENEMIES];
    Bullet shots[SHOTS];
    Effect fx[FX];
} Game;
static Game g;
static Profile profile;
static Settings cfg={true,false,true,4};
#define B(i) (g.stack[i])
#define E(i) (g.evo[i])
static unsigned randomInt(void){
    g.seed^=g.seed<<13;g.seed^=g.seed>>17;g.seed^=g.seed<<5;
    return g.seed;
}
static int roll(int n){return (int)(randomInt()%(unsigned)n);}
static Vec clampPos(Vec p,float r){
    return vec(limit(p.x,28+r,1252-r),limit(p.y,82+r,656-r));
}
static bool nearPoint(Vec a,Vec b,float r){Vec d=sub(a,b);return dot(d,d)<r*r;}
static void toast(const char *s){g.toast=s;g.toastTime=2.2f;}
static void effect(Vec p,Vec v,float life,float size,int type){
    g.fx[g.fxIndex++%FX]=(Effect){p,v,life,life,size,type};
}
static void sparks(Vec p,int count,int type){
    for(int i=0;i<count;i++) effect(p,polar(i*2.4f+g.time,45+(i*71)%180),.18f+.02f*(i%8),2+i%3,type);
}
static int dashMax(void){return 1+(g.hero==0)+B(EXTRA);}
static float shieldMax(void){return 30*(g.hero==1)+20*B(SHIELD)+16*B(GUARD);}
static float power(void){return (1+B(CORE))*(1+.6f*B(PACT))*(E(DEATHSTAR)?3-2*g.hp/g.max:1);}
static int need(void){return 6+3*g.level;}
static int intervals(void){return cfg.n<<B(FOCUS);}
static double stored(void){return energy(g.charge,intervals(),cfg.simpson||B(INTEGRAL));}
static void heal(float a){g.hp=fminf(g.max,g.hp+a);}
static int synergy(int i){
    Evo e=evos[i];
    return !!B(e.a)+!!B(e.b)+!!B(e.c);
}
static void acquire(int id){
    B(id)++;
    profile.seen|=1ULL<<id;
    if(id==CORE){g.max*=.6f;g.hp*=.6f;}
    if(id==EXTRA) g.dash++;
    if(id==ARMOR){g.max+=25;heal(25);}
    if(id==SHIELD) g.shield+=20;
    if(id==REPAIR) heal(45);
    toast(buffs[id].name);
    g.sounds|=8;
    for(int i=0;i<8;i++) if(!E(i)&&synergy(i)==3){
        E(i)=true;profile.evolutions|=1u<<i;
        toast(evos[i].name);
        g.sounds|=16;
    }
}
static bool available(int i){
    if((i==VOID||i==SHOCK)&&profile.best<1) return false;
    if((i==FURY||i==SEEK)&&profile.best<2) return false;
    return B(i)<buffs[i].max&&(i!=REPAIR||g.hp<g.max-10);
}
static void draft(int mode){
    static const int weight[]={13,10,7,4,2,4};
    g.mode=mode;
    g.rerolls=0;
    for(int j=0;j<3;j++){
        int sum=0,w[COUNT]={0};
        for(int i=0;i<COUNT;i++){
            if(!available(i)||(j>0&&i==g.offer[0])||(j>1&&i==g.offer[1])) continue;
            w[i]=weight[buffs[i].tier];
            for(int k=0;k<8;k++){
                Evo e=evos[k];
                if(!B(i)&&(i==e.a||i==e.b||i==e.c)) w[i]*=1+synergy(k)*2;
            }
            sum+=w[i];
        }
        if(!sum){g.offer[j]=REPAIR;continue;}
        int choice=roll(sum);
        for(int i=0;i<COUNT;i++) if((choice-=w[i])<0){g.offer[j]=i;break;}
    }
    g.sounds|=8;
}
static int rerollCost(void){return 35+25*g.rerolls;}
static void reroll(void){
    if(g.mode!=CHOICE||g.coins<rerollCost())return;
    g.coins-=rerollCost();
    int count=g.rerolls;
    draft(CHOICE);
    g.rerolls=count+1;
}
static void start(int hero,int gun,unsigned seed){
    g=(Game){.mode=PLAY,.hero=hero,.gun=gun,.seed=seed?seed:1,.level=1,.p={640,368},.aim={1,0}};
    g.hp=g.max=hero==0?110:hero==1?160:90;
    g.shield=shieldMax();g.dash=dashMax();
    toast(zones[0]);
}
static Enemy *nearest(Vec p,int skip){
    Enemy *best=NULL;float dist=1e9f;
    for(int i=0;i<ENEMIES;i++){
        Enemy *e=&g.enemies[i];
        if(e->hp<=0||i==skip)continue;
        Vec d=sub(e->p,p);
        if(dot(d,d)<dist){best=e;dist=dot(d,d);}
    }
    return best;
}
static Enemy *spawnAt(int k,bool elite,Vec p){
    static const int hp[]={19,32,42,95,35,25,55,24,26,40,48,32,4200,12000,32000,2100,6800,18000};
    static const int radius[]={12,15,16,22,14,14,16,10,13,16,19,15,43,49,56,40,45,51};
    for(int i=0;i<ENEMIES;i++) if(g.enemies[i].max==0){
        float r=radius[k]*(elite?1.45f:1);
        float health=hp[k]*(k>=ARGUS?1:(1+.55f*g.sector+.08f*g.wave))*(elite?4:1);
        Enemy *e=g.enemies+i;
        *e=(Enemy){.p=clampPos(p,r),.kind=k,.hp=health,.max=health,.r=r,.fire=k==PULSAR?2:1,.elite=elite};
        return e;
    }
    return NULL;
}
static Enemy *spawn(int k,bool elite){
    Vec p;
    do{
        p=roll(2)?vec(60+roll(1160),roll(2)?115:620):vec(roll(2)?61:1219,112+roll(504));
    }while(nearPoint(p,g.p,265));
    return spawnAt(k,elite,p);
}
static void escorts(Vec p,int count){
    Vec dir=unit(sub(g.p,p)),side=vec(-dir.y,dir.x);
    for(int j=0;j<count;j++){
        int offset=(1+j/2)*(j%2?1:-1);
        spawnAt(0,false,add(p,mul(side,42*offset)));
    }
}
static Bullet *shoot(Vec p,Vec v,float dmg,float life,bool red,int pierce,bool seek,bool bomb){
    for(int i=0;i<SHOTS;i++) if(g.shots[i].life<=0){
        g.shots[i]=(Bullet){{p,v},life,dmg,bomb?7:red?5:4,pierce,-1,red,seek,bomb,false,{0,0}};
        return g.shots+i;
    }
    return NULL;
}
static void burst(Vec p,int n,float speed,float angle,float dmg,bool red){
    for(int i=0;i<n;i++) shoot(p,polar(angle+TAU*i/n,speed),dmg,red?6:1.7f,red,0,false,false);
}
static void blast(Vec p,float radius,float damage){
    effect(p,vec(0,0),.34f,radius,3);
    for(int i=0;i<ENEMIES;i++){
        Enemy *e=&g.enemies[i];
        if(e->hp>0&&nearPoint(e->p,p,radius+e->r)){
            Vec d=sub(e->p,p);
            float bonus=B(PRESSURE)?.6f*fmaxf(0,1-dot(d,d)/(radius*radius)):0;
            e->hp-=damage*(1+bonus);e->flash=.09f;
        }
    }
}
static void hurt(float damage){
    if(g.invuln>0)return;
    damage*=1+B(VOID);
    if(B(SPLINE))damage*=1-.35f*smoothFraction(1-g.hp/g.max);
    g.hp-=fmaxf(0,damage-g.shield);
    g.shield=fmaxf(0,g.shield-damage);
    g.invuln=.83f;g.hit=.32f;g.shake=7;g.combo=0;g.sounds|=4;
    sparks(g.p,14,1);
}
static void release(void){
    g.lastEnergy=stored();
    if(B(GUARD))g.shield=fminf(shieldMax(),g.shield+.5f*g.lastEnergy);
    float refund=B(RICHARDSON)?.35f*richardsonEnergy(g.charge,intervals())/32:0;
    g.lastDamage=g.lastEnergy*(3+2*B(INTEGRAL))*(1+.4f*B(CAPACITOR))*power();
    for(int j=0;j<g.field.count;j++){
        Vec p=g.field.center[j];
        float r=g.field.radius;
        blast(p,r,g.lastDamage);
        if(B(NOVA))blast(p,r*1.28f,g.lastDamage);
        if(B(SHARDS))burst(p,(int)(g.lastEnergy/2),480,g.time,18*power(),false);
        if(E(INFERNO))burst(p,32,480,0,26*power(),false);
        if(B(REVERSE)) for(int i=0;i<SHOTS;i++){
            Bullet *b=g.shots+i;
            if(b->red&&b->life>0&&nearPoint(p,b->m.p,r)){
                b->red=false;b->m.v=mul(unit(sub(b->m.p,p)),550);b->dmg=36*power();b->life=2;
            }
        }
        sparks(p,36,2);
    }
    if(E(COLLAPSE))blast(mul(add(g.field.center[0],g.field.center[1]),.5f),g.field.radius*1.6f,3*g.lastDamage);
    if(g.captured)burst(g.field.center[0],g.captured,490,g.time,35*power(),false);
    g.charge=0;g.charging=false;g.field.count=0;g.captured=0;
    g.cool=3.6f*powf(.85f,B(CLOCK))*(1-refund);g.shake=5;g.sounds|=2;
}
static void gravity(Input in){
    if(!in.hold) g.spent=false;
    if(in.hold&&!g.spent&&!g.charging&&g.cool<=0){
        g.charging=true;g.spent=true;
        g.field=(Field){.count=1+B(TWIN),.radius=175+25*B(RANGE)+15*B(FOCUS)+90*B(VOID),.k=16*(1+.3f*B(MASS))};
        g.field.center[0]=clampPos(in.mouse,0);
        g.field.center[1]=clampPos(add(g.field.center[0],vec(in.mouse.x<640?150:-150,0)),0);
    }
    if(!g.charging)return;
    if(in.hold)g.charge=fminf(2,g.charge+DT*(1+.25f*B(QUICK)));
    if(g.charge>1.99999f)g.charge=2;
    if(E(COLLAPSE)){
        Vec move=mul(sub(g.field.center[1],g.field.center[0]),.025f);
        g.field.center[0]=add(g.field.center[0],move);
        g.field.center[1]=sub(g.field.center[1],move);
    }
    if(!in.hold||g.charge>=2)release();
}
static Vec leadPoint(Enemy *e){
    Vec aim=e->p,v=e->velocity;
    if(len(v)>460)v=mul(unit(v),460);
    for(int i=0;i<4;i++){
        float t=fmaxf(0,len(sub(aim,g.p))-20)/(g.gun==2?980:660);
        aim=clampPos(add(e->p,mul(v,t)),e->r);
    }
    return aim;
}
static void pilot(Input in){
    Vec previous=g.p;
    g.invuln-=DT;g.fire-=DT;g.cool-=DT;g.refill-=DT;g.orbit-=DT;
    if(g.dash<dashMax()&&g.refill<=0){g.dash++;g.refill=1.65f*powf(.85f,B(CLOCK));}
    heal(.6f*B(HEAL)*DT);
    if(B(RECOVERY))heal((g.max-g.hp)*(1-implicitDecay(.02f*B(RECOVERY),DT)));
    if(g.invuln<=0)g.shield=fminf(shieldMax(),g.shield+DT*(E(FORTRESS)?12:2));
    Enemy *target=nearest(g.p,-1);
    Vec aim=in.mouse;
    if(g.autoFire&&!in.shoot&&target)aim=B(LEAD)?leadPoint(target):target->p;
    g.aim=unit(sub(aim,g.p));
    if(in.dash&&g.dash&&g.dashTime<=0){
        g.travel=len(in.dir)>.1f?unit(in.dir):g.aim;
        if(g.dash==dashMax())g.refill=1.65f*powf(.85f,B(CLOCK));
        g.dash--;g.dashTime=.15f;g.invuln=.27f+.35f*B(PHASE);g.sounds|=32;
        if(E(PHANTOM))blast(g.p,135,110*power());
    }
    if(g.dashTime>0){
        g.dashTime-=DT;
        effect(g.p,vec(0,0),.2f,11,0);
        g.p=add(g.p,mul(g.travel,DT*970*(1+.25f*B(BLINK))));
        if(B(TRAIL))blast(g.p,35,15*B(TRAIL)*power());
    }else if(len(in.dir)>.1f)g.p=add(g.p,mul(unit(in.dir),DT*242*(1+.12f*B(SPEED))*(B(FURY)?.75f:1)));
    g.p=clampPos(g.p,14);
    g.velocity=mul(sub(g.p,previous),1/DT);
    gravity(in);
    if(g.fire<=0&&(in.shoot||(g.autoFire&&target))){
        static const float period[]={.155f,.49f,.62f,.24f,.68f};
        static const int damage[]={15,11,74,20,44};
        int n=(g.gun==1?5:1)+B(MULTI);
        float a=atan2f(g.aim.y,g.aim.x);
        for(int j=0;j<n;j++){
            Vec dir=polar(a+(j-(n-1)*.5f)*(g.gun==1?.128f:.085f),1);
            shoot(add(g.p,mul(dir,20)),mul(dir,g.gun==2?980:660),damage[g.gun]*power()*(1+.15f*B(FORCE)),
                  g.gun==1?.61f:1.85f,false,B(PIERCE)+B(PRECISION)+(g.gun==2?6:0),g.gun==3||B(SEEK),g.gun==4);
        }
        g.fire=period[g.gun]/((1+.18f*B(RAPID)+.35f*(g.hero==2))*(1+B(FURY)));
        g.sounds|=1;
    }
    if(E(SYSTEM)&&g.orbit<=0){burst(g.p,24,490,g.time,21*power(),false);g.orbit=1.5f;}
}
static int satellites(void){return E(SYSTEM)?24:3*B(ORBIT);}
static Vec satellite(int i){return add(g.p,polar(4*g.time+i*TAU/satellites(),83));}

// Bisect flight time to the player's projected position, including the lock delay.
static Vec intercept(Vec origin,Vec player,Vec velocity){
    if(len(velocity)>360)velocity=mul(unit(velocity),360);
    float lo=0,hi=4;
    for(int i=0;i<12;i++){
        float t=(lo+hi)/2;
        Vec target=clampPos(add(player,mul(velocity,LOCK_TIME+t)),14);
        if(len(sub(target,origin))>LANCE_SPEED*t)lo=t;else hi=t;
    }
    return clampPos(add(player,mul(velocity,LOCK_TIME+hi)),14);
}
static float wallCharge(int volley){return volley%2?1.5f:2;}
static Vec wallPoint(Enemy e,int j){
    return e.volley%2?vec(40+24*j,e.aim.y):vec(e.aim.x,94+24*j);
}
static void midbossAttack(Enemy *e){
    if(e->kind==KEPLER){
        for(int j=0;j<14;j++){
            Bullet *b=shoot(e->p,polar(e->clock+j*TAU/14,430),11,2.66f,true,0,false,false);
            if(b)b->anchor=e->p;
        }
        e->fire=1.8f;
    }else if(e->kind==VESPER){
        Vec d=sub(e->aim,e->p);
        for(int j=-3;j<=3;j++)shoot(e->p,polar(atan2f(d.y,d.x)+j*.14f,LANCE_SPEED),14,4,true,0,false,false);
        e->fire=1.55f;
    }else{
        float speed=130+10*energy(wallCharge(e->volley),cfg.n,cfg.simpson);
        for(int j=0;j<(e->volley%2?51:24);j++){
            Vec p=wallPoint(*e,j);
            if(!nearPoint(p,e->aim,72))shoot(p,mul(e->v,speed),13,5,true,0,false,false);
        }
        e->fire=wallCharge(++e->volley);
    }
}
static void enemies(void){
    static const int speed[]={79,58,70,46,93,74,48,147,110,63,69,77,51,65,78,95,92,75};
    for(int i=0;i<ENEMIES;i++){
        Enemy *e=g.enemies+i;
        if(e->hp<=0)continue;
        int k=e->kind;
        float previousFire=e->fire;
        e->clock+=DT;e->flash-=DT;e->slow-=DT;e->fire-=DT;
        Vec d=sub(g.p,e->p),dir=unit(d),side=vec(-dir.y,dir.x);
        float dist=len(d),spd=speed[k]*(1+.08f*g.sector);
        Vec v=mul(dir,spd);
        if(k==1||k==6||k==SALVO||k>=ARGUS){
            if(dist<(k==6?445:k==KEPLER?210:290))v=mul(side,spd);
        }
        if(k==VESPER&&e->fire<=LOCK_TIME){
            if(previousFire>LOCK_TIME)e->aim=intercept(e->p,g.p,g.velocity);
            v=vec(0,0);
        }
        if(k==PULSAR&&e->fire<=1&&previousFire>1){
            if(e->volley%2){
                e->aim=vec(g.p.x+(g.p.x<640?140:-140),g.p.y<369?644:94);
                e->v=vec(0,g.p.y<369?-1:1);
            }else{
                e->aim=vec(g.p.x<640?1240:40,g.p.y+(g.p.y<369?140:-140));
                e->v=vec(g.p.x<640?-1:1,0);
            }
        }
        if(k==4||k==7)v=add(v,mul(side,spd*sinf(5*e->clock+i)));
        if(k==FLANKER&&dist>110)v=add(v,mul(side,i%2?spd:-spd));
        if(k==2||k==6){
            if(e->fire>.65f)e->aim=dir;
            else if(e->fire>0)v=vec(0,0);
            if(k==2&&e->fire>2.55f)v=mul(e->v,460);
        }
        if(e->fire<=0){
            if(k==1||k==6)shoot(e->p,mul(k==6?e->aim:dir,k==6?470:194),k==6?18:10,6,true,0,false,false);
            if(k==2)e->v=e->aim;
            if(k==3||e->elite)burst(e->p,8,145,e->clock,10,true);
            if(k==SALVO){
                for(int j=-1;j<=1;j++)shoot(e->p,polar(atan2f(dir.y,dir.x)+j*.24f,205),9,6,true,0,false,false);
            }
            if(k==MEDIC)for(int j=0;j<ENEMIES;j++){
                Enemy *ally=g.enemies+j;
                if(ally->kind>=MEDIC||ally->hp<=0||ally->hp>=ally->max||!nearPoint(e->p,ally->p,175))continue;
                ally->hp=fminf(ally->max,ally->hp+12);
                effect(e->p,sub(ally->p,e->p),.25f,2,4);
            }
            if(k>=KEPLER)midbossAttack(e);
            else if(k>=ARGUS){
                int count=k==ARGUS?12:k==HELIX?8:17;
                burst(e->p,count,k==ARGUS?165:192,e->clock*(k==HELIX?2:1),13,true);
                if(k!=HELIX)shoot(e->p,mul(dir,305),15,5,true,0,false,false);
                if(k==ECLIPSE&&roll(4)==0)spawn(0,false);
            }
            if(k<KEPLER)e->fire=k==ARGUS?1.45f:k==HELIX?.72f:k==ECLIPSE?1.04f:k==1?2.45f:3;
        }
        if(e->slow>0)v=mul(v,.52f);
        Vec a=pull(e->p,g.field);
        if(k<ARGUS&&len(a)>0)v=E(TIMELOCK)?vec(0,0):add(v,mul(a,.23f));
        Vec previous=e->p;
        e->p=clampPos(add(e->p,mul(v,DT)),e->r);
        e->velocity=mul(sub(e->p,previous),1/DT);
        for(int j=0;j<satellites();j++)if(nearPoint(satellite(j),e->p,6+e->r))e->hp-=DT*95*power();
        if(k==5&&dist<76){
            burst(e->p,8,215,0,10,true);e->hp=0;
        }else if(dist<e->r+12)hurt(k>=ARGUS?22:12);
    }
}
static void bullets(void){
    for(int i=0;i<SHOTS;i++){
        Bullet *b=&g.shots[i];
        if(b->life<=0)continue;
        b->life-=DT;
        Vec p=b->m.p;
        if(b->seek){
            Enemy *e=nearest(p,b->last);
            if(e)b->m.v=mul(unit(add(b->m.v,mul(unit(sub(e->p,p)),90))),660);
        }
        bool inside=len(pull(p,g.field))>0;
        if(b->red&&B(HORIZON)&&inside){b->life=0;g.captured++;continue;}
        int n=(cfg.fine?2:1)*(inside&&B(ADAPT)?2:1);
        Field field=g.field;
        if(b->red&&b->anchor.x&&!inside)field=(Field){.center={b->anchor},.count=1,.radius=2000,.k=1.44f};
        for(int step=0;step<n&&b->life>0;step++){
            b->m=integrate(b->m,field,DT/n,cfg.rk4||B(PRECISION));
            if(inside&&b->red&&B(DRAG))b->m.v=mul(b->m.v,implicitDecay(4,DT/n));
            p=b->m.p;
            if(p.x<20||p.x>1260||p.y<75||p.y>665){
                if(b->red||!B(BANK)||b->bounced){b->life=0;break;}
                if(p.x<20||p.x>1260){p.x=2*limit(p.x,20,1260)-p.x;b->m.v.x*=-1;}
                if(p.y<75||p.y>665){p.y=2*limit(p.y,75,665)-p.y;b->m.v.y*=-1;}
                b->m.p=p;b->bounced=true;
            }
            if(b->red){
                if(nearPoint(g.p,p,16)){hurt(b->dmg);b->life=0;}
                continue;
            }
            for(int j=0;j<ENEMIES;j++){
                Enemy *e=g.enemies+j;
                if(e->hp<=0||b->last==j||!nearPoint(e->p,p,e->r+b->r))continue;
                bool crit=roll(100)<5+15*B(CRIT);
                float dmg=b->dmg*(crit?2:1)*(B(EXECUTE)&&e->hp<.3f*e->max?2:1);
                if(B(LONGSHOT))dmg*=1+.5f*fminf(1,len(sub(g.p,e->p))/500);
                e->hp-=dmg;e->flash=.09f;
                if(B(FROST))e->slow=1;
                if((crit&&B(SHOCK))||E(STORM)){
                    Enemy *next=nearest(p,j);
                    if(next){next->hp-=dmg;effect(p,sub(next->p,p),.15f,2,4);}
                }
                if(b->bomb||(E(DEATHSTAR)&&g.hp<.3f*g.max))blast(p,86,dmg*.85f);
                sparks(p,4,crit?2:0);
                b->last=j;
                if(b->pierce--<=0){b->life=0;break;}
            }
        }
    }
}
static void clearArena(void){
    memset(g.enemies,0,sizeof g.enemies);memset(g.shots,0,sizeof g.shots);
    g.field.count=0;g.charge=0;g.captured=0;g.charging=false;g.cool=0;
    g.dashTime=0;g.dash=dashMax();g.time=0;g.elite=false;g.spawn=.5f;g.squad=0;
}
static void finishWave(void){
    clearArena();
    g.wave++;
    if(g.wave==4){
        spawn(ARGUS+g.sector,false);toast(foes[ARGUS+g.sector]);g.sounds|=16;
    }else if(g.wave==2){
        g.wave=MIDBOSS;
        spawnAt(KEPLER+g.sector,false,vec(g.p.x<640?900:380,369));
        toast(bossHints[g.sector]);g.sounds|=16;
    }else if(g.wave==3)g.mode=EVENT;
    else draft(CHOICE);
}
static void deaths(void){
    bool victory=false;
    for(int i=0;i<ENEMIES;i++){
        Enemy *e=g.enemies+i;
        if(e->max==0||e->hp>0)continue;
        g.kills++;profile.kills++;g.combo++;g.comboTime=2;
        if(g.combo>g.peak)g.peak=g.combo;
        g.coins+=(1+B(COIN))*(e->elite?20:1);
        g.xp+=(1+.25f*B(XP))*(e->elite?10:1);
        if(g.hp>0)heal(.8f*B(LEECH)-.5f*B(PACT));
        if(E(PHANTOM))g.dash=dashMax();
        if(B(FRAG))burst(e->p,4,440,g.time,14*power(),false);
        if(e->kind>=ARGUS)victory=true;
        if(e->kind==SPLITTER)escorts(e->p,2);
        sparks(e->p,16,1);e->max=0;
        g.sounds|=64;
    }
    if(g.hp<=0){g.mode=LOST;return;}
    if(victory){
        clearArena();
        if(g.wave==MIDBOSS){g.wave=2;draft(SHOP);g.sounds|=16;return;}
        if(profile.best<g.sector+1)profile.best=g.sector+1;
        g.mode=g.sector==2?WON:REPORT;g.sounds|=16;return;
    }
    if(g.xp>=need()){
        g.xp-=need();g.level++;draft(CHOICE);
    }else if(g.wave<4&&g.time>=WAVE)finishWave();
}
static void nextSector(void){
    g.sector++;g.wave=0;heal(45);g.shield=shieldMax();
    g.p=vec(640,368);draft(CHOICE);toast(zones[g.sector]);
}
static int price(int id){return 15+5*buffs[id].tier;}
static void choose(int j){
    if(g.mode==EVENT){
        if(j==0)heal(45);
        if(j==1&&g.hp>20){g.hp-=20;draft(CHOICE);return;}
        if(j==2)g.coins+=50;
    }else{
        if(j<0||j>2){if(g.mode==SHOP)g.mode=PLAY;return;}
        int id=g.offer[j];
        if(g.mode==SHOP){
            if(g.coins<price(id))return;
            g.coins-=price(id);
        }
        acquire(id);
    }
    g.mode=PLAY;
}
static void tick(Input in){
    if(g.mode!=PLAY)return;
    g.time+=DT;g.elapsed+=DT;g.hit-=DT;g.shake*=.84f;g.toastTime-=DT;
    g.comboTime-=DT;if(g.comboTime<=0)g.combo=0;
    for(int i=0;i<FX;i++){
        Effect *fx=&g.fx[i];
        if(fx->life>0){fx->life-=DT;if(fx->type!=4)fx->p=add(fx->p,mul(fx->v,DT));}
    }
    if(g.wave<4){
        g.spawn-=DT;
        if(g.spawn<=0){
            int types=3+g.wave+2*g.sector;
            spawn(roll(types<FLANKER?types:FLANKER),false);
            g.spawn=.97f-.105f*g.wave-.15f*g.sector-.14f*g.time/WAVE;
        }
        if(g.time>=4+12*g.squad){
            Enemy *lead=spawn(FLANKER+(g.squad+g.wave)%4,false);
            if(lead)escorts(lead->p,2+g.sector);
            g.squad++;
        }
        if(g.wave==1&&g.time>=32&&!g.elite){spawn(3,true);g.elite=true;toast("ELITE  /  Bastion");}
    }
    pilot(in);enemies();bullets();deaths();
}
