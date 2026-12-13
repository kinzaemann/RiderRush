"""Setup screen. Step 1: choose mode. Step 2: choose the shift and see the plan.

Step 1 shows two big picture cards: a warm orange daytime street with a
delivery rider (HUMAN) and a deep blue night sky with a delivery drone (AI).
Step 2 shows three difficulty rows on the left and a "shift ticket" on the
right. The ticket changes with the mode: Human sees the three route tools
(just for show), AI sees "A* only" and the Hill Climbing switch.
"""
import math
import random

import pygame

from ui import home_screen as hs
from ui import theme
from ui.buttons import Button

W, H = 1280, 720
CW, CH = 520, 400                  # size of one mode card
CARD_Y = 190
CARD_X = {"Human": 100, "AI": 660}
ROAD = 330                         # y (inside a card) where the road starts
RK = 1.55                          # the rider is drawn this much bigger
DS = 1.2                           # the drone is drawn this much bigger

# step 2 layout
LVL_X, LVL_W, LVL_H = 110, 640, 124
LVL_Y = (186, 336, 486)
TK_X, TK_Y, TK_W, TK_H = 790, 186, 380, 424
PERF = 312                         # y of the dotted tear line on the ticket
THUMB_W, THUMB_H = 176, 100
DOT = chr(183)

SKY = (96, 165, 250)
SKY_L = (191, 219, 254)
ICE = (239, 246, 255)
CREAM = (255, 247, 237)
KEY = (255, 0, 255)

_step = 1   # only the GUI needs to know which step is showing


