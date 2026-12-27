"""Fixed-step combat and progression. All lengths are in logical screen pixels."""
from dataclasses import dataclass
from math import cos, sin, tau
from collections import deque

import content as c
from numeric import Field, energy, implicit_decay, richardson_energy, smooth_fraction

DT = 1 / 60
WAVE = 75
MIDBOSS = 5
LOCK_TIME = .65
LANCE_SPEED = 460
HOME, LOADOUT, PLAY, CHOICE, SHOP, EVENT, PAUSE, CODEX, LAB, REPORT, LOST, WON = range(12)


@dataclass
class Settings:
    rk4: bool = True
    fine: bool = False
    simpson: bool = True
    n: int = 4


@dataclass
class Profile:
    best: int = 0
    kills: int = 0
    seen: int = 0
    evolutions: int = 0

    def encode(self):
        return f"GB1 {self.best} {self.kills} {self.seen} {self.evolutions}\n"

    @classmethod
    def decode(cls, text):
        try:
            version, best, kills, seen, evo = text.split()
            profile = cls(int(best), int(kills), int(seen), int(evo))
            if version == "GB1" and 0 <= profile.best <= 3 and min(profile.kills, profile.seen, profile.evolutions) >= 0:
                return profile
        except ValueError:
            pass
        return cls()


@dataclass
class Input:
    direction: complex = 0j
    mouse: complex = 0j
    shoot: bool = False
    hold: bool = False
    dash: bool = False


@dataclass(eq=False)
class Enemy:
    kind: int
    slot: int
    p: complex
    hp: float
    maximum: float
    radius: float
    elite: bool
    fire: float = 1
    clock: float = 0
    flash: float = 0
    slow: float = 0
    aim: complex = 0j
    v: complex = 0j
    volley: int = 0
    velocity: complex = 0j


@dataclass
class Bullet:
    p: complex
    v: complex
    dmg: float
    life: float
    red: bool = False
    pierce: int = 0
    seek: bool = False
    bomb: bool = False
    last: Enemy | None = None
    spring: Field | None = None
    bounced: bool = False

    @property
    def radius(self):
        return 7 if self.bomb else 5 if self.red else 4


def polar(angle, length=1):
    return length * complex(cos(angle), sin(angle))


def unit(v):
    return v / abs(v) if abs(v) > .001 else 1+0j


def clamp(p, r=0):
    return complex(max(28+r, min(1252-r, p.real)), max(82+r, min(656-r, p.imag)))


def intercept(origin, player, velocity):
    """Bisect flight time to the projected player position, including the lock delay."""
    if abs(velocity) > 360:
        velocity = unit(velocity)*360
    lo, hi = 0, 4
    for _ in range(12):
        t = (lo+hi)/2
        target = clamp(player+velocity*(LOCK_TIME+t), 14)
        if abs(target-origin) > LANCE_SPEED*t:
            lo = t
        else:
            hi = t
    return clamp(player+velocity*(LOCK_TIME+hi), 14)


def wall_charge(volley):
    return 1.5 if volley%2 else 2


def wall_points(e):
    if e.volley%2:
        return (complex(40+24*j, e.aim.imag) for j in range(51))
    return (complex(e.aim.real, 94+24*j) for j in range(24))


def price(i):
    return 15 + 5*c.BUFFS[i][3]


