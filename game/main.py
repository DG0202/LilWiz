#!/usr/bin/env python3
"""Aventura de plataforma feita com PyGame."""
import array
import math
import os
import random
import sys

import pygame

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")

TILE = 16
VW, VH = 288, 208
FPS = 60

# Física do jogador
SPEED = 65.0                      
JUMP_VELOCITY = -300.0            
GRAVITY = 980.0                   
FALL_GRAVITY_MULTIPLIER = 0.5     
MAX_FALL_SPEED = 200.0            
RUN_MULT = 1.6
JUMP_CUT_VELOCITY = -110.0        
COYOTE_TIME = 0.08
JUMP_BUFFER = 0.10

SOLID = set("GPB?MU")
LEVEL_W = 140
GROUND_ROW = 11
TIME_LIMIT = 300

DIGITS = {
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
    "+": ["000", "010", "111", "010", "000"],
}
QMARK = [" XXX ", "X   X", "    X", "   X ", "  X  ", "     ", "  X  "]


def pixel_text(surf, text, x, y, color=(255, 255, 255)):
    cx = x
    for ch in text:
        pat = DIGITS.get(ch)
        if not pat:
            continue
        for ry, row in enumerate(pat):
            for rx, v in enumerate(row):
                if v == "1":
                    surf.set_at((cx + rx + 1, y + ry + 1), (0, 0, 0))
        for ry, row in enumerate(pat):
            for rx, v in enumerate(row):
                if v == "1":
                    surf.set_at((cx + rx, y + ry), color)
        cx += 4

def load(name):
    return pygame.image.load(os.path.join(ASSETS, name + ".png")).convert_alpha()


def split(sheet, w, h=None):
    h = h or sheet.get_height()
    return [sheet.subsurface((x, 0, w, h)).copy() for x in range(0, sheet.get_width(), w)]


def union_rect(frames):
    r = frames[0].get_bounding_rect()
    for f in frames[1:]:
        r = r.union(f.get_bounding_rect())
    return r


