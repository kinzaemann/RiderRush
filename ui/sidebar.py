"""Smooth drawing helpers, the order slips and the rider cards.

Used by game_screen.py. Nothing here changes the game rules: it only draws
what is in `state`, and returns the clickable rectangles.
"""
import math

import pygame

from ui import panels, theme

ORDERS_RECT = pygame.Rect(880, 110, 380, 280)
RIDERS_RECT = pygame.Rect(880, 410, 380, 180)
VISIBLE_ORDERS = 3
LINE = (59, 74, 104)                    # thin grey button outline
LINE_HOVER = (100, 116, 139)

PANEL_FILL = (17, 27, 49)
PANEL_EDGE = (36, 52, 84)
CREAM = (255, 245, 232)
INK = (30, 41, 59)
BROWN = (138, 106, 74)
TEAR = (217, 185, 154)
ORANGE_DARK = (194, 65, 12)
SLATE = (71, 85, 105)
BLUE = (59, 130, 246)

STATUS_INK = {"Pending": (180, 83, 9), "Assigned": (3, 105, 161),
              "Collected": (79, 70, 229), "Delivered": (21, 128, 61)}

_cache = {}
S = 4                                   # draw big, then shrink = smooth


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ------------------------------------------------------------ smooth shapes
def rbox(w, h, radius, color):
    key = ("rbox", w, h, radius, color)
    if key not in _cache:
        big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
        pygame.draw.rect(big, color, big.get_rect(),
                         border_radius=radius * S)
        _cache[key] = pygame.transform.smoothscale(big, (w, h))
    return _cache[key]


def ring(w, h, radius, color, width=2):
    key = ("ring", w, h, radius, color, width)
    if key not in _cache:
        big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
        pygame.draw.rect(big, color, big.get_rect(), int(width * S),
                         border_radius=radius * S)
        _cache[key] = pygame.transform.smoothscale(big, (w, h))
    return _cache[key]


def box(surface, rect, radius, fill, edge=None, width=2):
    """A smooth rounded box with an optional border."""
    surface.blit(rbox(rect.w, rect.h, radius, fill), rect.topleft)
    if edge is not None:
        surface.blit(ring(rect.w, rect.h, radius, edge, width), rect.topleft)


