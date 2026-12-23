"""Launch with python py/main.py or call setup/frame from the browser."""
from array import array
from pathlib import Path
from time import perf_counter
import math
import os
import random
import sys

import pygame as pg
from art import SIZE
from game import Game, Input, Profile, DT, HOME, PLAY, PAUSE, CHOICE, SHOP, EVENT
from ui import UI

WEB = sys.platform == "emscripten"
if WEB:
    from js import window

SAVE = Path("gravity.sav")


def sounds():
    if not pg.mixer.get_init():
        return []
    sample_rate, _, channels = pg.mixer.get_init()
    data = []
    rng = random.Random(371)
    for i, (pitch, duration) in enumerate(zip((800, 150, 200, 510, 270, 400, 220), (.09, .48, .23, .21, .58, .14, .115))):
        wave = array('h')
        for j in range(int(sample_rate*duration)):
            t = j/sample_rate
            u = t/duration
            phase = math.tau*pitch*t*(1+(.5 if i in (3, 4) else -.46)*u)
            signal = math.sin(phase)+.4*math.sin(phase*1.5)
            if i in (1, 2, 6):
                signal += rng.uniform(-.8, .8)
            sample = int(signal*(1-u)**2*(1800 if i == 0 else 4100))
            wave.append(sample)
            if channels == 2:
                wave.append(sample)
        data.append(pg.mixer.Sound(buffer=wave))
    return data


class App:
    def __init__(self):
        if not WEB:
            os.chdir(Path(__file__).resolve().parent)
        pg.mixer.pre_init(44100, -16, 1, 512)
        pg.init()
        pg.display.set_caption("Gravity Breaker / Pygame")
        self.full = False
        self.window_size = SIZE
        if not WEB:
            w, h = pg.display.get_desktop_sizes()[0]
            if w < 1340 or h < 810:
                self.window_size = (1024, 576)
        self.window = pg.display.set_mode(self.window_size, 0 if WEB else pg.RESIZABLE)
        self.screen = self.window if WEB else pg.Surface(SIZE).convert()
        try:
            data = window.readProfile() if WEB else SAVE.read_text(encoding="ascii")
        except (OSError, UnicodeError):
            data = ""
        self.g = Game(Profile.decode(data))
        self.ui = UI(self.g, self.screen)
        self.sfx = sounds()
        self.accum = 0
        self.last = perf_counter()
        self.dash = False

    def save(self):
        data = self.g.profile.encode()
        try:
            if WEB:
                self.ui.save_error = not window.writeProfile(data)
            else:
                SAVE.write_text(data, encoding="ascii")
                self.ui.save_error = False
        except OSError:
            self.ui.save_error = True

    def frame(self):
        g, ui = self.g, self.ui
        now = perf_counter()
        dt = min(.1, now-self.last)
        self.last = now
        keys, click, wheel, blur = set(), False, 0, False
        for event in pg.event.get():
            if event.type == pg.QUIT:
                ui.running = False
            elif event.type == pg.WINDOWFOCUSLOST:
                blur = True
            elif event.type == pg.KEYDOWN:
                keys.add(event.key)
            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                click = True
            elif event.type == pg.MOUSEWHEEL:
                wheel += event.y
        if pg.K_F11 in keys and not WEB:
            if not self.full:
                self.window_size = self.window.get_size()
            self.full = not self.full
            self.window = pg.display.set_mode((0, 0), pg.FULLSCREEN) if self.full else pg.display.set_mode(self.window_size, pg.RESIZABLE)
        rect = self.screen.get_rect().fit(self.window.get_rect())
        x, y = pg.mouse.get_pos()
        mouse = complex((x-rect.x)*1280/max(1, rect.w), (y-rect.y)*720/max(1, rect.h))
        before = g.mode
        if before == PLAY and (blur or keys & {pg.K_ESCAPE, pg.K_p}):
            g.mode = PAUSE
            keys.clear()
            click = False
        elif before == PLAY and not keys & {pg.K_n, pg.K_c}:
            if pg.K_f in keys:
                g.auto = not g.auto
            self.dash |= pg.K_SPACE in keys
            held = pg.key.get_pressed()
            direction = complex(held[pg.K_d]-held[pg.K_a], held[pg.K_s]-held[pg.K_w])
            left, _, right = pg.mouse.get_pressed()
            self.accum += dt
            while self.accum >= DT and g.mode == PLAY:
                g.tick(Input(direction, mouse, left, right, self.dash))
                self.dash = False
                self.accum -= DT
            if g.mode != PLAY:
                ui.delay = .22
                keys.clear()
                click = False
        ui.render(dt, mouse, keys, click, wheel)
        if before != g.mode:
            self.accum, self.dash = 0, False
            pg.mouse.set_visible(g.mode != PLAY)
            if g.mode in (CHOICE, SHOP, EVENT):
                ui.delay = .22
            if before in (PLAY, CHOICE, SHOP):
                self.save()
        if not ui.muted:
            for i, sound in enumerate(self.sfx):
                if g.sounds & (1 << i):
                    sound.play()
        g.sounds = 0
        if not WEB:
            self.window.fill("black")
            if rect.size == SIZE:
                self.window.blit(self.screen, rect)
            else:
                self.window.blit(pg.transform.smoothscale(self.screen, rect.size), rect)
        pg.display.flip()
        if not ui.running:
            self.save()
            pg.quit()
            if WEB:
                window.exitGame()
        return ui.running


if __name__ == "__main__" and not WEB:
    app = App()
    clock = pg.time.Clock()
    while app.frame():
        clock.tick(60)
