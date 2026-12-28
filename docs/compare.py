"""Shared Phase 2 scenarios for native verification and the browser lab."""
from pathlib import Path
import json, math, sys, types
import game as B
import content as c

SEED = 143
DIRECTIONS = [0j,1,-1,1j,-1j]

def replace_once(source,edits):
    for old,new in edits:
        assert source.count(old)==1,old
        source=source.replace(old,new)
    return source

def normal_python():
    source=Path(B.__file__).read_text(encoding='utf-8')
    edits=[
        ('e.aim = intercept(', 'e.aim = self.p if case=="bisection" else intercept('),
        ('self.velocity = (self.p-previous)/DT','self.velocity = 0j if case=="player" else (self.p-previous)/DT'),
        ('e.velocity = (e.p-previous)/DT','e.velocity = 0j if case=="backward" else (e.p-previous)/DT'),
        ('aim = e.p\n        v =','if case=="fixed": return e.p\n        aim = e.p\n        v ='),
        ('self.last_energy = self.stored()', 'self.last_energy = 16*self.charge if case in ("trapezoid","simpson") else self.stored()'),
        ('refund = .35*richardson_energy','refund = 0 if case=="richardson" else .35*richardson_energy'),
        ('shot.p, shot.v = field.integrate(', 'shot.p, shot.v = (shot.p+shot.v*(DT/n),shot.v) if case in ("euler","rk4") else field.integrate('),
        ('shot.v *= implicit_decay(', 'shot.v *= 1 if case=="drag" else implicit_decay('),
        ('self.heal((self.maximum-self.hp)', 'self.heal(1.1*b[c.RECOVERY]*DT if case=="recovery" else (self.maximum-self.hp)'),
        ('min(1, abs(self.p-e.p)/500)', 'tier(abs(self.p-e.p)/500)'),
        ('smooth_fraction(1-self.hp/self.maximum)', 'tier(1-self.hp/self.maximum)'),
        ('.6*max(0, 1-(abs(e.p-p)/radius)**2)', '(.6 if abs(e.p-p)<radius/2 else 0)'),
        ('if shot.red or not b[c.BANK]', 'if case=="bank" or shot.red or not b[c.BANK]')]
    module=types.ModuleType('normal_game')
    sys.modules[module.__name__]=module
    module.tier=lambda t: 0 if t<.25 else .5 if t<.75 else 1
    exec(compile(replace_once(source,edits),'<analysis:normal_game>','exec'),module.__dict__)
    return module

