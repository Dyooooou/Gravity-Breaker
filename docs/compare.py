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

def equations(case,left,right):
    """Show the selected preset, independent of the replay cursor."""
    method,a,b,_,_=case
    def xy(x,y):
        return f'({x:.9g}, {y:.9g})'

    if method=='bisection':
        model='Vesper fires from B = (200, 368) px after 0.65 s at 460 px/s. From Vega’s position p and velocity v at lock, predict Q(t) after t seconds of flight. Clamp limits the prediction to the arena.'
        baseline='Aim = p\nDisplacement = 0'
        formula=('Q(t) = clamp(p + v(0.65 + t))\n'
                 'f(t) = ‖Q(t) − B‖ − 460t\n'
                 'm = (lo + hi)/2\n'
                 'f(m) > 0 → lo = m, else hi = m\n'
                 'Aim = Q(hi)')
        worked=(f"p = {xy(left['aim_x'],left['aim_y'])} px and v = {xy(right['vx'],right['vy'])} px/s. "
                f"After 12 halvings of [0, 4] s, the bracket is 0.000977 s wide. "
                f"The lock moves to {xy(right['aim_x'],right['aim_y'])} px. Displacement is ‖Aim − p‖.")
    elif method=='fixed':
        speed=980 if b==2 else 660
        model=(f"Target E starts 330 px to the right of pilot P and moves at v = (0, {a}) px/s. "
               f"The muzzle is 20 px ahead of P. Bullet speed s = {speed} px/s.")
        baseline='Aim = E\nθ = 0°'
        formula=('A₀ = E\n'
                 't = max(0, ‖Aᵢ − P‖ − 20) / s\n'
                 'Aᵢ₊₁ = clamp(E + vt)\n'
                 'θ = atan2(A₄ᵧ − Pᵧ, A₄ₓ − Pₓ)')
        worked=(f"The first estimate is (330 − 20) / {speed} ≈ {310/speed:.6f} s. After four updates the aim is "
                f"{xy(right['aim_x'],right['aim_y'])} px. The angle is measured in degrees, positive down.")
    elif method in ('backward','player'):
        subject='enemy' if method=='backward' else 'pilot'
        model=f"Sample the {subject} position p in pixels every h = 1/60 s. Both panels use the same targeting algorithm."
        baseline='v = (0, 0)'
        formula='vᵢ ≈ (pᵢ − pᵢ₋₁) / h\nSpeed = √(vₓ² + vᵧ²)'
        previous=890 if method=='backward' else 640
        worked=(f"From ({previous}, 368) to {xy(left['aim_x'],left['aim_y'])} px in one frame, "
                f"v ≈ {xy(right['vx'],right['vy'])} px/s. The predicted aim is {xy(right['aim_x'],right['aim_y'])} px.")
    elif method in CHARGE:
        t=a/60
        model=(f"Power P(t) = 8 + 6t² W. Charge T = {t:g} s, n = {b} intervals, h = T/n = {t/b:g} s. "
               "Each sample Pᵢ = P(ih).")
        if method=='richardson':
            baseline='Cooldown = 3.6 s'
            formula='R = (4T₂ₙ − Tₙ) / 3\nCooldown = 3.6(1 − 0.35R / 32)'
            worked=(f"Trapezoidal estimates Tₙ = {B.energy(t,b,False):.10g} J and T₂ₙ = {B.energy(t,2*b,False):.10g} J "
                    f"give R = {B.richardson_energy(t,b):g} J. Both blasts still deal {right['damage']:g} damage.")
        else:
            baseline=f'E = 16T = 16 × {t:g} J'
            simpson=method=='simpson'
            weights=[1]+[4 if simpson and i%2 else 2 for i in range(1,b)]+[1]
            factor=3 if simpson else 2
            formula=(f"E ≈ (h/{factor}) Σ wᵢPᵢ,  i = 0 … n\n"
                     f"Weights = {weights}"+(' (even n)' if simpson else ''))
            samples=[8+6*(i*t/b)**2 for i in range(b+1)]
            terms=' + '.join(f'{w}×{p:.10g}' if w!=1 else f'{p:.10g}' for w,p in zip(weights,samples))
            worked=(f"E = ({t/b:g}/{factor})({terms}) ≈ {right['energy']:.6f} J. "
                    f"The exact integral is 8T + 2T³ = {8*t+2*t**3:g} J. Blast damage = 3E.")
    elif method in MOTION:
        model=(f"Start at x = 50 px relative to the well, v = {a} px/s. Take {b} steps of h = 1/{b} s. "
               "Inside the well, y = (x, v) and F(y) = (v, −16x).")
        baseline='xᵢ₊₁ = xᵢ + hvᵢ\nvᵢ₊₁ = vᵢ'
        if method=='euler':
            formula='yᵢ₊₁ = yᵢ + hF(yᵢ)\nxᵢ₊₁ = xᵢ + hvᵢ\nvᵢ₊₁ = vᵢ − 16hxᵢ'
        elif method=='rk4':
            formula=('k₁ = F(yᵢ)\nk₂ = F(yᵢ + hk₁/2)\nk₃ = F(yᵢ + hk₂/2)\nk₄ = F(yᵢ + hk₃)\n'
                     'yᵢ₊₁ = yᵢ + h(k₁ + 2k₂ + 2k₃ + k₄)/6')
        else:
            baseline='(x*, v*) = RK4(yᵢ, h)\nyᵢ₊₁ = (x*, v*)'
            formula='(x*, v*) = RK4(yᵢ, h)\nvᵢ₊₁ = v* − 4hvᵢ₊₁\nyᵢ₊₁ = (x*, v*/(1 + 4h))'
        x,v=B.Field([0j]).integrate(50+0j,complex(a),1/b,method!='euler')
        if method=='drag':
            v*=B.implicit_decay(4,1/b)
        worked=(f"Step 1 gives x = {x.real:.6f} px and v = {v.real:.6f} px/s. "
                f"At 1 s, x = {right['x']:.6f} px and v = {right['vx']:.6f} px/s.")
    elif method=='recovery':
        hp=110*a/8
        model=f"H = health in HP, M = 110 − H, stacks s = {b}. Take 60 steps of h = 1/60 s."
        baseline='Hᵢ₊₁ = min(110, Hᵢ + 1.1sh)'
        formula='Mᵢ₊₁ = Mᵢ − 0.02shMᵢ₊₁\nMᵢ₊₁ = Mᵢ / (1 + 0.02sh)\nH = 110 − M'
        worked=(f"Starting at {hp:g} HP, the missing health after 1 s is "
                f"{110-hp:g} / (1 + 0.02 × {b}/60)⁶⁰ ≈ {110-right['hp']:.6f} HP.")
    elif method in ('linear','cubic'):
        model='Normal uses tier q = 0 below u = 0.25, ½ from 0.25 to below 0.75, and 1 from 0.75 onward.'
        if method=='linear':
            baseline='Damage = 15(1 + 0.5q)'
            formula='u = min(1, d / 500)\nDamage = 15 + (22.5 − 15)u'
            worked=f"Distance d = {500*a/8:g} px gives u = {a/8:g}. The target has {right['hp']:g} HP left after the hit."
        else:
            baseline='H after = H − 20(1 − 0.35q)'
            formula='u = 1 − H / 110\nS(u) = 3u² − 2u³\nH after = H − 20(1 − 0.35S(u))'
            worked=(f"Starting health H = {110*a/8:g} HP gives u = {1-a/8:g}. "
                    f"Armor absorbs {20+right['change']:.6f} HP of the incoming 20 HP hit.")
    elif method=='pressure':
        model='Distance d is measured from the center of a blast with radius r = 175 px. All selected targets are within reach.'
        baseline='d < r/2 → D = 48\nOtherwise D = 30'
        formula='D = 30[1 + 0.6 max(0, 1 − (d/r)²)]'
        worked=f"At d = {175*a/8:g} px, d/r = {a/8:g}. The blast leaves {right['hp']:g} of 95 HP."
    else:
        assert method=='bank'
        model='For each crossed axis, let w be the wall coordinate and p the position after a 1/60 s step. Only the first crossing can bounce.'
        baseline='Remove the shot on exit.'
        formula='Reflected position = 2w − p\nReflected velocity = −v'
        worked=(f"At the right wall, x = 2 × 1260 − 1264 = 1256 px. "
                +("At the bottom wall, y = 2 × 665 − 669 = 661 px. " if a else "The vertical position stays at 663 px. ")
                +"Normal reports the last velocity before removal.")
    return dict(model=model,baseline=baseline,formula=formula,worked=worked)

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
                               equations=equations(case,left['result'],right['result']),
                               metric=metric,unit=unit,difference=right['value']-left['value'],
                               effect=explain(method,left['result'],right['result'])),allow_nan=False)
