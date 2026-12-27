#pragma once
enum {FORCE,CLOCK,TWIN,HORIZON,NOVA,CORE,EXTRA,TRAIL,ORBIT,MULTI,PRECISION,CRIT,PACT,
      PIERCE,RAPID,SEEK,FRAG,EXECUTE,ARMOR,HEAL,SHIELD,LEECH,REPAIR,SPEED,BLINK,PHASE,
      MASS,RANGE,REVERSE,CAPACITOR,ADAPT,INTEGRAL,FOCUS,QUICK,COIN,XP,FROST,SHOCK,FURY,VOID,
      LEAD,LONGSHOT,BANK,SPLINE,RECOVERY,GUARD,SHARDS,PRESSURE,DRAG,RICHARDSON,COUNT};
enum {OFF,DEF,MOB,GRAV,NUM,CURSE};
enum {WHITE_TIER,GREEN_TIER,BLUE_TIER,PURPLE_TIER,GOLD_TIER,RED_TIER};
typedef struct {const char *name,*desc; int cat,tier,max;} Buff;
static const char *categories[]={"Offense","Defense","Mobility","Gravity","Numerics","Curse"};
static const char *tiers[]={"COMMON","UNCOMMON","RARE","EPIC","LEGENDARY","CURSED"};
static const Buff buffs[COUNT]={
    {"Kinetic Force","+15% bullet damage",OFF,0,6},
    {"Temporal Boost","-15% well and dash cooldowns",MOB,1,4},
    {"Binary Star","Create two gravity wells",GRAV,2,1},
    {"Event Horizon","Turn enemy bullets into ammo",GRAV,3,1},
    {"Supernova","Add a second blast to each well",GRAV,4,1},
    {"Unstable Core","Double damage, -40% max HP",CURSE,5,1},
    {"Extra Dash","+1 dash charge",MOB,1,2},
    {"Electrical Trail","Shock enemies along your dash",MOB,2,3},
    {"Orbital Bullets","+3 orbiting bullets",GRAV,2,3},
    {"Multishot","+1 bullet per shot",OFF,2,3},
    {"Precision Core","Enable RK4 and pierce 1 more target",NUM,1,1},
    {"Critical Overload","+15% critical hit chance",OFF,1,5},
    {"Blood Pact","+60% damage, lose 0.5 HP per kill",CURSE,5,1},
    {"Piercing Rounds","Pierce 1 more target",OFF,0,4},
    {"Rapid Cycle","+18% fire rate",OFF,0,5},
    {"Seeker","Bullets home in on enemies",OFF,3,1},
    {"Shrapnel","Enemies fire 4 shards on death",OFF,3,1},
    {"Execution","Double damage below 30% enemy HP",OFF,2,1},
    {"Titan Plating","+25 current and max HP",DEF,0,6},
    {"Repair Drone","Restore 0.6 HP per second",DEF,1,4},
    {"Aegis","+20 regenerating shield points",DEF,2,4},
    {"Vampire","Restore 0.8 HP per kill",DEF,3,2},
    {"Med Kit","Restore 45 HP now",DEF,0,99},
    {"Ion Engine","+12% movement speed",MOB,0,5},
    {"Blink Drive","+25% dash distance",MOB,1,3},
    {"Phase Shift","+0.35 s of immunity after dashing",MOB,2,3},
    {"Dense Matter","+30% pull strength",GRAV,0,4},
    {"Wide Lens","+25 px well radius",GRAV,1,4},
    {"Polarity","Reflect bullets when wells burst",GRAV,2,1},
    {"Flux Cell","+40% blast damage",GRAV,0,5},
    {"Adaptive Clock","Halve the time step inside wells",NUM,2,1},
    {"Integral Reactor","Enable Simpson, +2 damage per J",NUM,2,1},
    {"Fine Mesh","Double intervals, +15 px radius",NUM,1,3},
    {"Fast Charge","+25% well charge speed",GRAV,1,3},
    {"Salvager","Double credits per kill",OFF,1,1},
    {"Scholar","+25% EXP",NUM,1,3},
    {"Cryo Shot","Shots slow enemies",OFF,2,1},
    {"Chain Arc","Critical hits strike another enemy",OFF,3,1},
    {"Redline","Double fire rate, -25% speed",CURSE,5,1},
    {"Void Crown","+90 px radius, take double damage",CURSE,5,1},
    {"Lead Computer","Auto-fire leads moving targets",NUM,2,1},
    {"Longshot","Up to +50% damage at 500 px",OFF,1,1},
    {"Bank Shot","Your shots bounce off walls once",OFF,3,1},
    {"Spline Armor","Up to 35% less damage at low HP",DEF,2,1},
    {"Recovery Loop","Regrow 2% of missing HP per sec",DEF,1,2},
    {"Integral Guard","+16 shield cap, refill 1 per 2 J",DEF,2,1},
    {"Flux Shards","Wells fire one shard per 2 J",GRAV,3,1},
    {"Core Pressure","Up to +60% damage at blast center",GRAV,1,1},
    {"Drag Field","Wells slow enemy bullets",GRAV,2,1},
    {"Richardson Coil","Up to 35% shorter well cooldown",NUM,2,1}
};
static const char *methods[]={
    "Fixed-point iteration","Linear interpolation","Boundary reflection","Cubic interpolation","Implicit Euler",
    "Energy integral","Energy integral","Quadratic falloff","Implicit Euler","Richardson extrapolation"
};
enum {COLLAPSE,PHANTOM,SYSTEM,DEATHSTAR,STORM,FORTRESS,TIMELOCK,INFERNO};
typedef struct {const char *name,*desc;int a,b,c;} Evo;
static const Evo evos[]={
    {"Singularity Collapse","Two cores merge for a triple-damage blast",TWIN,HORIZON,NOVA},
    {"Lightning Phantom","Dash to explode. Kills refill all dashes.",EXTRA,CLOCK,TRAIL},
    {"Planetary System","24 satellites fire together",ORBIT,MULTI,PRECISION},
    {"Death Star","Low HP boosts damage and makes shots explode",CORE,CRIT,PACT},
    {"Ion Storm","Every shot chains lightning to another target",CRIT,SHOCK,RAPID},
    {"Iron Citadel","Regenerate 12 shield points per second",ARMOR,SHIELD,HEAL},
    {"Time Lock","Gravity wells freeze enemies in place",MASS,FROST,ADAPT},
    {"Solar Flare","Each blast fires 32 bullets",INTEGRAL,CAPACITOR,QUICK}
};
static const char *pilots[]={"Vega","Atlas","Nyx"};
static const char *traits[]={"110 HP   /   Double dash","160 HP   /   30 shield","90 HP   /   +35% fire rate"};
static const char *guns[]={"Pulse","Scatter","Lance","Vortex","Nova"};
static const char *gunInfo[]={"Automatic","5-shot spread","Piercing","Homing","Explosive"};
static const char *zones[]={"Aruna Orbit","Nadir Belt","Umbra Core"};
enum {FLANKER=8,SALVO,SPLITTER,MEDIC,ARGUS,HELIX,ECLIPSE,KEPLER,VESPER,PULSAR,FOE_COUNT};
static const char *foes[]={"Drone","Gunner","Ram","Bastion","Weaver","Mine","Sniper","Wisp",
                           "Flanker","Salvo","Splitter","Medic","Argus","Helix","Eclipse","Kepler","Vesper","Pulsar"};
static const char *bossHints[]={"Kepler  /  Dodge the returning rings","Vesper  /  Turn after target lock","Pulsar  /  Fly through the marked gap"};
static const int locks[]={0,1,3,0,0,1,2,3};
