#pragma once
#include "art.h"
static int hero,gun,page;
static bool quit,mutedSound,saveError,clicked;
static float inputDelay;
static bool key(int k){return IsKeyPressed(k);}
static bool hover(int x,int y,int w,int h){return CheckCollisionPointRec(mouse,(Rectangle){x,y,w,h});}
static bool button(int x,int y,int w,int h,const char *s,Color c,bool primary){
    bool over=hover(x,y,w,h);
    box(x,y,w,h,primary?(over?pale:c):(over?line:panel),over?pale:c);
    middle(bold,s,x+w/2,y+(h-24)/2-1,23,primary?ink:over?pale:c);
    return clicked&&over;
}
static void badge(Vec p,int id,float r,Color c){
    DrawPoly(p,6,r,30,Fade(c,.085f));DrawPolyLinesEx(p,6,r,30,2,c);
    int k=buffs[id].cat;
    if(k==GRAV||k==NUM){
        ring(p,r*.36f,3,c);DrawCircleV(p,r*.14f,c);
        for(int i=0;i<3;i++)segment(p,r*.62f,i*120+now*40,60,3,c);
    }else if(k==DEF){
        for(int i=-1;i<=1;i+=2)tri(add(p,vec(0,r*.62f)),add(p,vec(i*r*.45f,-r*.35f)),add(p,vec(0,-r*.56f)),c);
    }else{
        for(int i=-1;i<=1;i++){
            Vec a=add(p,vec(i*12,-r*.31f+abs(i)*9));
            stroke(add(a,vec(-6,r*.58f)),add(a,vec(6,0)),4,c);
        }
        if(k==CURSE)stroke(add(p,vec(-15,-18)),add(p,vec(15,18)),4,c);
    }
}
static void hud(void){
    DrawRectangle(0,0,1280,71,ink);
    tag(TextFormat("%s  /  %s",pilots[g.hero],guns[g.gun]),30,12,19,cyan);
    tag(TextFormat("%d / %d HP",(int)ceilf(g.hp),(int)g.max),243,13,17,pale);
    bar(30,39,326,9,g.hp/g.max,g.hp<.3f*g.max?red:cyan);
    if(shieldMax()>0)bar(30,53,326,4,g.shield/shieldMax(),blue);
    middle(bold,TextFormat("%02d   /   %s",g.sector+1,zones[g.sector]),640,6,25,pale);
    if(g.wave<4){
        int left=(int)ceilf(WAVE-g.time);
        middle(mono,TextFormat("WAVE  %d/4    %02d:%02d",g.wave+1,left/60,left%60),640,38,18,gold);
    }else{
        Enemy e=g.enemies[0];
        middle(mono,foes[e.kind],640,32,18,red);
        if(e.max>0)bar(460,56,360,6,e.hp/e.max,red);
    }
    tag(TextFormat("LV %02d    KILLS %d   %d CR",g.level,g.kills,g.coins),915,13,18,pale);
    if(mutedSound)tag("OFF",1218,14,16,muted);
    bar(915,39,335,9,g.xp/need(),gold);
    DrawRectangle(0,666,1280,54,ink);
    tag("SPACE  DASH",28,682,18,muted);
    for(int i=0;i<dashMax();i++)DrawRectangle(149+i*21,685,15,13,i<g.dash?cyan:line);
    tag("RMB  WELL",253,682,18,muted);
    if(g.charging)tag(TextFormat("%.1f J",stored()),365,682,18,violet);
    else tag(g.cool>0?TextFormat("%.1f s",g.cool):"READY",365,682,18,g.cool>0?muted:cyan);
    tag(TextFormat("%s   /   %s",cfg.rk4||B(PRECISION)?"RK4":"EULER",cfg.simpson||B(INTEGRAL)?"SIMPSON":"TRAPEZOID"),485,682,18,violet);
    tag(g.autoFire?"F  AUTO ON":"F  AUTO OFF",739,682,18,g.autoFire?cyan:muted);
    tag("C  CODEX     N  LAB    ESC  PAUSE",902,682,18,muted);
    if(g.combo>=3)tag(TextFormat("x%d COMBO",g.combo),1100,100,23,gold);
    if(g.toastTime>0)middle(bold,g.toast,640,106,29,cyan);
    if(g.elapsed<8)middle(mono,"WASD to move    /    Left click to fire    /    Hold right click to charge. Release to detonate.",640,605,18,pale);
    ring(mouse,12,1.6f,pale);
    for(int i=0;i<4;i++)stroke(add(mouse,polar(i*PI/2,9)),add(mouse,polar(i*PI/2,17)),2,cyan);
}
static void background(void){
    DrawTexture(sky,0,0,WHITE);
    for(int i=0;i<80;i++){
        float x=fmodf(hash(i+11)*1280+now*(8+i%5),1280);
        Vec p=vec(x,hash(i+63)*770-.2f*(x-700));
        DrawCircleV(p,1+hash(i)*1.1f,Fade(pale,.45f+.42f*sinf(i+now*2)));
    }
}
static void heading(const char *kicker,const char *name){
    background();DrawRectangle(0,0,1280,720,Fade(ink,.91f));
    tag(kicker,65,37,18,cyan);title(name,62,58,50,pale);
    DrawLine(65,128,1215,128,line);
}
static void home(void){
    background();
    for(int i=0;i<3;i++)DrawRectanglePro((Rectangle){87+i*12,78,7,22},vec(0,0),19,i==0?orange:cyan);
    tag("ARUNA    /    ORBITAL DEFENSE",132,78,19,cyan);
    txt(display,"GRAVITY",68,126,119,pale);
    txt(display,"BREAKER",68,223,119,orange);
    title("Bend gravity. Defeat all six bosses.",81,373,26,pale);
    tag("ARENA ROGUELIKE    /    1 PLAYER",83,416,18,muted);
    ship(vec(765,508+7*sinf(now)),unit(vec(.86f,-.5f)),2.45f,0);
    ship(vec(656,509+7*sinf(now+.85f)),unit(vec(.86f,-.5f)),.94f,1);
    ship(vec(735,595+7*sinf(now+.26f)),unit(vec(.86f,-.5f)),1.13f,2);
    if(button(81,486,310,64,"START RUN     [ENTER]",cyan,true)||key(KEY_ENTER))g.mode=LOADOUT;
    if(button(81,565,148,47,"Codex  [C]",muted,false)||key(KEY_C)){g.back=HOME;g.mode=CODEX;page=0;}
    if(button(243,565,148,47,"Lab  [N]",muted,false)||key(KEY_N)){g.back=HOME;g.mode=LAB;}
    tag(TextFormat("BEST   %d/3 SECTORS     KILLS %d",profile.best,profile.kills),81,661,18,muted);
    tag("M  AUDIO     F11  FULLSCREEN     ESC  EXIT",744,661,18,pale);
    if(key(KEY_ESCAPE))quit=true;
}
static void loadout(void){
    heading("01    /    LOADOUT","Choose your pilot and weapon");
    for(int i=0;i<3;i++){
        int x=65+i*388;
        bool ok=profile.best>=locks[i],over=hover(x,155,370,180);
        Color c=ok?(i==0?cyan:i==1?gold:violet):muted;
        if(ok&&((over&&clicked)||key(KEY_ONE+i)))hero=i;
        box(x,155,370,180,hero==i?Fade(c,.1f):panel,hero==i?c:over?pale:line);
        tag(TextFormat("0%d",i+1),x+18,170,18,c);
        ship(vec(x+184,214),unit(vec(1,-.23f)),1.74f,i);
        middle(bold,pilots[i],x+185,252,32,c);
        middle(mono,ok?traits[i]:TextFormat("Clear sector %d",locks[i]),x+185,297,17,pale);
    }
    tag("WEAPON    /    LEFT AND RIGHT ARROWS",65,361,18,muted);
    int unlocked=2+profile.best;
    if(key(KEY_RIGHT))gun=(gun+1)%unlocked;
    if(key(KEY_LEFT))gun=(gun+unlocked-1)%unlocked;
    for(int i=0;i<5;i++){
        int x=65+i*232;
        bool ok=profile.best>=locks[i+3],over=hover(x,396,218,90);
        if(ok&&over&&clicked)gun=i;
        box(x,396,218,90,gun==i?Fade(cyan,.13f):panel,gun==i?cyan:over?pale:line);
        middle(bold,guns[i],x+109,407,26,ok?pale:muted);
        middle(mono,ok?gunInfo[i]:TextFormat("Clear sector %d",locks[i+3]),x+109,447,17,ok?cyan:muted);
    }
    tag("WASD   Move       LEFT CLICK   Fire       SPACE   Dash       F   Auto-fire",65,518,18,pale);
    tag("Hold the right mouse button to pull enemies in. Release to detonate or wait 2 seconds.",65,550,18,violet);
    if(button(65,610,212,56,"Back  [Esc]",muted,false)||key(KEY_ESCAPE))g.mode=HOME;
    if(button(883,610,332,56,"Launch   [Enter]",cyan,true)||key(KEY_ENTER))
        start(hero,gun,(unsigned)GetRandomValue(1,2000000000));
}
static void choices(void){
    bool shop=g.mode==SHOP,event=g.mode==EVENT;
    heading(TextFormat("SECTOR 0%d     /     LV %02d     /     %d CR     /     %d HP",g.sector+1,g.level,g.coins,(int)ceilf(g.hp)),
            shop?"Orbital shop":event?"Emergency pod":"Choose one buff");
    const char *names[]={"Repair","Transfusion","Salvage"};
    const char *desc[]={"Restore 45 HP","Trade 20 HP for a buff choice","Take 50 credits"};
    for(int i=0;i<3;i++){
        int id=event?(int[]){REPAIR,PACT,COIN}[i]:g.offer[i],x=65+i*388;
        Buff b=buffs[id];Color c=rarity[b.tier];
        bool over=hover(x,174,370,365);
        bool enabled=shop?g.coins>=price(id):!event||i!=1||g.hp>20;
        box(x,174,370,365,over?ColorBrightness(panel,.1f):panel,over?c:line);
        DrawRectangle(x,174,370,4,c);
        tag(event?"EVENT":tiers[b.tier],x+22,198,18,c);
        tag(TextFormat("[ %d ]",i+1),x+293,198,17,pale);
        badge(vec(x+185,290),id,50,c);
        middle(bold,event?names[i]:b.name,x+185,359,30,pale);
        middle(bold,event?desc[i]:b.desc,x+185,403,19,muted);
        if(!event)middle(mono,TextFormat("%s   /   Lv %d",categories[b.cat],B(id)+1),x+185,446,17,c);
        const char *label=shop?TextFormat("%d CR",price(id)):enabled?"SELECT":"LOW HP";
        if(!shop&&!event)for(int j=0;j<8;j++){
            Evo e=evos[j];
            if(!B(id)&&(id==e.a||id==e.b||id==e.c)&&synergy(j)>0)
                label=TextFormat("%s  %d/3",e.name,synergy(j)+1);
        }
        middle(mono,label,x+185,493,18,enabled?c:red);
        if(inputDelay<=0&&enabled&&((clicked&&over)||key(KEY_ONE+i))){choose(i);return;}
    }
    tag(shop?"Buy one buff or skip the shop.":"Click a card or press 1, 2 or 3.",65,591,20,muted);
    if(g.mode==CHOICE){
        bool affordable=g.coins>=rerollCost();
        if(button(890,585,320,53,TextFormat("Reroll   %d CR   [R]",rerollCost()),affordable?gold:muted,false)||key(KEY_R)){
            if(inputDelay<=0&&affordable){reroll();inputDelay=.2f;}
        }
    }
    if(shop&&(button(970,585,240,53,"Skip   [Esc]",muted,false)||key(KEY_ESCAPE)))choose(-1);
    if(!event)tag("C   View evolution recipes in the Codex",65,635,17,cyan);
}
static void codex(void){
    const int recipes=(COUNT+9)/10;
    heading("ARCHIVE    /    A & D TO TURN PAGES",page==recipes?"Secret evolutions":"Buff Codex");
    for(int i=0;i<=recipes;i++){
        if(button(574+i*107,65,97,39,i==recipes?"Recipes":TextFormat("%d-%d",10*i+1,10*i+10),i==page?cyan:muted,i==page))page=i;
    }
    if(key(KEY_D)||key(KEY_RIGHT)||GetMouseWheelMove()<0)page=(page+1)%(recipes+1);
    else if(key(KEY_A)||key(KEY_LEFT)||GetMouseWheelMove()>0)page=(page+recipes)%(recipes+1);
    if(page<recipes)for(int i=0;i<10&&page*10+i<COUNT;i++){
        int x=65+580*(i/5),y=148+90*(i%5),id=page*10+i;
        Buff b=buffs[id];
        Color c=rarity[b.tier];
        box(x,y,567,82,panel,line);badge(vec(x+44,y+41),id,25,c);
        title(b.name,x+87,y+6,23,c);
        tag(id>=LEAD?TextFormat("%s  /  %s  /  %s",tiers[b.tier],categories[b.cat],methods[id-LEAD]):
            TextFormat("%s  /  %s",tiers[b.tier],categories[b.cat]),x+87,y+35,14,muted);
        title(b.desc,x+87,y+50,19,pale);
        bool locked=((id==VOID||id==SHOCK)&&profile.best<1)||((id==FURY||id==SEEK)&&profile.best<2);
        tag(locked?"LOCKED":g.back!=HOME&&B(id)?TextFormat("LV %d",B(id)):(profile.seen>>id)&1?"FOUND":"--",x+460,y+11,16,locked?red:cyan);
    }else for(int i=0;i<8;i++){
        int x=65+580*(i/4),y=148+113*(i%4);
        Evo e=evos[i];
        box(x,y,567,104,panel,line);
        title(e.name,x+17,y+8,24,profile.evolutions&(1u<<i)?gold:pale);
        title(e.desc,x+17,y+37,19,muted);
        int ids[]={e.a,e.b,e.c},xx=x+17;
        for(int j=0;j<3;j++){
            const char *s=buffs[ids[j]].name;
            tag(s,xx,y+71,15,g.back!=HOME&&B(ids[j])?cyan:violet);
            xx+=MeasureTextEx(mono,s,15,0).x+21;
        }
    }
    if(button(65,623,210,51,"Back  [Esc]",muted,false)||key(KEY_ESCAPE)||key(KEY_C))g.mode=g.back;
    tag("Cyan = equipped this run    /    Gold = evolution discovered",392,640,17,muted);
}
static void lab(void){
    static double cost[4],last=-1;
    if(now-last>=1){
        for(int i=0;i<4;i++){
            // Keep all 256 identical reference runs in optimized builds.
            volatile int steps=i%2?120:60;
            volatile float result;
            double begin=GetTime();
            for(int j=0;j<256;j++)result=trial(steps,i>=2).p.x;
            cost[i]=isfinite(result)?(GetTime()-begin)*1e6/256:0;
        }
        last=now;
    }
    heading("NUMERICAL METHODS    /    REFERENCE TESTS WITHOUT BUFFS","Laboratory");
    for(int j=0;j<2;j++){
        int x=65+j*585;
        Color c=j?cyan:violet;
        box(x,155,565,380,panel,line);
        title(j?"07   Bullet trajectory":"05   Gravity well energy",x+22,174,30,c);
        tag(j?"x'' = -16x    x(0) = 50 px    v(0) = 0":"P(t) = 8 + 6t^2 W     D = 3E",x+22,218,18,pale);
        tag(j?"At 1 s    50 cos(4) = -32.6822 px":"At 2 s    E = 8T + 2T^3 = 32 J",x+22,248,17,muted);
        tag(j?"Method    h (s)    x (px)     Error     us/run":"Method     n       E (J)      Damage",x+22,293,18,c);
        for(int i=0;i<4;i++){
            bool high=i>=2;int n=2*(1+i%2);
            double value=j?trial(30*n,high).p.x:energy(2,n,high);
            tag(j?TextFormat("%-8s  1/%-5d  %9.5f   %.6f  %5.2f",high?"RK4":"Euler",30*n,value,fabs(value-50*cos(4)),cost[i]):
                  TextFormat("%-10s %d       %5.2f      %5.2f",high?"Simpson":"Trapezoid",n,value,value*3),x+22,327+31*i,18,pale);
        }
        bool over=g.back!=HOME&&(j?B(PRECISION):B(INTEGRAL));
        if(button(x+22,465,257,46,j?(cfg.rk4?"RK4   [R]":"Euler   [R]"):(cfg.simpson?"Simpson   [T]":"Trapezoid   [T]"),c,false)||key(j?KEY_R:KEY_T)){
            if(j)cfg.rk4=!cfg.rk4;else cfg.simpson=!cfg.simpson;
        }
        if(button(x+299,465,244,46,j?TextFormat("1/%d s   [H]",cfg.fine?120:60):TextFormat("n = %d   [I]",cfg.n),c,false)||key(j?KEY_H:KEY_I)){
            if(j)cfg.fine=!cfg.fine;else cfg.n=cfg.n==2?4:2;
        }
        if(over)tag(j?"Precision Core locks RK4":"Integral Reactor locks Simpson",x+23,514,15,gold);
    }
    tag("These settings affect combat. Fine Mesh doubles n. Adaptive Clock halves h inside wells.",65,554,18,muted);
    if(g.back!=HOME)tag(TextFormat("Last blast   %.2f J   /   %.2f damage per core    /    Kills %d",g.lastEnergy,g.lastDamage,g.kills),65,586,18,cyan);
    if(button(65,630,211,48,"Back  [Esc]",muted,false)||key(KEY_ESCAPE)||key(KEY_N))g.mode=g.back;
}
static void summary(void){
    bool pause=g.mode==PAUSE,report=g.mode==REPORT;
    heading(pause?"PAUSED":report?"SECTOR REPORT":"RUN SUMMARY",
            pause?zones[g.sector]:report?"Guardian defeated":g.mode==WON?"Station saved":"Signal lost");
    int t=(int)g.elapsed;
    tag(TextFormat("%s  /  %s    %02d:%02d    KILLS %d   LV %d    COMBO x%d    %d CR",pilots[g.hero],guns[g.gun],t/60,t%60,g.kills,g.level,g.peak,g.coins),65,162,22,pale);
    tag("ACTIVE BUFFS",65,219,19,cyan);
    int n=0;
    for(int i=0;i<COUNT;i++)if(B(i)){
        tag(TextFormat("%s x%d",buffs[i].name,B(i)),65+(n/10)*230,251+(n%10)*23,16,rarity[buffs[i].tier]);n++;
    }
    if(!n)title("Defeat enemies to earn EXP.",65,250,22,muted);
    if(pause){
        tag("WASD move    Space dash    F auto-fire    M sound    F11 fullscreen",65,490,18,pale);
        tag("Left-click to fire. Hold the right mouse button to pull enemies in. Release to detonate.",65,521,18,muted);
    }else{
        tag(TextFormat("Best  %d/3 sectors   /   %d total kills   /   Unlocks carry over between runs",profile.best,profile.kills),65,490,18,pale);
        tag(g.mode==LOST?"Buffs reset at the start of each run.":g.sector==0?"Unlocked    Atlas, Lance, Chain Arc, Void Crown":g.sector==1?"Unlocked    Vortex, Redline, Seeker":"Unlocked    Nyx, Nova",65,525,18,gold);
    }
    if(button(65,600,312,59,pause?"Resume  [Enter]":report?"Next sector  [Enter]":"Play again  [Enter]",cyan,true)||key(KEY_ENTER)){
        if(report)nextSector();else g.mode=pause?PLAY:LOADOUT;
        return;
    }
    if(button(405,600,204,59,"Codex  [C]",muted,false)){g.back=g.mode;g.mode=CODEX;page=0;}
    if(button(627,600,204,59,"Lab  [N]",muted,false)){g.back=g.mode;g.mode=LAB;}
    if(button(963,600,250,59,pause?"End run":"Main menu",muted,false))g.mode=pause?LOST:HOME;
    if(key(KEY_ESCAPE))g.mode=pause?PLAY:report?REPORT:HOME;
}
static void render(void){
    switch(g.mode){
        case HOME:home();break;
        case LOADOUT:loadout();break;
        case PLAY:{
            float a=now*150;
            BeginMode2D((Camera2D){.offset=polar(a,g.shake),.zoom=1});
            world();EndMode2D();hud();break;
        }
        case CHOICE:case EVENT:case SHOP:choices();break;
        case CODEX:codex();break;
        case LAB:lab();break;
        default:summary();break;
    }
    if(saveError)middle(mono,"Could not save progress",640,64,16,red);
    else if(mutedSound&&g.mode!=PLAY)tag("M  /  AUDIO OFF",1072,12,15,muted);
}