def gloss(w, h, color):
    """A pill with a lighter shine across the top."""
    key = ("gloss", w, h, color)
    if key not in _cache:
        big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
        pygame.draw.rect(big, color, big.get_rect(), border_radius=h * S // 2)
        shine = mix(color, (255, 225, 180), 0.5)
        pygame.draw.rect(big, shine, (6 * S, 3 * S, (w - 12) * S,
                                      (h // 2 - 4) * S),
                         border_radius=(h // 2 - 4) * S // 2)
        _cache[key] = pygame.transform.smoothscale(big, (w, h))
    return _cache[key]


def _perimeter(w, h, r, step):
    """Points all round a rounded rectangle, `step` apart."""
    points = []

    def line(x1, y1, x2, y2):
        length = math.hypot(x2 - x1, y2 - y1)
        count = max(1, int(length / step))
        for i in range(count):
            t = i / count
            points.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t))

    def arc(cx, cy, start):
        count = max(1, int(math.pi * r / 2 / step))
        for i in range(count):
            angle = math.radians(start + 90 * i / count)
            points.append((cx + r * math.cos(angle),
                           cy + r * math.sin(angle)))

    line(r, 0, w - r, 0)
    arc(w - r, r, -90)
    line(w, r, w, h - r)
    arc(w - r, h - r, 0)
    line(w - r, h, r, h)
    arc(r, h - r, 90)
    line(0, h - r, 0, r)
    arc(r, r, 180)
    return points


def dashed_ring(w, h, radius, color, width=2, dash=7, gap=5):
    key = ("dash", w, h, radius, color, width, dash, gap)
    if key not in _cache:
        big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
        half = width * S / 2
        points = _perimeter(w * S - width * S, h * S - width * S,
                            max(1, radius * S - half), 1.0)
        period = (dash + gap) * S
        for i, (x, y) in enumerate(points):
            if i % period >= dash * S:
                continue
            pygame.draw.circle(big, color, (x + half, y + half), half)
        _cache[key] = pygame.transform.smoothscale(big, (w, h))
    return _cache[key]


def paper(w, h, radius, notch, color=CREAM):
    """A cream ticket with a half-circle bitten out of each side."""
    key = ("paper", w, h, radius, notch, color)
    if key not in _cache:
        big = pygame.Surface((w * S, h * S), pygame.SRCALPHA)
        pygame.draw.rect(big, color, big.get_rect(),
                         border_radius=radius * S)
        for x in (0, w):
            pygame.draw.circle(big, (0, 0, 0, 0), (x * S, h * S // 2),
                               notch * S)
        _cache[key] = pygame.transform.smoothscale(big, (w, h))
    return _cache[key]


def avatar(color):
    key = ("avatar", color)
    if key not in _cache:
        size = 36
        big = pygame.Surface((size * S, size * S), pygame.SRCALPHA)
        c = size * S // 2
        pygame.draw.circle(big, (11, 18, 32), (c, c), 17 * S)
        pygame.draw.circle(big, color, (c, c), 17 * S, 3 * S)
        _cache[key] = pygame.transform.smoothscale(big, (size, size))
    return _cache[key]


def dot(surface, center, radius, color):
    key = ("dot", radius, color)
    if key not in _cache:
        size = radius * 2 + 2
        big = pygame.Surface((size * S, size * S), pygame.SRCALPHA)
        pygame.draw.circle(big, color, (size * S // 2, size * S // 2),
                           radius * S)
        _cache[key] = pygame.transform.smoothscale(big, (size, size))
    pic = _cache[key]
    surface.blit(pic, (center[0] - pic.get_width() // 2,
                       center[1] - pic.get_height() // 2))


def icon(kind, color, size=22):
    """The little BFS (rings), DFS (zigzag) and A* (star) pictures."""
    key = ("icon", kind, color, size)
    if key not in _cache:
        big = pygame.Surface((size * S, size * S), pygame.SRCALPHA)
        c = size * S / 2
        k = size * S / 22
        if kind == "BFS":
            pygame.draw.circle(big, color, (c, c), 9.5 * k, int(2.4 * k))
            pygame.draw.circle(big, color, (c, c), 3.6 * k)
        elif kind == "DFS":
            pts = [(3 * k, 17 * k), (8 * k, 5 * k), (14 * k, 17 * k),
                   (19 * k, 5 * k)]
            pygame.draw.lines(big, color, False, pts, int(3 * k))
            for p in pts:
                pygame.draw.circle(big, color, p, 1.5 * k)
        else:
            pts = []
            for i in range(10):
                radius = (10.5 if i % 2 == 0 else 4.4) * k
                angle = math.radians(-90 + i * 36)
                pts.append((c + radius * math.cos(angle),
                            c + radius * math.sin(angle)))
            pygame.draw.polygon(big, color, pts)
        _cache[key] = pygame.transform.smoothscale(big, (size, size))
    return _cache[key]


# --------------------------------------------------------------------- text
_words = {}


def put(surface, text, size, color, x, y, bold=True, align="left"):
    key = (str(text), size, bool(bold), tuple(color))
    pic = _words.get(key)
    if pic is None:                     # draw each word once, then reuse it
        if len(_words) > 1500:
            _words.clear()
        pic = _words[key] = theme.get_font(size, bold).render(
            str(text), True, color)
    rect = pic.get_rect()
    if align == "left":
        rect.midleft = (x, y)
    elif align == "right":
        rect.midright = (x, y)
    else:
        rect.center = (x, y)
    surface.blit(pic, rect)
    return rect


def spaced(text, size, color, gap=2):
    key = ("spaced", text, size, color, gap)
    if key not in _cache:
        font = theme.get_font(size, True)
        pics = [font.render(ch, True, color) for ch in text]
        width = sum(p.get_width() + gap for p in pics) - gap
        out = pygame.Surface((width, font.get_height()), pygame.SRCALPHA)
        x = 0
        for pic in pics:
            out.blit(pic, (x, 0))
            x += pic.get_width() + gap
        _cache[key] = out
    return _cache[key]


def put_spaced(surface, text, size, color, x, y, gap=2):
    pic = spaced(text, size, color, gap)
    rect = pic.get_rect(midleft=(x, y))
    surface.blit(pic, rect)
    return rect


def _poster_font(size):
    if "impact" not in _cache:
        _cache["impact"] = bool(pygame.font.match_font("impact"))
    if _cache["impact"]:
        return pygame.font.SysFont("impact", size)
    return theme.get_font(int(size * 0.8), True)


def poster(text, color, shadow, size=44, gap=2, off=(3, 3)):
    """Big poster letters with a hard offset shadow (the logo)."""
    key = ("poster", text, color, shadow, size, gap, off)
    if key not in _cache:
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
        area = full.get_bounding_rect()
        out = pygame.Surface(area.size, pygame.SRCALPHA)
        out.blit(full, (0, 0), area)
        _cache[key] = out
    return _cache[key]


def _fit(font, text, width):
    if font.size(text)[0] > width:
        while len(text) > 1 and font.size(text + "..")[0] > width:
            text = text[:-1]
        text += ".."
    return text


def _arrow(surface, x, y, color):
    pygame.draw.line(surface, color, (x, y), (x + 9, y), 2)
    pygame.draw.polygon(surface, color, [(x + 13, y), (x + 7, y - 4),
                                         (x + 7, y + 4)])


def _tear_line(surface, x, top, bottom, color):
    y = top
    while bottom > y:
        pygame.draw.line(surface, color, (x, y), (x, min(bottom, y + 3)), 1)
        y += 7


def header(surface, text, y, count=None):
    rect = put_spaced(surface, text, 13, (148, 163, 184), 900, y, 3)
    if count is not None:
        center = (rect.right + 20, y)
        dot(surface, center, 11, theme.ORANGE)
        put(surface, count, 13, (43, 20, 3), center[0], y, True, "center")


def priority_position(state, order):
    if order is None:
        return None

    for rider in state.riders:
        if rider.rider_id == order.assigned_rider:
            if order.order_id in rider.assigned_orders:
                return rider.assigned_orders.index(order.order_id) + 1

    return None


# ------------------------------------------------------------------- orders


def _slip(surface, state, order, rect, chosen):
    surface.blit(paper(rect.w, rect.h, 9, 6), rect.topleft)
    stub_x = rect.right - 96
    _tear_line(surface, stub_x, rect.y + 7, rect.bottom - 7, TEAR)

    status_dot = panels.STATUS_COLORS.get(order.status, theme.DFS_COLOR)
    dot(surface, (rect.x + 17, rect.y + 15), 5, status_dot)
    put(surface, f"#{order.order_id}", 17, INK, rect.x + 30, rect.y + 15)
    label = order.status.upper()
    if order.assigned_rider is not None:
        label += f"  R{order.assigned_rider}"
    put(surface, label, 12, STATUS_INK.get(order.status, BROWN),
        rect.x + 84, rect.y + 16)
    if state.mode == "Human":
        priority = priority_position(state, order)

        if priority is not None:
            text = "1ST" if priority == 1 else "2ND"
            color = (22, 163, 74) if priority == 1 else SLATE

            badge = pygame.Rect(
                rect.x + 210, rect.y + 5, 44, 21
            )

            box(surface, badge, 7, color)

            put(surface, text, 12, (255, 255, 255),
                badge.centerx, badge.centery, True, "center")

    font = theme.get_font(13, False)
    start = panels.node_name(state, order.restaurant)
    end = panels.node_name(state, order.customer)
    room = stub_x - (rect.x + 30) - 10
    if font.size(start)[0] + font.size(end)[0] + 24 > room:
        each = (room - 24) // 2
        start, end = _fit(font, start, each), _fit(font, end, each)
    x = rect.x + 30
    y = rect.y + 34
    put(surface, start, 13, SLATE, x, y, False)
    x += font.size(start)[0] + 6
    _arrow(surface, x, y, SLATE)
    put(surface, end, 13, SLATE, x + 20, y, False)

    left = order.deadline - state.elapsed_time
    center = (stub_x + rect.right - 6) // 2
    if 0 >= left:
        put(surface, "LATE", 19, (220, 38, 38), center, rect.y + 20,
            True, "center")
    else:
        urgent = 10 >= left
        put(surface, f"{int(left)}s", 22,
            (220, 38, 38) if urgent else ORANGE_DARK, center, rect.y + 19,
            True, "center")
        put(surface, "left", 11, BROWN, center, rect.y + 37, False, "center")
    if chosen:
        surface.blit(ring(rect.w, rect.h, 9, theme.ORANGE, 3), rect.topleft)


def visible_orders(state):
    """AI Mode has no Assign / Priority buttons, so one more slip fits."""
    return 4 if state.mode == "AI" else VISIBLE_ORDERS


def draw_orders(surface, state, scroll):
    """Draw the order slips. Returns [(rect, order_id)] for clicking."""
    box(surface, ORDERS_RECT, 14, PANEL_FILL, PANEL_EDGE)
    orders = panels.open_orders(state)
    header(surface, "ORDERS", 128, len(orders))
    shown = visible_orders(state)
    more = len(orders) - shown
    if more > 0:
        put(surface, f"scroll: {more} more", 13, theme.GRAY, 1244, 128,
            False, "right")
    if not orders:
        put(surface, "No active orders", 17, theme.GRAY,
            ORDERS_RECT.centerx, 215, False, "center")
    hits = []
    for i, order in enumerate(orders[scroll:scroll + shown]):
        rect = pygame.Rect(890, 146 + i * 52, 360, 46)
        _slip(surface, state, order, rect,
              order.order_id == state.selected_order_id)
        hits.append((rect, order.order_id))
    return hits


# ------------------------------------------------------------------- riders
def _parcel(surface, x, y, full):
    if full:
        surface.blit(rbox(28, 22, 6, theme.ORANGE), (x, y))
        pygame.draw.rect(surface, ORANGE_DARK, (x + 12, y, 4, 22))
        pygame.draw.rect(surface, (253, 186, 116), (x + 4, y + 4, 5, 3),
                         border_radius=1)
    else:
        surface.blit(dashed_ring(28, 22, 6, (100, 116, 139), 2, 5, 4),
                     (x, y))


def draw_riders(surface, state):
    """Draw the rider cards. Returns [(rect, rider_id)] for clicking."""
    box(surface, RIDERS_RECT, 14, PANEL_FILL, PANEL_EDGE)
    header(surface, "RIDERS", 428)
    hits = []
    for i, rider in enumerate(state.riders[:3]):
        rect = pygame.Rect(890, 446 + i * 48, 360, 44)
        chosen = rider.rider_id == state.selected_rider_id
        box(surface, rect, 10, (15, 23, 42),
            theme.ORANGE if chosen else PANEL_EDGE)
        busy = bool(rider.assigned_orders)
        ring_color = theme.ORANGE if busy else theme.ASTAR_COLOR
        surface.blit(avatar(ring_color), (rect.x + 8, rect.centery - 18))
        put(surface, rider.rider_id, 16, theme.TEXT, rect.x + 26,
            rect.centery, True, "center")
        put(surface, f"Rider {rider.rider_id}", 16, theme.TEXT,
            rect.x + 52, rect.y + 14)
        word = "BUSY" if busy else "IDLE"
        text_color = (251, 146, 60) if busy else (74, 222, 128)
        back = (67, 34, 12) if busy else (16, 62, 40)
        width = theme.get_font(11, True).size(word)[0] + 16
        surface.blit(rbox(width, 17, 8, back), (rect.x + 52, rect.y + 25))
        put(surface, word, 11, text_color, rect.x + 52 + width // 2,
            rect.y + 33, True, "center")
        if busy:
            algo = panels.rider_algorithm(state, rider)
            put(surface, algo, 13,
                panels.ALGORITHM_COLORS.get(algo, theme.GRAY),
                rect.x + 52 + width + 8, rect.y + 33)
        load = len(rider.assigned_orders)
        slots = rider.capacity * 34 - 6
        start = rect.x + 292 - slots
        for slot in range(rider.capacity):
            _parcel(surface, start + slot * 34, rect.centery - 11,
                    load > slot)
        full = load >= rider.capacity
        put(surface, f"{load}/{rider.capacity}", 15,
            theme.TRAFFIC_COLOR if full else (226, 232, 240),
            rect.right - 12, rect.centery, True, "right")
        hits.append((rect, rider.rider_id))
    return hits