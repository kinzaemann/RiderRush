"""How to Play screen: three tabs (Basics, Algorithms, Scoring)."""
import math

import pygame

from ui import sidebar, theme
from ui.game_screen import (DARK, GREEN, PillButton, _face, _heads, _heading,
                            _say)

HELP_BACK = PillButton(515, 630, 250, 56, "Back to Home", "go_home")
TABS = [("Basics", PillButton(336, 100, 192, 50, "Basics", "tab")),
        ("Algorithms", PillButton(544, 100, 192, 50, "Algorithms", "tab")),
        ("Scoring", PillButton(752, 100, 192, 50, "Scoring", "tab"))]

_view = {"tab": "Basics"}
_art = {}

YELLOW = (250, 204, 21)
RED_TEXT = (248, 113, 113)
SOFT = (203, 213, 225)
MUTED = (148, 163, 184)
GRID = (36, 52, 84)
GOAL = (129, 140, 248)

# tiny route pictures: (column, row) on a 5 x 3 grid of crossroads
ROUTES = {
    "BFS": {"color": theme.BFS_COLOR, "dashed": False,
            "seen": [(0, 2), (1, 2), (0, 1), (2, 2), (1, 1), (0, 0), (3, 2),
                     (2, 1), (1, 0)],
            "path": [(0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (4, 1),
                     (4, 0)]},
    "DFS": {"color": theme.DFS_COLOR, "dashed": True, "seen": [],
            "path": [(0, 2), (0, 0), (1, 0), (1, 1), (2, 1), (2, 0), (3, 0),
                     (3, 2), (4, 2), (4, 0)]},
    "A*": {"color": theme.ASTAR_COLOR, "dashed": False,
           "seen": [(1, 2), (2, 1), (3, 1)],
           "path": [(0, 2), (1, 2), (2, 1), (3, 1), (4, 0)]},
}
ALGO_TEXT = {
    "BFS": ("Checks nearby places first.", "Uses the fewest roads.",
            "SPREADS OUT", (125, 211, 252)),
    "DFS": ("Follows one road as far as it", "can, then turns back.",
            "DIVES DEEP", (253, 224, 71)),
    "A*": ("Uses a smart guess of the way", "left to head toward the goal.",
           "SMART GUESS", (134, 239, 172)),
}


def _center_heading(surface, text, cx, cy, size, color=theme.TEXT):
    """Poster heading centred on cx."""
    _heading(surface, text, -2000, cy, size, color)    # builds the picture
    width = _heads[(text, size, color, 2)].get_width()
    _heading(surface, text, cx - width // 2, cy, size, color)


def _dashed(surf, color, points, width, dash, gap):
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        dx, dy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        pos = 0
        while length > pos:
            end = min(length, pos + dash)
            pygame.draw.line(surf, color, (a[0] + dx * pos, a[1] + dy * pos),
                             (a[0] + dx * end, a[1] + dy * end), width)
            pos += dash + gap


def _diagram(name):
    """A smooth 324 x 168 picture of how one algorithm finds its way."""
    if name in _art:
        return _art[name]
    S = 4
    big = pygame.Surface((324 * S, 168 * S), pygame.SRCALPHA)
    info = ROUTES[name]
    color = info["color"]

    def at(cell):
        return ((40 + 61 * cell[0]) * S, (34 + 50 * cell[1]) * S)

    for col in range(5):
        for row in range(3):
            pygame.draw.circle(big, GRID, at((col, row)), int(3.5 * S))
    for cell in info["seen"]:
        pygame.draw.circle(big, (*color, 115), at(cell), 8 * S)
    points = [at(cell) for cell in info["path"]]
    if info["dashed"]:
        _dashed(big, color, points, 5 * S, 16 * S, 10 * S)
    else:
        pygame.draw.lines(big, color, False, points, 5 * S)
        for point in points:
            pygame.draw.circle(big, color, point, int(2.5 * S))
    pygame.draw.circle(big, theme.TEXT, at(info["path"][0]), 11 * S)
    pygame.draw.circle(big, GOAL, at(info["path"][-1]), 11 * S)
    _art[name] = pygame.transform.smoothscale(big, (324, 168))
    return _art[name]


def _card(surface, rect, edge=sidebar.PANEL_EDGE, width=1.5):
    sidebar.box(surface, rect, 18, sidebar.PANEL_FILL, edge, width)


def _tag(surface, text, ink, tint, x, cy):
    pic = sidebar.spaced(text, 13, ink, 2)
    chip = pygame.Rect(x, cy - 18, pic.get_width() + 36, 36)
    surface.blit(sidebar.rbox(chip.w, chip.h, 18,
                              sidebar.mix(sidebar.PANEL_FILL, tint, 0.22)),
                 chip.topleft)
    surface.blit(pic, pic.get_rect(center=chip.center))


CREAM = (245, 234, 210)
INK = (43, 20, 3)
BLUE = (56, 189, 248)
BLUE_TEXT = (125, 211, 252)
NOTE = (226, 232, 240)


def _glyph(kind, d=88, color=theme.ORANGE):
    """Smooth little pictures (drawn big, then shrunk) for the Basics tab."""
    key = (kind, d, color)
    if key in _art:
        return _art[key]
    S = 4
    k = d * S / 90.0
    if kind == "parcels":
        w, h = 68, 32
    elif kind == "bag":
        w, h = 52, 44
    elif kind == "arrow":
        w, h = 24, 32
    else:
        w, h = d, d
    big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
    c = d * S // 2
    if kind in ("slip", "rider", "assign", "csp", "climb"):
        pygame.draw.circle(big, sidebar.mix(sidebar.PANEL_FILL, color, 0.2),
                           (c, c), c)
        pygame.draw.circle(big, color, (c, c), c, max(1, int(3 * k)))
    if kind == "slip":
        pygame.draw.rect(big, CREAM, (c - 15 * k, c - 21 * k, 30 * k, 42 * k),
                         border_radius=int(4 * k))
        for j in range(3):
            y = c - 10 * k + j * 10 * k
            end = c + 3 * k if j == 2 else c + 9 * k
            pygame.draw.line(big, (160, 122, 74), (c - 9 * k, y), (end, y),
                             max(1, int(3 * k)))
    elif kind == "rider":
        pygame.draw.circle(big, GOAL, (c, c - 10 * k), int(10 * k))
        body = []
        for n in range(17):
            a = math.pi + math.pi * n / 16
            body.append((c + 20 * k * math.cos(a),
                         c + 24 * k + 20 * k * math.sin(a)))
        pygame.draw.polygon(big, GOAL, body)
    elif kind == "assign":
        pygame.draw.rect(big, theme.ORANGE,
                         (c - 26 * k, c - 12 * k, 52 * k, 24 * k),
                         border_radius=int(12 * k))
        dots = [(c - 11 * k, c), (c - 3 * k, c + 7 * k),
                (c + 11 * k, c - 6 * k)]
        pygame.draw.lines(big, INK, False, dots, int(4.5 * k))
        for dot in dots:
            pygame.draw.circle(big, INK, dot, int(2.2 * k))
    elif kind == "climb":
        dots = [(c - 14 * k, c + 10 * k), (c - 4 * k, c - 4 * k),
                (c + 4 * k, c + 2 * k), (c + 16 * k, c - 12 * k)]
        pygame.draw.lines(big, BLUE_TEXT, False, dots, int(4 * k))
        for dot in dots:
            pygame.draw.circle(big, BLUE_TEXT, dot, int(2 * k))
    elif kind == "parcels":
        for x in (0, 38):
            pygame.draw.rect(big, theme.ORANGE, (x * S, 1 * S, 30 * S, 30 * S),
                             border_radius=7 * S)
    elif kind == "bag":
        pygame.draw.ellipse(big, CREAM, (13 * S, 0, 26 * S, 28 * S), 4 * S)
        pygame.draw.rect(big, CREAM, (0, 16 * S, 52 * S, 28 * S),
                         border_radius=7 * S)
    elif kind == "arrow":
        dots = [(5 * S, 4 * S), (19 * S, 16 * S), (5 * S, 28 * S)]
        pygame.draw.lines(big, theme.ORANGE, False, dots, 4 * S)
        for dot in dots:
            pygame.draw.circle(big, theme.ORANGE, dot, 2 * S)
    pic = pygame.transform.smoothscale(big, (w, h))
    if kind == "csp":
        text = theme.get_font(17, True).render("CSP", True, BLUE_TEXT)
        pic.blit(text, text.get_rect(center=(w // 2, h // 2)))
    _art[key] = pic
    return pic


def _accent(card, color):
    """A coloured strip along the top edge, trimmed to the rounded card."""
    key = ("bar", card.w, card.h, color)
    if key not in _art:
        bar = pygame.Surface((card.w, card.h), pygame.SRCALPHA)
        pygame.draw.rect(bar, color, (0, 0, card.w, 6))
        mask = sidebar.rbox(card.w, card.h, 18, (255, 255, 255))
        bar.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        _art[key] = bar
    return _art[key]


def _chip(surface, text, ink, tint, x, cy):
    """A small coloured word-pill. Returns the x where it ends."""
    pic = sidebar.spaced(text, 13, ink, 2)
    chip = pygame.Rect(x, cy - 18, pic.get_width() + 36, 36)
    surface.blit(sidebar.rbox(chip.w, chip.h, 18,
                              sidebar.mix(sidebar.PANEL_FILL, tint, 0.22)),
                 chip.topleft)
    surface.blit(pic, pic.get_rect(center=chip.center))
    return chip.right


def _put(surface, pic, cx, cy):
    surface.blit(pic, pic.get_rect(center=(cx, cy)))


def _draw_basics(surface):
    steps = [("slip", "Pick an order", "Choose a slip in", "the order list."),
             ("rider", "Pick a rider", "A rider holds up", "to 2 orders."),
             ("assign", "Assign Order", "Food is collected",
              "first, then delivered.")]
    for i, (icon, title, line1, line2) in enumerate(steps):
        card = pygame.Rect(64 + i * 400, 172, 352, 170)
        _card(surface, card)
        _put(surface, _glyph(icon, 88), card.x + 66, card.centery)
        sidebar.dot(surface, (card.x + 30, card.y + 26), 15, theme.ORANGE)
        _say(surface, theme.get_font(20, True), i + 1, INK,
             card.x + 30, card.y + 26, "center")
        _say(surface, theme.get_font(26, True), title, theme.TEXT,
             card.x + 128, card.centery - 26)
        _say(surface, theme.get_font(18), line1, MUTED, card.x + 128,
             card.centery + 10)
        _say(surface, theme.get_font(18), line2, MUTED, card.x + 128,
             card.centery + 34)
        if i != 2:
            _put(surface, _glyph("arrow"), card.right + 24, card.centery)

    ai = pygame.Rect(64, 358, 564, 248)
    _card(surface, ai)
    surface.blit(_accent(ai, BLUE), ai.topleft)
    _heading(surface, "AI MODE", ai.x + 28, ai.y + 46, 28, theme.TEXT)
    blocks = [("csp", "CSP", "Assigns orders without breaking any rule."),
              ("climb", "Hill Climbing",
               "Keeps small changes that make the plan better.")]
    for i, (icon, name, text) in enumerate(blocks):
        cy = ai.y + 116 + i * 78
        _put(surface, _glyph(icon, 52, BLUE), ai.x + 54, cy)
        _say(surface, theme.get_font(24, True), name, theme.TEXT,
             ai.x + 100, cy - 13)
        _say(surface, theme.get_font(18), text, SOFT, ai.x + 100, cy + 16)

    know = pygame.Rect(652, 358, 564, 248)
    _card(surface, know)
    surface.blit(_accent(know, theme.ORANGE), know.topleft)
    _heading(surface, "GOOD TO KNOW", know.x + 28, know.y + 46, 28,
             theme.TEXT)
    _put(surface, _glyph("parcels"), know.x + 62, know.y + 102)
    _say(surface, theme.get_font(19, True), "A rider holds 2 orders at most.",
         NOTE, know.x + 116, know.y + 102)
    _put(surface, _glyph("bag"), know.x + 62, know.y + 156)
    _say(surface, theme.get_font(19, True),
         "Food is collected before it is delivered.", NOTE, know.x + 116,
         know.y + 156)
    x = know.x + 28
    for text, ink, tint in (("EASY", (134, 239, 172), GREEN),
                            ("MEDIUM", (253, 224, 71), YELLOW),
                            ("HARD", (252, 165, 165), (239, 68, 68))):
        x = _chip(surface, text, ink, tint, x, know.y + 212) + 10
    _say(surface, theme.get_font(18), "Pick before the shift.", SOFT, x + 10,
         know.y + 212)


def _draw_algorithms(surface):
    for i, name in enumerate(("BFS", "DFS", "A*")):
        card = pygame.Rect(64 + i * 392, 172, 368, 434)
        if name == "A*":
            _card(surface, card, theme.ASTAR_COLOR, 2)
        else:
            _card(surface, card)
        area = pygame.Rect(card.x + 22, card.y + 22, 324, 168)
        sidebar.box(surface, area, 14, DARK, DARK)
        surface.blit(_diagram(name), area.topleft)
        line1, line2, tag, ink = ALGO_TEXT[name]
        _heading(surface, name, card.x + 22, card.y + 236, 38)
        _say(surface, theme.get_font(18), line1, SOFT, card.x + 22,
             card.y + 286)
        _say(surface, theme.get_font(18), line2, SOFT, card.x + 22,
             card.y + 314)
        _tag(surface, tag, ink, ROUTES[name]["color"], card.x + 22,
             card.y + 380)


def _draw_scoring(surface):
    tiles = [("+100", "ON TIME", "Delivered in time", GREEN),
             ("+30", "LATE", "Delivered, but late", YELLOW),
             ("-50", "UNDELIVERED", "Never delivered", RED_TEXT),
             ("-0.1", "EACH DISTANCE UNIT", "Every unit travelled",
              theme.TEXT)]
    for i, (value, label, sub, color) in enumerate(tiles):
        tile = pygame.Rect(64 + i * 294, 172, 270, 220)
        _card(surface, tile)
        _say(surface, _face("bahnschrift", 76, True), value, color,
             tile.centerx, tile.y + 78, "center")
        pic = sidebar.spaced(label, 14, MUTED, 2)
        surface.blit(pic, pic.get_rect(center=(tile.centerx, tile.y + 140)))
        _say(surface, theme.get_font(17), sub, SOFT, tile.centerx,
             tile.y + 174, "center")

    box = pygame.Rect(64, 416, 1152, 190)
    _card(surface, box)
    _heading(surface, "EXAMPLE", box.x + 28, box.y + 38, 26, theme.ORANGE)
    parts = [("2 on time", "+200", GREEN), ("1 late", "+30", YELLOW),
             ("80 distance units", "-8", RED_TEXT)]
    x = box.x + 28
    for text, value, color in parts:
        small = theme.get_font(17)
        big = _face("bahnschrift", 40, True)
        width = max(small.size(text)[0], big.size(value)[0]) + 48
        pill = pygame.Rect(x, box.y + 78, width, 84)
        sidebar.box(surface, pill, 14, DARK, sidebar.PANEL_EDGE, 1.5)
        _say(surface, big, value, color, pill.centerx, pill.y + 34, "center")
        _say(surface, small, text, MUTED, pill.centerx, pill.y + 66,
             "center")
        x = pill.right + 20
        _say(surface, _face("bahnschrift", 36, True),
             "=" if text.startswith("80") else "+", MUTED, x + 10,
             pill.centery, "center")
        x += 40
    total = pygame.Rect(x, box.y + 78, box.right - 28 - x, 84)
    surface.blit(sidebar.rbox(total.w, total.h, 14,
                              sidebar.mix(sidebar.PANEL_FILL, GREEN, 0.2)),
                 total.topleft)
    surface.blit(sidebar.ring(total.w, total.h, 14, GREEN, 2), total.topleft)
    _say(surface, _face("bahnschrift", 44, True), "222", GREEN,
         total.centerx, total.y + 34, "center")
    _say(surface, theme.get_font(17), "points", SOFT, total.centerx,
         total.y + 66, "center")


def draw_help_screen(surface, state):
    surface.fill(theme.BACKGROUND)
    _center_heading(surface, "HOW TO PLAY", 640, 56, 46, theme.ORANGE)
    for name, button in TABS:
        button.kind = "solid" if name == _view["tab"] else "outline"
        button.draw(surface)
    if _view["tab"] == "Algorithms":
        _draw_algorithms(surface)
    elif _view["tab"] == "Scoring":
        _draw_scoring(surface)
    else:
        _draw_basics(surface)
    HELP_BACK.draw(surface)


def handle_help_event(event):
    for name, button in TABS:
        if button.handle_event(event):
            _view["tab"] = name
            return None
    result = HELP_BACK.handle_event(event)
    if result:
        _view["tab"] = "Basics"
    return result