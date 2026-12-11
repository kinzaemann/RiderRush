"""Home screen: a night city, a live motorbike and the three menu buttons."""
import math
import random

import pygame

from ui import theme
from ui.buttons import Button


def _pill_mask(w, h):
    """A white pill shape, used to cut light effects to the button's shape."""
    S = 4
    big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
    pygame.draw.rect(big, (255, 255, 255, 255), big.get_rect(),
                     border_radius=h * S // 2)
    return pygame.transform.smoothscale(big, (w, h))


class HeroButton(Button):
    """The big START button: glossy, glowing, with a light that sweeps
    across it. It lifts when hovered and sinks when pressed."""

    def __init__(self, x, y, width, height, label, action):
        super().__init__(x, y, width, height, label, action)
        self._images = {}
        self._halo = None
        self._mask = None

    def _make(self, hover):
        S = 4                                   # draw big, then shrink
        w, h = self.rect.size
        size = (w * S, h * S)
        big = pygame.Surface(size, pygame.SRCALPHA)
        box = big.get_rect()
        radius = h * S // 2
        pygame.draw.rect(big, (253, 150, 70) if hover else theme.ORANGE, box,
                         border_radius=radius)
        shade = pygame.Surface(size, pygame.SRCALPHA)      # gloss and edge
        pygame.draw.rect(shade, (255, 255, 255, 46),
                         (0, 0, size[0], size[1] * 45 // 100))
        pygame.draw.rect(shade, (120, 40, 0, 60),
                         (0, size[1] * 80 // 100, size[0], size[1]))
        cut = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(cut, (255, 255, 255, 255), box,
                         border_radius=radius)
        shade.blit(cut, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        big.blit(shade, (0, 0))
        if hover:
            pygame.draw.rect(big, theme.TEXT, box, 2 * S,
                             border_radius=radius)
        cx, cy = size[1] // 2, size[1] // 2                # round play icon
        pygame.draw.circle(big, theme.BACKGROUND, (cx, cy),
                           int(size[1] * 0.34))
        r = int(size[1] * 0.15)
        pygame.draw.polygon(big, theme.ORANGE,
                            [(cx - int(r * 0.6), cy - r),
                             (cx - int(r * 0.6), cy + r), (cx + r, cy)])
        return pygame.transform.smoothscale(big, (w, h)).convert_alpha()

    def draw(self, surface):
        now = pygame.time.get_ticks() / 1000
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        pressed = hover and pygame.mouse.get_pressed()[0]
        rect = self.rect.move(0, 2 if pressed else (-3 if hover else 0))
        if self._halo is None:
            self._halo = _glow((rect.w + 140, rect.h + 110), theme.ORANGE,
                               14, 130)
            self._mask = _pill_mask(rect.w, rect.h)
        pulse = (205 if hover else 165) + 55 * math.sin(now * 2.4)
        self._halo.set_alpha(max(0, min(255, int(pulse))))
        surface.blit(self._halo, self._halo.get_rect(center=rect.center))
        if hover not in self._images:
            self._images[hover] = self._make(hover)
        surface.blit(self._images[hover], rect)
        u = (now % 3.4) / 0.8                   # a shine sweeps across
        if 1 > u:
            band = pygame.Surface(rect.size, pygame.SRCALPHA)
            x = -60 + u * (rect.w + 120)
            pygame.draw.polygon(band, (255, 255, 255, 90),
                                [(x, 0), (x + 36, 0), (x + 6, rect.h),
                                 (x - 30, rect.h)])
            band.blit(self._mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            surface.blit(band, rect)
        left = rect.x + int(rect.h * 0.95)
        theme.draw_text(surface, self.label,
                        ((left + rect.right - 14) // 2, rect.centery), 24,
                        theme.BACKGROUND, True, True)


_link_fonts = {}


def _link_font():
    """Heavy 'Arial Black' look; falls back to the theme's bold font."""
    if "f" not in _link_fonts:
        if pygame.font.match_font("arialblack"):
            _link_fonts["f"] = pygame.font.SysFont("arialblack", 15)
        else:
            _link_fonts["f"] = theme.get_font(16, True)
    return _link_fonts["f"]


def _tracked(text, color, gap=2):
    """Heavy letters with a little extra space between them."""
    font = _link_font()
    pics = [font.render(ch, True, color) for ch in text]
    width = sum(p.get_width() + gap for p in pics) - gap
    out = pygame.Surface((width, font.get_height()), pygame.SRCALPHA)
    x = 0
    for pic in pics:
        out.blit(pic, (x, 0))
        x += pic.get_width() + gap
    return out


class LinkButton(Button):
    """A bold text link with an orange dot. On hover the dot glows, the
    words turn orange and an orange line grows from the middle."""

    def __init__(self, x, y, width, height, label, action):
        super().__init__(x, y, width, height, label, action)
        self._amount = 0.0
        self._last = 0
        self._halo = None

    def draw(self, surface):
        now = pygame.time.get_ticks()
        dt = min(0.05, (now - self._last) / 1000) if self._last else 0.016
        self._last = now
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        self._amount += ((1.0 if hover else 0.0) - self._amount) * min(
            1, dt * 12)
        rect = self.rect.move(0, -1 if hover else 0)
        color = _mix((226, 232, 240), theme.ORANGE, self._amount)
        text = _tracked(self.label, color)
        total = 8 + 12 + text.get_width()           # dot + space + words
        left = rect.centerx - total // 2
        cy = rect.centery
        if self._halo is None:
            self._halo = _glow((34, 34), theme.ORANGE, 8, 200)
        self._halo.set_alpha(int(255 * self._amount))
        surface.blit(self._halo, self._halo.get_rect(center=(left + 4, cy)))
        pygame.draw.circle(surface, theme.ORANGE, (left + 4, cy), 4)
        pos = text.get_rect(midleft=(left + 20, cy))
        surface.blit(text, pos)
        grow = int(text.get_width() * self._amount)
        if grow:
            y = pos.bottom + 1
            pygame.draw.line(surface, theme.ORANGE,
                             (pos.centerx - grow // 2, y),
                             (pos.centerx + grow // 2, y), 3)


BUTTONS = [
    HeroButton(490, 194, 300, 60, "START GAME", "start_game"),
    LinkButton(436, 268, 200, 36, "HOW TO PLAY", "show_help"),
    LinkButton(644, 268, 200, 36, "EXIT GAME", "exit_game"),
]

W, H = 1280, 720
WALK_TOP, ROAD_TOP, ROAD_END = 596, 620, 692
BIKE_GROUND, FAR_GROUND = 682, 654  # where the wheels touch the road
LAYER_H = 330                       # height of each skyline picture
LAYER_Y = WALK_TOP - LAYER_H
KEY = (255, 0, 255)                 # see-through colour of the skylines
SPEED = {"far": 14, "mid": 36, "near": 90, "road": 300}      # pixels / second
SKY_TOP, SKY_LOW = (5, 9, 22), (38, 46, 96)
WARM = [(255, 226, 148), (255, 240, 196), (172, 206, 240)]
NEON = [theme.ORANGE, theme.BFS_COLOR, theme.CUSTOMER_COLOR,
        theme.ASTAR_COLOR, (244, 114, 182)]
SHOPS = ["NOODLES", "BURGER", "PIZZA", "CAFE", "SUSHI", "24H", "TACOS",
         "RAMEN"]
FX = pygame.Rect(60, 520, 900, 172)  # area for speed lines and exhaust smoke

ORG, ORG_D, ORG_L = (249, 115, 22), (194, 80, 12), (253, 164, 92)
SLATE, SLATE_D = (71, 85, 105), (30, 41, 59)
STEEL, INK = (148, 163, 184), (15, 23, 42)
JACKET, JACKET_D = (129, 140, 248), (99, 102, 241)
PANTS, PANTS_D = (60, 74, 102), (38, 50, 82)

_art = {}                           # pictures, built once
_live = {"last": 0, "puffs": [], "spawn": 0.0, "mouse": 0.0}


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _glow(size, color, steps=8, peak=70):
    """A soft spot of light: stacked see-through ovals, brightest inside."""
    w, h = size
    steps = max(steps, 24)
    pic = pygame.Surface((w, h), pygame.SRCALPHA)
    for i in range(steps):
        ring = pygame.Surface((w, h), pygame.SRCALPHA)
        shrink = 1 - 0.9 * i / steps
        rect = pygame.Rect(0, 0, max(2, int(w * shrink)),
                           max(2, int(h * shrink)))
        rect.center = (w // 2, h // 2)
        pygame.draw.ellipse(ring, (*color, max(2, peak // steps)), rect)
        pic.blit(ring, (0, 0))
    return pic


def _arc(center, r_out, r_in, start, end):
    """Points of a curved strip (for mudguards). Angles are in degrees."""
    angles = list(range(start, end + 1, 8))
    outer = [(center[0] + r_out * math.cos(math.radians(a)),
              center[1] + r_out * math.sin(math.radians(a))) for a in angles]
    inner = [(center[0] + r_in * math.cos(math.radians(a)),
              center[1] + r_in * math.sin(math.radians(a)))
             for a in reversed(angles)]
    return outer + inner


# ------------------------------------------------------------ building art
def _build_sky():
    sky = pygame.Surface((W, WALK_TOP))
    for y in range(WALK_TOP):
        pygame.draw.line(sky, _mix(SKY_TOP, SKY_LOW, (y / WALK_TOP) ** 1.7),
                         (0, y), (W, y))
    moon = (1090, 118)
    halo = _glow((300, 300), (190, 205, 255), 10, 80)
    sky.blit(halo, (moon[0] - 150, moon[1] - 150))
    big = pygame.Surface((320, 320), pygame.SRCALPHA)
    pygame.draw.circle(big, (236, 241, 250), (160, 160), 144)
    for dx, dy, r in ((-52, -36, 34), (44, 48, 24), (58, -52, 16),
                      (-56, 56, 20), (4, -6, 12)):
        pygame.draw.circle(big, (208, 217, 234), (160 + dx, 160 + dy), r)
    sky.blit(pygame.transform.smoothscale(big, (80, 80)),
             (moon[0] - 40, moon[1] - 40))
    rng = random.Random(11)
    stars = []
    while len(stars) != 100:
        x, y = rng.randrange(W), rng.randrange(0, 340)
        if math.dist((x, y), moon) > 80:
            stars.append((x, y, rng.random() * 6.3,
                          rng.choice((1, 1, 1, 2)), rng.uniform(0.8, 2.4)))
    return sky.convert(), stars


def _skyline(seed, body, edge, widths, heights, window=None, lit=0.3,
             blink=0.1, shops=False, lights=False):
    """One strip of buildings. Its left and right ends match up, so the
    picture can slide round and round without a seam."""
    rng = random.Random(seed)
    pic = pygame.Surface((W, LAYER_H))
    pic.fill(KEY)
    blinkers, signs = [], []
    x = 0
    while x != W:
        w = rng.randint(*widths)
        if widths[0] > W - x - w:
            w = W - x
        h = rng.randint(*heights)
        top = LAYER_H - h
        pygame.draw.rect(pic, body, (x, top, w, h))
        pygame.draw.rect(pic, edge, (x, top, w, 3))
        extra = rng.randrange(6)
        if extra == 0 and w > 40:                       # radio mast
            ax, tall = x + w // 2, rng.randint(16, 34)
            pygame.draw.line(pic, body, (ax, top), (ax, top - tall), 2)
            if lights:
                blinkers.append((ax - 1, top - tall - 3, 3, 3,
                                 theme.TRAFFIC_COLOR, 0.9, rng.random()))
        elif extra == 1 and w > 50:                     # stepped top
            pygame.draw.rect(pic, body, (x + w // 4, top - 14, w // 2, 14))
            pygame.draw.rect(pic, edge, (x + w // 4, top - 14, w // 2, 3))
        elif extra == 2 and w > 46:                     # water tank
            pygame.draw.rect(pic, body, (x + 8, top - 10, 18, 10))
        if window:
            ww, wh, gx, gy = window
            unlit = _mix(body, (120, 140, 190), 0.2)
            bottom = LAYER_H - (50 if shops else 12)
            for wy in range(top + 14, bottom, gy):
                for wx in range(x + 8, x + w - ww - 6, gx):
                    roll = rng.random()
                    if lit > roll:
                        pygame.draw.rect(pic, rng.choice(WARM),
                                         (wx, wy, ww, wh))
                    else:
                        pygame.draw.rect(pic, unlit, (wx, wy, ww, wh))
                        if lit + blink > roll:
                            blinkers.append((wx, wy, ww, wh,
                                             rng.choice(WARM),
                                             rng.uniform(2.5, 8),
                                             rng.random() * 8))
        if shops and w >= 84:
            base = LAYER_H
            pygame.draw.rect(pic, (232, 186, 112), (x + 8, base - 34,
                                                    w - 16, 28))
            for mx in range(x + 8 + (w - 16) // 3, x + w - 16,
                            (w - 16) // 3):
                pygame.draw.line(pic, (150, 110, 60), (mx, base - 34),
                                 (mx, base - 6), 2)
            pygame.draw.rect(pic, INK, (x + w - 28, base - 36, 14, 36))
            for i, sx in enumerate(range(x + 8, x + w - 10, 10)):
                pygame.draw.rect(pic, ORG if i % 2 else theme.TEXT,
                                 (sx, base - 44, min(10, x + w - 8 - sx), 10))
            if 0.7 > rng.random():                      # neon shop sign
                neon, label = rng.choice(NEON), rng.choice(SHOPS)
                text = theme.get_font(13, True).render(label, True, neon)
                sw, sy = text.get_width() + 16, base - 120
                sx = x + 8
                if x + w - 6 > sx + sw:
                    phase = rng.random() * 6
                    if sy >= top + 6:       # sign sits high: above the lamps
                        pygame.draw.rect(pic, (12, 18, 34), (sx, sy, sw, 22),
                                         border_radius=4)
                        pygame.draw.rect(pic, neon, (sx, sy, sw, 22), 2,
                                         border_radius=4)
                        pic.blit(text, (sx + 8, sy + 3))
                        signs.append((sx - 22, sy - 22,
                                      _glow((sw + 44, 66), neon, 7, 90),
                                      phase))
        x += w
    pic = pic.convert()
    pic.set_colorkey(KEY, pygame.RLEACCEL)
    return {"pic": pic, "blinkers": blinkers, "signs": signs}


def _build_ground():
    ground = pygame.Surface((W, H - WALK_TOP))
    ground.fill((14, 20, 38))
    pygame.draw.rect(ground, (52, 62, 90), (0, 0, W, ROAD_TOP - WALK_TOP))
    pygame.draw.line(ground, (82, 95, 128), (0, 0), (W, 0), 2)
    pygame.draw.rect(ground, (102, 114, 142),
                     (0, ROAD_TOP - WALK_TOP - 4, W, 4))
    pygame.draw.rect(ground, (32, 40, 60),
                     (0, ROAD_TOP - WALK_TOP, W, ROAD_END - ROAD_TOP))
    pygame.draw.rect(ground, (92, 102, 130),
                     (0, ROAD_END - WALK_TOP, W, 3))
    return ground.convert()


def _build_lamps():
    """Four street lamps in one strip that slides round."""
    top = 520
    pic = pygame.Surface((W, 180), pygame.SRCALPHA)
    cone = pygame.Surface((W, 180), pygame.SRCALPHA)
    for x in range(160, W, 320):
        for y in range(24, 174):                       # light fades downward
            k = (y - 24) / 150
            half = 6 + 58 * k
            alpha = int(34 * (1 - k) ** 0.9) + 3
            pygame.draw.line(cone, (255, 232, 170, alpha),
                             (x + 20 - half, y), (x + 20 + half, y))
        pic.blit(_glow((150, 20), (255, 232, 170), 6, 70), (x - 55, 148))
    pic.blit(cone, (0, 0))
    for x in range(160, W, 320):
        pygame.draw.rect(pic, (70, 82, 110), (x - 2, 20, 4, 76))
        pygame.draw.line(pic, (70, 82, 110), (x, 21), (x + 20, 19), 3)
        pygame.draw.rect(pic, (110, 124, 156), (x + 12, 17, 18, 6),
                         border_radius=3)
        pic.blit(_glow((64, 64), (255, 232, 170), 8, 150), (x + 21 - 32,
                                                          21 - 32 + 4))
        pygame.draw.ellipse(pic, (255, 246, 214), (x + 15, 21, 12, 4))
    return pic.convert_alpha(), top


def _build_car(kind, body):
    S = 4
    w, h = (92, 30) if kind == "car" else (112, 40)
    big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
    dark = _mix(body, INK, 0.35)

    def rect(color, r, rad=0):
        pygame.draw.rect(big, color, [v * S for v in r],
                         border_radius=int(rad * S))

    def poly(color, pts):
        pygame.draw.polygon(big, color, [(x * S, y * S) for x, y in pts])

    def disc(color, c, r):
        pygame.draw.circle(big, color, (int(c[0] * S), int(c[1] * S)),
                           int(r * S))

    glass = (84, 112, 158)
    if kind == "car":
        rect(body, (0, 13, 92, 13), 5)
        poly(body, [(18, 14), (30, 2), (64, 2), (77, 14)])
        poly(glass, [(23, 13), (31, 5), (46, 5), (46, 13)])
        poly(glass, [(49, 13), (49, 5), (62, 5), (71, 13)])
        rect(dark, (2, 22, 88, 4), 2)
        wheels = [(20, 25), (72, 25)]
        lights = ((88, 15), (0, 15))
    else:
        rect(body, (0, 4, 112, 28), 5)
        poly(glass, [(86, 9), (101, 9), (110, 22), (86, 22)])
        rect(glass, (72, 9, 11, 12), 2)
        rect(dark, (0, 26, 112, 5), 2)
        rect(_mix(body, theme.TEXT, 0.3), (6, 12, 58, 6), 2)
        wheels = [(24, 34), (88, 34)]
        lights = ((108, 22), (0, 22))
    for c in wheels:
        disc(INK, c, 6.4)
        disc(STEEL, c, 3.2)
    rect((255, 244, 200), (lights[0][0], lights[0][1], 4, 4))
    rect((239, 68, 68), (lights[1][0], lights[1][1], 3, 4))
    small = pygame.transform.smoothscale(big, (w, h))
    return pygame.transform.flip(small, True, False).convert_alpha()


def _build_bike():
    """The rider and bike are drawn big, then shrunk, so edges stay smooth."""
    S = 4
    big = pygame.Surface((160 * S, 120 * S), pygame.SRCALPHA)

    def P(pts):
        return [(x * S, y * S) for x, y in pts]

    def poly(color, pts):
        pygame.draw.polygon(big, color, P(pts))

    def disc(color, c, r):
        pygame.draw.circle(big, color, (int(c[0] * S), int(c[1] * S)),
                           int(r * S))

    def limb(color, a, b, width):
        pygame.draw.line(big, color, (a[0] * S, a[1] * S),
                         (b[0] * S, b[1] * S), int(width * S))
        disc(color, a, width / 2)
        disc(color, b, width / 2)

    def box(color, r, rad=3):
        pygame.draw.rect(big, color, [v * S for v in r],
                         border_radius=int(rad * S))

    limb(STEEL, (16, 60), (54, 60), 3)                         # rack
    box(ORG, (4, 16, 50, 44), 7)                               # food box
    box(ORG_L, (4, 16, 50, 9), 6)
    box(ORG_D, (4, 52, 50, 8), 5)
    pygame.draw.ellipse(big, theme.TEXT, [17 * S, 28 * S, 24 * S, 10 * S])
    box(ORG_D, (17, 39, 24, 3), 1)
    box(theme.TEXT, (17, 43, 24, 6), 3)
    box(theme.TRAFFIC_COLOR, (2, 38, 5, 12), 2)                # tail light
    limb(STEEL, (60, 100), (14, 102), 4)                       # exhaust
    disc((100, 116, 139), (14, 102), 2.6)
    poly(SLATE, _arc((34, 92), 25, 22, -168, -12))             # rear mudguard
    limb(SLATE, (34, 92), (72, 88), 4)
    box(SLATE, (68, 82, 32, 18), 4)                            # engine
    for fx in (76, 82, 88):
        pygame.draw.line(big, STEEL, (fx * S, 84 * S), (fx * S, 98 * S), S)
    poly(ORG, [(30, 62), (76, 60), (98, 68), (104, 84), (96, 94), (66, 96),
               (44, 90), (32, 76)])                            # body
    poly(ORG_D, [(40, 87), (66, 93), (96, 93), (99, 88), (66, 89),
                 (42, 82)])
    box(INK, (26, 54, 52, 10), 5)                              # seat
    pygame.draw.line(big, STEEL, (30 * S, 55 * S), (72 * S, 55 * S), S)
    poly(ORG, [(95, 40), (108, 40), (112, 54), (108, 74), (100, 90),
               (92, 84), (96, 66)])                            # leg shield
    limb(STEEL, (108, 44), (122, 92), 4)                       # front fork
    poly(ORG, _arc((122, 92), 25, 22, -152, -22))              # front mudguard
    limb(INK, (106, 42), (94, 36), 3.5)                        # handlebar
    limb(STEEL, (102, 40), (106, 28), 1.6)
    disc((100, 116, 139), (107, 27), 3.6)                      # mirror
    disc((203, 213, 225), (112, 50), 7.6)                      # headlight
    disc((255, 244, 200), (112, 50), 6)
    limb(PANTS_D, (50, 60), (76, 70), 9)                       # far leg
    limb(PANTS_D, (76, 70), (72, 92), 8)
    box(INK, (62, 90, 20, 8), 3)
    limb(PANTS, (46, 58), (72, 68), 10)                        # near leg
    limb(PANTS, (72, 68), (66, 90), 9)
    box(INK, (54, 88, 22, 9), 3)
    poly(JACKET, [(38, 58), (54, 62), (84, 32), (72, 18)])     # jacket
    poly(JACKET_D, [(38, 58), (47, 60), (77, 28), (72, 18)])
    pygame.draw.line(big, (226, 232, 255), (47 * S, 50 * S),
                     (66 * S, 33 * S), int(1.6 * S))           # reflective
    limb(JACKET, (78, 30), (92, 38), 7)                        # arm
    limb(JACKET, (92, 38), (101, 40), 6)
    disc(INK, (102, 40), 4)
    disc(JACKET_D, (74, 28), 5.5)
    disc((240, 244, 250), (80, 19), 11)                        # helmet
    poly(theme.BFS_COLOR, [(82, 11), (91, 13), (93, 21), (85, 23)])
    pygame.draw.line(big, theme.TEXT, (84 * S, 13 * S), (90 * S, 15 * S), S)
    limb(ORG, (70, 15), (86, 8), 2.4)
    body = pygame.transform.smoothscale(big, (160, 120)).convert_alpha()

    master = pygame.Surface((176, 176), pygame.SRCALPHA)       # a wheel
    pygame.draw.circle(master, SLATE, (88, 88), 80)
    pygame.draw.circle(master, (10, 16, 30), (88, 88), 74)
    pygame.draw.circle(master, STEEL, (88, 88), 46)
    pygame.draw.circle(master, SLATE_D, (88, 88), 40)
    for k in range(6):
        a = math.radians(k * 60)
        pygame.draw.line(master, (203, 213, 225), (88, 88),
                         (88 + 40 * math.cos(a), 88 + 40 * math.sin(a)), 5)
    pygame.draw.circle(master, theme.TEXT, (88, 88), 12)
    pygame.draw.circle(master, SLATE_D, (88, 88), 5)
    wheels = [pygame.transform.rotozoom(master, -a * 5, 0.25).convert_alpha()
              for a in range(72)]

    beam = pygame.Surface((380, 150), pygame.SRCALPHA)
    core = pygame.Surface((380, 150), pygame.SRCALPHA)
    for x in range(380):
        k = x / 380
        fade = (1 - k) ** 1.5
        pygame.draw.line(beam, (255, 240, 190, int(46 * fade)),
                         (x, 66 - 46 * k), (x, 76 + 70 * k))
        pygame.draw.line(core, (255, 240, 190, int(40 * fade)),
                         (x, 68 - 28 * k), (x, 74 + 38 * k))
    beam.blit(core, (0, 0))
    shadow = pygame.Surface((150, 16), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 110), (0, 0, 150, 16))
    return {"body": body, "wheels": wheels, "beam": beam.convert_alpha(),
            "shadow": shadow.convert_alpha(),
            "head": _glow((90, 60), (255, 244, 200), 7, 150),
            "tail": _glow((36, 36), theme.TRAFFIC_COLOR, 6, 150)}


def _build_title():
    font = theme.get_font(96, True)
    w1, w2 = font.size("RIDER ")[0], font.size("RUSH.")[0]
    size = (w1 + w2 + 12, font.get_height() + 10)
    title = pygame.Surface(size, pygame.SRCALPHA)
    mask = pygame.Surface(size, pygame.SRCALPHA)
    for dx, dy, shadow in ((5, 6, True), (0, 0, False)):
        for text, x, color in (("RIDER ", 0, theme.TEXT),
                               ("RUSH.", w1, theme.ORANGE)):
            if shadow:
                color = (4, 8, 20)
            title.blit(font.render(text, True, color), (x + dx, dy))
            if not shadow:
                mask.blit(font.render(text, True, (255, 255, 255)), (x, dy))
    return title.convert_alpha(), mask.convert_alpha()


def _build():
    sky, stars = _build_sky()
    lamps, lamp_y = _build_lamps()
    title, mask = _build_title()
    _art.update(
        sky=sky, stars=stars, ground=_build_ground(), lamps=lamps,
        lamp_y=lamp_y, bike=_build_bike(), title=title, mask=mask,
        far=_skyline(1, (17, 26, 50), (30, 42, 72), (60, 110),
                     (150, 280), lights=True),
        mid=_skyline(2, (24, 36, 66), (44, 60, 98), (56, 100), (110, 220),
                     window=(6, 9, 12, 17), lit=0.22, blink=0.1, lights=True),
        near=_skyline(3, (31, 45, 80), (60, 78, 118), (92, 150), (96, 170),
                      window=(9, 12, 18, 24), lit=0.3, blink=0.12,
                      shops=True),
        cars=[(_build_car("car", (176, 60, 72)), 6.4, 0.0),
              (_build_car("van", (70, 120, 190)), 9.7, 3.1),
              (_build_car("car", (214, 174, 70)), 12.3, 7.4)],
        car_glow=_glow((80, 36), (255, 244, 200), 6, 120),
        fx=pygame.Surface(FX.size, pygame.SRCALPHA))


# ------------------------------------------------------------ moving parts
def _scroll(surface, pic, y, offset):
    x = -(int(offset) % W)
    surface.blit(pic, (x, y))
    surface.blit(pic, (x + W, y))


def _wrapped(surface, img, tile_x, y, offset):
    x = (tile_x - int(offset)) % W
    surface.blit(img, (x, y))
    if x + img.get_width() > W:
        surface.blit(img, (x - W, y))


def _stars(surface, t):
    for x, y, phase, size, speed in _art["stars"]:
        level = 0.3 + 0.7 * (0.5 + 0.5 * math.sin(t * speed + phase))
        surface.fill(_mix((30, 40, 80), (255, 255, 255), level),
                     (x, y, size, size))


def _shooting_star(surface, t):
    u = ((t + 3) % 11) / 0.9                    # one streak every 11 s
    if u >= 1:
        return
    hx, hy = 930 - 520 * u, 30 + 200 * u
    for i in range(8):
        k = i / 8
        color = _mix((20, 28, 60), theme.TEXT, (1 - k) * (1 - u * 0.4))
        pygame.draw.line(surface, color,
                         (hx + 9 * i, hy - 5.5 * i),
                         (hx + 9 * i + 9, hy - 5.5 * i - 5.5), 2)


def _lights(surface, layer, t, offset, top):
    for x, y, w, h, color, period, phase in layer["blinkers"]:
        if int((t + phase) / period) % 2 == 0:
            sx = (x - int(offset)) % W
            surface.fill(color, (sx, top + y, w, h))


def _signs(surface, layer, t, offset, top):
    for x, y, glow, phase in layer["signs"]:
        flicker = 55 if int(t * 7 + phase * 3) % 23 == 0 else (
            185 + 70 * math.sin(t * 2 + phase))
        glow.set_alpha(int(flicker))
        _wrapped(surface, glow, x, top + y, offset)


def _traffic(surface, t):
    for sprite, period, phase in _art["cars"]:
        x = 1400 - ((t + phase) % period) * 560
        if -140 > x:
            continue
        y = FAR_GROUND - sprite.get_height()
        surface.blit(_art["car_glow"],
                     (x - 62, y + sprite.get_height() // 2 - 12))
        surface.blit(sprite, (x, y))


def _bike(surface, t, dt):
    art = _art["bike"]
    bx = 330 + 22 * math.sin(t * 0.55)
    by = BIKE_GROUND - 112
    bob = 1.4 * math.sin(t * 17) + 0.7 * math.sin(t * 31)
    hx, hy = bx + 112, by + 50 + bob
    fx = _art["fx"]
    fx.fill((0, 0, 0, 0))
    for i in range(7):                                      # speed lines
        u = (t * 1.5 + i * 0.37) % 1
        x = bx - 16 - u * 280 - FX.x
        y = by + 26 + (i * 23) % 76 - FX.y
        pygame.draw.line(fx, (255, 255, 255, int(70 * (1 - u))),
                         (x, y), (x - 40 - (i * 13) % 50, y), 2)
    _live["spawn"] += dt                                    # exhaust smoke
    while _live["spawn"] > 0.07:
        _live["spawn"] -= 0.07
        _live["puffs"].append([bx + 8, by + 100, 0.0])
    keep = []
    for puff in _live["puffs"]:
        puff[0] -= SPEED["road"] * dt
        puff[1] -= 16 * dt
        puff[2] += dt
        if 0.8 > puff[2]:
            keep.append(puff)
            k = puff[2] / 0.8
            pygame.draw.circle(fx, (170, 182, 205, int(110 * (1 - k))),
                               (int(puff[0] - FX.x), int(puff[1] - FX.y)),
                               int(3 + 9 * k))
    _live["puffs"] = keep
    surface.blit(fx, FX.topleft)
    surface.blit(art["shadow"], (bx + 6, BIKE_GROUND - 8))
    beam = art["beam"]
    beam.set_alpha(int(205 + 40 * math.sin(t * 9)))
    surface.blit(beam, (hx + 4, hy - 71))
    surface.blit(art["head"], (hx - 45 + 22, hy - 30))
    angle = int((t * 825) % 360) // 5
    for cx in (34, 122):                                    # spinning wheels
        wheel = art["wheels"][angle]
        surface.blit(wheel, wheel.get_rect(center=(bx + cx, by + 92 +
                                                   0.4 * bob)))
    surface.blit(art["body"], (bx, by + bob))
    neck = (bx + 72, by + 27 + bob)                         # waving scarf
    points = [neck]
    for k in range(1, 5):
        points.append((neck[0] - 9 * k,
                       neck[1] + 2 * k + 3 * math.sin(t * 22 + k * 1.1)))
    pygame.draw.lines(surface, theme.ORANGE, False, points, 5)
    pygame.draw.polygon(surface, theme.ORANGE, [
        points[-1], (points[-1][0] - 8, points[-1][1] - 4),
        (points[-1][0] - 8, points[-1][1] + 5)])
    surface.blit(art["tail"], (bx - 2 - 18 + 4, by + 44 + bob - 18 + 6))


def _title(surface, t):
    title, mask = _art["title"], _art["mask"]
    pos = title.get_rect(center=(640, 98))
    surface.blit(title, pos)
    u = (t % 6) / 1.1                           # a shine sweeps across
    if 1 > u:
        band = pygame.Surface(title.get_size(), pygame.SRCALPHA)
        x = -80 + u * (title.get_width() + 160)
        pygame.draw.polygon(band, (255, 255, 255, 120),
                            [(x, 0), (x + 34, 0), (x - 16, title.get_height()),
                             (x - 50, title.get_height())])
        band.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        surface.blit(band, pos)


def draw_home_screen(surface, state):
    if not _art:
        _build()
    now = pygame.time.get_ticks()
    t = now / 1000
    dt = min(0.05, (now - _live["last"]) / 1000) if _live["last"] else 0.016
    _live["last"] = now
    aim = (pygame.mouse.get_pos()[0] - W / 2) / (W / 2)     # mouse nudges
    _live["mouse"] += (aim - _live["mouse"]) * min(1, dt * 4)  # the city
    look = _live["mouse"]

    surface.blit(_art["sky"], (0, 0))
    _stars(surface, t)
    _shooting_star(surface, t)
    for name, shift in (("far", 8), ("mid", 18), ("near", 34)):
        offset = t * SPEED[name] + look * shift
        layer = _art[name]
        top = LAYER_Y + (14 if name == "far" else 0)
        _scroll(surface, layer["pic"], top, offset)
        _lights(surface, layer, t, offset, top)
        if layer["signs"]:
            _signs(surface, layer, t, offset, top)

    road = t * SPEED["road"]
    surface.blit(_art["ground"], (0, WALK_TOP))
    for x in range(-(int(road) % 56), W, 56):               # pavement joints
        pygame.draw.line(surface, (40, 50, 76), (x, WALK_TOP + 5),
                         (x, ROAD_TOP - 8), 2)
    for x in range(-(int(road) % 82) - 82, W, 82):          # road markings
        surface.fill((206, 213, 226), (x, 655, 46, 4))
    _scroll(surface, _art["lamps"], _art["lamp_y"], road)
    _traffic(surface, t)
    _bike(surface, t, dt)

    theme.draw_text(surface, "HUMAN  VS  AI", (640, 24), theme.BODY_SIZE,
                    theme.GRAY, bold=True, center=True)
    _title(surface, t)
    theme.draw_text(surface, "Every second. Every route. Every delivery.",
                    (640, 166), 22, (226, 232, 240), True, True)
    for button in BUTTONS:
        button.draw(surface)
    theme.draw_text(surface, "BFS   |   DFS   |   A*   |   CSP   |   "
                    "HILL CLIMBING", (640, 706), theme.SMALL_SIZE,
                    theme.GRAY, bold=True, center=True)


def handle_home_event(event):
    for button in BUTTONS:
        result = button.handle_event(event)
        if result:
            return result
    return None


# ---------- How to Play screen ----------
HELP_BACK = Button(515, 630, 250, 56, "Back to Home", "go_home")
HELP_LINES = [
    "HUMAN MODE: you pick an order, pick a rider, then press Assign Order.",
    "AI MODE: CSP assigns orders and Hill Climbing improves the plan.",
    "A rider can hold 2 orders and must collect food before delivering it.",
    "BFS: checks nearby places first (fewest roads).",
    "DFS: follows one road as far as it can, then turns back.",
    "A*: uses a smart guess of the remaining way to head toward the goal.",
    "CSP: assigns orders without breaking any rule.",
    "Hill Climbing: keeps small changes that make the plan better.",
    "Difficulty: Easy, Medium or Hard, chosen before the shift.",
    "Score: on time +100, late +30, undelivered -50, each distance unit -1.",
]


def draw_help_screen(surface, state):
    surface.fill(theme.BACKGROUND)
    theme.draw_text(surface, "How to Play", (640, 70), 44, theme.ORANGE,
                    True, True)
    theme.draw_panel(surface, pygame.Rect(190, 130, 900, 470))
    for i, line in enumerate(HELP_LINES):
        theme.draw_text(surface, line, (220, 155 + i * 43))
    HELP_BACK.draw(surface)


def handle_help_event(event):
    return HELP_BACK.handle_event(event)