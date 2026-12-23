#include <stdlib.h>
#include "ui.h"
#ifdef PLATFORM_WEB
#include <emscripten/emscripten.h>
#endif

static Sound sfx[7];
static bool audioReady;
static RenderTexture2D canvas;
static float accumulator;
static bool dashPending;
static void initAudio(void){
    InitAudioDevice();audioReady=IsAudioDeviceReady();
    if(!audioReady)return;
    const float pitch[]={800,150,200,510,270,400,220};
    const float duration[]={.09f,.48f,.23f,.21f,.58f,.14f,.115f};
    short samples[32000];
    for(int i=0;i<7;i++){
        unsigned n=(unsigned)(duration[i]*44100);
        for(unsigned j=0;j<n;j++){
            float t=j/44100.f,u=j/(float)n,f=pitch[i];
            float phase=f*t*(1+(i==3||i==4?.5f:-.46f)*u);
            float s=sinf(TAU*phase)+.4f*sinf(TAU*phase*1.5f);
            if(i==1||i==2||i==6)s+=hash(j)*1.6f-.8f;
            samples[j]=(short)(s*(1-u)*(1-u)*(i==0?1800:4100));
        }
        sfx[i]=LoadSoundFromWave((Wave){n,44100,16,1,samples});
    }
}
static void audio(void){
    if(!mutedSound&&audioReady)for(int i=0;i<7;i++)if(g.sounds&(1<<i))PlaySound(sfx[i]);
    g.sounds=0;
}
static void loadProfile(void){
#ifdef PLATFORM_WEB
    const char *data=emscripten_run_script_string("window.readProfile()");
#else
    FILE *f=fopen("gravity.sav","r");
    if(!f)return;
    char data[128]={0};
    if(!fgets(data,sizeof data,f))data[0]=0;
    fclose(f);
#endif
    Profile p={0};unsigned long long seen=0;
    if(sscanf(data,"GB1 %d %d %llu %u",&p.best,&p.kills,&seen,&p.evolutions)==4&&p.best>=0&&p.best<=3&&p.kills>=0){
        p.seen=seen;profile=p;
    }
}
static void saveProfile(void){
    char data[128];
    snprintf(data,sizeof data,"GB1 %d %d %llu %u\n",profile.best,profile.kills,(unsigned long long)profile.seen,profile.evolutions);
#ifdef PLATFORM_WEB
    saveError=!EM_ASM_INT({return window.writeProfile(UTF8ToString($0));},data);
#else
    FILE *f=fopen("gravity.sav","w");
    if(!f){saveError=true;return;}
    int result=fputs(data,f);
    saveError=fclose(f)!=0||result<0;
#endif
}
static Font font(const char *name,int size){
#ifdef PLATFORM_WEB
    (void)name;
    const char *path="mono.ttf";
#else
    const char *path=TextFormat("C:/Windows/Fonts/%s.ttf",name);
#endif
    if(!FileExists(path))return GetFontDefault();
    Font f=LoadFontEx(path,size,NULL,91);
    SetTextureFilter(f.texture,TEXTURE_FILTER_BILINEAR);
    return f;
}
static void setup(void){
    SetExitKey(KEY_NULL);
    SetWindowMinSize(800,450);
    canvas=LoadRenderTexture(1280,720);
    SetTextureFilter(canvas.texture,TEXTURE_FILTER_BILINEAR);
    bold=font("segoeuib",44);mono=font("consolab",30);display=font("seguibli",145);
    sky=backdrop();
}
#ifndef PLATFORM_WEB
static void teardown(void){
    if(audioReady){
        for(int i=0;i<7;i++)UnloadSound(sfx[i]);
        CloseAudioDevice();
    }
    UnloadTexture(sky);UnloadFont(bold);UnloadFont(mono);UnloadFont(display);
    UnloadRenderTexture(canvas);CloseWindow();
}
#endif
static void update(float dt){
#ifndef PLATFORM_WEB
    if(key(KEY_F11))ToggleBorderlessWindowed();
#endif
    if(key(KEY_M))mutedSound=!mutedSound;
    if(g.mode==PLAY&&(key(KEY_ESCAPE)||key(KEY_P)||!IsWindowFocused())){g.mode=PAUSE;return;}
    if(g.mode!=LAB&&g.mode!=CODEX&&g.mode!=HOME&&g.mode!=LOADOUT){
        if(key(KEY_N)||key(KEY_C)){g.back=g.mode;g.mode=key(KEY_N)?LAB:CODEX;page=0;return;}
    }
    if(g.mode!=PLAY)return;
    if(key(KEY_F))g.autoFire=!g.autoFire;
    dashPending|=key(KEY_SPACE);
    Vec dir=vec(IsKeyDown(KEY_D)-IsKeyDown(KEY_A),IsKeyDown(KEY_S)-IsKeyDown(KEY_W));
    accumulator+=dt;
    while(accumulator>=DT&&g.mode==PLAY){
        tick((Input){dir,mouse,IsMouseButtonDown(MOUSE_BUTTON_LEFT),IsMouseButtonDown(MOUSE_BUTTON_RIGHT),dashPending});
        dashPending=false;accumulator-=DT;
    }
}
static void frame(void){
    float dt=fminf(.1f,GetFrameTime());
    now+=dt;inputDelay-=dt;
    float scale=fminf(GetScreenWidth()/1280.f,GetScreenHeight()/720.f);
    Vec offset=vec((GetScreenWidth()-1280*scale)/2,(GetScreenHeight()-720*scale)/2);
    mouse=mul(sub(GetMousePosition(),offset),1/scale);
    clicked=IsMouseButtonPressed(MOUSE_BUTTON_LEFT);
    int before=g.mode;
    update(dt);
    BeginTextureMode(canvas);
    ClearBackground(ink);
    if(before!=g.mode&&g.mode==PAUSE){world();hud();}
    else if(before!=g.mode&&(g.mode==CODEX||g.mode==LAB))heading("ARSIP",g.mode==LAB?"Laboratorium":"Buff Codex");
    else render();
    EndTextureMode();
    if(before!=g.mode){
        accumulator=0;dashPending=false;
#ifdef PLATFORM_WEB
        // Raylib's web backend ignores absolute mouse moves while cursorHidden is set.
        EM_ASM({Module.canvas.style.cursor = $0 ? 'none' : 'default';},g.mode==PLAY);
#else
        if(g.mode==PLAY)HideCursor();else ShowCursor();
#endif
        if(g.mode==CHOICE||g.mode==SHOP||g.mode==EVENT)inputDelay=.22f;
        if(before==PLAY||before==CHOICE||before==SHOP)saveProfile();
    }
    audio();
    BeginDrawing();
    ClearBackground(BLACK);
    DrawTexturePro(canvas.texture,(Rectangle){0,0,1280,-720},(Rectangle){offset.x,offset.y,1280*scale,720*scale},vec(0,0),0,WHITE);
    EndDrawing();
#ifdef PLATFORM_WEB
    if(quit){saveProfile();emscripten_cancel_main_loop();EM_ASM({window.exitGame();});}
#endif
}
#ifndef SCREEN_TEST
int main(void){
#ifdef PLATFORM_WEB
    InitWindow(1280,720,"Gravity Breaker");
    setup();loadProfile();initAudio();
    emscripten_set_main_loop(frame,0,true);
#else
    SetConfigFlags(FLAG_WINDOW_RESIZABLE|FLAG_MSAA_4X_HINT);
    InitWindow(1280,720,"Gravity Breaker");
    if(GetMonitorWidth(0)<1340||GetMonitorHeight(0)<810){
        SetWindowSize(1024,576);SetWindowPosition((GetMonitorWidth(0)-1024)/2,(GetMonitorHeight(0)-576)/2);
    }
    ChangeDirectory(GetApplicationDirectory());
    setup();loadProfile();initAudio();SetTargetFPS(60);
    while(!WindowShouldClose()&&!quit)frame();
    saveProfile();teardown();
#endif
    return 0;
}
#endif