def python_case(m,method,a,b,x,y,trace=None):
    if m is not B: m.case=method
    g=m.Game()
    g.start(0,b if method=='fixed' else 0,SEED)
    def capture(enemy=None, shots=(), **details):
        if trace is not None:
            def xy(z):
                return [round(z.real,4),round(z.imag,4)]
            trace.append(dict(p=xy(g.p),e=xy(enemy.p) if enemy else None,
                              hp=g.hp,target=enemy.hp if enemy else None,
                              shots=[xy(s.p) if s.life>0 else None for s in shots],**details))

    def impact(e):
        before=e.maximum
        after=e.hp
        g.deaths()
        return dict(damage=before-after,hp=max(0,after),kills=g.kills,hit=int(after<before))
    if method in ('bisection','player'):
        action=m.Input(direction=complex(x,y))
        e=g.spawn(c.VESPER,p=200+368j)
        e.fire=m.LOCK_TIME+m.DT/2
        g.pilot(action)
        g.move_enemies()
        result=dict(vx=g.velocity.real,vy=g.velocity.imag,aim_x=e.aim.real,aim_y=e.aim.imag,offset=abs(e.aim-g.p))
        capture(e)
        for _ in range(39):
            g.pilot(action)
            g.move_enemies()
            capture(e)
        assert len(g.shots)==7
        fan=g.shots.copy()
        for i in range(240):
            if i:g.pilot(action)
            g.bullets()
            capture(e,fan)
        return dict(**result,hp=g.hp,hit=int(g.hp<110),damage=110-g.hp)
    if method in ('fixed','backward'):
        fixed=method=='fixed'
        g.acquire(c.LEAD)
        g.auto=True
        e=g.spawn(3 if fixed else a,p=970+368j if fixed else 890+368j)
        if fixed:e.velocity=complex(0,a)
        else:g.move_enemies()
        aim=g.lead_point(e)
        g.pilot(m.Input())
        result=dict(vx=e.velocity.real,vy=e.velocity.imag,aim_x=aim.real,aim_y=aim.imag,
                    offset=abs(aim-e.p),angle=math.degrees(math.atan2(g.aim.imag,g.aim.real)))
        pulse=g.shots.copy()
        capture(e,pulse)
        for _ in range(60):
            if not g.shots or e.hp!=e.maximum:break
            if fixed:e.p=m.clamp(e.p+a*1j*m.DT,e.radius)
            else:g.move_enemies()
            g.bullets()
            capture(e,pulse)
        return dict(**result,**impact(e))
    if method in ('trapezoid','simpson','richardson'):
        g.cfg.n,g.cfg.simpson=b,method!='trapezoid'
        g.sector,g.wave,g.p=2,3,800+360j
        e=g.spawn(2,p=510+360j)
        if method=='richardson':g.acquire(c.RICHARDSON)
        else:
            g.acquire(c.GUARD)
            g.acquire(c.SHARDS)
        g.charge=a/60
        g.field=m.Field([e.p])
        capture(e,radius=g.field.radius)
        g.release()
        result=dict(energy=g.last_energy,shield=g.shield,shards=len(g.shots),cooldown=g.cool,**impact(e))
        if trace is not None:
            capture(e,shards=[[s.v.real,s.v.imag] for s in g.shots],cooldown=g.cool)
            if method=='richardson':
                # Both panels run through the full base cooldown, including the first ready tick.
                for _ in range(217):
                    g.pilot(m.Input())
                    capture(e,cooldown=max(0,g.cool))
        return result
    if method in ('linear','pressure'):
        line=method=='linear'
        g.acquire(c.LONGSHOT if line else c.PRESSURE)
        e=g.spawn(3,p=g.p+a*(500 if line else 175)/8)
        if line:
            if trace is None or a==0:
                g.shoot(e.p,0j,15,1)
                capture(e,g.shots)
                g.bullets()
                capture(e,g.shots)
            else:
                # Show the approach using the real Pulse and the same stationary target.
                g.pilot(m.Input(shoot=True,mouse=e.p))
                capture(e,g.shots)
                while g.shots:
                    g.bullets()
                    capture(e,g.shots)
                assert e.hp < e.maximum
        else:
            capture(e,radius=175)
            g.blast(g.p,175,30)
            capture(e)
        return impact(e)
    if method in ('cubic','recovery'):
        before=g.hp=110*a/8
        if method=='cubic':
            g.acquire(c.SPLINE)
            if trace is None:
                g.hurt(20)
            else:
                g.shoot(g.p+240,-300+0j,20,2,True)
                capture(shots=g.shots)
                while g.shots:
                    g.bullets()
                    capture(shots=g.shots)
                assert g.hp < before
        else:
            for _ in range(b):g.acquire(c.RECOVERY)
            capture()
            for _ in range(60):
                g.pilot(m.Input())
                capture()
        return dict(change=g.hp-before,hp=g.hp)
    if method=='bank':
        g.acquire(c.BANK)
        speed=complex(360,a)
        # Extend the replay around the exact one-frame wall test without changing its reading.
        lead=30 if trace is not None else 0
        shot=g.shoot(1258+663j-lead*speed*m.DT,speed,1,2)
        for _ in range(lead):
            capture(shots=[shot])
            g.bullets()
        assert shot.p==1258+663j
        capture(shots=[shot])
        g.bullets()
        result=dict(x=shot.p.real,y=shot.p.imag,vx=shot.v.real,vy=shot.v.imag,active=int(shot.life>0))
        capture(shots=[shot])
        for _ in range(lead):
            g.bullets()
            capture(shots=[shot])
        return result
    assert method in ('euler','rk4','drag')
    g.cfg.rk4,g.cfg.fine=method!='euler',b==120
    if method=='drag':g.acquire(c.DRAG)
    g.p=complex(x,y)
    g.field=m.Field([640+360j])
    center=g.field.centers[0]
    shot=g.shoot(690+360j,complex(a,0),10,4,True)
    def sample():
        if trace is not None:
            trace.append(dict(x=shot.p.real-center.real,vx=shot.v.real,
                              distance=abs(shot.p-g.p),hp=g.hp,
                              pilot=[g.p.real-center.real,g.p.imag-center.imag],
                              radius=g.field.radius))
    sample()
    frame=0
    for i in range(1,61):
        g.bullets()
        sample()
        if g.hp<110 and not frame:frame=i
    return dict(x=shot.p.real-640,vx=shot.v.real,hp=g.hp,hit=int(g.hp<110),frame=frame)