class Assets:
    def __init__(self):
        self.wiz_idle = split(load("wiz_idle"), 32)
        self.wiz_run = split(load("wiz_run"), 32)
        self.wiz_jump = split(load("wiz_jump"), 32)
        self.wiz_fall = split(load("wiz_fall"), 32)
        self.wiz_duck = split(load("wiz_duck"), 32)
        self.wiz_hurt = split(load("wiz_hurt"), 32)
        self.wiz_cast = split(load("wiz_cast"), 32)
        self.wiz_cast_air = split(load("wiz_cast_air"), 32)
        self.orb = split(load("orb"), 32)
        self.chomp_walk = split(load("chomp_walk"), 32)
        self.chomp_hurt = split(load("chomp_hurt"), 32)[0]
        self.worm_move = split(load("worm_move"), 32)
        self.worm_hurt = split(load("worm_hurt"), 32)[0]
        pack = os.path.join(BASE, "Sprite Pack 5")
        self.bigred = split(pygame.image.load(os.path.join(pack, "3 - Big Red", "Running_(32 x 32).png")).convert_alpha(), 32)
        self.bigred_hurt = split(pygame.image.load(os.path.join(pack, "3 - Big Red", "Hurt_(32 x 32).png")).convert_alpha(), 32)[0]
        self.fire = split(pygame.image.load(os.path.join(pack, "9 - Wispy Fire", "Idle_Flicker_(32 x 32).png")).convert_alpha(), 32)
        self.fire_hurt = split(pygame.image.load(os.path.join(pack, "9 - Wispy Fire", "Death_(32 x 32).png")).convert_alpha(), 32)[0]
        self.orc = split(pygame.image.load(os.path.join(pack, "8 - Orc", "Walking_(64 x 32).png")).convert_alpha(), 64)
        self.orc_hurt = split(pygame.image.load(os.path.join(pack, "8 - Orc", "Hurt_(64 x 32).png")).convert_alpha(), 64)[0]
        self.grizzly = split(pygame.image.load(os.path.join(pack, "7 - Grizzly", "Walking_(48 x 32).png")).convert_alpha(), 48)
        self.grizzly_hurt = split(pygame.image.load(os.path.join(pack, "7 - Grizzly", "Idle_(48 x 32).png")).convert_alpha(), 48)[0]
        self.moe = split(pygame.image.load(os.path.join(pack, "5 - Moe Scotty", "Flying_(32 x 32).png")).convert_alpha(), 32)
        self.moe_hurt = split(pygame.image.load(os.path.join(pack, "5 - Moe Scotty", "Hurt_(32 x 32).png")).convert_alpha(), 32)[0]
        seasonal = os.path.join(BASE, "Seasonal Tilesets")
        self.seasonal_bg = {
            1: pygame.image.load(os.path.join(seasonal, "2 - Autumn Forest", "Background parts", "_Complete_static_BG_(288 x 208).png")).convert_alpha(),
            2: pygame.image.load(os.path.join(seasonal, "4 - Winter World", "Background parts", "_Complete_static_BG_(288 x 208).png")).convert_alpha(),
        }
        self.seasonal_terrain = {
            1: pygame.image.load(os.path.join(seasonal, "2 - Autumn Forest", "Terrain (16 x 16).png")).convert_alpha(),
            2: pygame.image.load(os.path.join(seasonal, "4 - Winter World", "Terrain (16 x 16).png")).convert_alpha(),
        }
        self.seasonal_entities = {
            1: pygame.image.load(os.path.join(seasonal, "2 - Autumn Forest", "Autumn_entities (16 x 16).png")).convert_alpha(),
            2: pygame.image.load(os.path.join(seasonal, "4 - Winter World", "Winter_entities (16 x 16).png")).convert_alpha(),
        }
        self.terrain = load("terrain")
        self.blocks = load("blocks")
        self.water = split(load("water"), 16)
        self.lava = split(load("lava"), 16)
        self.house_closed = load("house_closed")
        self.house_open = load("house_open")
        for n in ("bg_sky", "bg_hills", "bg_clouds1", "bg_clouds2", "bg_foreground"):
            setattr(self, n, load(n))
        self.decor = {n: load(n) for n in
                      ("tree_round", "tree_pine", "tree_flower", "bush", "sign", "fence", "fence2")}
        m = load("mushroom")
        bb = m.get_bounding_rect()
        m = m.subsurface(bb).copy()
        # Ajusta dentro de 20x20 sem distorcer nem cortar o sprite.
        scale = min(20 / m.get_width(), 20 / m.get_height())
        size = (max(1, round(m.get_width() * scale)), max(1, round(m.get_height() * scale)))
        self.mushroom = pygame.transform.smoothscale(m, size)
        # Gemas
        tints = [((120, 60, 0), (255, 240, 110)), ((0, 70, 120), (140, 250, 255)),
                 ((120, 20, 80), (255, 170, 230)), ((10, 90, 40), (170, 255, 150))]
        self.gems = [self.recolor(self.blocks.subsurface((80 + 8 * (i % 2), 16 + 8 * (i // 2), 8, 8)).copy(), *tints[i])
                     for i in range(4)]
        # Blocos
        self.brick = self.tile(self.blocks, 1, 1)
        self.stone = self.tile(self.blocks, 3, 1)
        q = self.tile(self.blocks, 9, 1).copy()
        for ry, row in enumerate(QMARK):
            for rx, v in enumerate(row):
                if v == "X":
                    q.set_at((5 + rx, 4 + ry + 1), (80, 40, 100))
                    q.set_at((5 + rx, 4 + ry), (255, 232, 120))
        self.qblock = q

    @staticmethod
    def recolor(img, dark, light):
        """Troca a paleta do sprite por um degradê dark->light (pela luminosidade)."""
        out = img.copy()
        for x in range(out.get_width()):
            for y in range(out.get_height()):
                r, g, b, a = out.get_at((x, y))
                if a == 0:
                    continue
                l = (0.3 * r + 0.59 * g + 0.11 * b) / 255.0
                k = max(0.0, min(1.0, (l - 0.15) / 0.7))
                out.set_at((x, y), (int(dark[0] + (light[0] - dark[0]) * k),
                                    int(dark[1] + (light[1] - dark[1]) * k),
                                    int(dark[2] + (light[2] - dark[2]) * k), a))
        return out

    @staticmethod
    def tile(sheet, c, r):
        return sheet.subsurface((c * TILE, r * TILE, TILE, TILE))

class Sfx:
    def __init__(self):
        self.ok = False
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(44100, -16, 1, 512)
            freq, fmt, ch = pygame.mixer.get_init()
            if fmt != -16:
                return
            self.rate, self.ch = freq, ch
            self.ok = True
            T = self.tone
            self.sounds = {
                "jump": T([(300, 620, .16)], .18),
                "coin": T([(988, 988, .06), (1319, 1319, .18)], .2),
                "stomp": T([(220, 90, .12)], .3, "tri"),
                "bump": T([(140, 100, .07)], .3, "tri"),
                "appear": T([(300, 700, .08), (400, 900, .08), (500, 1100, .1)], .18),
                "power": T([(523, 523, .07), (659, 659, .07), (784, 784, .07), (1047, 1047, .16)], .2),
                "shoot": T([(900, 400, .1)], .15),
                "hurt": T([(400, 120, .3)], .22),
                "die": T([(500, 400, .12), (380, 300, .12), (300, 120, .35)], .22),
                "win": T([(523, 523, .12), (659, 659, .12), (784, 784, .12), (1047, 1047, .35)], .2),
                "check": T([(660, 660, .08), (880, 880, .16)], .18),
            }
        except Exception:
            self.ok = False

    def tone(self, parts, vol, wave="square"):
        buf = array.array("h")
        phase = 0.0
        for f0, f1, dur in parts:
            n = int(self.rate * dur)
            for i in range(n):
                t = i / max(1, n)
                phase += (f0 + (f1 - f0) * t) / self.rate
                if wave == "square":
                    s = 1.0 if (phase % 1.0) < 0.5 else -1.0
                else:
                    s = 4 * abs((phase % 1.0) - 0.5) - 1
                env = min(1.0, (n - i) / (self.rate * 0.02)) * (1 - 0.4 * t)
                v = int(32767 * vol * s * env)
                for _ in range(self.ch):
                    buf.append(v)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def play(self, name):
        if self.ok and name in self.sounds:
            self.sounds[name].play()

class Anim:
    def __init__(self, frames, durs, loop=True):
        self.frames = frames
        self.durs = durs if isinstance(durs, (list, tuple)) else [durs] * len(frames)
        self.loop = loop
        self.t = 0.0
        self.i = 0

    def reset(self):
        self.t = 0.0
        self.i = 0

    def update(self, dt):
        self.t += dt
        while self.t >= self.durs[self.i]:
            if self.i + 1 < len(self.frames):
                self.t -= self.durs[self.i]
                self.i += 1
            elif self.loop:
                self.t -= self.durs[self.i]
                self.i = 0
            else:
                self.t = self.durs[self.i]
                break

    @property
    def image(self):
        return self.frames[self.i]

def step_physics(o, level, dt):
    o.x += o.vx * dt
    o.hit_wall = False
    hits = level.tiles_overlapping(o.x, o.y, o.w, o.h)
    if hits:
        if o.vx > 0:
            o.x = min(c for c, r in hits) * TILE - o.w
        elif o.vx < 0:
            o.x = (max(c for c, r in hits) + 1) * TILE
        o.hit_wall = True
    o.y += o.vy * dt
    o.on_floor = False
    o.bumped = None
    hits = level.tiles_overlapping(o.x, o.y, o.w, o.h)
    if hits:
        if o.vy > 0:
            o.y = min(r for c, r in hits) * TILE - o.h
            o.on_floor = True
            o.vy = 0.0
        elif o.vy < 0:
            row = max(r for c, r in hits)
            o.y = (row + 1) * TILE
            o.bumped = [(c, r) for c, r in hits if r == row]
            o.vy = 0.0
    # Mantém o contato com o chão quando os pés encostam exatamente no tile.
    if not o.on_floor and o.vy >= 0:
        support = level.tiles_overlapping(o.x, o.y + 0.5, o.w, o.h)
        if support:
            top = min(r for c, r in support) * TILE
            if o.y + o.h <= top + 1:
                o.y = top - o.h
                o.vy = 0.0
                o.on_floor = True


class Body:
    x = y = vx = vy = 0.0
    w = h = 8
    on_floor = False
    hit_wall = False
    bumped = None

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

class Level:
    PALETTES = ((255, 255, 255), (185, 225, 255), (225, 190, 255), (255, 215, 165), (205, 245, 235), (220, 235, 255))

    def __init__(self, A, stage=0):
        self.stage = stage % 3
        self.A = A
        self.grid = {}
        self.hazards = {}
        self.gems = []
        self.enemy_spawns = []
        self.decor = []
        self.bumps = {}
        self.house_col = 125
        self.checkpoint_col = 60
        self.build()
        self.blocks = [k for k, v in self.grid.items() if v in "B?MU"]
        self.static = self.render_static()

    def build(self):
        g = self.grid

        def ground(c0, c1, top=GROUND_ROW):
            for c in range(c0, c1 + 1):
                for r in range(top, 13):
                    g[(c, r)] = "G"

        def hazard(c0, c1, kind):
            for c in range(c0, c1 + 1):
                self.hazards[c] = kind
                # Remove o piso sob o perigo para permitir a queda.
                for r in range(GROUND_ROW, 13):
                    if g.get((c, r)) == "G":
                        del g[(c, r)]

        def plat(c0, c1, r):
            for c in range(c0, c1 + 1):
                g[(c, r)] = "P"

        def gem(c, r):
            self.gems.append([c * TILE + 8, r * TILE + 8, (c + r) % 4, False])

        def gems(c0, c1, r):
            for c in range(c0, c1 + 1):
                gem(c, r)

        def enemy(kind, c):
            self.enemy_spawns.append((kind, c))

        ground(0, 27)
        hazard(28, 30, "W")
        ground(31, 52)
        ground(40, 43, top=10)
        ground(41, 42, top=9)
        hazard(53, 56, "W")
        plat(54, 55, 9)
        ground(57, 82)
        hazard(83, 85, "L")
        ground(86, 99)
        for i, top in enumerate((10, 9, 8, 7)):
            ground(96 + i, 96 + i, top=top)
        hazard(100, 102, "L")
        ground(103, LEVEL_W - 1)

        plat(33, 36, 8)
        plat(46, 49, 7)
        plat(62, 64, 8)
        plat(88, 91, 7)
        plat(105, 108, 8)
        plat(110, 113, 6)

        for c, ch in ((10, "?"), (12, "B"), (13, "M"), (14, "B"),
                      (21, "?"), (23, "?"),
                      (66, "?"), (67, "B"), (68, "M"), (69, "B"), (70, "?"),
                      (118, "?"), (119, "M"), (120, "?")):
            g[(c, 8)] = ch
        g[(22, 4)] = "?"

        gems(16, 19, 9)
        gem(28, 8); gem(29, 7); gem(30, 8)
        gems(33, 36, 7)
        gems(46, 49, 6)
        gems(50, 52, 9)
        gem(53, 7); gem(54, 6); gem(55, 6); gem(56, 7)
        gems(62, 64, 7)
        gems(73, 76, 9)
        gem(83, 8); gem(84, 7); gem(85, 8)
        gems(88, 91, 6)
        gem(100, 4); gem(101, 3); gem(102, 4)
        gems(105, 108, 7)
        gems(110, 113, 5)
        gems(114, 117, 9)

        for c in (19, 34, 48, 64, 74, 90, 107, 116):
            enemy("chomp", c)
        for c in (24, 45, 71, 93, 114):
            enemy("worm", c)

        if self.stage == 1:
            self.enemy_spawns = []
            kinds = ("bigred", "fire", "moe", "chomp")
            for i, c in enumerate((18, 35, 48, 64, 78, 91, 108, 116)):
                enemy(kinds[i % len(kinds)], c)
            hazard(28, 30, "W")
            hazard(83, 85, "L")
        elif self.stage == 2:
            self.enemy_spawns = []
            kinds = ("orc", "grizzly", "moe", "worm")
            for i, c in enumerate((18, 35, 48, 64, 78, 91, 108, 116)):
                enemy(kinds[i % len(kinds)], c)
            hazard(28, 30, "L")
            hazard(53, 56, "W")
            hazard(100, 102, "L")

        # Decoração
        rng = random.Random(11)
        c = 2
        names = ["tree_round", "tree_pine", "tree_flower", "bush", "fence", "bush", "fence2",
                 "tree_round", "tree_pine"]
        while c < LEVEL_W - 3:
            tops = {self.ground_top(c + d) for d in (-1, 0, 1)}
            if (len(tops) == 1 and None not in tops and abs(c - self.checkpoint_col) > 3
                    and not (self.house_col - 3 <= c <= self.house_col + 9)):
                self.decor.append((rng.choice(names), c))
            c += rng.randint(3, 6)
        self.decor.append(("sign", self.checkpoint_col))

    def tint(self, image):
        color = self.PALETTES[self.stage]
        if color == (255, 255, 255):
            return image
        result = image.copy()
        result.fill((*color, 255), special_flags=pygame.BLEND_RGBA_MULT)
        return result

    def ground_top(self, c):
        for r in range(13):
            if self.grid.get((c, r)) == "G":
                return r
        return None

    def solid_at(self, c, r):
        return self.grid.get((c, r)) in SOLID

    def tiles_overlapping(self, x, y, w, h):
        c0 = int(math.floor(x / TILE))
        c1 = int(math.floor((x + w - 0.001) / TILE))
        r0 = int(math.floor(y / TILE))
        r1 = int(math.floor((y + h - 0.001) / TILE))
        return [(c, r) for c in range(c0, c1 + 1) for r in range(r0, r1 + 1) if self.solid_at(c, r)]

    def render_static(self):
        A, g = self.A, self.grid
        surf = pygame.Surface((LEVEL_W * TILE, VH), pygame.SRCALPHA)
        for name, c in self.decor:
            top = self.ground_top(c)
            if self.stage in A.seasonal_entities and name.startswith("tree"):
                sheet = A.seasonal_entities[self.stage]
                # Árvores sazonais completas, recortadas em células do tileset.
                tree = sheet.subsurface((16, 16, 32, 48)).copy()
                surf.blit(tree, (c * TILE - 8, top * TILE - tree.get_height() + 1))
            else:
                img = self.tint(A.decor[name])
                surf.blit(img, (c * TILE + 8 - img.get_width() // 2, top * TILE - img.get_height() + 1))
        terrain_source = A.seasonal_terrain.get(self.stage, A.terrain)
        terrain = self.tint(terrain_source)
        T = lambda c, r: A.tile(terrain, c, r)
        for (c, r), ch in g.items():
            if ch == "G":
                above = g.get((c, r - 1)) == "G"
                left = g.get((c - 1, r)) == "G" or c == 0
                right = g.get((c + 1, r)) == "G" or c == LEVEL_W - 1
                col = 4
                if not left and right:
                    col = 3
                elif left and not right:
                    col = 5
                surf.blit(T(col, 2 if above else 1), (c * TILE, r * TILE))
            elif ch == "P":
                l = g.get((c - 1, r)) == "P"
                rr = g.get((c + 1, r)) == "P"
                if not l and not rr:
                    t = T(15, 3)
                elif not l:
                    t = T(9, 3)
                elif not rr:
                    t = T(13, 3)
                else:
                    t = T(10, 3)
                surf.blit(t, (c * TILE, r * TILE))
        return surf

    def door_rect(self):
        hx = self.house_col * TILE
        hy = GROUND_ROW * TILE - 96
        return pygame.Rect(hx + 27, hy + 68, 12, 28)

class Player(Body):
    def __init__(self, A, x, y):
        self.A = A
        self.w, self.h = 14, 20          
        self.x, self.y = x, y
        self.vx = self.vy = 0.0
        self.facing = 1                   
        self.powered = False
        self.cast_t = 0.0
        self.visible = True
        self.dead = False
        self.drown = False
        self.dead_timer = 0.0
        self.invuln = 0.0
        self.coyote = COYOTE_TIME
        self.jump_buf = 0.0
        self.on_floor = True
        self.feet = union_rect(A.wiz_idle).bottom
        self.anims = {
            "Idle": Anim(A.wiz_idle, 0.2),
            "Walk": Anim(A.wiz_run, 0.95 / 5),
            "Run": Anim(A.wiz_run, 0.11),
            "Jump": Anim(A.wiz_jump, 1.0),
            "Falling": Anim(A.wiz_fall, 1.0 / 5),
            "Duck": Anim(A.wiz_duck, 1.0),
            "Cast": Anim(A.wiz_cast, 0.07, loop=False),
            "CastAir": Anim(A.wiz_cast_air, 0.07, loop=False),
            "Hurt": Anim(A.wiz_hurt, 0.15),
        }
        self.cur = "Idle"

    def play(self, name):
        if name != self.cur:
            self.cur = name
            self.anims[name].reset()

    def die(self, game, drown=False):
        if self.dead:
            return
        self.dead = True
        self.drown = drown
        self.powered = False
        self.vx = 0.0
        self.vy = 0.0 if drown else -220.0
        game.sfx.play("die")
        self.play("Hurt")

    def hurt(self, game):
        if self.invuln > 0 or self.dead:
            return
        if self.powered:
            self.powered = False
            self.invuln = 1.6
            self.vy = -120.0
            game.sfx.play("hurt")
        else:
            self.die(game)

    def update(self, dt, inp, jump_pressed, shoot_pressed, game):
        level = game.level
        if self.dead:
            self.vy += GRAVITY * FALL_GRAVITY_MULTIPLIER * dt
            self.y += self.vy * dt
            if self.y > VH + 30:
                self.dead_timer += dt
            self.anims["Hurt"].update(dt)
            return

        self.invuln = max(0.0, self.invuln - dt)
        self.cast_t = max(0.0, self.cast_t - dt)

        if not self.on_floor:
            self.vy += GRAVITY * FALL_GRAVITY_MULTIPLIER * dt
            if self.vy > MAX_FALL_SPEED:
                self.vy = MAX_FALL_SPEED

        self.coyote = COYOTE_TIME if self.on_floor else max(0.0, self.coyote - dt)
        self.jump_buf = JUMP_BUFFER if jump_pressed else max(0.0, self.jump_buf - dt)
        if self.jump_buf > 0 and self.coyote > 0:
            self.vy = JUMP_VELOCITY
            self.jump_buf = 0.0
            self.coyote = 0.0
            game.sfx.play("jump")
        if not inp["jump"] and self.vy < JUMP_CUT_VELOCITY:
            self.vy = JUMP_CUT_VELOCITY                  

        direction = (1 if inp["right"] else 0) - (1 if inp["left"] else 0)
        ducking = inp["down"] and self.on_floor
        speed = SPEED * (RUN_MULT if inp["run"] else 1.0)
        if ducking:
            direction = 0
        if direction:
            self.vx = direction * speed
            self.facing = direction
        else:
            self.vx = 0.0                                

        if shoot_pressed and self.powered and len(game.orbs) < 2 and not ducking:
            game.orbs.append(Orb(self.x + self.w / 2 + self.facing * 9, self.y + 8, self.facing))
            self.cast_t = 0.28
            self.anims["Cast"].reset()
            self.anims["CastAir"].reset()
            game.sfx.play("shoot")

        old_bottom = self.y + self.h
        self.prev_bottom = old_bottom
        step_physics(self, level, dt)
        if self.x < 0:
            self.x = 0
        if self.bumped:
            cx = self.x + self.w / 2
            best = min(self.bumped, key=lambda t: abs(t[0] * TILE + 8 - cx))
            game.bump_block(*best)

        if self.cast_t > 0:
            self.play("Cast" if self.on_floor else "CastAir")
        elif self.on_floor:
            if ducking:
                self.play("Duck")
            elif direction:
                self.play("Run" if inp["run"] else "Walk")
            else:
                self.play("Idle")
        else:
            self.play("Jump" if self.vy < 0 else "Falling")
        self.anims[self.cur].update(dt)

    def draw(self, canvas, cam):
        if not self.visible:
            return
        if self.invuln > 0 and int(self.invuln * 14) % 2 == 0:
            return
        img = self.anims[self.cur].image
        if self.facing < 0:                              
            img = pygame.transform.flip(img, True, False)
        px = int(self.x + self.w / 2 - 16) - cam
        py = int(self.y + self.h - self.feet)
        canvas.blit(img, (px, py))


class Enemy(Body):
    def __init__(self, kind, col, A):
        self.kind = kind
        if kind == "chomp":
            frames, self.hurt_img = A.chomp_walk, A.chomp_hurt
            self.speed, dur = 24.0, 0.12
        elif kind == "worm":
            frames, self.hurt_img = A.worm_move, A.worm_hurt
            self.speed, dur = 13.0, 0.25
        elif kind == "bigred":
            frames, self.hurt_img = A.bigred, A.bigred_hurt
            self.speed, dur = 18.0, 0.16
        elif kind == "fire":
            frames, self.hurt_img = A.fire, A.fire_hurt
            self.speed, dur = 16.0, 0.12
        elif kind == "orc":
            frames, self.hurt_img = A.orc, A.orc_hurt
            self.speed, dur = 12.0, 0.14
        elif kind == "moe":
            frames, self.hurt_img = A.moe, A.moe_hurt
            self.speed, dur = 15.0, 0.12
        else:
            frames, self.hurt_img = A.grizzly, A.grizzly_hurt
            self.speed, dur = 10.0, 0.18
        self.frame_w = frames[0].get_width()
        self.bb = union_rect(frames)
        self.w = max(8, self.bb.w - 6)
        self.h = max(6, self.bb.h - 2)
        self.x = col * TILE + (TILE - self.w) / 2
        self.y = 8.0 * TILE
        self.vx = self.vy = 0.0
        self.dir = 1 if kind in ("worm", "bigred", "fire") else -1
        self.ledge_turn = True
        self.anim = Anim(frames, dur)
        self.state = "walk"
        self.active = False
        self.timer = 0.0
        self.remove = False

    def squish(self):
        self.state = "squish"
        self.timer = 0.5

    def fling(self, direction):
        self.state = "fling"
        self.vx = 50.0 * direction
        self.vy = -150.0

    def update(self, dt, level, cam_x):
        if self.state == "squish":
            self.timer -= dt
            self.remove = self.timer <= 0
            return
        if self.state == "fling":
            self.vy += GRAVITY * FALL_GRAVITY_MULTIPLIER * dt
            self.x += self.vx * dt
            self.y += self.vy * dt
            self.remove = self.y > VH + 60
            return
        if not self.active:
            if self.x < cam_x + VW + 16:
                self.active = True
            else:
                return
        if not self.on_floor:
            self.vy = min(self.vy + GRAVITY * FALL_GRAVITY_MULTIPLIER * dt, MAX_FALL_SPEED)
        # Vira antes de entrar em um vão ou em um trecho de água/lava.
        if self.on_floor:
            ahead = self.x + (self.w + 2 if self.dir > 0 else -2)
            ahead_col = int(ahead // TILE)
            foot_row = int((self.y + self.h + 2) // TILE)
            if (not level.solid_at(ahead_col, foot_row) or ahead_col in level.hazards):
                self.dir *= -1
        self.vx = self.dir * self.speed
        step_physics(self, level, dt)
        if self.hit_wall:
            self.dir *= -1
        self.anim.update(dt)
        if self.y > VH + 40:
            self.remove = True

    def draw(self, canvas, cam):
        img = self.hurt_img if self.state != "walk" else self.anim.image
        flip_x = self.dir > 0 if self.kind in ("chomp", "worm", "bigred", "fire") else self.dir < 0
        cx = self.bb.centerx
        if flip_x:
            img = pygame.transform.flip(img, True, False)
            cx = self.frame_w - cx
        if self.state == "fling":
            img = pygame.transform.flip(img, False, True)
        px = int(self.x + self.w / 2 - cx) - cam
        py = int(self.y + self.h - self.bb.bottom)
        canvas.blit(img, (px, py))


class Mushroom(Body):
    def __init__(self, A, col, row):
        self.img = A.mushroom
        self.w, self.h = 14, 16
        self.x = col * TILE + 1
        self.final_y = row * TILE - self.h
        self.y = row * TILE
        self.vx = self.vy = 0.0
        self.emerge = 0.0
        self.state = "emerge"
        self.dir = 1
        self.remove = False

    def update(self, dt, level):
        if self.state == "emerge":
            self.emerge += dt
            k = min(1.0, self.emerge / 0.5)
            self.y = self.final_y + (1 - k) * (self.h + 2)
            if k >= 1.0:
                self.y = self.final_y
                self.state = "walk"
            return
        self.vy = min(self.vy + GRAVITY * FALL_GRAVITY_MULTIPLIER * dt, MAX_FALL_SPEED)
        self.vx = self.dir * 38.0
        step_physics(self, level, dt)
        if self.hit_wall:
            self.dir *= -1
        if self.y > VH + 40:
            self.remove = True

    def draw(self, canvas, cam):
        canvas.blit(self.img, (int(self.x) - cam, int(self.y) - 2))


class Orb(Body):
    def __init__(self, x, y, direction):
        self.w = self.h = 8
        self.x, self.y = x - 4, y - 4
        self.vx = 140.0 * direction
        self.vy = -20.0
        self.life = 2.5
        self.remove = False
        self.t = 0.0

    def update(self, dt, level):
        self.life -= dt
        self.t += dt
        self.vy = min(self.vy + GRAVITY * FALL_GRAVITY_MULTIPLIER * dt, MAX_FALL_SPEED)
        step_physics(self, level, dt)
        if self.on_floor:
            self.vy = -110.0
        if self.hit_wall or self.life <= 0 or self.y > VH + 20:
            self.remove = True

    def draw(self, canvas, cam, A):
        img = A.orb[int(self.t / 0.07) % len(A.orb)]
        canvas.blit(img, (int(self.x + 4) - 16 - cam, int(self.y + 4) - 16))


# Jogo
class Game:
    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("Lil Wiz Adventure")
        self.screen = pygame.display.set_mode((VW * 3, VH * 3), pygame.RESIZABLE)
        self.canvas = pygame.Surface((VW, VH))
        self.clock = pygame.time.Clock()
        self.A = Assets()
        self.sfx = Sfx()
        self.state = "title"
        self.paused = False
        self.t = 0.0
        self.hi = 0
        self.stage = 0
        self.new_game()

    def new_game(self):
        self.score = 0
        self.stage = 0
        self.gems = 0
        self.lives = 3
        self.checkpoint_x = None
        self.reset_level()

    def reset_level(self):
        self.level = Level(self.A, self.stage)
        sx = self.checkpoint_x if self.checkpoint_x is not None else 3 * TILE
        self.player = Player(self.A, sx, GROUND_ROW * TILE - 20)
        self.enemies = [Enemy(k, c, self.A) for k, c in self.level.enemy_spawns]
        self.items, self.orbs, self.effects = [], [], []
        self.cam_x = max(0.0, min(sx - VW / 2, LEVEL_W * TILE - VW))
        self.time_left = float(TIME_LIMIT)
        self.win_timer = 0.0
        self.door_open = False
        self.jump_pressed = self.shoot_pressed = False

    def add_score(self, n, x=None, y=None):
        self.score += n
        if x is not None:
            self.effects.append({"k": "text", "x": x, "y": y, "t": 0.0, "s": "+%d" % n})

    def get_input(self):
        k = pygame.key.get_pressed()
        return {
            "left": k[pygame.K_LEFT] or k[pygame.K_a],
            "right": k[pygame.K_RIGHT] or k[pygame.K_d],
            "down": k[pygame.K_DOWN] or k[pygame.K_s],
            "run": k[pygame.K_LSHIFT] or k[pygame.K_RSHIFT],
            "jump": k[pygame.K_SPACE] or k[pygame.K_UP] or k[pygame.K_w],
        }

    def handle_event(self, e):
        if e.type == pygame.QUIT:
            return False
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            elif self.state in ("title", "gameover", "win"):
                if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    if self.state == "win":
                        self.state = "title"
                    else:
                        self.new_game()
                        self.state = "play"
                elif e.key == pygame.K_ESCAPE and self.state == "title":
                    return False
            elif self.state == "play":
                if e.key in (pygame.K_ESCAPE, pygame.K_p):
                    self.paused = not self.paused
                elif e.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    self.jump_pressed = True
                elif e.key in (pygame.K_x, pygame.K_z, pygame.K_LCTRL, pygame.K_RCTRL):
                    self.shoot_pressed = True
        return True

    def bump_block(self, c, r):
        L = self.level
        ch = L.grid.get((c, r))
        if ch not in ("B", "?", "M"):
            return
        L.bumps[(c, r)] = 0.0
        top = r * TILE
        for e in self.enemies:
            if e.state == "walk" and abs(e.y + e.h - top) < 3 and e.x + e.w > c * TILE and e.x < (c + 1) * TILE:
                e.fling(self.player.facing)
                self.add_score(100, e.x, e.y - 8)
        if ch == "?":
            L.grid[(c, r)] = "U"
            self.gems += 1
            self.effects.append({"k": "gem", "x": c * TILE + 4, "y": r * TILE, "t": 0.0, "v": 0})
            self.add_score(100, c * TILE + 2, r * TILE - 14)
            self.sfx.play("coin")
        elif ch == "M":
            L.grid[(c, r)] = "U"
            self.items.append(Mushroom(self.A, c, r))
            self.sfx.play("appear")
        else:
            self.sfx.play("bump")

    def update(self, dt):
        self.t += dt
        if self.state != "play" or self.paused:
            if self.state == "title":
                self.player.anims["Idle"].update(dt)
            return
        P, L = self.player, self.level
        inp = self.get_input()
        jp, sp = self.jump_pressed, self.shoot_pressed
        self.jump_pressed = self.shoot_pressed = False

        if self.win_timer > 0:
            self.win_timer -= dt
            if self.win_timer <= 0:
                self.score += int(self.time_left) * 10
                if self.stage < 2:
                    self.stage += 1
                    self.checkpoint_x = None
                    self.reset_level()
                else:
                    self.hi = max(self.hi, self.score)
                    self.state = "win"
            return

        if not P.dead:
            self.time_left -= dt
            if self.time_left <= 0:
                P.die(self)
        P.update(dt, inp, jp, sp, self)

        # Câmera
        target = P.x + P.w / 2 - VW / 2
        self.cam_x += (target - self.cam_x) * min(1.0, 5.0 * dt)
        self.cam_x = max(0.0, min(self.cam_x, LEVEL_W * TILE - VW))

        if P.dead:
            if P.dead_timer > 1.0:
                self.lives -= 1
                if self.lives <= 0:
                    self.hi = max(self.hi, self.score)
                    self.state = "gameover"
                else:
                    self.reset_level()
            self.update_effects(dt)
            return

        # Blocos atingidos
        for k in list(L.bumps):
            L.bumps[k] += dt
            if L.bumps[k] > 0.2:
                del L.bumps[k]

        # Água e lava
        first_col = int(P.x // TILE)
        last_col = int((P.x + P.w - 1) // TILE)
        over_hazard = any(col in L.hazards for col in range(first_col, last_col + 1))
        if over_hazard and P.y + P.h > GROUND_ROW * TILE:
            P.die(self, drown=True)
        elif P.y > VH + 20:
            P.die(self)

        # Checkpoint
        cpx = L.checkpoint_col * TILE
        if P.x > cpx and (self.checkpoint_x is None or self.checkpoint_x < cpx):
            self.checkpoint_x = float(cpx)
            self.effects.append({"k": "text", "x": cpx - 2, "y": GROUND_ROW * TILE - 30, "t": 0.0, "s": "+50"})
            self.score += 50
            self.sfx.play("check")

        # Gemas
        pr = P.rect
        for g in L.gems:
            if not g[3] and pr.colliderect(pygame.Rect(g[0] - 6, g[1] - 6, 12, 12)):
                g[3] = True
                self.gems += 1
                self.score += 100
                self.sfx.play("coin")

        # Itens
        for it in self.items:
            it.update(dt, L)
            if it.state != "emerge" and pr.colliderect(it.rect):
                it.remove = True
                if not P.powered:
                    P.powered = True
                self.add_score(1000, it.x - 4, it.y - 10)
                self.sfx.play("power")
        self.items = [i for i in self.items if not i.remove]

        # Orbes
        for o in self.orbs:
            o.update(dt, L)
            for e in self.enemies:
                if e.state == "walk" and o.rect.colliderect(e.rect):
                    e.fling(1 if o.vx > 0 else -1)
                    o.remove = True
                    self.add_score(200, e.x, e.y - 8)
                    self.sfx.play("stomp")
                    break
        self.orbs = [o for o in self.orbs if not o.remove]

        # Inimigos
        for e in self.enemies:
            e.update(dt, L, self.cam_x)
            if e.state == "walk" and e.active and pr.colliderect(e.rect):
                if P.vy > 0 and getattr(P, "prev_bottom", P.y + P.h) <= e.y + 6:
                    e.squish()
                    P.vy = -250.0 if self.get_input()["jump"] else -170.0
                    self.add_score(200, e.x, e.y - 8)
                    self.sfx.play("stomp")
                else:
                    P.hurt(self)
        self.enemies = [e for e in self.enemies if not e.remove]

        # Fim da fase
        if pr.colliderect(L.door_rect()):
            self.door_open = True
            P.visible = False
            self.win_timer = 1.2
            self.sfx.play("win")

        self.update_effects(dt)

    def update_effects(self, dt):
        for f in self.effects:
            f["t"] += dt
        self.effects = [f for f in self.effects if f["t"] < 0.7]

    def draw_bg(self, cam):
        A, c = self.A, self.canvas
        if self.level.stage in A.seasonal_bg:
            c.blit(A.seasonal_bg[self.level.stage], (0, 0))
            return
        c.blit(self.level.tint(A.bg_sky), (0, 0))
        for source, f, drift in ((A.bg_clouds2, 0.05, 2.0), (A.bg_clouds1, 0.10, 4.0),
                                 (A.bg_hills, 0.25, 0.0), (A.bg_foreground, 0.45, 0.0)):
            img = self.level.tint(source)
            off = int(-(cam * f + self.t * drift)) % VW
            c.blit(img, (off - VW, 0))
            c.blit(img, (off, 0))

    def draw_world(self):
        A, L, c = self.A, self.level, self.canvas
        cam = int(round(self.cam_x))
        self.draw_bg(cam)
        c.blit(L.static, (0, 0), pygame.Rect(cam, 0, VW, VH))

        # Gemas
        for gx, gy, v, got in L.gems:
            if got or not (cam - 8 < gx < cam + VW + 8):
                continue
            bob = int(math.sin(self.t * 4 + gx * 0.3) * 2)
            c.blit(A.gems[v], (gx - 4 - cam, gy - 4 + bob))

        for it in self.items:
            it.draw(c, cam)

        # blocos
        for (bc, br) in L.blocks:
            if not (cam - 16 <= bc * TILE <= cam + VW):
                continue
            ch = L.grid[(bc, br)]
            img = {"B": A.brick, "?": A.qblock, "M": A.qblock, "U": A.stone}[ch]
            off = 0
            if (bc, br) in L.bumps:
                off = -int(math.sin(math.pi * L.bumps[(bc, br)] / 0.2) * 5)
            c.blit(img, (bc * TILE - cam, br * TILE + off))

        # Casa
        house = A.house_open if self.door_open else A.house_closed
        c.blit(house, (L.house_col * TILE - cam, GROUND_ROW * TILE - 96))

        for e in self.enemies:
            if cam - 40 < e.x < cam + VW + 40:
                e.draw(c, cam)
        for o in self.orbs:
            o.draw(c, cam, A)
        self.player.draw(c, cam)

        # Efeitos
        for f in self.effects:
            if f["k"] == "gem":
                y = f["y"] - int(math.sin(min(1, f["t"] / 0.4) * math.pi) * 26)
                c.blit(A.gems[int(f["t"] * 12) % 4], (int(f["x"]) - cam, y))
            elif f["k"] == "text":
                pixel_text(c, f["s"], int(f["x"]) - cam, int(f["y"] - f["t"] * 25))

        # Água e lava
        fr = int(self.t / 0.35)
        hazard_top = GROUND_ROW * TILE
        hazard_height = VH - hazard_top
        for col, kind in L.hazards.items():
            x = col * TILE - cam
            if x + TILE <= 0 or x >= VW:
                continue
            frames = A.water if kind == "W" else A.lava
            frame = frames[fr % len(frames)]
            # Cada frame original mede 16x32; repete sem redimensionar.
            frame_h = frame.get_height()
            for y in range(hazard_top, VH, frame_h):
                visible_h = min(frame_h, VH - y)
                c.blit(frame, (x, y), pygame.Rect(0, 0, TILE, visible_h))

    def draw_hud(self, screen, ox, oy, s):
        def font(size):
            return pygame.font.Font(None, max(8, int(size * s)))

        def text(f, msg, x, y, color=(255, 255, 255), center=False):
            shadow = f.render(msg, True, (0, 0, 0))
            img = f.render(msg, True, color)
            r = img.get_rect()
            if center:
                r.midtop = (x, y)
            else:
                r.topleft = (x, y)
            screen.blit(shadow, r.move(max(1, int(s * 0.6)), max(1, int(s * 0.6))))
            screen.blit(img, r)

        f = font(11)
        y = oy + int(4 * s)
        if self.state != "title":
            text(f, "PONTOS %06d" % self.score, ox + int(6 * s), y)
            text(f, "GEMAS x%02d" % self.gems, ox + int(84 * s), y, (170, 235, 255))
            text(f, "TEMPO %03d" % max(0, int(self.time_left)), ox + int(152 * s), y,
                 (255, 120, 120) if self.time_left < 30 else (255, 255, 255))
            text(f, "VIDAS x%d" % self.lives, ox + int(218 * s), y, (255, 225, 120))
            if self.player.powered:
                text(font(9), "MAGIA ATIVA  [X]", ox + int(6 * s), y + int(11 * s), (150, 220, 255))

        cx = ox + int(VW * s / 2)
        if self.state == "title":
            shade = pygame.Surface((int(VW * s), int(VH * s)), pygame.SRCALPHA)
            shade.fill((10, 10, 40, 110))
            screen.blit(shade, (ox, oy))
            text(font(34), "LIL WIZ", cx, oy + int(28 * s), (255, 225, 120), True)
            text(font(22), "ADVENTURE", cx, oy + int(58 * s), (255, 255, 255), True)
            if int(self.t * 2) % 2 == 0:
                text(font(12), "Pressione ENTER para jogar", cx, oy + int(118 * s), (255, 255, 255), True)
            text(font(8.5), "SETAS mover   SHIFT correr   ESPAÇO pular", cx, oy + int(148 * s), (210, 230, 255), True)
            text(font(8.5), "Pegue o cogumelo e use X para lançar magia!", cx, oy + int(160 * s), (210, 230, 255), True)
            if self.hi:
                text(font(8.5), "Recorde: %06d" % self.hi, cx, oy + int(176 * s), (255, 225, 120), True)
        elif self.paused:
            text(font(26), "PAUSADO", cx, oy + int(80 * s), (255, 255, 255), True)
        elif self.state == "gameover":
            shade = pygame.Surface((int(VW * s), int(VH * s)), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 150))
            screen.blit(shade, (ox, oy))
            text(font(28), "FIM DE JOGO", cx, oy + int(60 * s), (255, 110, 110), True)
            text(font(12), "Pontos: %06d" % self.score, cx, oy + int(100 * s), (255, 255, 255), True)
            text(font(11), "ENTER para tentar de novo", cx, oy + int(130 * s), (255, 255, 255), True)
        elif self.state == "win":
            shade = pygame.Surface((int(VW * s), int(VH * s)), pygame.SRCALPHA)
            shade.fill((0, 0, 30, 150))
            screen.blit(shade, (ox, oy))
            text(font(28), "VOCÊ VENCEU!", cx, oy + int(48 * s), (255, 225, 120), True)
            text(font(12), "Pontos: %06d" % self.score, cx, oy + int(92 * s), (255, 255, 255), True)
            text(font(10), "Gemas: %d   Bônus de tempo incluído" % self.gems, cx, oy + int(112 * s), (170, 235, 255), True)
            text(font(11), "ENTER para voltar ao início", cx, oy + int(145 * s), (255, 255, 255), True)

    def present(self):
        screen = pygame.display.get_surface()
        sw, sh = screen.get_size()
        s = min(sw / VW, sh / VH)
        w, h = int(VW * s), int(VH * s)
        ox, oy = (sw - w) // 2, (sh - h) // 2
        screen.fill((0, 0, 0))
        screen.blit(pygame.transform.scale(self.canvas, (w, h)), (ox, oy))
        self.draw_hud(screen, ox, oy, s)
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            dt = min(self.clock.tick(FPS) / 1000.0, 1 / 30)
            for e in pygame.event.get():
                if not self.handle_event(e):
                    running = False
            self.update(dt)
            self.draw_world()
            self.present()
        pygame.quit()


def main():
    Game().run()


if __name__ == "__main__":
    main()
