"""Gameplay dashboard, pause menu, AI log and route comparison popup."""
import importlib

import pygame

from ui import panels, sidebar, theme
from ui.buttons import Button

# Use the Navigation member's real map. We look in both folder names.
draw_city = None
for _module in ("navigation.city_map", "map.city_map"):
    try:
        draw_city = importlib.import_module(_module).draw_city
        break
    except (ImportError, AttributeError):
        pass

TOP_RECT = pygame.Rect(20, 20, 1240, 70)
MAP_RECT = pygame.Rect(20, 110, 840, 480)
BOTTOM_RECT = pygame.Rect(20, 610, 1240, 90)

BLUE = (59, 130, 246)
RED = (239, 68, 68)
DARK = (15, 23, 42)
LINE = sidebar.LINE
LINE_HOVER = sidebar.LINE_HOVER


class AlgoChip(Button):
    """BFS / DFS / A* button: a thin outline and a small coloured dot."""

    def draw(self, surface):
        r = self.rect
        hover = r.collidepoint(pygame.mouse.get_pos()) and not self.disabled
        radius = r.h // 2
        dot = sidebar.mix(self.color, sidebar.PANEL_FILL, 0.5) \
            if self.disabled else self.color
        if self.selected:
            tint = sidebar.mix(sidebar.PANEL_FILL, self.color, 0.16)
            surface.blit(sidebar.rbox(r.w, r.h, radius, tint), r.topleft)
            surface.blit(sidebar.ring(r.w, r.h, radius, dot, 2), r.topleft)
            ink = theme.TEXT
        else:
            if hover:
                soft = sidebar.mix(sidebar.PANEL_FILL, (255, 255, 255), 0.06)
                surface.blit(sidebar.rbox(r.w, r.h, radius, soft), r.topleft)
            line = LINE_HOVER if hover else LINE
            surface.blit(sidebar.ring(r.w, r.h, radius, line, 1.5),
                         r.topleft)
            ink = (91, 106, 133) if self.disabled else (226, 232, 240)
        text_w = theme.get_font(19, True).size(self.label)[0]
        x = r.centerx - (12 + 8 + text_w) // 2
        sidebar.dot(surface, (x + 6, r.centery), 6, dot)
        sidebar.put(surface, self.label, 19, ink, x + 20, r.centery)


class PillButton(Button):
    """kind: 'solid' (orange), 'outline' (thin grey) or 'danger' (red text)."""

    def __init__(self, x, y, width, height, label, action, kind="outline"):
        super().__init__(x, y, width, height, label, action)
        self.kind = kind

    def draw(self, surface):
        r = self.rect
        hover = r.collidepoint(pygame.mouse.get_pos()) and not self.disabled
        radius = r.h // 2
        if self.kind == "solid":
            color = theme.ORANGE
            ink = (43, 20, 3)
            if self.disabled:
                color = sidebar.mix(color, DARK, 0.72)
                ink = (176, 130, 96)
            elif hover:
                color = sidebar.mix(color, (255, 255, 255), 0.18)
            surface.blit(sidebar.rbox(r.w, r.h, radius, color), r.topleft)
        elif self.disabled:
            surface.blit(sidebar.dashed_ring(r.w, r.h, radius,
                                             (42, 54, 82), 2), r.topleft)
            ink = (91, 106, 133)
        elif self.selected:
            tint = sidebar.mix(sidebar.PANEL_FILL, BLUE, 0.16)
            surface.blit(sidebar.rbox(r.w, r.h, radius, tint), r.topleft)
            surface.blit(sidebar.ring(r.w, r.h, radius, BLUE, 2), r.topleft)
            ink = theme.TEXT
        else:
            danger = self.kind == "danger"
            if hover:
                soft = (52, 24, 32) if danger else \
                    sidebar.mix(sidebar.PANEL_FILL, (255, 255, 255), 0.06)
                surface.blit(sidebar.rbox(r.w, r.h, radius, soft), r.topleft)
            line = (RED if danger else LINE_HOVER) if hover else LINE
            surface.blit(sidebar.ring(r.w, r.h, radius, line, 1.5),
                         r.topleft)
            ink = (248, 113, 113) if danger else (226, 232, 240)
        sidebar.put(surface, self.label, 19, ink, r.centerx, r.centery,
                    True, "center")