def scenarios():
    for method in ('bisection','player'):
        for i,d in enumerate(DIRECTIONS):yield method,i,0,d.real,d.imag
    for gun in (0,2):
        for vy in (-100,0,100):yield 'fixed',vy,gun,0,0
    for k in (0,1,4,7):yield 'backward',k,0,0,0
    for method in ('trapezoid','simpson','richardson'):
        for n in (2,4):
            for hold in (30,60,90,120):yield method,hold,n,0,0
    for method in ('linear','pressure','cubic','recovery'):
        for stacks in ((1,2) if method=='recovery' else (0,)):
            for i in range(int(method in ('cubic','recovery')),9):yield method,i,stacks,0,0
    for method in ('euler','rk4','drag'):
        for n in (60,120):
            for vx in (0,-194):yield method,vx,n,1000,370
    for vy in (0,360):yield 'bank',vy,0,0,0


# Browser adapter. The same scenarios and substitutions run in analysis/run.py.
VOLLEY = ('bisection', 'player')
LEAD = ('fixed', 'backward')
CHARGE = ('trapezoid', 'simpson', 'richardson')
MOTION = ('euler', 'rk4', 'drag')
IMPACTS = ('linear', 'pressure', 'cubic')
METRICS = {
    'bisection': ('offset', 'Lock displacement', 'px'),
    'fixed': ('angle', 'Firing angle', '°'),
    'backward': ('speed', 'Enemy speed estimate', 'px/s'),
    'player': ('speed', 'Pilot speed estimate', 'px/s'),
    'trapezoid': ('energy', 'Energy released', 'J'),
    'simpson': ('energy', 'Energy released', 'J'),
    'richardson': ('cooldown', 'Cooldown', 's'),
    'euler': ('x', 'Final position', 'px'),
    'rk4': ('x', 'Final position', 'px'),
    'drag': ('vx', 'Final velocity', 'px/s'),
    'linear': ('damage', 'Hit damage', 'HP'),
    'pressure': ('damage', 'Blast damage', 'HP'),
    'cubic': ('hp', 'Remaining health', 'HP'),
    'recovery': ('change', 'Health restored', 'HP'),
    'bank': ('vx', 'Horizontal velocity', 'px/s')
}

def label(method,a,b,x,y):
    if method in VOLLEY:
        return ('Still','Right','Left','Down','Up')[a]
    if method == 'fixed':
        return f'{c.GUNS[b]} · {a} px/s'
    if method == 'backward':
        return c.FOES[a]
    if method in CHARGE:
        return f'{a/60:g} s · n = {b}'
    if method in MOTION:
        return f'{a} px/s · {b} steps'
    if method in ('cubic','recovery'):
        return f'{a*12.5:g}% HP' + (f' · {b}×' if b else '')
    if method == 'bank':
        return 'Corner' if a else 'Right wall'
    return f'{a*(500 if method=="linear" else 175)/8:g} px'

def effect(method,r):
    if method in VOLLEY + LEAD:
        return ('Hit' if r['hit'] else 'Miss') + f" · {r['hp']:g} HP left"
    if method in CHARGE:
        return f"{r['damage']:.2f} damage · " + ('Ram killed' if r['kills'] else f"{r['hp']:.2f} HP left")
    if method in MOTION:
        field = f"x = {r['x']:.2f} px" if method=='drag' else f"v = {r['vx']:.2f} px/s"
        return field + (' · Hit' if r['hit'] else ' · Miss')
    if method == 'bank':
        return 'Reflected · active' if r['active'] else 'Removed at wall'
    if method=='cubic':
        return f"{-r['change']:.3f} damage taken"
    return f"{r['hp']:.3f} HP left"

