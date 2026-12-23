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
    for(int k=0;k<11;k++){
        start(0,0,42);
        Enemy *e=spawn(k,false);
        assert(e&&e->kind==k);
        for(int frame=0;frame<90;frame++)enemies();
        assert(isfinite(e->p.x)&&isfinite(e->p.y));
    }
}
int main(void){
    checkField();
    checkBuilds();
    assert(COUNT==40&&trial(60,true).p.x<0);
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