# bottom bar (Human Mode): algorithms on the left, a short line, then tools
BFS = AlgoChip(40, 627, 112, 56, "BFS", "select_bfs", theme.BFS_COLOR)
DFS = AlgoChip(164, 627, 112, 56, "DFS", "select_dfs", theme.DFS_COLOR)
ASTAR = AlgoChip(288, 627, 112, 56, "A*", "select_astar", theme.ASTAR_COLOR)
COMPARE = PillButton(448, 627, 196, 56, "Compare Routes", "compare_routes")
LOG = PillButton(252, 627, 130, 56, "AI Log", "open_log")  # AI Mode only
PAUSE = PillButton(996, 627, 112, 56, "Pause", "pause_game")
END = PillButton(1120, 627, 120, 56, "End Shift", "end_shift", "danger")
DIVIDER_X = 424

# sidebar (Human Mode only): under the order slips
ASSIGN = PillButton(890, 316, 174, 50, "Assign Order", "assign_order",
                    "solid")
PRIORITY = PillButton(1076, 316, 174, 50, "Change Priority",
                      "change_priority")


def _layout(state):
    """The buttons that exist in this mode: (bottom bar, sidebar)."""
    if state.mode == "AI":      # AI picks the orders and always uses A*
        COMPARE.rect.x = 40
        return [COMPARE, LOG, PAUSE, END], []
    COMPARE.rect.x = 448
    return [BFS, DFS, ASTAR, COMPARE, PAUSE, END], [ASSIGN, PRIORITY]


RESUME = PillButton(490, 290, 300, 56, "Resume Shift", "resume_game",
                    "solid")
PAUSE_END = PillButton(490, 360, 300, 56, "End Shift", "end_shift", "danger")
PAUSE_HOME = PillButton(490, 430, 300, 56, "Return Home", "go_home")
NO = PillButton(430, 452, 200, 48, "Keep playing", "cancel", "solid")
YES = PillButton(650, 452, 200, 48, "End shift", "end_shift", "danger")
CLOSE = PillButton(570, 472, 140, 40, "Close", "close")

_view = {"popup": None, "log": False, "scroll": 0, "orders": [], "riders": []}
_map = {"key": None, "base": None, "corners": None, "warm": False}


def _reset():
    _view.update(popup=None, log=False, scroll=0)


def _overlay(surface, title, rect):
    shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    shade.fill((*theme.BACKGROUND, 200))
    surface.blit(shade, (0, 0))
    theme.draw_panel(surface, rect)
    theme.draw_text(surface, title, (rect.centerx, rect.y + 40),
                    theme.HEADING_SIZE, bold=True, center=True)