def outcome(m,case,frames=None):
    r=python_case(m,*case,trace=frames)
    method=case[0]
    if method in ('backward','player'):
        r['speed']=math.hypot(r['vx'],r['vy'])
    return r

def curve(m,case,frames):
    method,a,b,x,y=case
    if method in MOTION:
        k='vx' if method=='drag' else 'x'
        return [[i/60,row[k]] for i,row in enumerate(frames)]
    if method=='recovery':
        return [[i/60,row['hp']-frames[0]['hp']] for i,row in enumerate(frames)]
    metric=METRICS[method][0]
    if method in CHARGE:
        # Each point asks what would happen if the player released on that frame.
        return [[i/60,python_case(m,method,i,b,x,y)[metric]] for i in range(a+1)]
    if method in IMPACTS:
        # Independent impacts, all using the exact same tier/curve and RNG as the preset.
        scale={'linear':500,'pressure':175,'cubic':100}[method]
        return [[scale*i/8,python_case(m,method,i,b,x,y)[metric]]
                for i in range(int(method=='cubic'),9)]
    return []

def explain(method,left,right):
    if method in VOLLEY + LEAD:
        target='Vega' if method in VOLLEY else 'The enemy'
        if left['hit']==right['hit']:
            return f"Both shots {'hit' if right['hit'] else 'miss'}. {target} ends with {right['hp']:g} HP."
        return f"{target} ends with {left['hp']:g} HP under Normal and {right['hp']:g} HP under Numerical."
    if method in CHARGE:
        if method=='richardson':
            return f"The next well is ready {left['cooldown']-right['cooldown']:.3f} s sooner. Damage stays at {right['damage']:.2f}."
        return (f"Ram HP {left['hp']:.2f} → {right['hp']:.2f}. Shield {left['shield']:.2f} → {right['shield']:.2f}. "
                f"Shards {left['shards']} → {right['shards']}.")
    if method in MOTION:
        return f"Final x moves from {left['x']:.3f} to {right['x']:.3f} px. Both miss Vega, who stays at 110 HP."
    if method=='bank':
        return 'Normal removes the shot. The reflected shot stays active and reverses ' + ('both axes.' if right['vy'] else 'horizontal direction.')
    who='Vega' if method in ('recovery','cubic') else 'The Bastion'
    return f"{who} ends with {left['hp']:.3f} HP under Normal and {right['hp']:.3f} HP under Numerical."

class Lab:
    def __init__(self):
        self.normal=normal_python()
        self.cases={k:[] for k in METRICS}
        for case in scenarios():
            self.cases[case[0]].append(case)
        self.tables={}

    def table(self,method):
        if method not in self.tables:
            key=METRICS[method][0]
            rows=[]
            for case in self.cases[method]:
                a,b=[outcome(m,case) for m in (self.normal,B)]
                rows.append([label(*case),a[key],b[key],b[key]-a[key],effect(method,a),effect(method,b)])
            self.tables[method]=rows
        return self.tables[method]

    def replay(self,method,index):
        case=self.cases[method][index]
        key,metric,unit=METRICS[method]
        panels=[]
        for m in (self.normal,B):
            frames=[]
            r=outcome(m,case,frames)
            samples=curve(m,case,frames)
            if samples:
                selected=case[1]-int(method=='cubic') if method in IMPACTS else -1
                assert math.isclose(samples[selected][1],r[key],abs_tol=1e-10)
            # The longer gameplay replays must preserve every original measurement.
            if method in IMPACTS or method=='bank':
                assert r==outcome(m,case)
            panels.append(dict(result=r,value=r[key],effect=effect(method,r),samples=samples,frames=frames))
        left,right=panels
        last=max(len(p['frames']) for p in panels)-1
        if method in CHARGE:
            last=case[1]+(217 if method=='richardson' else 42)
        elif method in IMPACTS:
            last+=48
        return json.dumps(dict(seed=SEED,case=case,rows=self.table(method),panels=panels,last=last,
                               metric=metric,unit=unit,difference=right['value']-left['value'],
                               effect=explain(method,left['result'],right['result'])),allow_nan=False)