class BackButton(Button):
    def draw(self, surface):
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        pill = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        box = pill.get_rect()
        pygame.draw.rect(pill, (6, 12, 32, 225 if hover else 185), box,
                         border_radius=box.h // 2)
        pygame.draw.rect(pill, (*SKY, 255 if hover else 130), box, 2,
                         border_radius=box.h // 2)
        surface.blit(pill, self.rect)
        cy = self.rect.centery
        chip = _arrow_chip(hover)
        surface.blit(chip, chip.get_rect(center=(self.rect.x + 26, cy)))
        color = ICE if hover else SKY_L
        theme.draw_text(surface, "Back", (self.rect.centerx + 14, cy), 20,
                        color, True, True)


class BeginButton(Button):
    """The big glossy orange BEGIN SHIFT button on the ticket."""

    def draw(self, surface):
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        rect = self.rect.move(0, -2 if hover else 0)
        base = (255, 134, 40) if hover else (249, 115, 22)
        surface.blit(_pill(rect.w, rect.h, base), rect)
        label = _sp("BEGIN SHIFT", 22, (67, 20, 7), 4)
        surface.blit(label, label.get_rect(center=rect.center))


def _arrow_chip(hover):
    """A round blue chip with a dark arrow inside (drawn smooth, then cached)."""
    key = ("chip", hover)
    if key not in _text:
        S = 4
        size = 30
        big = pygame.Surface((size * S, size * S), pygame.SRCALPHA)
        fill = (147, 197, 253) if hover else SKY
        pygame.draw.circle(big, fill, (size * S // 2, size * S // 2),
                           size * S // 2)
        dark = (3, 7, 23)
        c = size * S // 2
        pygame.draw.line(big, dark, (c + 7 * S, c), (c - 7 * S, c), 3 * S)
        pygame.draw.line(big, dark, (c - 7 * S, c), (c - S, c - 6 * S), 3 * S)
        pygame.draw.line(big, dark, (c - 7 * S, c), (c - S, c + 6 * S), 3 * S)
        for end in ((c + 7 * S, c), (c - 7 * S, c), (c - S, c - 6 * S),
                    (c - S, c + 6 * S)):
            pygame.draw.circle(big, dark, end, int(1.5 * S))
        _text[key] = pygame.transform.smoothscale(big, (size, size))
    return _text[key]


MODE_CARDS = [
    (Button(CARD_X["Human"], CARD_Y, CW, CH, "", "select_human"), "Human",
     "HUMAN MODE", []),
    (Button(CARD_X["AI"], CARD_Y, CW, CH, "", "select_ai"), "AI",
     "AI MODE", []),
]
LEVEL_CARDS = [
    (Button(LVL_X, LVL_Y[0], LVL_W, LVL_H, "", "select_easy"), "Easy",
     "First Shift", "Relaxed pace"),
    (Button(LVL_X, LVL_Y[1], LVL_W, LVL_H, "", "select_medium"), "Medium",
     "Lunch Rush", "Busier shift"),
    (Button(LVL_X, LVL_Y[2], LVL_W, LVL_H, "", "select_hard"), "Hard",
     "Rush Hour", "Toughest shift"),
]
HILL = Button(TK_X + 24, TK_Y + 246, TK_W - 48, 44, "",
              "toggle_hill_climbing")
# "Begin Shift" reuses the official start_game action
BEGIN = BeginButton(TK_X + 30, TK_Y + 336, 320, 56, "BEGIN SHIFT",
                    "start_game")
BACK = BackButton(36, 28, 132, 44, "Back", "go_home")

# the little street pictures on the difficulty rows
SCENES = {
    "Easy": dict(
        sky=((249, 115, 22), (253, 186, 116)), blds=(194, 65, 12),
        road=(124, 45, 18), dash=(255, 237, 213), win=None,
        glass=(254, 215, 170), body=(15, 23, 42), tail=False,
        cars=[(20, 0, 38), (120, 1, 30)]),
    "Medium": dict(
        sky=((154, 52, 18), (251, 146, 60)), blds=(124, 45, 18),
        road=(67, 20, 7), dash=(254, 215, 170), win=None,
        glass=(254, 215, 170), body=(15, 23, 42), tail=False,
        cars=[(10, 0, 28), (100, 0, 28), (50, 1, 22), (140, 1, 22)]),
    "Hard": dict(
        sky=((6, 12, 38), (30, 42, 120)), blds=(22, 39, 90),
        road=(6, 12, 32), dash=(59, 89, 170), win=(96, 165, 250),
        glass=(147, 197, 253), body=(71, 85, 125), tail=True,
        cars=[(5, 0, 14), (48, 0, 14), (92, 0, 14), (135, 0, 14),
              (20, 1, 11), (75, 1, 11), (130, 1, 11)]),
}
BLDS = [(0, 40, 26), (30, 26, 34), (68, 42, 26), (98, 32, 34), (136, 40, 40)]

_art = {}
_live = {"last": 0, "Human": 0.0, "AI": 0.0, "Easy": 0.0, "Medium": 0.0,
         "Hard": 0.0}
_text = {}


# ------------------------------------------------------------ small helpers
def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _grad(w, h, stops):
    """A top-to-bottom colour fade. stops = [(0..1, colour), ...]."""
    pic = pygame.Surface((w, h))
    for y in range(h):
        f = y / (h - 1)
        color = stops[-1][1]
        for i in range(len(stops) - 1):
            a, b = stops[i], stops[i + 1]
            if b[0] >= f:
                color = _mix(a[1], b[1], (f - a[0]) / max(1e-6, b[0] - a[0]))
                break
        pygame.draw.line(pic, color, (0, y), (w, y))
    return pic


def _spaced(text, size, color, gap=3):
    """Bold letters with a little extra space between them."""
    font = theme.get_font(size, True)
    pics = [font.render(ch, True, color) for ch in text]
    width = sum(p.get_width() + gap for p in pics) - gap
    out = pygame.Surface((width, font.get_height()), pygame.SRCALPHA)
    x = 0
    for pic in pics:
        out.blit(pic, (x, 0))
        x += pic.get_width() + gap
    return out


def _sp(text, size, color, gap=3):
    """Same as _spaced, but remembered so it is only drawn once."""
    key = ("sp", text, size, color, gap)
    if key not in _text:
        _text[key] = _spaced(text, size, color, gap)
    return _text[key]


def _put(surface, text, size, color, x, y, bold=True, align="left"):
    """Draw one line of text and line it up left, right or centre."""
    pic = theme.get_font(size, bold).render(text, True, color)
    rect = pic.get_rect()
    if align == "left":
        rect.midleft = (x, y)
    elif align == "right":
        rect.midright = (x, y)
    else:
        rect.center = (x, y)
    surface.blit(pic, rect)
    return rect


def _poster_font(size):
    if pygame.font.match_font("impact"):
        return pygame.font.SysFont("impact", size)
    return theme.get_font(int(size * 0.8), True)


def _poster(text, color, shadow, size=96, gap=3, off=(5, 6)):
    """Big tight poster letters with a hard offset shadow."""
    font = _poster_font(size)
    mains = [font.render(ch, True, color) for ch in text]
    shads = [font.render(ch, True, shadow) for ch in text]
    width = sum(p.get_width() + gap for p in mains) - gap
    full = pygame.Surface((width + off[0], font.get_height() + off[1]),
                          pygame.SRCALPHA)
    x = 0
    for main, shad in zip(mains, shads):
        full.blit(shad, (x + off[0], off[1]))
        x += main.get_width() + gap
    x = 0
    for main in mains:
        full.blit(main, (x, 0))
        x += main.get_width() + gap
    box = full.get_bounding_rect()
    out = pygame.Surface(box.size, pygame.SRCALPHA)
    out.blit(full, (0, 0), box)
    return out


def _skyline(seed, w, h, body, edge, widths, heights, wins, lit, unlit,
             blink=0.0):
    """A strip of buildings whose ends match, so it can scroll forever."""
    rng = random.Random(seed)
    pic = pygame.Surface((w, h))
    pic.fill(KEY)
    blinkers = []
    x = 0
    while x != w:
        bw = rng.randint(*widths)
        if widths[0] > w - x - bw:
            bw = w - x
        bh = rng.randint(*heights)
        top = h - bh
        pygame.draw.rect(pic, body, (x, top, bw, bh))
        pygame.draw.rect(pic, edge, (x, top, bw, 3))
        for wy in range(top + 12, h - 8, 20):
            for wx in range(x + 8, x + bw - 12, 14):
                roll = rng.random()
                if lit > roll:
                    pygame.draw.rect(pic, rng.choice(wins), (wx, wy, 6, 9))
                else:
                    pygame.draw.rect(pic, unlit, (wx, wy, 6, 9))
                    if lit + blink > roll:
                        blinkers.append((wx, wy, rng.choice(wins),
                                         rng.uniform(2.0, 6.0),
                                         rng.random() * 6))
        x += bw
    pic = pic.convert()
    pic.set_colorkey(KEY, pygame.RLEACCEL)
    return {"pic": pic, "blinkers": blinkers, "w": w, "h": h}


# ------------------------------------------------------------ artwork
def _build_rider():
    """The home-screen rider: navy bike, cream jacket, drawn bigger."""
    names = ("ORG", "ORG_D", "ORG_L", "JACKET", "JACKET_D")
    saved = [getattr(hs, n) for n in names]
    hs.ORG, hs.ORG_D, hs.ORG_L = (30, 41, 59), (15, 23, 42), (71, 85, 105)
    hs.JACKET, hs.JACKET_D = (255, 237, 213), (254, 215, 170)
    try:
        art = hs._build_bike()
    finally:
        for name, value in zip(names, saved):
            setattr(hs, name, value)

    def big(pic):
        size = (int(pic.get_width() * RK), int(pic.get_height() * RK))
        return pygame.transform.smoothscale(pic, size).convert_alpha()

    return {"body": big(art["body"]), "shadow": big(art["shadow"]),
            "wheels": [big(wheel) for wheel in art["wheels"]]}


def _build_drone():
    S = 4
    w, h = 150, 90
    big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)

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

    LIGHT, MID, DARK = (219, 234, 254), (147, 197, 253), (15, 30, 86)
    limb(MID, (44, 32), (16, 20), 4)                         # arms
    limb(MID, (106, 32), (134, 20), 4)
    for c in ((16, 20), (134, 20)):
        disc(DARK, c, 7)
        disc(SKY, c, 4)
    limb(DARK, (66, 50), (66, 60), 1.8)                      # straps
    limb(DARK, (84, 50), (84, 60), 1.8)
    box(LIGHT, (56, 60, 38, 24), 4)                          # parcel
    box(SKY, (71, 60, 8, 24), 0)
    box(MID, (56, 60, 38, 6), 3)
    box(MID, (32, 26, 86, 26), 13)                           # body
    box(LIGHT, (32, 26, 86, 14), 13)
    pygame.draw.ellipse(big, SKY, [60 * S, 14 * S, 30 * S, 20 * S])
    disc(DARK, (75, 42), 6)                                  # camera eye
    disc(SKY, (75, 42), 3.6)
    size = (int(w * DS), int(h * DS))
    body = pygame.transform.smoothscale(big, size).convert_alpha()
    prop = pygame.Surface((int(46 * DS), 10), pygame.SRCALPHA)
    pygame.draw.ellipse(prop, (219, 234, 254, 160), prop.get_rect())
    return {"body": body, "prop": prop.convert_alpha(),
            "motors": [(16, 12), (134, 12)]}


def _round_mask(w, h, radius):
    S = 4
    big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
    pygame.draw.rect(big, (255, 255, 255, 255), big.get_rect(),
                     border_radius=radius * S)
    return pygame.transform.smoothscale(big, (w, h)).convert_alpha()


def _rbox(w, h, radius, color):
    """A smooth filled rounded box (colour may carry an alpha)."""
    S = 4
    big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
    pygame.draw.rect(big, color, big.get_rect(), border_radius=radius * S)
    return pygame.transform.smoothscale(big, (w, h)).convert_alpha()


def _border(w, h, radius, color, width):
    S = 4
    big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
    pygame.draw.rect(big, color, big.get_rect(), width * S,
                     border_radius=radius * S)
    return pygame.transform.smoothscale(big, (w, h)).convert_alpha()


def _card_glow(color, w=CW, h=CH):
    pad = 40
    glow = pygame.Surface((w + 2 * pad, h + 2 * pad), pygame.SRCALPHA)
    for i in range(18):
        grow = 36 - 2 * i
        rect = pygame.Rect(pad - grow, pad - grow, w + 2 * grow,
                           h + 2 * grow)
        pygame.draw.rect(glow, (*color, 8 + i * 5), rect, 3,
                         border_radius=18 + grow)
    return glow


def _cloud(w):
    pic = pygame.Surface((w, 30), pygame.SRCALPHA)
    pygame.draw.rect(pic, (*CREAM, 150), (0, 12, w, 16), border_radius=8)
    pygame.draw.rect(pic, (*CREAM, 150), (w // 4, 2, w // 2, 20),
                     border_radius=10)
    return pic


def _pill(w, h, color):
    """A glossy pill: the colour, with a lighter shine across the top."""
    key = ("pill", w, h, color)
    if key not in _text:
        S = 4
        big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
        pygame.draw.rect(big, color, big.get_rect(), border_radius=h * S // 2)
        shine = _mix(color, (255, 225, 180), 0.55)
        pygame.draw.rect(big, shine, (5 * S, 3 * S, (w - 10) * S,
                                      (h // 2 - 3) * S),
                         border_radius=(h // 2 - 3) * S // 2)
        _text[key] = pygame.transform.smoothscale(big, (w, h))
    return _text[key]


def _radio(on):
    key = ("radio", on)
    if key not in _text:
        S = 4
        size = 34
        big = pygame.Surface((size * S, size * S), pygame.SRCALPHA)
        c = size * S // 2
        if on:
            pygame.draw.circle(big, (249, 115, 22), (c, c), 14 * S)
            pygame.draw.circle(big, CREAM, (c, c), 5 * S)
        else:
            pygame.draw.circle(big, (59, 130, 246), (c, c), 14 * S, 3 * S)
        _text[key] = pygame.transform.smoothscale(big, (size, size))
    return _text[key]


def _switch(on, hover):
    key = ("switch", on, hover)
    if key not in _text:
        S = 4
        w, h = 60, 30
        big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
        if on:
            track = (255, 134, 40) if hover else (249, 115, 22)
        else:
            track = (184, 196, 211) if hover else (203, 213, 225)
        pygame.draw.rect(big, track, big.get_rect(), border_radius=h * S // 2)
        knob = (w - 15) if on else 15
        pygame.draw.circle(big, (255, 255, 255) if not on else CREAM,
                           (knob * S, h * S // 2), 11 * S)
        _text[key] = pygame.transform.smoothscale(big, (w, h))
    return _text[key]


def _build_scene(cfg):
    pic = _grad(THUMB_W, THUMB_H, [(0, cfg["sky"][0]), (0.68, cfg["sky"][1]),
                                   (1, cfg["sky"][1])]).convert_alpha()
    return pic


def _scene_static(level):
    cfg = SCENES[level]
    pic = _build_scene(cfg)
    if level == "Easy":
        pygame.draw.circle(pic, CREAM, (140, 26), 15)
    elif level == "Medium":
        pygame.draw.circle(pic, (254, 215, 170), (128, 60), 20)
    else:
        pygame.draw.circle(pic, (219, 234, 254), (148, 22), 10)
        pygame.draw.circle(pic, (14, 22, 70), (153, 19), 9)
    for x, top, bw in BLDS:
        pygame.draw.rect(pic, cfg["blds"], (x, top, bw, 70 - top))
        if cfg["win"]:
            for wx in range(x + 6, x + bw - 6, 10):
                for wy in range(top + 6, 62, 12):
                    if (wx + wy) % 3 != 0:
                        pygame.draw.rect(pic, cfg["win"], (wx, wy, 3, 5))
    pygame.draw.rect(pic, cfg["road"], (0, 68, THUMB_W, THUMB_H - 68))
    for x in range(6, THUMB_W, 28):
        pygame.draw.rect(pic, cfg["dash"], (x, 83, 14, 2))
    return pic


def _build():
    # ---- HUMAN card: a warm orange day
    day_bg = _grad(CW, ROAD, [(0, (244, 100, 10)), (1, (253, 160, 80))])
    day_bg.blit(hs._glow((190, 190), CREAM, 24, 170), (430 - 95, 86 - 95))
    road = pygame.Surface((CW, CH - ROAD))
    road.fill((124, 45, 18))
    pygame.draw.rect(road, (154, 52, 18), (0, 0, CW, 8))
    wins = [(255, 237, 213), (254, 215, 170)]
    day = {
        "bg": day_bg.convert(), "road": road.convert(),
        "far": _skyline(1, 1040, 170, (225, 95, 15), (240, 125, 50),
                        (60, 100), (70, 110), wins, 0.1, (205, 85, 14)),
        "mid": _skyline(2, 1040, 170, (205, 78, 12), (230, 110, 40),
                        (56, 96), (80, 125), wins, 0.2, (186, 70, 12)),
        "near": _skyline(3, 1040, 170, (170, 58, 10), (205, 85, 25),
                         (70, 120), (80, 150), wins, 0.28, (150, 52, 10),
                         blink=0.08),
        "rider": _build_rider(),
        "clouds": [(_cloud(90), 40, 152, 9.0), (_cloud(70), 260, 170, 6.0),
                   (_cloud(110), 420, 158, 7.5)],
    }
    # ---- AI card: a deep blue night
    night_bg = _grad(CW, ROAD, [(0, (5, 10, 30)), (1, (16, 32, 84))])
    floor = pygame.Surface((CW, CH - ROAD))
    floor.fill((6, 12, 32))
    pygame.draw.rect(floor, (59, 130, 246), (0, 0, CW, 3))
    rng = random.Random(5)
    stars = []
    while len(stars) != 46:
        x, y = rng.randrange(CW), rng.randrange(0, 200)
        if x > 330 or y > 150:                    # keep the heading clear
            stars.append((x, y, rng.random() * 6.3, rng.choice((1, 2, 2)),
                          rng.uniform(0.8, 2.4)))
    swins = [(96, 165, 250), (147, 197, 253)]
    night = {
        "bg": night_bg.convert(), "floor": floor.convert(), "stars": stars,
        "far": _skyline(11, 1040, 170, (12, 26, 70), (26, 48, 110),
                        (60, 100), (70, 110), swins, 0.1, (20, 38, 92)),
        "mid": _skyline(12, 1040, 170, (17, 34, 88), (36, 64, 136),
                        (56, 96), (80, 125), swins, 0.2, (26, 48, 108)),
        "near": _skyline(13, 1040, 170, (22, 42, 108), (50, 88, 170),
                         (70, 120), (80, 150), swins, 0.28, (32, 58, 124),
                         blink=0.08),
        "drone": _build_drone(),
    }
    # ---- shared bits
    black = pygame.Surface((CW, CH))
    black.fill((0, 0, 0))
    white = pygame.Surface((CW, CH))
    white.fill((255, 255, 255))
    backdrop = _grad(W, H, [(0, (3, 7, 22)), (0.7, (9, 20, 60)),
                            (1, (14, 32, 92))]).convert()
    # ---- step 2 pieces: the ticket, its shadow, the row cards
    S = 4
    paper_big = pygame.Surface((TK_W * S, TK_H * S), pygame.SRCALPHA)
    pygame.draw.rect(paper_big, (255, 247, 237), paper_big.get_rect(),
                     border_radius=22 * S)
    for nx in (0, TK_W * S):                      # the two tear-off notches
        pygame.draw.circle(paper_big, (0, 0, 0, 0), (nx, PERF * S), 13 * S)
    paper = pygame.transform.smoothscale(paper_big, (TK_W, TK_H))
    for x in range(30, TK_W - 30, 16):
        paper.fill((253, 186, 116), (x, PERF - 1, 9, 3))
    paper.fill((253, 186, 116), (32, 64, TK_W - 64, 2))
    pad = 30
    shadow = pygame.Surface((TK_W + 2 * pad, TK_H + 2 * pad), pygame.SRCALPHA)
    for i in range(16):
        grow = 16 - i
        pygame.draw.rect(shadow, (0, 0, 0, 4 + i * 5),
                         (pad - grow, pad - grow, TK_W + 2 * grow,
                          TK_H + 2 * grow), border_radius=22 + grow)
    _art.update(
        day=day, night=night, black=black, white=white,
        card=pygame.Surface((CW, CH), pygame.SRCALPHA),
        mask=_round_mask(CW, CH, 22),
        border={"Human": (_border(CW, CH, 22, (254, 215, 170), 4),
                          _border(CW, CH, 22, (255, 247, 237), 5)),
                "AI": (_border(CW, CH, 22, (59, 130, 246), 4),
                       _border(CW, CH, 22, (147, 197, 253), 5))},
        glow={"Human": _card_glow((249, 115, 22)),
              "AI": _card_glow((59, 130, 246))},
        backdrop=backdrop,
        words={"Human": _poster("HUMAN", CREAM, (15, 23, 42)),
               "AI": _poster("AI", (248, 250, 252), (59, 130, 246))},
        bd_city=_skyline(21, 1400, 110, (11, 24, 70), (24, 48, 112),
                         (70, 120), (50, 100), [(59, 100, 190)], 0.1,
                         (20, 40, 96)),
        bd_stars=[(rng.randrange(W), rng.randrange(0, 420),
                   rng.random() * 6.3, rng.choice((1, 1, 2)),
                   rng.uniform(0.8, 2.4)) for _ in range(110)],
        tk_paper=paper.convert_alpha(), tk_shadow=shadow,
        thumbs={lvl: _scene_static(lvl) for lvl in SCENES},
        thumb_mask=_round_mask(THUMB_W, THUMB_H, 14),
        row_base=_rbox(LVL_W, LVL_H, 18, (11, 21, 53, 240)),
        row_hover=_rbox(LVL_W, LVL_H, 18, (255, 255, 255, 18)),
        row_glow=_card_glow((249, 115, 22), LVL_W, LVL_H),
        row_border={"on": _border(LVL_W, LVL_H, 18, (251, 146, 60), 4),
                    "off": _border(LVL_W, LVL_H, 18, (59, 130, 246, 110), 3),
                    "hover": _border(LVL_W, LVL_H, 18, (96, 165, 250), 3)})


# ------------------------------------------------------------ moving scenes
def _scroll(surface, layer, offset):
    x = -(int(offset) % layer["w"])
    y = ROAD - layer["h"]
    surface.blit(layer["pic"], (x, y))
    surface.blit(layer["pic"], (x + layer["w"], y))
    t = pygame.time.get_ticks() / 1000
    for wx, wy, color, period, phase in layer["blinkers"]:
        if int((t + phase) / period) % 2 == 0:
            sx = (wx - int(offset)) % layer["w"]
            if CW > sx:
                surface.fill(color, (sx, y + wy, 6, 9))


def _scene_day(s, t):
    art = _art["day"]
    s.blit(art["bg"], (0, 0))
    pulse = 1.0 + 0.04 * math.sin(t * 1.6)                  # the sun
    pygame.draw.circle(s, CREAM, (430, 86), int(34 * pulse))
    for cloud, x, y, speed in art["clouds"]:
        cx = (x + t * speed) % (CW + 200) - 100
        s.blit(cloud, (cx, y))
    _scroll(s, art["far"], t * 6)
    _scroll(s, art["mid"], t * 16)
    _scroll(s, art["near"], t * 40)
    s.blit(art["road"], (0, ROAD))
    road = t * 220
    for x in range(-(int(road) % 90) - 90, CW, 90):
        s.fill((255, 237, 213), (x, 384, 52, 4))

    rider = art["rider"]
    bx = 120 + 14 * math.sin(t * 0.55)
    by = 195
    bob = RK * (1.2 * math.sin(t * 17) + 0.6 * math.sin(t * 31))
    s.blit(rider["shadow"], (bx + 6 * RK, by + 104 * RK))
    wheel = rider["wheels"][int((t * 825) % 360) // 5]
    for cx in (34, 122):
        s.blit(wheel, wheel.get_rect(center=(bx + cx * RK,
                                             by + 92 * RK + 0.4 * bob)))
    s.blit(rider["body"], (bx, by + bob))
    neck = (bx + 72 * RK, by + 27 * RK + bob)               # waving scarf
    points = [neck]
    for k in range(1, 5):
        points.append((neck[0] - 9 * RK * k, neck[1] + 2 * RK * k
                       + 4 * math.sin(t * 22 + k * 1.1)))
    pygame.draw.lines(s, (249, 115, 22), False, points, 7)


def _curve(u):
    return 160 + 240 * u, 292 - 30 * math.sin(math.pi * u)


def _scene_night(s, t):
    art = _art["night"]
    s.blit(art["bg"], (0, 0))
    for x, y, phase, size, speed in art["stars"]:
        level = 0.3 + 0.7 * (0.5 + 0.5 * math.sin(t * speed + phase))
        s.fill(_mix((20, 30, 70), (255, 255, 255), level), (x, y, size, size))
    top = art["bg"].get_at((440, 70))[:3]                   # crescent moon
    pygame.draw.circle(s, (219, 234, 254), (430, 82), 30)
    pygame.draw.circle(s, top, (442, 74), 27)
    _scroll(s, art["far"], t * 5)
    _scroll(s, art["mid"], t * 12)
    _scroll(s, art["near"], t * 30)
    s.blit(art["floor"], (0, ROAD))
    for x in range(-(int(t * 60) % 64), CW, 64):            # glowing floor
        pygame.draw.aaline(s, (20, 40, 100), (x, ROAD + 3),
                           (x + (x - 260) * 0.5, CH))

    pts = [_curve(i / 60) for i in range(61)]               # the route
    for i in range(60):
        if (i - int(t * 10)) % 4 in (0, 1):
            pygame.draw.line(s, SKY, pts[i], pts[i + 1], 3)
    sx, sy = pts[0]
    pygame.draw.circle(s, SKY_L, (int(sx), int(sy)), 8, 3)
    ex, ey = pts[-1]
    pygame.draw.circle(s, SKY, (int(ex), int(ey)), 9)
    pygame.draw.circle(s, ICE, (int(ex), int(ey)), 4)

    drone = art["drone"]
    u = 0.5 - 0.5 * math.cos(t * 0.45)
    px, py = _curve(u)
    body = drone["body"]
    dx = px - body.get_width() / 2
    dy = py - 50 + 4 * math.sin(t * 2.2)
    s.blit(body, (dx, dy))
    for i, (mx, my) in enumerate(drone["motors"]):
        prop = drone["prop"]
        prop.set_alpha(int(150 + 70 * math.sin(t * 43 + i * 1.7)))
        s.blit(prop, prop.get_rect(center=(dx + mx * DS, dy + (my - 4) * DS)))


# ------------------------------------------------------------ drawing: step 1
def _subtitle(mode, hv, chosen):
    left = mode == "Human"
    if hv > 0.5:
        text = "CLICK TO CHOOSE"
    else:
        text = "YOU DRIVE" if left else "IT DRIVES"
    key = (mode, text)
    if key not in _text:
        _text[key] = _spaced(text, 18, (67, 20, 7) if left else SKY, 4)
    return _text[key]


def _draw_card(surface, mode, hv, other, t, state):
    x = CARD_X[mode]
    y = CARD_Y - int(12 * hv)
    if hv > 0.02:
        glow = _art["glow"][mode]
        glow.set_alpha(int(255 * hv))
        surface.blit(glow, (x - 40, y - 40))
    card = _art["card"]
    (_scene_day if mode == "Human" else _scene_night)(card, t)

    word = _art["words"][mode]                              # the heading
    card.blit(word, (30, 26))
    sub = _subtitle(mode, hv, state.mode == mode)
    card.blit(sub, (34, 26 + word.get_height() + 14))

    if hv > 0.01:
        _art["white"].set_alpha(int(22 * hv))
        card.blit(_art["white"], (0, 0))
    if other > 0.01:
        _art["black"].set_alpha(int(110 * other))
        card.blit(_art["black"], (0, 0))
    card.blit(_art["mask"], (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surface.blit(card, (x, y))
    surface.blit(_art["border"][mode][1 if hv > 0.5 else 0], (x, y))


def _draw_step_one(surface, state, t, dt):
    pos = pygame.mouse.get_pos()
    over = None
    if not BACK.rect.collidepoint(pos):
        for button, mode, *_ in MODE_CARDS:
            if button.rect.collidepoint(pos):
                over = mode
    for mode in ("Human", "AI"):
        goal = 1.0 if over == mode else 0.0
        _live[mode] += (goal - _live[mode]) * min(1, dt * 10)

    label = _sp("CHOOSE YOUR MODE", 16, SKY, 6)
    surface.blit(label, label.get_rect(center=(640, 78)))
    theme.draw_text(surface, "Who controls the city?", (640, 128), 46,
                    theme.TEXT, True, True)
    _draw_card(surface, "Human", _live["Human"], _live["AI"], t, state)
    _draw_card(surface, "AI", _live["AI"], _live["Human"], t, state)


def _backdrop(surface, t):
    """A calm night city behind both steps."""
    surface.blit(_art["backdrop"], (0, 0))
    for x, y, phase, size, speed in _art["bd_stars"]:
        level = 0.3 + 0.7 * (0.5 + 0.5 * math.sin(t * speed + phase))
        surface.fill(_mix((20, 30, 70), (255, 255, 255), level),
                     (x, y, size, size))
    city = _art["bd_city"]
    x = -(int(t * 6) % city["w"])
    surface.blit(city["pic"], (x, H - city["h"]))
    surface.blit(city["pic"], (x + city["w"], H - city["h"]))


# ------------------------------------------------------------ drawing: step 2
def _thumb(level, t):
    """The little moving street picture for one difficulty row."""
    cfg = SCENES[level]
    pic = _art["thumbs"][level].copy()
    for x0, lane, speed in cfg["cars"]:
        x = int((x0 + t * speed) % (THUMB_W + 60) - 40)
        y = 71 if lane == 0 else 85
        pygame.draw.rect(pic, cfg["body"], (x, y, 28, 9), border_radius=3)
        pygame.draw.rect(pic, cfg["body"], (x + 6, y - 5, 15, 6),
                         border_radius=2)
        pygame.draw.rect(pic, cfg["glass"], (x + 8, y - 4, 11, 3))
        pygame.draw.rect(pic, (254, 240, 138), (x + 25, y + 3, 3, 3))
        if cfg["tail"]:
            pygame.draw.rect(pic, (239, 68, 68), (x, y + 2, 3, 4))
    pic.blit(_art["thumb_mask"], (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return pic


def _draw_level(surface, button, level, nickname, detail, selected, hv, t):
    r = button.rect
    if selected:
        surface.blit(_art["row_glow"], (r.x - 40, r.y - 40))
    surface.blit(_art["row_base"], r.topleft)
    if hv > 0.01:
        _art["row_hover"].set_alpha(int(255 * hv))
        surface.blit(_art["row_hover"], r.topleft)
    surface.blit(_thumb(level, t), (r.x + 14, r.y + 12))

    name = _sp(level.upper(), 34, (248, 250, 252), 4)
    surface.blit(name, name.get_rect(midleft=(r.x + 216, r.y + 44)))
    sub_color = (253, 186, 116) if selected else (147, 197, 253)
    _put(surface, nickname + "  " + DOT + "  " + detail.lower(), 19,
         sub_color, r.x + 216, r.y + 86, False, "left")

    radio = _radio(selected)
    surface.blit(radio, radio.get_rect(center=(r.right - 44, r.centery)))
    if selected:
        surface.blit(_art["row_border"]["on"], r.topleft)
    elif hv > 0.5:
        surface.blit(_art["row_border"]["hover"], r.topleft)
    else:
        surface.blit(_art["row_border"]["off"], r.topleft)


def _draw_ticket(surface, state):
    x0, y0 = TK_X, TK_Y
    ai = state.mode == "AI"
    surface.blit(_art["tk_shadow"], (x0 - 30, y0 - 30 + 10))
    surface.blit(_art["tk_paper"], (x0, y0))

    head = _sp("SHIFT TICKET", 17, (194, 65, 12), 5)
    surface.blit(head, head.get_rect(center=(x0 + TK_W // 2, y0 + 40)))

    label_color = (154, 52, 18)
    ink = (15, 23, 42)
    right = x0 + TK_W - 36

    def row(name, value, ry, size=22):
        pic = _sp(name, 15, label_color, 3)
        surface.blit(pic, pic.get_rect(midleft=(x0 + 36, y0 + ry)))
        _put(surface, value, size, ink, right, y0 + ry, True, "right")

    if ai:
        row("MODE", "AI", 112)
        row("LEVEL", state.difficulty, 164)
        row("TOOL", "A*", 216)
        pic = _sp("HILL CLIMBING", 15, label_color, 3)
        surface.blit(pic, pic.get_rect(midleft=(x0 + 36, y0 + 268)))
        hover = HILL.rect.collidepoint(pygame.mouse.get_pos())
        sw = _switch(state.hill_climbing_enabled, hover)
        surface.blit(sw, sw.get_rect(midright=(right + 8, y0 + 268)))
    else:
        row("MODE", "Human", 124)
        row("LEVEL", state.difficulty, 184)
        row("TOOLS", "BFS  " + DOT + "  DFS  " + DOT + "  A*", 244, 20)


def _draw_step_two(surface, state, t, dt):
    pos = pygame.mouse.get_pos()
    for button, level, *_ in LEVEL_CARDS:
        goal = 1.0 if button.rect.collidepoint(pos) else 0.0
        _live[level] += (goal - _live[level]) * min(1, dt * 10)

    label = _sp("SET UP YOUR SHIFT", 16, SKY, 6)
    surface.blit(label, label.get_rect(center=(640, 78)))
    theme.draw_text(surface, "Choose your challenge", (640, 128), 46,
                    theme.TEXT, True, True)
    for button, level, nickname, detail in LEVEL_CARDS:
        _draw_level(surface, button, level, nickname, detail,
                    state.difficulty == level, _live[level], t)
    _draw_ticket(surface, state)
    BEGIN.draw(surface)


def draw_setup_screen(surface, state):
    if not _art:
        _build()
    now = pygame.time.get_ticks()
    t = now / 1000
    dt = min(0.05, (now - _live["last"]) / 1000) if _live["last"] else 0.016
    _live["last"] = now

    _backdrop(surface, t)
    if _step == 1:
        _draw_step_one(surface, state, t, dt)
    else:
        _draw_step_two(surface, state, t, dt)
    BACK.draw(surface)


def handle_setup_event(event, state):
    global _step

    if _step == 1:
        if BACK.handle_event(event):
            return {"action": "go_home"}
        for button, *_ in MODE_CARDS:
            result = button.handle_event(event)
            if result:
                _step = 2
                return result
        return None

    if BACK.handle_event(event):
        _step = 1               # stay on setup, so no action is needed
        return None

    buttons = [card[0] for card in LEVEL_CARDS] + [BEGIN]
    if state.mode == "AI":
        buttons.append(HILL)
    for button in buttons:
        result = button.handle_event(event)
        if result:
            if button is BEGIN:
                _step = 1       # ready for the next visit
            return result
    return None