import math
import random
from time import perf_counter
import pygame as pg

import content as c
from game import (HOME, LOADOUT, PLAY, CHOICE, SHOP, EVENT, PAUSE, CODEX, LAB,
                  REPORT, LOST, WON, price, polar, unit)
from art import (INK, PANEL, PALE, MUTED, LINE, CYAN, ORANGE, GOLD, RED, VIOLET,
                 RARITY, SIZE, xy, poly, arc, text, ship, world, hud)
from numeric import energy, trial


class UI:
    def __init__(self, game, screen):
        self.g, self.s = game, screen
        self.sky = pg.image.load("sky.png").convert()
        self.dim = self.sky.copy()
        veil = pg.Surface(SIZE)
        veil.fill(INK)
        veil.set_alpha(232)
        self.dim.blit(veil, (0, 0))
        self.page = self.hero = self.gun = self.back = 0
        self.delay = self.now = 0
        self.running, self.muted, self.save_error = True, False, False
        self.last_measure = -1
        self.costs = [0]*4
        rng = random.Random(493)
        self.stars = [(rng.random()*1280, rng.random()*720) for _ in range(80)]

    def label(self, s, x, y, size=18, color=PALE, style="mono", center=False):
        return text(self.s, s, x, y, size, color, style, center)

    def box(self, rect, border=LINE, fill=PANEL):
        pg.draw.rect(self.s, fill, rect)
        pg.draw.rect(self.s, border, rect, 1)
        return pg.Rect(rect).collidepoint(xy(self.mouse))

    def button(self, x, y, w, h, label, color=MUTED, primary=False):
        rect = (x, y, w, h)
        over = pg.Rect(rect).collidepoint(xy(self.mouse))
        edge = PALE if over else color
        self.box(rect, edge, edge if primary else LINE if over else PANEL)
        self.label(label, x+w//2, y+h//2-9, 24, INK if primary else edge, "bold", True)
        return over and self.click

    def heading(self, subtitle, title):
        self.s.blit(self.dim, (0, 0))
        self.label(subtitle, 65, 37, 18, CYAN)
        self.label(title, 62, 68, 52, PALE, "bold")
        pg.draw.line(self.s, LINE, (65, 128), (1215, 128))

    def badge(self, p, i, r, color):
        poly(self.s, color, [p+polar((j+.5)*math.pi/3, r) for j in range(6)], 2)
        cat = c.BUFFS[i][2]
        if cat in (c.GRAV, c.NUM):
            pg.draw.circle(self.s, color, xy(p), r*.36, 2)
            pg.draw.circle(self.s, color, xy(p), r*.14)
            for j in range(3):
                arc(self.s, color, p, r*.62, j*math.tau/3+self.now*.7, 1.05, 2)
        elif cat == c.DEF:
            poly(self.s, color, [p+z*r for z in (-.45-.35j, -.56j, .45-.35j, .62j)])
        else:
            for j in range(-1, 2):
                a = p+r*complex(.25*j, -.32+.17*abs(j))
                pg.draw.line(self.s, color, xy(a+r*(-.12+.58j)), xy(a+r*.12), 3)
            if cat == c.CURSE:
                pg.draw.line(self.s, color, xy(p-r*(.3+.36j)), xy(p+r*(.3+.36j)), 3)

    def open_panel(self, mode):
        self.back, self.g.mode, self.page = self.g.mode, mode, 0

    def home(self):
        self.s.blit(self.sky, (0, 0))
        for i, (x, y) in enumerate(self.stars):
            pg.draw.circle(self.s, MUTED, ((x+self.now*(8+i%5))%1280, y), 1)
        for i in range(3):
            p = 87+12*i+78j
            poly(self.s, ORANGE if i == 0 else CYAN, [p, p+7, p+22j, p-7+22j])
        self.label("ARUNA    /    ORBITAL DEFENSE", 132, 78, 19, CYAN)
        self.label("GRAVITY", 68, 144, 116, PALE, "display")
        self.label("BREAKER", 68, 241, 116, ORANGE, "display")
        self.label("Kendalikan gravitasi. Hancurkan tiga penjaga.", 81, 373, 27, PALE, "bold")
        self.label("ARENA ROGUELIKE    /    01 PEMAIN", 83, 416, 18, MUTED)
        for i, (p, scale) in enumerate(((765+508j, 2.45), (656+509j, .94), (735+595j, 1.13))):
            ship(self.s, p+7j*math.sin(self.now+i), unit(.86-.5j), scale, i, self.now)
        if self.button(81, 486, 310, 64, "MULAI MISI     [ENTER]", CYAN, True) or pg.K_RETURN in self.keys:
            self.g.mode = LOADOUT
        if self.button(81, 565, 148, 47, "Codex  [C]"):
            self.open_panel(CODEX)
        if self.button(243, 565, 148, 47, "Lab  [N]"):
            self.open_panel(LAB)
        p = self.g.profile
        self.label(f"REKOR   {p.best}/3 SEKTOR     {p.kills} KILL", 81, 661, 17, MUTED)
        self.label("M  AUDIO    F11  LAYAR PENUH    ESC  KELUAR", 744, 661, 17)
        if pg.K_ESCAPE in self.keys:
            self.running = False

    def loadout(self):
        self.heading("01    /    PERSIAPAN", "Pilih pilot dan senjata")
        best = self.g.profile.best
        for i in range(3):
            x = 65+i*388
            ok = best >= c.LOCKS[i]
            color = (CYAN, GOLD, VIOLET)[i] if ok else MUTED
            over = self.box((x, 155, 370, 180), color if self.hero == i else LINE)
            if ok and ((over and self.click) or pg.K_1+i in self.keys):
                self.hero = i
            self.label(f"0{i+1}", x+18, 170, 18, color)
            ship(self.s, complex(x+184, 214), unit(1-.23j), 1.74, i, self.now)
            self.label(c.PILOTS[i], x+185, 257, 32, color, "bold", True)
            self.label(c.TRAITS[i] if ok else f"Kalahkan {c.LOCKS[i]} bos", x+185, 297, 17, center=True)
        self.label("SENJATA    /    PANAH KIRI DAN KANAN", 65, 361, 18, MUTED)
        self.gun = (self.gun+(pg.K_RIGHT in self.keys)-(pg.K_LEFT in self.keys)) % (best+2)
        for i in range(5):
            x = 65+i*232
            ok = best >= c.LOCKS[i+3]
            if self.box((x, 396, 218, 90), CYAN if self.gun == i else LINE) and self.click and ok:
                self.gun = i
            self.label(c.GUNS[i], x+109, 410, 28, PALE if ok else MUTED, "bold", True)
            self.label(c.GUNINFO[i] if ok else f"Kalahkan {c.LOCKS[i+3]} bos", x+109, 447, 17, CYAN if ok else MUTED, center=True)
        self.label("WASD   Bergerak       KLIK KIRI   Tembak       SPASI   Dash       F   Tembak otomatis", 65, 518)
        self.label("Tahan klik kanan untuk menarik musuh. Lepas untuk meledak atau tunggu 2 detik.", 65, 550, 18, VIOLET)
        if self.button(65, 610, 212, 56, "Kembali  [Esc]") or pg.K_ESCAPE in self.keys:
            self.g.mode = HOME
        if self.button(883, 610, 332, 56, "Luncurkan   [Enter]", CYAN, True) or pg.K_RETURN in self.keys:
            self.g.start(self.hero, self.gun, random.randint(1, 2000000000))

    def choices(self):
        g = self.g
        shop, event = g.mode == SHOP, g.mode == EVENT
        self.heading(f"SEKTOR 0{g.sector+1}     /     LV {g.level:02}     /     {g.coins} CR     /     {math.ceil(g.hp)} HP",
                     "Bengkel orbit" if shop else "Kapsul darurat" if event else "Pilih satu penguat")
        for i, item in enumerate((c.REPAIR, c.PACT, c.COIN) if event else g.offer):
            x = 65+i*388
            name, desc, cat, tier, _ = c.BUFFS[item]
            color = RARITY[tier]
            enabled = g.coins >= price(item) if shop else not event or i != 1 or g.hp > 20
            if event:
                name = ("Perbaikan", "Transfusi", "Salvage")[i]
                desc = ("Pulihkan 45 HP", "Tukar 20 HP untuk pilihan buff", "Ambil 50 kredit")[i]
            over = pg.Rect(x, 174, 370, 365).collidepoint(xy(self.mouse))
            self.box((x, 174, 370, 365), color if over else LINE, "#202c40" if over else PANEL)
            pg.draw.rect(self.s, color, (x, 174, 370, 4))
            self.label("EVENT" if event else c.TIERS[tier], x+22, 198, 18, color)
            self.label(f"[ {i+1} ]", x+293, 198, 17)
            self.badge(complex(x+185, 290), item, 50, color)
            self.label(name, x+185, 359, 30, PALE, "bold", True)
            self.label(desc, x+185, 403, 19, MUTED, "bold", True)
            label = f"{price(item)} CR" if shop else "PILIH" if enabled else "HP KURANG"
            if not event:
                self.label(f"{c.CATEGORIES[cat]}   /   Lv {g.stack[item]+1}", x+185, 446, 17, color, center=True)
                if not shop and not g.stack[item]:
                    for j, recipe in enumerate(c.EVOS):
                        if item in recipe[2:] and g.synergy(j):
                            label = f"{recipe[0]}  {g.synergy(j)+1}/3"
            self.label(label, x+185, 493, 18, color if enabled else RED, center=True)
            if self.delay <= 0 and enabled and ((self.click and over) or pg.K_1+i in self.keys):
                g.choose(i)
                return
        self.label("Beli satu atau lewati." if shop else "Tekan 1, 2, 3 atau klik kartu.", 65, 591, 20, MUTED)
        if g.mode == CHOICE:
            if self.button(890, 585, 320, 53, f"Acak ulang   {g.cost()} CR   [R]", GOLD if g.coins >= g.cost() else MUTED) or pg.K_r in self.keys:
                if self.delay <= 0:
                    g.reroll()
                    self.delay = .2
        if shop and (self.button(970, 585, 240, 53, "Lewati   [Esc]") or pg.K_ESCAPE in self.keys):
            g.choose(-1)
        if not event:
            self.label("C   Buka Codex untuk melihat kombinasi evolusi", 65, 635, 17, CYAN)

    def codex(self):
        g = self.g
        self.heading("ARSIP    /    A & D UNTUK BERPINDAH", "Evolusi rahasia" if self.page == 4 else "Buff Codex")
        for i in range(5):
            name = "Evolusi" if i == 4 else f"{10*i+1}-{10*i+10}"
            if self.button(681+i*107, 65, 97, 39, name, CYAN if i == self.page else MUTED, i == self.page):
                self.page = i
        if self.keys & {pg.K_d, pg.K_RIGHT} or self.wheel < 0:
            self.page = (self.page+1)%5
        elif self.keys & {pg.K_a, pg.K_LEFT} or self.wheel > 0:
            self.page = (self.page-1)%5
        if self.page < 4:
            for i in range(10):
                x, y, item = 65+580*(i//5), 148+90*(i%5), self.page*10+i
                name, desc, cat, tier, _ = c.BUFFS[item]
                color = RARITY[tier]
                self.box((x, y, 567, 82))
                self.badge(complex(x+44, y+41), item, 25, color)
                self.label(name, x+87, y+7, 24, color, "bold")
                self.label(f"{c.TIERS[tier]}  /  {c.CATEGORIES[cat]}", x+87, y+34, 14, MUTED)
                self.label(desc, x+87, y+54, 19, PALE, "bold")
                status = "DIDAPAT" if g.profile.seen & (1 << item) else "--"
                if self.back != HOME and g.stack[item]:
                    status = f"LV {g.stack[item]}"
                self.label("TERKUNCI" if g.locked(item) else status, x+460, y+11, 16, RED if g.locked(item) else CYAN)
        else:
            for i, (name, desc, *items) in enumerate(c.EVOS):
                x, y = 65+580*(i//4), 148+113*(i%4)
                self.box((x, y, 567, 104))
                self.label(name, x+17, y+8, 25, GOLD if g.profile.evolutions & (1 << i) else PALE, "bold")
                self.label(desc, x+17, y+38, 20, MUTED, "bold")
                xx = x+17
                for item in items:
                    xx += self.label(c.BUFFS[item][0], xx, y+71, 15, CYAN if self.back != HOME and g.stack[item] else VIOLET)+20
        if self.button(65, 623, 210, 51, "Kembali  [Esc]") or self.keys & {pg.K_ESCAPE, pg.K_c}:
            g.mode = self.back
        self.label("Biru muda = dimiliki saat ini    /    Emas pada judul evolusi = pernah aktif", 392, 640, 17, MUTED)

    def lab(self):
        g, cfg = self.g, self.g.cfg
        if self.now-self.last_measure >= 1:
            for i in range(4):
                begin = perf_counter()
                for _ in range(256):
                    trial(60*(1+i%2), i >= 2)
                self.costs[i] = (perf_counter()-begin)*1e6/256
            self.last_measure = self.now
        self.heading("KOMPUTASI NUMERIK    /    UJI ACUAN TANPA BUFF", "Laboratorium")
        for j, color in enumerate((VIOLET, CYAN)):
            x = 65+j*585
            self.box((x, 155, 565, 380))
            self.label("07   Lintasan peluru" if j else "05   Energi medan", x+22, 175, 31, color, "bold")
            self.label("x'' = -16x    x(0) = 50 px    v(0) = 0" if j else "P(t) = 8 + 6t^2 W     D = 3E", x+22, 218)
            self.label("Acuan 1 s    50 cos(4) = -32.6822 px" if j else "Acuan 2 s    E = 8T + 2T^3 = 32 J", x+22, 248, 17, MUTED)
            self.label("Metode    h (s)    x (px)     Galat     us/uji" if j else "Metode     n       E (J)      Damage", x+22, 293, 17, color)
            for i in range(4):
                high, n = i >= 2, (2, 4)[i%2]
                if j:
                    v = trial(n*30, high)
                    row = f"{'RK4' if high else 'Euler':8}  1/{30*n:<5}  {v:9.5f}   {abs(v-50*math.cos(4)):.6f}  {self.costs[i]:6.2f}"
                else:
                    v = energy(2, n, high)
                    row = f"{'Simpson' if high else 'Trapesium':10} {n}       {v:5.2f}      {3*v:5.2f}"
                self.label(row, x+22, 327+31*i, 17)
            method = ("RK4   [R]" if cfg.rk4 else "Euler   [R]") if j else ("Simpson   [T]" if cfg.simpson else "Trapesium   [T]")
            if self.button(x+22, 465, 257, 46, method, color) or (pg.K_r if j else pg.K_t) in self.keys:
                if j:
                    cfg.rk4 = not cfg.rk4
                else:
                    cfg.simpson = not cfg.simpson
            step = f"1/{120 if cfg.fine else 60} s   [H]" if j else f"n = {cfg.n}   [I]"
            if self.button(x+299, 465, 244, 46, step, color) or (pg.K_h if j else pg.K_i) in self.keys:
                if j:
                    cfg.fine = not cfg.fine
                else:
                    cfg.n = 6-cfg.n
            if self.back != HOME and g.stack[c.PRECISION if j else c.INTEGRAL]:
                self.label("Precision Core mengunci RK4" if j else "Integral Reactor mengunci Simpson", x+23, 514, 15, GOLD)
        self.label("Tombol di atas mengubah simulasi. Fine Mesh menggandakan n, Adaptive Clock membagi h di medan.", 65, 554, 18, MUTED)
        if self.back != HOME:
            self.label(f"Ledakan terakhir   {g.last_energy:.2f} J   /   {g.last_damage:.2f} damage per inti    /    {g.kills} kill", 65, 586, 18, CYAN)
        if self.button(65, 630, 211, 48, "Kembali  [Esc]") or self.keys & {pg.K_ESCAPE, pg.K_n}:
            g.mode = self.back

    def summary(self):
        g = self.g
        pause, report = g.mode == PAUSE, g.mode == REPORT
        title = {PAUSE: c.ZONES[g.sector], REPORT: "Penjaga dikalahkan", WON: "Stasiun terselamatkan", LOST: "Sinyal terputus"}
        self.heading("MISI DIJEDA" if pause else "LAPORAN SEKTOR" if report else "LAPORAN AKHIR", title[g.mode])
        t = int(g.elapsed)
        self.label(f"{c.PILOTS[g.hero]}  /  {c.GUNS[g.gun]}    {t//60:02}:{t%60:02}    {g.kills} KILL    LV {g.level}    KOMBO x{g.peak}    {g.coins} CR", 65, 162, 22)
        self.label("PENGUAT AKTIF", 65, 219, 19, CYAN)
        items = [i for i in range(40) if g.stack[i]]
        for n, i in enumerate(items):
            self.label(f"{c.BUFFS[i][0]} x{g.stack[i]}", 65+n//10*285, 251+n%10*23, 17, RARITY[c.BUFFS[i][3]])
        if not items:
            self.label("Kalahkan musuh untuk mengumpulkan EXP.", 65, 250, 22, MUTED, "bold")
        if pause:
            self.label("WASD gerak    Spasi dash    F tembak otomatis    M audio    F11 layar penuh", 65, 490)
            self.label("Klik kiri untuk menembak. Tahan kanan untuk menarik, lepas untuk meledakkan medan.", 65, 521, 18, MUTED)
        else:
            self.label(f"Rekor {g.profile.best}/3 sektor   /   {g.profile.kills} kill total   /   Progres tersimpan antarmisi", 65, 490)
            unlock = ("Atlas, Lance, Chain Arc, Void Crown", "Vortex, Redline, Seeker", "Nyx, Nova")[g.sector]
            self.label("Penguat direset saat misi baru." if g.mode == LOST else "Terbuka    "+unlock, 65, 525, 18, GOLD)
        action = "Lanjut" if pause else "Sektor baru" if report else "Main lagi"
        if self.button(65, 600, 312, 59, action+"  [Enter]", CYAN, True) or pg.K_RETURN in self.keys:
            if report:
                g.next_sector()
            else:
                g.mode = PLAY if pause else LOADOUT
            return
        if self.button(405, 600, 204, 59, "Codex  [C]"):
            self.open_panel(CODEX)
        if self.button(627, 600, 204, 59, "Lab  [N]"):
            self.open_panel(LAB)
        if self.button(963, 600, 250, 59, "Akhiri misi" if pause else "Menu utama"):
            g.mode = LOST if pause else HOME
        if pg.K_ESCAPE in self.keys and not report:
            g.mode = PLAY if pause else HOME

    def render(self, dt, mouse, keys, click, wheel):
        g = self.g
        self.now += dt
        self.delay -= dt
        self.mouse, self.keys, self.click, self.wheel = mouse, keys, click, wheel
        if pg.K_m in keys:
            self.muted = not self.muted
        if g.mode not in (LOADOUT, CODEX, LAB) and keys & {pg.K_c, pg.K_n}:
            self.open_panel(CODEX if pg.K_c in keys else LAB)
            self.keys = set()
        if g.mode == PLAY:
            world(self.s, g, self.now)
            hud(self.s, g, mouse)
        elif g.mode == HOME:
            self.home()
        elif g.mode == LOADOUT:
            self.loadout()
        elif g.mode in (CHOICE, EVENT, SHOP):
            self.choices()
        elif g.mode == CODEX:
            self.codex()
        elif g.mode == LAB:
            self.lab()
        else:
            self.summary()
        if self.muted:
            self.label("OFF" if g.mode == PLAY else "M  /  AUDIO OFF", 1218 if g.mode == PLAY else 1072, 13, 15, MUTED)
        if self.save_error:
            self.label("Gagal menyimpan progres", 640, 64, 16, RED, center=True)
