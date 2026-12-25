import math
import unittest
from pathlib import Path
import re

import content as c
from game import Game, Profile, Input, DT, CHOICE, SHOP, EVENT, LOST, WON, PLAY, REPORT, price, MIDBOSS, WAVE, intercept
from numeric import energy, Field, trial


class Tests(unittest.TestCase):
    def test_catalog(self):
        source = (Path(__file__).parent.parent / "c/content.h").read_text()
        self.assertEqual((len(c.BUFFS), len(c.EVOS)), (40, 8))
        for values in re.findall(r'\{"([^"]+)","([^"]+)",(\w+),(\w+),(\w+)\}', source):
            name, desc, *ids = values
            parts = tuple(int(a) if a.isnumeric() else getattr(c, a) for a in ids)
            self.assertIn((name, desc, *parts), c.BUFFS+c.EVOS)
        for i, item in enumerate(c.BUFFS):
            g = Game()
            g.acquire(i)
            self.assertEqual(g.stack[i], 1)
        for i, recipe in enumerate(c.EVOS):
            for piece in recipe[2:]:
                g.acquire(piece)
            self.assertTrue(g.evo[i])
        self.assertEqual(g.profile.evolutions, 255)
        self.assertEqual(Profile.decode(g.profile.encode()), g.profile)

    def test_numeric(self):
        self.assertEqual([energy(2, n, s) for n in (2, 4) for s in (False, True)], [34, 32, 32.5, 32])
        self.assertEqual(Field([0]).integrate(50, 0, .1, False), (50, -80))
        self.assertAlmostEqual(Field([0]).integrate(50, 0, .1, True)[0], 50*math.cos(.4), delta=.001)
        exact = 50*math.cos(4)
        self.assertLess(abs(trial(120, False)-exact), abs(trial(60, False)-exact))
        self.assertAlmostEqual(trial(60, True), exact, delta=.001)

    def test_mechanics(self):
        g = Game()
        for gun in range(5):
            g.start(gun%3, gun, 11)
            g.tick(Input(mouse=900+300j, shoot=True, dash=True))
            self.assertEqual(len(g.shots), 5 if gun == 1 else 1)
            self.assertGreater(g.dash_time, 0)
        g.start(0, 0, 77)
        g.cfg.simpson, g.cfg.n = False, 2
        for _ in range(120):
            g.gravity(Input(mouse=360+300j, hold=True))
        self.assertEqual(g.last_damage, 102)
        g.start(0, 0, 77)
        for i in [c.INTEGRAL, c.FOCUS, c.TWIN]:
            g.acquire(i)
        for _ in range(120):
            g.gravity(Input(mouse=360+300j, hold=True))
        self.assertEqual(g.last_damage, 160)
        g.start(0, 0, 77)
        g.gravity(Input(mouse=360+300j, hold=True))
        g.shoot(410+300j, 0j, 12, 3, True)
        g.cfg.rk4 = False
        g.bullets()
        self.assertEqual(g.shots[0].p.real, 410)
        g.acquire(c.ADAPT)
        g.acquire(c.PRECISION)
        g.shots[0].v = 0j
        g.bullets()
        self.assertAlmostEqual(g.shots[0].p.real, 360+50*math.cos(4*DT), delta=.001)
        g.acquire(c.REVERSE)
        g.release()
        self.assertFalse(g.shots[0].red)
        g.start(0, 0, 77)
        g.gravity(Input(mouse=360+300j, hold=True))
        g.acquire(c.HORIZON)
        g.shoot(410+300j, 0j, 12, 3, True)
        g.bullets()
        self.assertEqual(g.captured, 1)
        g.release()
        self.assertFalse(g.shots[0].red)
        for _ in range(100):
            g.draft(CHOICE)
            self.assertEqual(len(set(g.offer)), 3)
        g.coins = 95
        for _ in range(3):
            g.reroll()
        self.assertEqual((g.coins, g.rerolls), (0, 2))
        g.choose(0)
        g.hurt(500)
        g.deaths()
        self.assertEqual(g.mode, LOST)
        g.start(0, 0, 77)
        self.assertFalse(any(g.stack))
        self.assertTrue(g.profile.seen)

    def test_squads(self):
        g = Game()
        for sector in range(3):
            g.start(0, 0, 42)
            g.sector = sector
            for j in range(6):
                g.time, g.spawn_timer = 4+12*j, 1
                g.tick(Input())
                self.assertEqual(len(g.enemies), (j+1)*(3+sector))
                self.assertEqual(g.enemies[j*(3+sector)].kind, c.FLANKER+j%4)
            g.wave = 3
            g.finish_wave()
            g.time = 4
            g.tick(Input())
            self.assertEqual([e.kind for e in g.enemies], [c.ARGUS+sector])

    def test_squad_leaders(self):
        g = Game()
        g.start(0, 0, 42)
        flanker = g.spawn(c.FLANKER, p=300+368j)
        salvo = g.spawn(c.SALVO, p=300+368j)
        medic = g.spawn(c.MEDIC, p=300+300j)
        splitter = g.spawn(c.SPLITTER, p=320+300j)
        salvo.fire = medic.fire = splitter.hp = 0
        flanker.hp = 1
        salvo.hp -= 1
        medic.hp -= 1
        g.move_enemies()
        self.assertGreater(flanker.p.real, 300)
        self.assertNotEqual(flanker.p.imag, 368)
        self.assertEqual([math.copysign(1, s.v.imag) if s.v.imag else 0 for s in g.shots], [-1, 0, 1])
        self.assertEqual((flanker.hp, salvo.hp, medic.hp), (13, salvo.maximum, medic.maximum-1))
        g.deaths()
        self.assertEqual((g.mode, g.kills), (PLAY, 1))
        self.assertEqual([e.kind for e in g.enemies], [c.FLANKER, c.SALVO, c.MEDIC, 0, 0])

    def test_midboss_progression(self):
        for sector in range(3):
            g = Game(Profile(best=sector))
            g.start(0, 0, 42)
            g.sector, g.wave = sector, 1
            g.finish_wave()
            g.time = WAVE
            g.tick(Input())
            self.assertEqual((g.mode, g.wave), (PLAY, MIDBOSS))
            self.assertEqual([e.kind for e in g.enemies], [c.KEPLER+sector])
            g.enemies[0].hp = 0
            g.deaths()
            self.assertEqual((g.mode, g.wave, g.profile.best, g.enemies), (SHOP, 2, sector, []))
            g.choose(-1)
            self.assertEqual(g.mode, PLAY)

    def test_kepler(self):
        g = Game()
        g.p = 640+120j
        g.midboss_attack(g.spawn(c.KEPLER, p=640+368j))
        self.assertEqual(len(g.shots), 14)
        shot = g.shots[0]
        for _ in range(120):
            g.bullets()
        self.assertLess(shot.v.real, 0)
        self.assertAlmostEqual(shot.p.real, 640+430*math.sin(2.4)/1.2, delta=.01)

    def test_vesper(self):
        self.assertAlmostEqual(intercept(200+368j, 495+368j, 100).real, 660, delta=.1)
        g = Game()
        e = g.spawn(c.VESPER, p=200+368j)
        for _ in range(30):
            g.move_enemies()
        self.assertEqual(e.aim, g.p)
        g.p += 120j
        for _ in range(32):
            g.move_enemies()
        self.assertEqual((len(g.shots), g.shots[3].v, e.aim), (7, 460, 640+368j))

    def test_pulsar(self):
        g = Game()
        e = g.spawn(c.PULSAR, p=380+369j)
        for _ in range(122):
            g.move_enemies()
        self.assertEqual((len(g.shots), g.shots[0].v, abs(e.aim.imag-g.p.imag)), (18, 450, 140))
        self.assertTrue(all(abs(s.p-e.aim) >= 72 for s in g.shots))
        for _ in range(90):
            g.move_enemies()
        self.assertEqual((len(g.shots), g.shots[18].v), (63, -317.5j))
        g.cfg.simpson, g.cfg.n = False, 2
        g.midboss_attack(e)
        self.assertEqual(abs(g.shots[-1].v), 470)

    def test_campaign(self):
        for seed in (143, 144, 145):
            g = Game()
            g.start(0, 0, seed)
            frame = shops = events = bosses = 0
            elite = set()
            while g.mode not in (WON, LOST) and frame < 60*1250:
                if g.mode == PLAY:
                    if g.elite:
                        elite.add(g.sector)
                    a = frame*DT*.47
                    goal = 640+360j+complex(460*math.cos(a), 215*math.sin(a))
                    target = g.nearest(g.p)
                    g.tick(Input(goal-g.p, target.p if target else 640+360j, True, frame%346 < 122, frame%119 == 0))
                    frame += 1
                elif g.mode == REPORT:
                    bosses += 1
                    g.next_sector()
                elif g.mode == EVENT:
                    events += 1
                    g.choose(0)
                else:
                    self.assertIn(g.mode, (CHOICE, SHOP))
                    shops += g.mode == SHOP

                    def score(j):
                        i = g.offer[j]
                        if i in (c.HEAL, c.SHIELD, c.MULTI, c.LEECH, c.RAPID):
                            return 9
                        if i in (c.FORCE, c.ARMOR, c.PIERCE):
                            return 6
                        return -15 if c.BUFFS[i][3] == 5 else c.BUFFS[i][3]

                    pick = max(range(3), key=score)
                    g.choose(-1 if g.mode == SHOP and g.coins < price(g.offer[pick]) else pick)
            print(f"Seed {seed}: {frame/60:.1f}s, kills {g.kills}, level {g.level}, sectors cleared {g.profile.best}")
            self.assertEqual((g.mode, g.profile.best, shops, events, bosses, len(elite)), (WON, 3, 3, 3, 2, 3))
            self.assertTrue(900 <= frame/60 <= 1200)


if __name__ == "__main__":
    unittest.main()