def _draw_top(surface, state):
    sidebar.box(surface, TOP_RECT, 16, sidebar.PANEL_FILL, sidebar.PANEL_EDGE)
    logo = sidebar.poster("RIDER RUSH", theme.ORANGE, (24, 12, 4))
    surface.blit(logo, (44, 55 - logo.get_height() // 2))

    font = theme.get_font(16, True)
    mode = str(state.mode).upper()
    width = font.size(mode)[0] + 36
    chip = pygame.Rect(290, 38, width, 34)
    surface.blit(sidebar.rbox(chip.w, chip.h, 17, theme.ORANGE), chip.topleft)
    sidebar.put(surface, mode, 16, (43, 20, 3), chip.centerx, chip.centery,
                True, "center")
    level = str(state.difficulty).upper()
    width = font.size(level)[0] + 36
    chip = pygame.Rect(chip.right + 12, 38, width, 34)
    surface.blit(sidebar.ring(chip.w, chip.h, 17, LINE, 1.5), chip.topleft)
    sidebar.put(surface, level, 16, theme.TEXT, chip.centerx, chip.centery,
                True, "center")

    done = sum(o.status == "Delivered" for o in state.orders)
    left = max(0, int(state.time_left))
    urgent = 15 >= left
    ticket = pygame.Rect(830, 30, 414, 50)
    surface.blit(sidebar.paper(ticket.w, ticket.h, 10, 6), ticket.topleft)
    items = [("DELIVERED", done, sidebar.INK),
             ("SCORE", state.score, sidebar.INK),
             ("TIME LEFT", f"{left // 60}:{left % 60:02d}",
              (220, 38, 38) if urgent else sidebar.ORANGE_DARK)]
    for i, (label, value, color) in enumerate(items):
        cx = ticket.x + 69 + i * 138
        sidebar.put(surface, label, 12, sidebar.BROWN, cx, ticket.y + 14,
                    True, "center")
        sidebar.put(surface, value, 22, color, cx, ticket.y + 34,
                    True, "center")
        if 2 > i:
            sidebar._tear_line(surface, ticket.x + 138 + i * 138,
                               ticket.y + 8, ticket.bottom - 8,
                               sidebar.TEAR)


def _corner_mask():
    """Four small corner pieces that round off the square map picture."""
    if _map["corners"] is None:
        mask = pygame.Surface(MAP_RECT.size, pygame.SRCALPHA)
        mask.fill((*theme.BACKGROUND, 255))
        pygame.draw.rect(mask, (0, 0, 0, 0), mask.get_rect(),
                         border_radius=theme.RADIUS)
        r, (w, h) = theme.RADIUS, MAP_RECT.size
        spots = [(0, 0), (w - r, 0), (0, h - r), (w - r, h - r)]
        _map["corners"] = [
            (mask.subsurface((x, y, r, r)).copy(), (x, y)) for x, y in spots]
    return _map["corners"]


def _draw_map(surface, state):
    area = surface.subsurface(MAP_RECT)   # (0, 0) is the map's own corner
    if draw_city is None or not state.city:
        panels.draw_stand_in_city(area, state)
    else:
        if _map["key"] != id(state.city):   # draw the city picture only once
            plain = pygame.Surface(MAP_RECT.size)
            draw_city(plain, state.city, [])
            panels.draw_ground(plain, state.city)
            bright = plain.copy()
            panels.draw_pins(bright, state.city)
            shade = pygame.Surface(MAP_RECT.size, pygame.SRCALPHA)
            shade.fill((10, 16, 30, 70))       # darker copy, for focus mode
            plain.blit(shade, (0, 0))
            panels.draw_pins(plain, state.city)
            _map.update(key=id(state.city), base=bright, dim=plain)
        focus = state.selected_order_id is not None
        area.blit(_map["dim"] if focus else _map["base"], (0, 0))
        panels.draw_map_layer(area, state)
    for piece, spot in _corner_mask():
        area.blit(piece, spot)
    pygame.draw.rect(surface, theme.BORDER, MAP_RECT, 2,
                     border_radius=theme.RADIUS)


_fonts = {}
_heads = {}
GREEN = (74, 222, 128)
ALGOS = ("BFS", "DFS", "A*")


def _face(name, size, bold=False):
    """A special font if this computer has it, else the normal game font."""
    key = (name, size, bold)
    if key not in _fonts:
        if pygame.font.match_font(name):
            _fonts[key] = pygame.font.SysFont(name, size, bold=bold)
        elif name == "impact":
            _fonts[key] = theme.get_font(int(size * 0.85), True)
        else:
            _fonts[key] = theme.get_font(size, bold)
    return _fonts[key]


def _say(surface, face, text, color, x, cy, align="left"):
    pic = face.render(str(text), True, color)
    rect = pic.get_rect()
    if align == "left":
        rect.midleft = (x, cy)
    elif align == "right":
        rect.midright = (x, cy)
    else:
        rect.center = (x, cy)
    surface.blit(pic, rect)
    return rect


def _heading(surface, text, x, cy, size=30, color=theme.TEXT, gap=2):
    """Big poster-style heading with the letters a little apart."""
    key = (text, size, color, gap)
    if key not in _heads:
        face = _face("impact", size)
        pics = [face.render(ch, True, color) for ch in text]
        width = sum(p.get_width() + gap for p in pics) - gap
        out = pygame.Surface((width, face.get_height()), pygame.SRCALPHA)
        pos = 0
        for pic in pics:
            out.blit(pic, (pos, 0))
            pos += pic.get_width() + gap
        _heads[key] = out
    pic = _heads[key]
    surface.blit(pic, pic.get_rect(midleft=(x, cy)))


def _chip(surface, label, fill, ink, x, cy):
    pic = sidebar.spaced(label, 11, ink, 1)
    width = pic.get_width() + 20
    surface.blit(sidebar.rbox(width, 20, 10, fill), (x, cy - 10))
    surface.blit(pic, pic.get_rect(center=(x + width // 2, cy)))
    return width


def _classify(message):
    """Pick a coloured chip and the short text for one AI log line."""
    low = message.lower()
    if low.endswith("delivered"):
        return ("DELIVERED", (34, 197, 94), (5, 46, 22),
                message[:-9].strip() or message)
    if "given to" in low or "assigned" in low:
        return ("ASSIGNED", (56, 189, 248), (12, 42, 58),
                message.replace("given to", "to"))
    return ("AI", (71, 85, 105), (241, 245, 249), message)


def _draw_log(surface, state):
    box = pygame.Rect(470, 120, 380, 460)
    sidebar.box(surface, box, 14, sidebar.PANEL_FILL, sidebar.PANEL_EDGE)
    _heading(surface, "AI DECISIONS", box.x + 22, box.y + 36, 28)
    logs = [str(m) for m in state.ai_logs]
    delivered = sum("delivered" in m.lower() for m in logs)
    tiles = [("DECISIONS", len(logs), theme.TEXT),
             ("DELIVERED", delivered, GREEN)]
    for i, (label, value, color) in enumerate(tiles):
        tile = pygame.Rect(box.x + 20 + i * 180, box.y + 66, 168, 64)
        sidebar.box(surface, tile, 12, DARK, sidebar.PANEL_EDGE, 1.5)
        _say(surface, _face("bahnschrift", 30, True), value, color,
             tile.centerx, tile.y + 26, "center")
        pic = sidebar.spaced(label, 11, (148, 163, 184), 2)
        surface.blit(pic, pic.get_rect(center=(tile.centerx, tile.y + 50)))
    if not logs:
        _say(surface, theme.get_font(16), "No decisions yet", theme.GRAY,
             box.centerx, box.y + 250, "center")
    face = theme.get_font(16, True)
    for i, message in enumerate(reversed(logs[-6:])):      # newest first
        row = pygame.Rect(box.x + 20, box.y + 150 + i * 48, 340, 40)
        surface.blit(sidebar.rbox(row.w, row.h, 10, DARK), row.topleft)
        label, fill, ink, text = _classify(message)
        width = _chip(surface, label, fill, ink, row.x + 12, row.centery)
        start = row.x + 12 + width + 12
        text = sidebar._fit(face, text, row.right - start - 10)
        _say(surface, face, text, theme.TEXT, start, row.centery)
    if len(logs) > 6:
        _say(surface, theme.get_font(13), f"showing the latest 6 of "
             f"{len(logs)}", (100, 116, 139), box.centerx, box.bottom - 18,
             "center")


def _path_text(path):
    if 4 >= len(path):
        return " \u203a ".join(path)
    return f"{path[0]} \u203a {path[1]} \u203a \u2026 \u203a {path[-1]}"


def _seconds(value):
    return f"{value:.1f}s"


def _verdict(results):
    """(bold part, grey part) for the strip at the bottom."""
    found = {n: r for n, r in results.items() if r.get("found")}
    if not found:
        return "No route found", "none of the algorithms could reach it"
    best = min(r["travel_time"] for r in found.values())
    winners = [n for n in ALGOS if n in found
               and found[n]["travel_time"] == best]
    others = [(n, found[n]["travel_time"] - best) for n in ALGOS
              if n in found and n not in winners]
    if len(winners) > 1:
        return " and ".join(winners) + " tie", f"fastest time {_seconds(best)}"
    if not others:
        return f"{winners[0]} wins", "it was the only route found"
    return f"{winners[0]} wins", " and ".join(
        f"{_seconds(d)} faster than {n}" for n, d in others)


def _shade(surface):
    shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    shade.fill((*theme.BACKGROUND, 200))
    surface.blit(shade, (0, 0))


CARD_TEXT = {
    "A*": ("Guesses the direction to the goal,",
           "so it checks fewer wrong turns."),
    "BFS": ("Spreads out one step at a time,",
            "so it finds the fewest stops."),
    "DFS": ("Dives down one road until it ends,",
            "so the route can be long."),
}
MEDALS = [((250, 204, 21), (66, 32, 6)),
          ((203, 213, 225), (30, 41, 59)),
          ((217, 119, 6), (43, 20, 3))]


def _num(value):
    return f"{value:.1f}" if isinstance(value, float) else str(value)


def _rank_order(results):
    """BFS / DFS / A* sorted fastest first; routes not found go last."""
    def key(name):
        result = results.get(name)
        if result and result.get("found"):
            return (0, result["travel_time"], ALGOS.index(name))
        return (1, 0, ALGOS.index(name))
    return sorted(ALGOS, key=key)


def _best_values(results):
    """The best (lowest) value in each row, so it can get a star."""
    found = [r for r in results.values() if r.get("found")]
    if not found:
        return {}
    return {"Explored": min(r["nodes_explored"] for r in found),
            "Distance": min(r["distance"] for r in found),
            "Stops": min(len(r["path"]) for r in found)}


def _draw_card(surface, name, result, rect, rank, win, stars):
    if win:
        tint = sidebar.mix(sidebar.PANEL_FILL, theme.ASTAR_COLOR, 0.14)
        surface.blit(sidebar.rbox(rect.w, rect.h, 12, tint), rect.topleft)
        surface.blit(sidebar.ring(rect.w, rect.h, 12, theme.ASTAR_COLOR, 2),
                     rect.topleft)
    else:
        sidebar.box(surface, rect, 12, DARK, sidebar.PANEL_EDGE)
    found = bool(result and result.get("found"))
    if found:
        fill, ink = MEDALS[min(rank - 1, 2)]
        sidebar.dot(surface, (rect.x + 28, rect.y + 28), 14, fill)
        _say(surface, theme.get_font(16, True), rank, ink,
             rect.x + 28, rect.y + 28, "center")
    else:
        sidebar.dot(surface, (rect.x + 28, rect.y + 28), 14, (51, 65, 85))
        _say(surface, theme.get_font(16, True), "-", theme.GRAY,
             rect.x + 28, rect.y + 28, "center")
    _say(surface, _face("impact", 26), name, theme.TEXT,
         rect.x + 52, rect.y + 28)
    if not result:
        _say(surface, theme.get_font(17), "No data yet", theme.GRAY,
             rect.x + 16, rect.y + 90)
        return
    if not found:
        _say(surface, theme.get_font(17, True), "No route found",
             theme.TRAFFIC_COLOR, rect.x + 16, rect.y + 90)
        return
    time_text = _seconds(result["travel_time"])
    time_color = GREEN if win else (226, 232, 240)
    _say(surface, _face("bahnschrift", 32, True), time_text,
         time_color, rect.right - 16, rect.y + 30, "right")
    rows = [("Explored", result["nodes_explored"]),
            ("Distance", result["distance"]),
            ("Stops", len(result["path"]))]
    for i, (label, value) in enumerate(rows):
        cy = rect.y + 74 + i * 24
        _say(surface, theme.get_font(17), label, theme.GRAY,
             rect.x + 16, cy)
        best = value == stars.get(label)
        right = rect.right - 16
        if best:
            surface.blit(sidebar.icon("A*", GREEN, 14), (right - 14, cy - 7))
            right -= 20
        _say(surface, theme.get_font(15, True), _num(value),
             GREEN if best else theme.TEXT, right, cy, "right")
    small = theme.get_font(12)
    for i, line in enumerate(CARD_TEXT[name]):
        _say(surface, small, sidebar._fit(small, line, rect.w - 32),
             (203, 213, 225), rect.x + 16, rect.y + 156 + i * 18)


def _draw_comparison(surface, state):
    _shade(surface)
    ox, oy = 240, 184
    sidebar.box(surface, pygame.Rect(ox, oy, 800, 352), 16,
                sidebar.PANEL_FILL, sidebar.PANEL_EDGE)
    _heading(surface, "ROUTE COMPARISON", ox + 32, oy + 40, 34)

    order = next((o for o in state.orders
                  if o.order_id == state.selected_order_id), None)
    if order:                                   # which order is compared
        small, bold = theme.get_font(14), theme.get_font(14, True)
        route = (f"{panels.node_name(state, order.restaurant)} \u203a "
                 f"{panels.node_name(state, order.customer)}")
        route = sidebar._fit(small, route, 190)
        parts = [("Order", small, theme.GRAY),
                 (f"#{order.order_id}", bold, theme.TEXT),
                 (route, small, theme.GRAY)]
        width = sum(f.size(t)[0] for t, f, _ in parts) + 2 * 10 + 32
        chip = pygame.Rect(ox + 768 - width, oy + 26, width, 30)
        sidebar.box(surface, chip, 15, DARK, LINE, 1.5)
        x = chip.x + 16
        for text, face, color in parts:
            rect = _say(surface, face, text, color, x, chip.centery)
            x = rect.right + 10

    results = state.route_result or {}
    times = [r["travel_time"] for r in results.values() if r.get("found")]
    best = min(times) if times else None
    stars = _best_values(results)
    for i, name in enumerate(_rank_order(results)):
        result = results.get(name)
        found = bool(result and result.get("found"))
        rank = 1 + sum(1 for t in times
                       if found and result["travel_time"] > t)
        win = found and result["travel_time"] == best
        rect = pygame.Rect(ox + 24 + i * 256, oy + 68, 240, 196)
        _draw_card(surface, name, result, rect, rank, win, stars)
    CLOSE.draw(surface)


def _heading_mid(surface, text, cx, cy, size=30):
    """Poster heading centred on cx."""
    _heading(surface, text, -2000, cy, size)      # builds the picture
    width = _heads[(text, size, theme.TEXT, 2)].get_width()
    _heading(surface, text, cx - width // 2, cy, size)


def _draw_confirm(surface, state):
    """The 'End this shift?' popup: a short summary, then the choice."""
    _shade(surface)
    box = pygame.Rect(410, 200, 460, 320)
    sidebar.box(surface, box, 16, sidebar.PANEL_FILL, sidebar.PANEL_EDGE)
    cx = box.centerx
    sidebar.dot(surface, (cx, box.y + 56), 26,
                sidebar.mix(sidebar.PANEL_FILL, RED, 0.16))
    surface.blit(sidebar.ring(52, 52, 26, RED, 2), (cx - 26, box.y + 30))
    _say(surface, theme.get_font(34, True), "!", (248, 113, 113),
         cx, box.y + 56, "center")
    _heading_mid(surface, "END THIS SHIFT?", cx, box.y + 112, 32)
    _say(surface, theme.get_font(16), "The shift will finish and your "
         "score is counted.", (148, 163, 184), cx, box.y + 146, "center")

    done = sum(o.status == "Delivered" for o in state.orders)
    left = max(0, int(state.time_left))
    tiles = [("DELIVERED", done, theme.TEXT),
             ("SCORE", state.score, theme.TEXT),
             ("TIME LEFT", f"{left // 60}:{left % 60:02d}", GREEN)]
    for i, (label, value, color) in enumerate(tiles):
        tile = pygame.Rect(box.x + 24 + i * 142, box.y + 172, 128, 64)
        sidebar.box(surface, tile, 12, DARK, sidebar.PANEL_EDGE, 1.5)
        _say(surface, _face("bahnschrift", 26, True), value, color,
             tile.centerx, tile.y + 27, "center")
        pic = sidebar.spaced(label, 11, (148, 163, 184), 2)
        surface.blit(pic, pic.get_rect(center=(tile.centerx, tile.y + 50)))
    NO.draw(surface)
    YES.draw(surface)


def warm_up(state):
    """Draw one hidden frame so the first real frame is not slow.
    Fonts, the map picture, the pins and the panels get built here."""
    if _map["warm"] or not getattr(state, "city", None):
        return
    _map["warm"] = True
    try:
        draw_game_screen(pygame.Surface((1280, 720)), state)
    except Exception:           # warming up is optional, never stop the game
        pass


def draw_game_screen(surface, state):
    surface.fill(theme.BACKGROUND)
    _draw_top(surface, state)
    _draw_map(surface, state)

    last = max(0, len(panels.open_orders(state))
               - sidebar.visible_orders(state))
    _view["scroll"] = min(_view["scroll"], last)
    _view["orders"] = sidebar.draw_orders(surface, state, _view["scroll"])
    _view["riders"] = sidebar.draw_riders(surface, state)

    ai = state.mode == "AI"
    bar, side = _layout(state)
    for button, name in [(BFS, "BFS"), (DFS, "DFS"), (ASTAR, "A*")]:
        button.selected = state.algorithm == name
    picked = state.selected_order_id is not None
    ASSIGN.disabled = not picked or state.selected_rider_id is None
    for rider in state.riders:
        if (rider.rider_id == state.selected_rider_id
                and len(rider.assigned_orders) >= rider.capacity):
            ASSIGN.disabled = True
        selected_order = next(
            (o for o in state.orders
             if o.order_id == state.selected_order_id),
            None
        )

    priority = sidebar.priority_position(state, selected_order)

    PRIORITY.disabled = priority is None or priority == 1
    LOG.selected = _view["log"]

    for button in side:
        button.draw(surface)
    sidebar.box(surface, BOTTOM_RECT, 16, sidebar.PANEL_FILL,
                sidebar.PANEL_EDGE)
    if not ai:
        pygame.draw.line(surface, LINE, (DIVIDER_X, 639),
                         (DIVIDER_X, 671), 2)
    if not ai:
        pic = sidebar.spaced("ROUTE FOR NEXT ORDER", 11, (148, 163, 184), 2)
        spot = pic.get_rect(midleft=(52, BOTTOM_RECT.y))   # on the top edge
        gap = spot.inflate(16, 0)           # break the edge line behind it
        above = pygame.Rect(gap.x, gap.y, gap.w, BOTTOM_RECT.y + 2 - gap.y)
        below = pygame.Rect(gap.x, above.bottom, gap.w,
                            gap.bottom - above.bottom)
        pygame.draw.rect(surface, theme.BACKGROUND, above)
        pygame.draw.rect(surface, sidebar.PANEL_FILL, below)
        surface.blit(pic, spot)
    for button in bar:
        button.draw(surface)
    if ai and _view["log"]:
        _draw_log(surface, state)

    if _view["popup"] == "compare":
        _draw_comparison(surface, state)
    elif _view["popup"] == "confirm":
        _draw_confirm(surface, state)
    elif state.paused:
        _overlay(surface, "SHIFT PAUSED", pygame.Rect(430, 200, 420, 320))
        for button in (RESUME, PAUSE_END, PAUSE_HOME):
            button.draw(surface)


def _first_click(buttons, event):
    for button in buttons:
        result = button.handle_event(event)
        if result:
            return result
    return None


def handle_game_event(event, state):
    popup = _view["popup"]
    if popup == "compare":
        if CLOSE.handle_event(event):
            _view["popup"] = None
            return {"action": "close_comparison"}
        return None
    if popup == "confirm":
        if NO.handle_event(event):
            _view["popup"] = None
        result = YES.handle_event(event)
        if result:
            _reset()
        return result
    if state.paused:
        if PAUSE_END.handle_event(event):
            _view["popup"] = "confirm"
            return None
        result = _first_click([RESUME, PAUSE_HOME], event)
        if result and result["action"] == "go_home":
            _reset()
        return result

    if event.type == pygame.MOUSEWHEEL:
        if sidebar.ORDERS_RECT.collidepoint(pygame.mouse.get_pos()):
            _view["scroll"] = max(0, _view["scroll"] - event.y)
        return None
    if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
        return None

    bar, side = _layout(state)
    if state.mode == "AI" and LOG.handle_event(event):
        _view["log"] = not _view["log"]
        return None
    if END.handle_event(event):
        _view["popup"] = "confirm"
        return None
    result = _first_click(bar + side, event)
    if result:
        if result["action"] == "compare_routes":
            _view["popup"] = "compare"
        if result["action"] in ("assign_order", "change_priority"):
            result["order_id"] = state.selected_order_id
        if result["action"] == "assign_order":
            result["rider_id"] = state.selected_rider_id
        return result
    if state.mode == "AI" and _view["log"] and event.pos[0] >= 470 \
            and MAP_RECT.collidepoint(event.pos):
        return None
    for rect, order_id in _view["orders"]:
        if rect.collidepoint(event.pos):
            return {"action": "select_order", "order_id": order_id}
    for rect, rider_id in _view["riders"]:
        if rect.collidepoint(event.pos):
            return {"action": "select_rider", "rider_id": rider_id}
    return None
