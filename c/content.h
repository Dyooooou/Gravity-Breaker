#pragma once
enum {FORCE,CLOCK,TWIN,HORIZON,NOVA,CORE,EXTRA,TRAIL,ORBIT,MULTI,PRECISION,CRIT,PACT,
      PIERCE,RAPID,SEEK,FRAG,EXECUTE,ARMOR,HEAL,SHIELD,LEECH,REPAIR,SPEED,BLINK,PHASE,
      MASS,RANGE,REVERSE,CAPACITOR,ADAPT,INTEGRAL,FOCUS,QUICK,COIN,XP,FROST,SHOCK,FURY,VOID,COUNT};
enum {OFF,DEF,MOB,GRAV,NUM,CURSE};
enum {WHITE_TIER,GREEN_TIER,BLUE_TIER,PURPLE_TIER,GOLD_TIER,RED_TIER};
typedef struct {const char *name,*desc; int cat,tier,max;} Buff;
static const char *categories[]={"Serangan","Pertahanan","Mobilitas","Gravitasi","Numerik","Kutukan"};
static const char *tiers[]={"COMMON","UNCOMMON","RARE","EPIC","LEGENDARY","CURSED"};
static const Buff buffs[COUNT]={
    {"Kinetic Force","+15% damage peluru",OFF,0,6},
    {"Temporal Boost","Jeda medan dan dash -15%",MOB,1,4},
    {"Binary Star","Buat dua pusat gravitasi",GRAV,2,1},
    {"Event Horizon","Serap peluru lawan jadi amunisi",GRAV,3,1},
    {"Supernova","Ledakan kedua saat medan pecah",GRAV,4,1},
    {"Unstable Core","Damage x2, HP maks -40%",CURSE,5,1},
    {"Extra Dash","+1 cadangan dash",MOB,1,2},
    {"Electrical Trail","Dash menyetrum jalur yang dilewati",MOB,2,3},
    {"Orbital Bullets","+3 peluru yang mengorbit",GRAV,2,3},
    {"Multishot","+1 peluru per tembakan",OFF,2,3},
    {"Precision Core","Aktifkan RK4 dan +1 tembus",NUM,1,1},
    {"Critical Overload","+15% peluang kritis",OFF,1,5},
    {"Blood Pact","+60% damage, tiap kill -0.5 HP",CURSE,5,1},
    {"Piercing Rounds","Peluru menembus +1 target",OFF,0,4},
    {"Rapid Cycle","Laju tembak +18%",OFF,0,5},
    {"Seeker","Peluru membelok ke target",OFF,3,1},
    {"Shrapnel","Musuh mati melepas 4 serpihan",OFF,3,1},
    {"Execution","Damage x2 saat HP lawan <30%",OFF,2,1},
    {"Titan Plating","HP maks dan HP saat ini +25",DEF,0,6},
    {"Repair Drone","Pulihkan 0.6 HP per detik",DEF,1,4},
    {"Aegis","Perisai regeneratif +20",DEF,2,4},
    {"Vampire","Pulihkan 0.8 HP per kill",DEF,3,2},
    {"Med Kit","Pulihkan 45 HP sekarang",DEF,0,99},
    {"Ion Engine","Kecepatan gerak +12%",MOB,0,5},
    {"Blink Drive","Jarak dash +25%",MOB,1,3},
    {"Phase Shift","Kebal +0.35 s setelah dash",MOB,2,3},
    {"Dense Matter","Kekuatan tarikan +30%",GRAV,0,4},
    {"Wide Lens","Radius medan +25 px",GRAV,1,4},
    {"Polarity","Pantulkan peluru saat meledak",GRAV,2,1},
    {"Flux Cell","Damage ledakan +40%",GRAV,0,5},
    {"Adaptive Clock","Setengah langkah di dalam medan",NUM,2,1},
    {"Integral Reactor","Simpson aktif, +2 damage per J",NUM,2,1},
    {"Fine Mesh","Interval energi x2, radius +15 px",NUM,1,3},
    {"Fast Charge","Pengisian medan +25%",GRAV,1,3},
    {"Salvager","Kredit dari kill x2",OFF,1,1},
    {"Scholar","EXP +25%",NUM,1,3},
    {"Cryo Shot","Tembakan memperlambat lawan",OFF,2,1},
    {"Chain Arc","Kritis menyambar target lain",OFF,3,1},
    {"Redline","Laju tembak x2, gerak -25%",CURSE,5,1},
    {"Void Crown","Radius +90 px, damage diterima x2",CURSE,5,1}
};
enum {COLLAPSE,PHANTOM,SYSTEM,DEATHSTAR,STORM,FORTRESS,TIMELOCK,INFERNO};
typedef struct {const char *name,*desc;int a,b,c;} Evo;
static const Evo evos[]={
    {"Singularity Collapse","Dua inti menyatu dan meledak x3",TWIN,HORIZON,NOVA},
    {"Lightning Phantom","Dash meledak, kill mengisi dash",EXTRA,CLOCK,TRAIL},
    {"Planetary System","24 satelit menembak serentak",ORBIT,MULTI,PRECISION},
    {"Death Star","HP rendah memperkuat ledakan peluru",CORE,CRIT,PACT},
    {"Ion Storm","Semua tembakan memicu petir",CRIT,SHOCK,RAPID},
    {"Iron Citadel","Perisai pulih 12 poin per detik",ARMOR,SHIELD,HEAL},
    {"Time Lock","Medan membekukan gerak musuh",MASS,FROST,ADAPT},
    {"Solar Flare","Ledakan memuntahkan 32 peluru",INTEGRAL,CAPACITOR,QUICK}
};
static const char *pilots[]={"Vega","Atlas","Nyx"};
static const char *traits[]={"110 HP   /   Dash ganda","160 HP   /   Perisai 30","90 HP   /   Laju tembak +35%"};
static const char *guns[]={"Pulse","Scatter","Lance","Vortex","Nova"};
static const char *gunInfo[]={"Otomatis","5 peluru","Tembus","Pencari","Eksplosif"};
static const char *zones[]={"Orbit Aruna","Sabuk Nadir","Inti Umbra"};
static const char *foes[]={"Drone","Gunner","Ram","Bastion","Weaver","Mine","Sniper","Wisp","Argus","Helix","Eclipse"};
static const int locks[]={0,1,3,0,0,1,2,3};