class Game:
    def __init__(self, profile=None, cfg=None):
        self.profile = profile or Profile()
        self.cfg = cfg or Settings()
        self.start(0, 0, 1)
        self.mode = HOME

    def start(self, hero, gun, seed):
        self.hero, self.gun, self.seed = hero, gun, seed or 1
        self.mode = PLAY
        self.stack = [0]*len(c.BUFFS)
        self.evo = [False]*len(c.EVOS)
        self.level = 1
        self.sector = self.wave = self.squad = self.coins = self.xp = self.kills = 0
        self.offer = []
        self.rerolls = 0
        self.p, self.aim = 640+368j, 1+0j
        self.hp = self.maximum = (110, 160, 90)[hero]
        self.shield, self.dash = self.shield_max(), self.dash_max()
        self.travel = self.velocity = 0j
        self.field = Field()
        self.spent = self.elite = self.auto = False
        self.time = self.elapsed = self.spawn_timer = self.refill = self.dash_time = 0
        self.fire = self.invuln = self.cool = self.charge = self.orbit = 0
        self.combo = self.peak = self.combo_time = self.hit = self.shake = 0
        self.last_energy = self.last_damage = self.captured = self.sounds = 0
        self.shots, self.enemies = [], []
        self.fx = deque(maxlen=640)
        self.toast(c.ZONES[0])

    def roll(self, n):
        x = self.seed
        x ^= (x << 13) & 0xffffffff
        x ^= x >> 17
        x ^= (x << 5) & 0xffffffff
        self.seed = x
        return x % n

    def toast(self, message):
        self.message, self.message_time = message, 2.2

    def effect(self, p, v, life, size, kind):
        self.fx.append((p, v, self.elapsed, life, size, kind))

    def sparks(self, p, count, kind):
        for i in range(count):
            self.effect(p, polar(i*2.4+self.time, 45+i*71%180), .18+.02*(i%8), 2+i%3, kind)

    def dash_max(self):
        return 1 + (self.hero == 0) + self.stack[c.EXTRA]

    def shield_max(self):
        return 30*(self.hero == 1) + 20*self.stack[c.SHIELD] + 16*self.stack[c.GUARD]

    def power(self):
        return (1+self.stack[c.CORE]) * (1+.6*self.stack[c.PACT]) * (3-2*self.hp/self.maximum if self.evo[c.DEATHSTAR] else 1)

    def need(self):
        return 6 + 3*self.level

    def stored(self):
        return energy(self.charge, self.cfg.n << self.stack[c.FOCUS], self.cfg.simpson or self.stack[c.INTEGRAL])

    def heal(self, amount):
        self.hp = min(self.maximum, self.hp+amount)

    def synergy(self, i):
        return sum(bool(self.stack[j]) for j in c.EVOS[i][2:])

    def acquire(self, i):
        self.stack[i] += 1
        self.profile.seen |= 1 << i
        if i == c.CORE:
            self.maximum *= .6
            self.hp *= .6
        elif i == c.EXTRA:
            self.dash += 1
        elif i == c.ARMOR:
            self.maximum += 25
            self.heal(25)
        elif i == c.SHIELD:
            self.shield += 20
        elif i == c.REPAIR:
            self.heal(45)
        self.toast(c.BUFFS[i][0])
        self.sounds |= 8
        for j, recipe in enumerate(c.EVOS):
            if not self.evo[j] and self.synergy(j) == 3:
                self.evo[j] = True
                self.profile.evolutions |= 1 << j
                self.toast(recipe[0])
                self.sounds |= 16

    def locked(self, i):
        return ((i in (c.VOID, c.SHOCK) and self.profile.best < 1) or
                (i in (c.FURY, c.SEEK) and self.profile.best < 2))

    def draft(self, mode):
        self.mode, self.rerolls, self.offer = mode, 0, []
        weights = {}
        for i, (_, _, _, tier, cap) in enumerate(c.BUFFS):
            if self.locked(i) or self.stack[i] >= cap or (i == c.REPAIR and self.hp >= self.maximum-10):
                continue
            weight = (13, 10, 7, 4, 2, 4)[tier]
            for j, recipe in enumerate(c.EVOS):
                if not self.stack[i] and i in recipe[2:]:
                    weight *= 1 + self.synergy(j)*2
            weights[i] = weight
        for _ in range(3):
            if not weights:
                self.offer.append(c.REPAIR)
                continue
            choice = self.roll(sum(weights.values()))
            for i, weight in weights.items():
                choice -= weight
                if choice < 0:
                    self.offer.append(i)
                    break
            weights.pop(i)
        self.sounds |= 8

    def cost(self):
        return 35 + 25*self.rerolls

    def reroll(self):
        if self.mode == CHOICE and self.coins >= self.cost():
            count = self.rerolls
            self.coins -= self.cost()
            self.draft(CHOICE)
            self.rerolls = count + 1

    def choose(self, j):
        if self.mode == EVENT:
            if j == 0:
                self.heal(45)
            elif j == 1:
                if self.hp > 20:
                    self.hp -= 20
                    self.draft(CHOICE)
                return
            elif j == 2:
                self.coins += 50
        elif j == -1 and self.mode == SHOP:
            self.mode = PLAY
            return
        else:
            i = self.offer[j]
            if self.mode == SHOP:
                if self.coins < price(i):
                    return
                self.coins -= price(i)
            self.acquire(i)
        self.mode = PLAY

    def nearest(self, p, skip=None):
        return min((e for e in self.enemies if e.hp > 0 and e is not skip),
                   key=lambda e: abs(e.p-p), default=None)

    def spawn(self, k, elite=False, p=None):
        if len(self.enemies) >= 96:
            return
        while p is None:
            if self.roll(2):
                p = complex(60+self.roll(1160), 115 if self.roll(2) else 620)
            else:
                p = complex(61 if self.roll(2) else 1219, 112+self.roll(504))
            if abs(p-self.p) < 265:
                p = None
        r = (12, 15, 16, 22, 14, 14, 16, 10, 13, 16, 19, 15, 43, 49, 56, 40, 45, 51)[k] * (1.45 if elite else 1)
        hp = (19, 32, 42, 95, 35, 25, 55, 24, 26, 40, 48, 32, 4200, 12000, 32000, 2100, 6800, 18000)[k]
        hp *= (1 if k >= c.ARGUS else 1+.55*self.sector+.08*self.wave) * (4 if elite else 1)
        slot = next((i for i, e in enumerate(self.enemies) if i != e.slot), len(self.enemies))
        enemy = Enemy(k, slot, clamp(p, r), hp, hp, r, elite)
        if k == c.PULSAR:
            enemy.fire = wall_charge(0)
        self.enemies.insert(slot, enemy)
        return enemy

    def escorts(self, p, count):
        side = unit(self.p-p)*1j
        for j in range(count):
            offset = (1+j//2)*(1 if j%2 else -1)
            self.spawn(0, p=p+side*42*offset)

    def shoot(self, *args):
        if len(self.shots) < 768:
            self.shots.append(Bullet(*args))
            return self.shots[-1]

    def burst(self, p, n, speed, angle, damage, red):
        for i in range(n):
            self.shoot(p, polar(angle+tau*i/n, speed), damage, 6 if red else 1.7, red)

    def blast(self, p, radius, damage):
        self.effect(p, 0j, .34, radius, 3)
        for e in self.enemies:
            if e.hp > 0 and abs(e.p-p) < radius+e.radius:
                bonus = .6*max(0, 1-(abs(e.p-p)/radius)**2) if self.stack[c.PRESSURE] else 0
                e.hp -= damage*(1+bonus)
                e.flash = .09

    def hurt(self, damage):
        if self.invuln > 0:
            return
        damage *= 1 + self.stack[c.VOID]
        if self.stack[c.SPLINE]:
            damage *= 1-.35*smooth_fraction(1-self.hp/self.maximum)
        self.hp -= max(0, damage-self.shield)
        self.shield = max(0, self.shield-damage)
        self.invuln, self.hit, self.shake, self.combo = .83, .32, 7, 0
        self.sounds |= 4
        self.sparks(self.p, 14, 1)

    def release(self):
        b = self.stack
        self.last_energy = self.stored()
        if b[c.GUARD]:
            self.shield = min(self.shield_max(), self.shield+.5*self.last_energy)
        refund = .35*richardson_energy(self.charge, self.cfg.n << b[c.FOCUS])/32 if b[c.RICHARDSON] else 0
        self.last_damage = self.last_energy*(3+2*b[c.INTEGRAL])*(1+.4*b[c.CAPACITOR])*self.power()
        r = self.field.radius
        for p in self.field.centers:
            self.blast(p, r, self.last_damage)
            if b[c.NOVA]:
                self.blast(p, r*1.28, self.last_damage)
            if b[c.SHARDS]:
                self.burst(p, int(self.last_energy/2), 480, self.time, 18*self.power(), False)
            if self.evo[c.INFERNO]:
                self.burst(p, 32, 480, 0, 26*self.power(), False)
            if b[c.REVERSE]:
                for shot in self.shots:
                    if shot.red and abs(shot.p-p) < r:
                        shot.red, shot.v = False, unit(shot.p-p)*550
                        shot.dmg, shot.life = 36*self.power(), 2
            self.sparks(p, 36, 2)
        if self.evo[c.COLLAPSE]:
            self.blast(sum(self.field.centers)/2, r*1.6, 3*self.last_damage)
        if self.captured:
            self.burst(self.field.centers[0], self.captured, 490, self.time, 35*self.power(), False)
        self.charge = self.captured = 0
        self.field.centers.clear()
        self.cool, self.shake = 3.6*.85**b[c.CLOCK]*(1-refund), 5
        self.sounds |= 2

    def gravity(self, action):
        b = self.stack
        if not action.hold:
            self.spent = False
        if action.hold and not self.spent and not self.field.centers and self.cool <= 0:
            self.spent = True
            centers = [clamp(action.mouse)]
            if b[c.TWIN]:
                centers.append(clamp(centers[0]+(150 if action.mouse.real < 640 else -150)))
            self.field = Field(centers, 175+25*b[c.RANGE]+15*b[c.FOCUS]+90*b[c.VOID], 16*(1+.3*b[c.MASS]))
        if not self.field.centers:
            return
        if action.hold:
            self.charge += DT*(1+.25*b[c.QUICK])
            if self.charge > 1.99999:
                self.charge = 2
        if self.evo[c.COLLAPSE]:
            centers = self.field.centers
            move = (centers[1]-centers[0])*.025
            centers[0] += move
            centers[1] -= move
        if not action.hold or self.charge >= 2:
            self.release()

    def lead_point(self, e):
        aim = e.p
        v = unit(e.velocity)*460 if abs(e.velocity) > 460 else e.velocity
        for _ in range(4):
            t = max(0, abs(aim-self.p)-20)/(980 if self.gun == 2 else 660)
            aim = clamp(e.p+v*t, e.radius)
        return aim

    def pilot(self, action):
        previous = self.p
        b = self.stack
        self.invuln -= DT
        self.fire -= DT
        self.cool -= DT
        self.refill -= DT
        self.orbit -= DT
        if self.dash < self.dash_max() and self.refill <= 0:
            self.dash += 1
            self.refill = 1.65*.85**b[c.CLOCK]
        self.heal(.6*b[c.HEAL]*DT)
        if b[c.RECOVERY]:
            self.heal((self.maximum-self.hp)*(1-implicit_decay(.02*b[c.RECOVERY], DT)))
        if self.invuln <= 0:
            self.shield = min(self.shield_max(), self.shield+DT*(12 if self.evo[c.FORTRESS] else 2))
        target = self.nearest(self.p) if self.auto and not action.shoot else None
        aim = action.mouse
        if target:
            aim = self.lead_point(target) if b[c.LEAD] else target.p
        self.aim = unit(aim-self.p)
        if action.dash and self.dash and self.dash_time <= 0:
            self.travel = unit(action.direction) if action.direction else self.aim
            if self.dash == self.dash_max():
                self.refill = 1.65*.85**b[c.CLOCK]
            self.dash -= 1
            self.dash_time = .15
            self.invuln = .27+.35*b[c.PHASE]
            self.sounds |= 32
            if self.evo[c.PHANTOM]:
                self.blast(self.p, 135, 110*self.power())
        if self.dash_time > 0:
            self.dash_time -= DT
            self.effect(self.p, 0j, .2, 11, 0)
            self.p += self.travel * DT*970*(1+.25*b[c.BLINK])
            if b[c.TRAIL]:
                self.blast(self.p, 35, 15*b[c.TRAIL]*self.power())
        elif action.direction:
            self.p += unit(action.direction)*DT*242*(1+.12*b[c.SPEED])*(.75 if b[c.FURY] else 1)
        self.p = clamp(self.p, 14)
        self.velocity = (self.p-previous)/DT
        self.gravity(action)
        if self.fire <= 0 and (action.shoot or target):
            gun = self.gun
            n = (5 if gun == 1 else 1) + b[c.MULTI]
            damage = (15, 11, 74, 20, 44)[gun] * self.power() * (1+.15*b[c.FORCE])
            for j in range(n):
                direction = self.aim * polar((j-(n-1)*.5)*(.128 if gun == 1 else .085))
                self.shoot(self.p+20*direction, direction*(980 if gun == 2 else 660), damage,
                           .61 if gun == 1 else 1.85, False, b[c.PIERCE]+b[c.PRECISION]+6*(gun == 2),
                           gun == 3 or b[c.SEEK], gun == 4)
            period = (.155, .49, .62, .24, .68)[gun]
            self.fire = period / ((1+.18*b[c.RAPID]+.35*(self.hero == 2))*(1+b[c.FURY]))
            self.sounds |= 1
        if self.evo[c.SYSTEM] and self.orbit <= 0:
            self.burst(self.p, 24, 490, self.time, 21*self.power(), False)
            self.orbit = 1.5

    def satellites(self):
        count = 24 if self.evo[c.SYSTEM] else 3*self.stack[c.ORBIT]
        return [self.p+polar(4*self.time+i*tau/count, 83) for i in range(count)]

    def midboss_attack(self, e):
        if e.kind == c.KEPLER:
            spring = Field([e.p], 2000, 1.44)
            for j in range(14):
                shot = self.shoot(e.p, polar(e.clock+j*tau/14, 430), 11, 2.66, True)
                if shot:
                    shot.spring = spring
            e.fire = 1.8
        elif e.kind == c.VESPER:
            direction = unit(e.aim-e.p)
            for j in range(-3, 4):
                self.shoot(e.p, direction*polar(j*.14, LANCE_SPEED), 14, 4, True)
            e.fire = 1.55
        else:
            speed = 130+10*energy(wall_charge(e.volley), self.cfg.n, self.cfg.simpson)
            for p in wall_points(e):
                if abs(p-e.aim) >= 72:
                    self.shoot(p, e.v*speed, 13, 5, True)
            e.volley += 1
            e.fire = wall_charge(e.volley)

    def move_enemies(self):
        sats = self.satellites()
        for e in self.enemies.copy():
            if e.hp <= 0:
                continue
            k = e.kind
            e.clock += DT
            e.flash -= DT
            e.slow -= DT
            previous_fire = e.fire
            e.fire -= DT
            dist = abs(self.p-e.p)
            direction = unit(self.p-e.p)
            speed = (79, 58, 70, 46, 93, 74, 48, 147, 110, 63, 69, 77, 51, 65, 78, 95, 92, 75)[k]*(1+.08*self.sector)
            v = direction*speed
            if (k in (1, 6, c.SALVO) or k >= c.ARGUS) and dist < (445 if k == 6 else 210 if k == c.KEPLER else 290):
                v *= 1j
            if k == c.VESPER and e.fire <= LOCK_TIME:
                if previous_fire > LOCK_TIME:
                    e.aim = intercept(e.p, self.p, self.velocity)
                v = 0j
            if k == c.PULSAR and e.fire <= 1 < previous_fire:
                if e.volley%2:
                    e.aim = complex(self.p.real+(140 if self.p.real < 640 else -140), 644 if self.p.imag < 369 else 94)
                    e.v = -1j if self.p.imag < 369 else 1j
                else:
                    e.aim = complex(1240 if self.p.real < 640 else 40, self.p.imag+(140 if self.p.imag < 369 else -140))
                    e.v = -1 if self.p.real < 640 else 1
            if k in (4, 7):
                v += direction*1j*speed*sin(5*e.clock+e.slot)
            if k == c.FLANKER and dist > 110:
                v += direction*1j*(speed if e.slot%2 else -speed)
            if k in (2, 6):
                if e.fire > .65:
                    e.aim = direction
                elif e.fire > 0:
                    v = 0j
                if k == 2 and e.fire > 2.55:
                    v = e.v*460
            if e.fire <= 0:
                if k in (1, 6):
                    self.shoot(e.p, e.aim*470 if k == 6 else direction*194, 18 if k == 6 else 10, 6, True)
                if k == 2:
                    e.v = e.aim
                if k == 3 or e.elite:
                    self.burst(e.p, 8, 145, e.clock, 10, True)
                if k == c.SALVO:
                    for j in (-1, 0, 1):
                        self.shoot(e.p, direction*polar(j*.24, 205), 9, 6, True)
                if k == c.MEDIC:
                    for ally in self.enemies:
                        if ally.kind < c.MEDIC and 0 < ally.hp < ally.maximum and abs(ally.p-e.p) < 175:
                            ally.hp = min(ally.maximum, ally.hp+12)
                            self.effect(e.p, ally.p-e.p, .25, 2, 4)
                if k >= c.KEPLER:
                    self.midboss_attack(e)
                elif k >= c.ARGUS:
                    self.burst(e.p, (12, 8, 17)[k-c.ARGUS], 165 if k == c.ARGUS else 192, e.clock*(2 if k == c.HELIX else 1), 13, True)
                    if k != c.HELIX:
                        self.shoot(e.p, direction*305, 15, 5, True)
                    if k == c.ECLIPSE and self.roll(4) == 0:
                        self.spawn(0)
                if k < c.KEPLER:
                    e.fire = {c.ARGUS: 1.45, c.HELIX: .72, c.ECLIPSE: 1.04, 1: 2.45}.get(k, 3)
            if e.slow > 0:
                v *= .52
            a = self.field.pull(e.p)
            if k < c.ARGUS and a:
                v = 0j if self.evo[c.TIMELOCK] else v+a*.23
            previous = e.p
            e.p = clamp(e.p+v*DT, e.radius)
            e.velocity = (e.p-previous)/DT
            for sat in sats:
                if abs(sat-e.p) < 6+e.radius:
                    e.hp -= DT*95*self.power()
            if k == 5 and dist < 76:
                self.burst(e.p, 8, 215, 0, 10, True)
                e.hp = 0
            elif dist < e.radius+12:
                self.hurt(22 if k >= c.ARGUS else 12)

    def hit_enemy(self, shot, e):
        b = self.stack
        crit = self.roll(100) < 5+15*b[c.CRIT]
        dmg = shot.dmg * (2 if crit else 1) * (2 if b[c.EXECUTE] and e.hp < .3*e.maximum else 1)
        if b[c.LONGSHOT]:
            dmg *= 1+.5*min(1, abs(self.p-e.p)/500)
        e.hp -= dmg
        e.flash = .09
        if b[c.FROST]:
            e.slow = 1
        if (crit and b[c.SHOCK]) or self.evo[c.STORM]:
            other = self.nearest(shot.p, e)
            if other:
                other.hp -= dmg
                self.effect(shot.p, other.p-shot.p, .15, 2, 4)
        if shot.bomb or (self.evo[c.DEATHSTAR] and self.hp < .3*self.maximum):
            self.blast(shot.p, 86, dmg*.85)
        self.sparks(shot.p, 4, 2 if crit else 0)
        shot.last = e
        shot.pierce -= 1
        if shot.pierce < 0:
            shot.life = 0

    def bullets(self):
        b = self.stack
        for shot in self.shots:
            shot.life -= DT
            if shot.seek:
                target = self.nearest(shot.p, shot.last)
                if target:
                    shot.v = unit(shot.v+unit(target.p-shot.p)*90)*660
            inside = bool(self.field.pull(shot.p))
            if inside and shot.red and b[c.HORIZON]:
                self.captured += 1
                shot.life = 0
                continue
            n = (2 if self.cfg.fine else 1) * (2 if inside and b[c.ADAPT] else 1)
            field = shot.spring if shot.red and shot.spring and not inside else self.field
            for _ in range(n):
                if shot.life <= 0:
                    break
                shot.p, shot.v = field.integrate(shot.p, shot.v, DT/n, self.cfg.rk4 or b[c.PRECISION])
                if inside and shot.red and b[c.DRAG]:
                    shot.v *= implicit_decay(4, DT/n)
                p = shot.p
                if not (20 <= p.real <= 1260 and 75 <= p.imag <= 665):
                    if shot.red or not b[c.BANK] or shot.bounced:
                        shot.life = 0
                        break
                    if not 20 <= p.real <= 1260:
                        p = complex(2*max(20, min(1260, p.real))-p.real, p.imag)
                        shot.v = -shot.v.conjugate()
                    if not 75 <= p.imag <= 665:
                        p = complex(p.real, 2*max(75, min(665, p.imag))-p.imag)
                        shot.v = shot.v.conjugate()
                    shot.p, shot.bounced = p, True
                if shot.red:
                    if abs(self.p-p) < 16:
                        self.hurt(shot.dmg)
                        shot.life = 0
                else:
                    for e in self.enemies:
                        if e.hp > 0 and e is not shot.last and abs(e.p-p) < e.radius+shot.radius:
                            self.hit_enemy(shot, e)
                            if not shot.life:
                                break
        self.shots = [s for s in self.shots if s.life > 0]

    def clear_arena(self):
        self.enemies.clear()
        self.shots.clear()
        self.field.centers.clear()
        self.charge = self.captured = self.cool = self.dash_time = self.time = self.squad = 0
        self.dash, self.elite, self.spawn_timer = self.dash_max(), False, .5

    def finish_wave(self):
        self.clear_arena()
        self.wave += 1
        if self.wave == 4:
            self.spawn(c.ARGUS+self.sector)
            self.toast(c.FOES[c.ARGUS+self.sector])
            self.sounds |= 16
        elif self.wave == 2:
            self.wave = MIDBOSS
            self.spawn(c.KEPLER+self.sector, p=complex(900 if self.p.real < 640 else 380, 369))
            self.toast(c.BOSS_HINTS[self.sector])
            self.sounds |= 16
        elif self.wave == 3:
            self.mode = EVENT
        else:
            self.draft(CHOICE)

    def next_sector(self):
        self.sector += 1
        self.wave = 0
        self.heal(45)
        self.shield = self.shield_max()
        self.p = 640+368j
        self.draft(CHOICE)
        self.toast(c.ZONES[self.sector])

    def deaths(self):
        victory = False
        b = self.stack
        for e in self.enemies.copy():
            if e.hp > 0:
                continue
            self.kills += 1
            self.profile.kills += 1
            self.combo += 1
            self.combo_time = 2
            self.peak = max(self.peak, self.combo)
            self.coins += (1+b[c.COIN])*(20 if e.elite else 1)
            self.xp += (1+.25*b[c.XP])*(10 if e.elite else 1)
            if self.hp > 0:
                self.heal(.8*b[c.LEECH]-.5*b[c.PACT])
            if self.evo[c.PHANTOM]:
                self.dash = self.dash_max()
            if b[c.FRAG]:
                self.burst(e.p, 4, 440, self.time, 14*self.power(), False)
            victory |= e.kind >= c.ARGUS
            if e.kind == c.SPLITTER:
                self.escorts(e.p, 2)
            self.sparks(e.p, 16, 1)
            self.sounds |= 64
        self.enemies = [e for e in self.enemies if e.hp > 0]
        if self.hp <= 0:
            self.mode = LOST
        elif victory:
            self.clear_arena()
            if self.wave == MIDBOSS:
                self.wave = 2
                self.draft(SHOP)
                self.sounds |= 16
                return
            self.profile.best = max(self.profile.best, self.sector+1)
            self.mode = WON if self.sector == 2 else REPORT
            self.sounds |= 16
        elif self.xp >= self.need():
            self.xp -= self.need()
            self.level += 1
            self.draft(CHOICE)
        elif self.wave < 4 and self.time >= WAVE:
            self.finish_wave()

    def tick(self, action):
        if self.mode != PLAY:
            return
        self.time += DT
        self.elapsed += DT
        self.hit -= DT
        self.shake *= .84
        self.message_time -= DT
        self.combo_time -= DT
        if self.combo_time <= 0:
            self.combo = 0
        while self.fx and self.fx[0][2]+self.fx[0][3] <= self.elapsed:
            self.fx.popleft()
        if self.wave < 4:
            self.spawn_timer -= DT
            if self.spawn_timer <= 0:
                self.spawn(self.roll(min(c.FLANKER, 3+self.wave+2*self.sector)))
                self.spawn_timer = .97-.105*self.wave-.15*self.sector-.14*self.time/WAVE
            if self.time >= 4+12*self.squad:
                lead = self.spawn(c.FLANKER+(self.squad+self.wave)%4)
                if lead:
                    self.escorts(lead.p, 2+self.sector)
                self.squad += 1
            if self.wave == 1 and self.time >= 32 and not self.elite:
                self.spawn(3, True)
                self.elite = True
                self.toast("ELITE  /  Bastion")
        self.pilot(action)
        self.move_enemies()
        self.bullets()
        self.deaths()
