#include "game.h"
#include <assert.h>
static Input bot(int frame){
    float t=frame*DT;
    Vec goal=add(vec(640,360),vec(460*cosf(t*.47f),215*sinf(t*.47f)));
    Enemy *e=nearest(g.p,-1);
    return (Input){sub(goal,g.p),e?e->p:vec(640,360),true,frame%346<122,frame%119==0};
}
static void checkField(void){
    start(0,0,77);
    cfg=(Settings){false,false,false,2};
    Input hold={.mouse={360,300},.hold=true};
    for(int i=0;i<119;i++)gravity(hold);
    assert(g.charging&&g.lastDamage==0);
    gravity(hold);
    assert(!g.charging&&g.lastDamage==102);
    start(0,0,77);
    acquire(INTEGRAL);acquire(FOCUS);acquire(TWIN);
    gravity(hold);
    assert(g.field.count==2&&intervals()==4);
    for(int i=1;i<120;i++)gravity(hold);
    assert(g.lastDamage==160);
    start(0,0,77);
    gravity(hold);
    shoot(vec(410,300),vec(0,0),12,3,true,0,false,false);
    Bullet initial=g.shots[0];
    bullets();
    assert(g.shots[0].m.p.x==410&&g.shots[0].m.v.x<0);
    acquire(ADAPT);g.shots[0]=initial;bullets();
    assert(g.shots[0].m.p.x<410);
    acquire(PRECISION);g.shots[0]=initial;bullets();
    assert(fabs(g.shots[0].m.p.x-360-50*cos(4*DT))<.001);
    acquire(REVERSE);release();
    assert(!g.shots[0].red&&g.shots[0].m.v.x>0);
    start(0,0,77);gravity(hold);acquire(HORIZON);
    g.shots[0]=initial;bullets();assert(g.captured==1&&g.shots[0].life<=0);
    release();assert(g.shots[0].life>0&&!g.shots[0].red);
    cfg=(Settings){true,false,true,4};
}
static void checkBuilds(void){
    start(0,0,42);g.coins=95;draft(CHOICE);
    reroll();assert(g.coins==60&&rerollCost()==60);
    reroll();reroll();assert(g.coins==0&&g.rerolls==2);
    draft(SHOP);choose(0);assert(g.mode==SHOP);
    g.coins=price(g.offer[0]);choose(0);assert(g.mode==PLAY&&g.coins==0&&B(g.offer[0]));
    start(0,0,42);acquire(CORE);acquire(FORCE);acquire(FORCE);
    assert(power()==2&&fabs(g.hp-66)<.001&&B(FORCE)==2&&!available(CORE));
    g.mode=EVENT;choose(1);assert(g.mode==CHOICE&&fabs(g.hp-46)<.001);
    start(0,0,42);assert(!B(CORE)&&!B(FORCE)&&g.hp==110);
    assert(!available(SEEK)&&!available(SHOCK));
    profile.best=1;assert(available(SHOCK)&&!available(SEEK));
    profile.best=2;assert(available(SEEK));
    for(int k=0;k<FOE_COUNT;k++){
        start(0,0,42);
        Enemy *e=spawn(k,false);
        assert(e&&e->kind==k);
        for(int frame=0;frame<90;frame++)enemies();
        assert(isfinite(e->p.x)&&isfinite(e->p.y));
    }
}
static void checkSquads(void){
    for(int sector=0;sector<3;sector++){
        start(0,0,42);g.sector=sector;
        for(int j=0;j<6;j++){
            g.time=4+12*j;g.spawn=1;tick((Input){0});
            int first=j*(3+sector);
            assert(g.enemies[first].kind==FLANKER+j%4);
            assert(g.enemies[first+2+sector].hp>0&&g.enemies[first+3+sector].hp==0);
        }
        g.wave=3;finishWave();g.time=4;tick((Input){0});
        assert(g.enemies[0].kind==ARGUS+sector&&g.enemies[1].hp==0);
    }
    start(0,0,42);
    Enemy *flanker=spawnAt(FLANKER,false,vec(300,368));
    Enemy *salvo=spawnAt(SALVO,false,vec(300,368));salvo->fire=0;
    Enemy *medic=spawnAt(MEDIC,false,vec(300,300));medic->fire=0;
    Enemy *splitter=spawnAt(SPLITTER,false,vec(320,300));splitter->hp=0;
    flanker->hp=1;salvo->hp--;medic->hp--;
    enemies();
    assert(flanker->p.x>300&&flanker->p.y!=368);
    assert(g.shots[0].m.v.y<0&&g.shots[1].m.v.y==0&&g.shots[2].m.v.y>0&&g.shots[3].life==0);
    assert(flanker->hp==13&&salvo->hp==salvo->max&&medic->hp==medic->max-1);
    deaths();
    assert(g.mode==PLAY&&g.kills==1&&g.enemies[4].hp>0&&g.enemies[5].hp>0);
    assert(g.enemies[4].kind==0&&g.enemies[5].kind==0&&g.enemies[6].hp==0);
}
static void checkMidbosses(void){
    for(int sector=0;sector<3;sector++){
        start(0,0,42);g.sector=sector;g.wave=1;profile.best=sector;
        finishWave();
        Enemy *e=g.enemies;
        assert(g.wave==MIDBOSS&&e->kind==KEPLER+sector&&g.mode==PLAY);
        g.time=WAVE;tick((Input){0});
        assert(g.wave==MIDBOSS&&!g.enemies[1].max);
        e->hp=0;deaths();
        assert(g.mode==SHOP&&g.wave==2&&profile.best==sector&&!g.enemies[0].max);
        choose(-1);assert(g.mode==PLAY);
    }
    start(0,0,42);g.p=vec(640,120);
    Enemy *e=spawnAt(KEPLER,false,vec(640,368));
    midbossAttack(e);
    assert(g.shots[13].red&&!g.shots[14].red);
    for(int j=0;j<120;j++)bullets();
    assert(g.shots[0].m.v.x<0&&fabs(g.shots[0].m.p.x-640-430*sin(2.4)/1.2)<.01);

    Vec aim=intercept(vec(200,368),vec(495,368),vec(100,0));
    assert(fabs(aim.x-660)<.1);
    start(0,0,42);e=spawnAt(VESPER,false,vec(200,368));
    for(int j=0;j<30;j++)enemies();
    aim=e->aim;g.p.y+=120;
    for(int j=0;j<32;j++)enemies();
    assert(aim.y==368&&e->aim.y==aim.y&&g.shots[3].m.v.x==LANCE_SPEED);
    assert(g.shots[6].red&&!g.shots[7].red);

    start(0,0,42);e=spawnAt(PULSAR,false,vec(380,369));
    for(int j=0;j<122;j++)enemies();
    assert(e->volley==1&&g.shots[0].m.v.x==450&&fabsf(e->aim.y-g.p.y)==140);
    for(int j=0;j<18;j++)assert(g.shots[j].red&&!nearPoint(g.shots[j].m.p,e->aim,72));
    assert(!g.shots[18].red);
    for(int j=0;j<90;j++)enemies();
    assert(e->volley==2&&g.shots[18].m.v.y==-317.5f&&g.shots[62].red&&!g.shots[63].red);
    cfg.simpson=false;cfg.n=2;midbossAttack(e);
    assert(fabsf(g.shots[63].m.v.y)==470);
    cfg.simpson=true;cfg.n=4;
}
static void checkNumericalBuffs(void){
    start(0,0,42);
    profile.seen=(1ULL<<40)-1;
    for(int i=LEAD;i<COUNT;i++){
        assert(methods[i-LEAD]&&available(i));
        for(int n=0;n<buffs[i].max;n++)acquire(i);
        assert(!available(i));
    }
    assert(profile.seen==(1ULL<<COUNT)-1);
    start(0,0,42);acquire(LEAD);g.autoFire=true;
    Enemy *e=spawnAt(3,false,vec(970,368));e->velocity=vec(0,100);
    pilot((Input){0});
    assert(g.aim.y>.14f&&g.aim.y<.15f);
    pilot((Input){.shoot=true,.mouse={640,120}});
    assert(g.aim.y==-1);

    start(0,0,42);acquire(LONGSHOT);acquire(PRESSURE);
    e=spawnAt(3,false,vec(890,368));
    shoot(e->p,vec(0,0),8,1,false,0,false,false);bullets();
    assert(e->hp==85);
    blast(e->p,100,10);assert(e->hp==69);
    blast(vec(790,368),100,10);assert(e->hp==59);

    start(0,0,42);acquire(BANK);
    Bullet *b=shoot(vec(1258,663),vec(360,360),1,2,false,0,false,false);
    bullets();assert(b->bounced&&b->m.p.x==1256&&b->m.p.y==661&&b->m.v.x==-360&&b->m.v.y==-360);
    b->m.p=vec(21,76);bullets();assert(b->life==0);
    start(0,0,42);acquire(DRAG);cfg.rk4=false;
    g.field=(Field){.center={{300,300}},.count=1,.radius=175,.k=16};
    b=shoot(vec(350,300),vec(0,0),1,1,true,0,false,false);
    bullets();assert(fabsf(b->m.v.x+12.5f)<.001f);cfg.rk4=true;

    start(0,0,42);acquire(SPLINE);acquire(RECOVERY);g.hp=55;
    hurt(20);assert(fabsf(g.hp-38.5f)<.001f);
    pilot((Input){0});assert(fabsf(g.hp-(110-71.5f/(1+.02f*DT)))<.001f);
    start(0,0,42);acquire(GUARD);acquire(SHARDS);acquire(RICHARDSON);acquire(TWIN);
    assert(shieldMax()==16&&richardsonEnergy(2,2)==32);
    gravity((Input){.mouse={350,300},.hold=true});g.charge=2;release();
    assert(g.shield==16&&fabsf(g.cool-2.34f)<.001f);
    assert(g.shots[31].life>0&&g.shots[32].life==0);
}
int main(void){
    checkField();
    checkBuilds();
    checkSquads();
    checkMidbosses();
    checkNumericalBuffs();
    assert(COUNT==50&&trial(60,true).p.x<0);
    for(int i=0;i<COUNT;i++)assert(buffs[i].name&&tiers[buffs[i].tier]&&categories[buffs[i].cat]);
    for(int i=0;i<5;i++)assert(guns[i]&&gunInfo[i]&&traits[i%3]&&pilots[i%3]);
    for(int i=0;i<8;i++){
        start(0,0,1);
        acquire(evos[i].a);acquire(evos[i].b);assert(!E(i));acquire(evos[i].c);assert(E(i));
    }
    for(int i=0;i<COUNT;i++){start(0,0,43);acquire(i);assert(B(i)==1);}
    for(int i=0;i<5;i++){
        start(i%3,i,11);
        tick((Input){.mouse={900,300},.shoot=true,.dash=true});
        assert(g.shots[0].life>0&&g.dashTime>0);
    }
    start(0,0,9);
    for(int i=0;i<100;i++){
        draft(CHOICE);
        assert(g.offer[0]!=g.offer[1]&&g.offer[1]!=g.offer[2]&&g.offer[0]!=g.offer[2]);
    }
    choose(0);assert(g.mode==PLAY);
    start(0,0,9);
    g.charging=true;g.charge=2;g.field=(Field){.count=1,.radius=175,.center={{300,300}},.k=16};
    Enemy *e=spawn(3,false);e->p=vec(300,300);
    release();assert(e->hp<0&&g.lastDamage==96);
    deaths();assert(g.kills==1);
    g.hp=1;hurt(20);deaths();assert(g.mode==LOST);
    start(0,0,1);assert(!B(CORE)&&profile.evolutions==255);
    int wins=0;
    for(int run=0;run<3;run++){
        profile=(Profile){0};
        start(0,0,143+run);
        int frame=0,shops=0,events=0,bosses=0,elites=0;
        while(g.mode!=WON&&g.mode!=LOST&&frame<60*1250){
            if(g.mode==PLAY){
                if(g.wave==1&&g.elite&&elites<=g.sector)elites++;
                tick(bot(frame));frame++;continue;
            }
            if(g.mode==REPORT){bosses++;nextSector();continue;}
            if(g.mode==EVENT){events++;choose(0);continue;}
            if(g.mode==SHOP)shops++;
            assert(g.mode==CHOICE||g.mode==SHOP);
            int pick=0,high=-100;
            for(int j=0;j<3;j++){
                int id=g.offer[j];
                int score=buffs[id].tier==5?-15:buffs[id].tier;
                if(id==HEAL||id==SHIELD||id==MULTI||id==LEECH||id==RAPID)score=9;
                if(id==FORCE||id==ARMOR||id==PIERCE)score=6;
                if(score>high){pick=j;high=score;}
            }
            if(g.mode==SHOP&&g.coins<price(g.offer[pick]))choose(-1);else choose(pick);
        }
        printf("Run %d: %s, %.1fs, sector %d wave %d, kills %d lv %d hp %.1f, shops %d events %d elites %d\n",run,g.mode==WON?"win":"incomplete",frame/60.,g.sector+1,g.wave+1,g.kills,g.level,g.hp,shops,events,elites);
        if(g.mode==WON){
            wins++;assert(profile.best==3&&shops==3&&events==3&&bosses==2&&elites==3);
            assert(frame>=60*900&&frame<=60*1200);
        }
    }
    fflush(stdout);assert(wins==3);
    puts("Game tests passed");
}
