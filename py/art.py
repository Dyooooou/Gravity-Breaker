"""Pygame drawing at the same logical resolution as the Raylib build."""
from functools import lru_cache
from math import sin, cos, pi, tau, ceil
from random import Random
import pygame as pg

import content as c
from game import polar, unit, wall_points, LOCK_TIME, WAVE

INK, PANEL, PALE, MUTED, LINE = "#070b17", "#0f1729", "#f2f5f8", "#9ab0c8", "#32445d"
CYAN, ORANGE, GOLD, RED, VIOLET, BLUE = "#5ef9e1", "#ff854b", "#ffd266", "#ff516a", "#b68eff", "#71b1ff"
RARITY = ("#deecff", "#65f7b0", "#6cb6ff", "#cd8cff", "#ffcb51", "#ff586c")
SIZE = (1280, 720)


def xy(p):
    return round(p.real), round(p.imag)


def poly(screen, color, points, width=0):
    pg.draw.polygon(screen, color, [xy(p) for p in points], width)


def arc(screen, color, p, r, angle, span, width):
    if r > width:
        pg.draw.arc(screen, color, (p.real-r, p.imag-r, 2*r, 2*r), angle, angle+span, width)


@lru_cache(None)
def font(size, style):
    f = pg.font.Font("mono.ttf" if style == "mono" else None, size)
    if style == "display":
        f.set_italic(True)
        f.set_bold(True)
    return f


@lru_cache(360)
def lettering(s, size, color, style):
    return font(size, style).render(s, True, color)


def text(screen, s, x, y, size=18, color=PALE, style="mono", center=False):
    image = lettering(s, size, color, style)
    screen.blit(image, (x-image.get_width()//2 if center else x, y))
    return image.get_width()


def bar(screen, x, y, w, h, value, color):
    pg.draw.rect(screen, LINE, (x, y, w, h))
    pg.draw.rect(screen, color, (x, y, w*min(1, max(0, value)), h))


@lru_cache(64)
def halo(radius, color, strength):
    s = pg.Surface((radius*2, radius*2), pg.SRCALPHA)
    for i in range(24, 0, -1):
        pg.draw.circle(s, (*pg.Color(color)[:3], int(strength*(1-i/25))), (radius, radius), radius*i/24)
    return s


def glow(screen, p, r, color, strength=60):
    r = int(r)
    screen.blit(halo(r, color, strength), xy(p-complex(r, r)))


def ship(screen, p, direction, scale, hero, now):
    color = (CYAN, GOLD, VIOLET)[hero]
    glow(screen, p, 42*scale, color)
    for i in (-1, 1):
        def pt(x, y):
            return p+direction*scale*complex(x, y*i)
        w = (16, 21, 12)[hero]
        poly(screen, color, [pt(-9, 5), pt(-9, 11), pt(-27-4*sin(now*29), 9)])
        poly(screen, color, [pt(14, 0), pt(-19, w), pt(-10, 3)])
        poly(screen, PANEL, [pt(9, 3), pt(-15, w-3), pt(-7, 0)])
        poly(screen, PALE, [pt(6, 6), pt(-14, w), pt(-10, w-1)])
        poly(screen, BLUE if i > 0 else PALE, [pt(23, 0), pt(-12, 8), pt(-7, 0)])
        poly(screen, INK, [pt(10, 0), pt(-5, 5), pt(-7, 0)])
        poly(screen, color, [pt(5, 0), pt(-4, 3), pt(-6, 0)])
        if hero == 1:
            pg.draw.line(screen, PALE, xy(pt(-15, 16)), xy(pt(8, 9)), int(scale*3))
        if hero == 2:
            pg.draw.line(screen, VIOLET, xy(pt(-18, 12)), xy(pt(15, 6)), int(scale*2))


def enemy(screen, e, t, offset):
    p, r, k = e.p+offset, e.radius, e.kind
    color = PALE if e.flash > 0 else GOLD if e.elite else ORANGE if k in (1, 6) else VIOLET if k in (4, 7) else RED
    angle = t if k%2 == 0 else -t
    if e.flash <= 0 and not e.elite and c.FLANKER <= k < c.ARGUS:
        color = ("#ff69ca", GOLD, BLUE, "#65f7b0")[k-c.FLANKER]
    if e.flash <= 0 and k >= c.KEPLER:
        color = (ORANGE, VIOLET, BLUE)[k-c.KEPLER]
    sides = 3+(k-4 if k >= c.ARGUS else k)%5
    if k in (2, 6) and e.fire < .65:
        pg.draw.line(screen, RED, xy(p), xy(p+e.aim*1100), 2)
    if k == c.KEPLER and e.fire < .75:
        for j in range(14):
            point = p+polar(e.clock+e.fire+j*tau/14, r+16+32*e.fire)
            pg.draw.circle(screen, ORANGE, xy(point), 5, 2)
    if k == c.VESPER and e.fire <= LOCK_TIME:
        aim = e.aim+offset
        for j in range(-3, 4):
            tip = p+(aim-p)*polar(j*.14)
            pg.draw.line(screen, "#715ba3" if j else RED, xy(p), xy(tip), 1 if j else 2)
        pg.draw.circle(screen, RED, xy(aim), 14+32*e.fire, 2)
        for j in range(4):
            pg.draw.line(screen, PALE, xy(aim+polar(j*pi/2, 9)), xy(aim+polar(j*pi/2, 22)), 3)
    if k == c.PULSAR and e.fire <= 1:
        for point in wall_points(e):
            if abs(point-e.aim) >= 72:
                point += offset
                pg.draw.circle(screen, RED, xy(point), 8, 2)
                pg.draw.line(screen, RED, xy(point), xy(point+e.v*(10+34*(1-e.fire))), 2)
        for j in (-1, 1):
            edge = e.aim+offset+e.v*55j*j
            pg.draw.line(screen, "#266569", xy(edge), xy(edge+e.v*1400), 1)
            pg.draw.line(screen, CYAN, xy(edge), xy(edge+e.v*90), 3)
    glow(screen, p, r*2, color)
    if k == 5:
        pg.draw.circle(screen, "#85324b", xy(p), 76, 1)
    if e.elite or k >= c.ARGUS:
        for j in range(4):
            arc(screen, GOLD, p, r+9, angle+j*pi/2, 1, 3)
        pg.draw.circle(screen, color, xy(p), r+3, 1)
    points = []
    for j in range(sides):
        a = angle+j*tau/sides
        tip = p+polar(a, r*1.13)
        left = p+polar(a-.56, r*.68)
        poly(screen, color, [tip, left, p+polar(a+.56, r*.68)])
        poly(screen, PANEL, [tip, p, left])
        points.append(p+polar(a, r*.7))
    poly(screen, INK, points)
    poly(screen, color, points, 2)
    if k == c.MEDIC:
        for axis in (6, 6j):
            pg.draw.line(screen, color, xy(p-axis), xy(p+axis), 4)
    elif k == c.SPLITTER:
        for j in (-1, 1):
            pg.draw.circle(screen, color, xy(p+polar(angle, j*5)), 3.5)
    elif k == c.SALVO:
        for j in (-1, 0, 1):
            pg.draw.circle(screen, color, xy(p+polar(angle+j*tau/3, 5)), 2.5)
    elif k == c.FLANKER:
        for j in (-1, 1):
            pg.draw.line(screen, color, xy(p+polar(angle, 5)), xy(p+polar(angle+j*2.3, 6)), 3)
    else:
        pg.draw.circle(screen, color, xy(p), r*.29)
        pg.draw.circle(screen, PALE, xy(p), r*.13)
    if k >= c.ARGUS:
        for j in range(6):
            arc(screen, PALE, p, r*.51, j*pi/3-angle*1.57, .68, 3)
    elif e.hp < e.maximum:
        bar(screen, p.real-r, p.imag-r-8, 2*r, 2, e.hp/e.maximum, color)


@lru_cache(3)
def arena(sector):
    s = pg.Surface(SIZE)
    s.fill(INK)
    tint = (BLUE, VIOLET, ORANGE)[sector]
    center = 640+369j
    glow(s, center, 710, tint, 22)
    rng = Random(777)
    for _ in range(260):
        pg.draw.circle(s, LINE, (rng.randrange(1280), rng.randrange(720)), 1)
    for x in range(40, 1280, 40):
        pg.draw.line(s, "#172138", (x, 82), (x, 656))
    for y in range(90, 655, 40):
        pg.draw.line(s, "#172138", (28, y), (1252, y))
    for r in (160, 207, 254):
        pg.draw.circle(s, "#1b2941", xy(center), r, 2)
    for i in range(60):
        a = i*tau/60
        pg.draw.line(s, LINE, xy(center+polar(a, 215)), xy(center+polar(a, 230 if i%5 == 0 else 220)), 2)
    text(s, f"0{sector+1}", 640, 316, 142, "#1a2944", "display", True)
    pg.draw.rect(s, LINE, (28, 82, 1224, 574), 2)
    for x in range(38, 1252, 51):
        for y in (78, 657):
            pg.draw.rect(s, tint, (x, y, 24, 3))
    for i in range(4):
        p = complex(1252 if i%2 else 28, 82 if i < 2 else 656)
        pg.draw.line(s, tint, xy(p), xy(p+(-50 if i%2 else 50)), 4)
        pg.draw.line(s, tint, xy(p), xy(p+(48j if i < 2 else -48j)), 4)
    return s


def world(s, g, now):
    offset = polar(now*150, g.shake)
    s.fill(INK)
    s.blit(arena(g.sector), xy(offset))
    for i in range(8):
        arc(s, "#1b2941", 640+369j+offset, 260, i*pi/4+g.elapsed*.035, .42, 5)
    for center in g.field.centers:
        p, r = center+offset, g.field.radius
        glow(s, p, r, VIOLET, 148)
        pg.draw.circle(s, VIOLET, xy(p), r, 2)
        for i in range(9):
            arc(s, VIOLET, p, r*(1-(now*.6+i/9)%1), now*2.8+i*tau/3, 2.02, 2)
        pg.draw.circle(s, INK, xy(p), 28)
        pg.draw.circle(s, PALE, xy(p), 28, 2)
        arc(s, CYAN, p, 34, pi/2-g.charge*pi, g.charge*pi, 4)
    for e in g.enemies:
        enemy(s, e, g.elapsed, offset)
    for b in g.shots:
        color = RED if b.red else CYAN
        p = b.p+offset
        glow(s, p, b.radius*3, color, 130)
        pg.draw.line(s, color, xy(p), xy(p-unit(b.v)*(8 if b.red else 17)), b.radius+1)
        pg.draw.circle(s, color, xy(p), b.radius)
        pg.draw.circle(s, PALE, xy(p), b.radius*.53)
    for pos, v, start, life, size, kind in g.fx:
        age = g.elapsed-start
        if age >= life:
            continue
        t = 1-age/life
        p = pos+offset
        if kind == 4:
            pg.draw.line(s, CYAN, xy(p), xy(p+v), 3)
        elif kind == 3:
            pg.draw.circle(s, VIOLET, xy(p), size*(1-t*.9), max(1, round(4*t)))
        else:
            pg.draw.circle(s, (CYAN, ORANGE, VIOLET)[kind], xy(p+v*age), max(1, size*t))
    ship(s, g.p+offset, g.aim, 1, g.hero, now)
    if g.invuln > 0 or g.shield > 0:
        pg.draw.circle(s, PALE if g.invuln > 0 else BLUE, xy(g.p+offset), 26, 2)
    for p in g.satellites():
        pg.draw.circle(s, GOLD, xy(p+offset), 5)
    if g.hit > 0:
        pg.draw.rect(s, RED, (5, 72, 1270, 592), 6)


def hud(s, g, mouse):
    pg.draw.rect(s, INK, (0, 0, 1280, 71))
    text(s, f"{c.PILOTS[g.hero]}  /  {c.GUNS[g.gun]}", 30, 12, 19, CYAN)
    text(s, f"{ceil(g.hp)} / {int(g.maximum)} HP", 239, 13, 17)
    bar(s, 30, 39, 326, 9, g.hp/g.maximum, RED if g.hp < .3*g.maximum else CYAN)
    if g.shield_max():
        bar(s, 30, 53, 326, 4, g.shield/g.shield_max(), BLUE)
    text(s, f"0{g.sector+1}   /   {c.ZONES[g.sector]}", 640, 7, 27, PALE, "bold", True)
    if g.wave < 4:
        left = ceil(WAVE-g.time)
        text(s, f"WAVE  {g.wave+1}/4    {left//60:02}:{left%60:02}", 640, 37, 18, GOLD, center=True)
    else:
        e = g.enemies[0]
        text(s, c.FOES[e.kind], 640, 32, 18, RED, center=True)
        bar(s, 460, 56, 360, 6, e.hp/e.maximum, RED)
    text(s, f"LV {g.level:02}    KILLS {g.kills}   {g.coins} CR", 915, 13)
    bar(s, 915, 39, 335, 9, g.xp/g.need(), GOLD)
    pg.draw.rect(s, INK, (0, 666, 1280, 54))
    text(s, "SPACE  DASH", 28, 682, 17, MUTED)
    for i in range(g.dash_max()):
        pg.draw.rect(s, CYAN if i < g.dash else LINE, (149+i*21, 685, 15, 13))
    text(s, "RMB  WELL", 253, 682, 17, MUTED)
    charge = f"{g.stored():.1f} J" if g.field.centers else f"{g.cool:.1f} s" if g.cool > 0 else "READY"
    text(s, charge, 365, 682, 17, VIOLET if g.field.centers else CYAN)
    solver = "RK4" if g.cfg.rk4 or g.stack[c.PRECISION] else "EULER"
    method = "SIMPSON" if g.cfg.simpson or g.stack[c.INTEGRAL] else "TRAPEZOID"
    text(s, f"{solver}   /   {method}", 475, 682, 17, VIOLET)
    text(s, "F  AUTO ON" if g.auto else "F  AUTO OFF", 739, 682, 17, CYAN if g.auto else MUTED)
    text(s, "C  CODEX    N  LAB    ESC  PAUSE", 902, 682, 17, MUTED)
    if g.combo >= 3:
        text(s, f"x{g.combo} COMBO", 1100, 100, 22, GOLD)
    if g.message_time > 0:
        text(s, g.message, 640, 106, 31, CYAN, "bold", True)
    if g.elapsed < 8:
        text(s, "WASD to move   /   Left click to fire   /   Hold right click to charge. Release to detonate.", 640, 605, 17, center=True)
    pg.draw.circle(s, PALE, xy(mouse), 12, 2)
    for i in range(4):
        pg.draw.line(s, CYAN, xy(mouse+polar(i*pi/2, 9)), xy(mouse+polar(i*pi/2, 17)), 2)
