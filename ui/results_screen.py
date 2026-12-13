"""Final results, plus the performance comparison view with charts."""
import math

import pygame
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from ui import sidebar, theme
from ui.buttons import Button
from ui.game_screen import (DARK, GREEN, PillButton, _face, _heads, _heading,
                            _say)

ROWS = [("total_orders", "Total orders"), ("on_time", "On time"),
        ("late", "Late"), ("undelivered", "Undelivered"),
        ("avg_delivery_time", "Average delivery time (s)"),
        ("distance", "Total distance")]
CHARTS = [("score", "Final score"), ("on_time", "On-time deliveries"),
          ("avg_delivery_time", "Avg delivery time (s)"),
          ("distance", "Distance")]

AGAIN = PillButton(260, 620, 230, 56, "Play Again", "restart_game", "solid")
COMPARE = PillButton(525, 620, 230, 56, "Compare", "open_comparison")
HOME = PillButton(790, 620, 230, 56, "Home", "go_home")
BACK = PillButton(525, 640, 230, 52, "Back", "back")
PLAY_OTHER = PillButton(0, 0, 256, 56, "Play shift", "restart_game", "solid")

_view = {"comparing": False, "key": None, "chart": None, "missing": None}


def _hex(color):
    return "#%02x%02x%02x" % color


def _make_chart(metrics):
    """Draw four bar charts with Matplotlib and turn them into a picture."""
    figure = Figure(figsize=(12, 5), dpi=100, facecolor=_hex(theme.BACKGROUND))
    names = list(metrics)
    colors = [_hex(c) for c in (theme.ORANGE, theme.BFS_COLOR,
                                theme.ASTAR_COLOR)]
    for i, (key, title) in enumerate(CHARTS):
        axis = figure.add_subplot(2, 2, i + 1)
        axis.bar(names, [metrics[n].get(key, 0) for n in names],
                 color=colors[:len(names)])
        axis.set_title(title, color=_hex(theme.TEXT))
        axis.set_facecolor(_hex(theme.PANEL))
        axis.tick_params(colors=_hex(theme.GRAY))
    figure.tight_layout()
    canvas = FigureCanvasAgg(figure)
    canvas.draw()
    return pygame.image.frombuffer(bytes(canvas.buffer_rgba()),
                                   canvas.get_width_height(), "RGBA")


def _dashed_box(surface, rect, color):
    """A dashed outline: 'nothing here yet'."""
    for x in range(rect.left + 12, rect.right - 12, 16):
        pygame.draw.line(surface, color, (x, rect.top), (x + 8, rect.top), 2)
        pygame.draw.line(surface, color, (x, rect.bottom),
                         (x + 8, rect.bottom), 2)
    for y in range(rect.top + 12, rect.bottom - 12, 16):
        pygame.draw.line(surface, color, (rect.left, y), (rect.left, y + 8), 2)
        pygame.draw.line(surface, color, (rect.right, y),
                         (rect.right, y + 8), 2)


SIDES = {"Human": (theme.ORANGE, (43, 20, 3), "H"),
         "AI": (theme.BFS_COLOR, (12, 42, 58), "AI")}
CARDS = {"Human": pygame.Rect(64, 134, 544, 464),
         "AI": pygame.Rect(672, 134, 544, 464)}
STAT_ROWS = [("score", "FINAL SCORE", True), ("on_time", "ON-TIME", True),
             ("avg_delivery_time", "AVG DELIVERY", False),
             ("distance", "DISTANCE", False)]
EMPTY_LINE = (59, 74, 104)


def _center_heading(surface, text, cx, cy, size, color):
    """Poster heading centred on cx."""
    _heading(surface, text, -2000, cy, size, color)    # builds the picture
    width = _heads[(text, size, color, 2)].get_width()
    _heading(surface, text, cx - width // 2, cy, size, color)


def _winners(metrics):
    """For each stat: 'Human', 'AI' or None (tie, or nothing to compare)."""
    out = {}
    for key, _, higher in STAT_ROWS:
        a, b = metrics["Human"].get(key), metrics["AI"].get(key)
        ok = all(isinstance(v, (int, float)) for v in (a, b))
        if ok and not higher and not (a > 0 and b > 0):
            ok = False                  # 0 means "nothing delivered"
        if not ok or a == b:
            out[key] = None
        else:
            human_better = a > b if higher else b > a
            out[key] = "Human" if human_better else "AI"
    return out


def _draw_played_card(surface, side, data, wins):
    color, ink, letter = SIDES[side]
    rect = CARDS[side]
    sidebar.box(surface, rect, 18, sidebar.PANEL_FILL, color, 2)
    sidebar.dot(surface, (rect.x + 46, rect.y + 46), 22, color)
    _say(surface, theme.get_font(20, True), letter, ink, rect.x + 46,
         rect.y + 46, "center")
    _heading(surface, side.upper(), rect.x + 80, rect.y + 46, 34)

    won = sum(1 for w in wins.values() if w == side)
    label = f"WINS {won} OF 4" if won else "PLAYED"
    pic = sidebar.spaced(label, 14, GREEN, 2)
    chip = pygame.Rect(0, 0, pic.get_width() + 36, 34)
    chip.midright = (rect.right - 28, rect.y + 46)
    surface.blit(sidebar.rbox(chip.w, chip.h, 17,
                              sidebar.mix(sidebar.PANEL_FILL, GREEN, 0.22)),
                 chip.topleft)
    surface.blit(pic, pic.get_rect(center=chip.center))

    for i, (key, name, _) in enumerate(STAT_ROWS):
        tile = pygame.Rect(rect.x + 32 + (i % 2) * 248,
                           rect.y + 110 + (i // 2) * 164, 232, 148)
        sidebar.box(surface, tile, 14, DARK, sidebar.PANEL_EDGE, 1.5)
        value = data.get(key, "-")
        shown = _seconds_text(value) if key == "avg_delivery_time" else value
        tint = theme.TEXT
        if key == "score" and isinstance(value, (int, float)):
            if value > 0:
                tint = GREEN
            elif 0 > value:
                tint = RED_TEXT
        if wins.get(key) == side:
            tint = GREEN
            surface.blit(sidebar.ring(tile.w, tile.h, 14, GREEN, 2),
                         tile.topleft)
            surface.blit(sidebar.icon("A*", GREEN, 20),
                         (tile.right - 36, tile.y + 14))
        _say(surface, _face("bahnschrift", 52, True), shown, tint,
             tile.centerx, tile.y + 66, "center")
        pic = sidebar.spaced(name, 14, theme.GRAY, 2)
        surface.blit(pic, pic.get_rect(center=(tile.centerx, tile.y + 116)))


def _draw_missing_card(surface, side, title, lines):
    rect = CARDS[side]
    surface.blit(sidebar.dashed_ring(rect.w, rect.h, 18, EMPTY_LINE, 2),
                 rect.topleft)
    cx = rect.centerx
    surface.blit(sidebar.dashed_ring(96, 96, 48, EMPTY_LINE, 2),
                 (cx - 48, rect.y + 64))
    _say(surface, _face("impact", 56), "?", (100, 116, 139), cx,
         rect.y + 112, "center")
    _center_heading(surface, title, cx, rect.y + 214, 34, (148, 163, 184))
    for i, line in enumerate(lines):
        _say(surface, theme.get_font(17), line, (100, 116, 139), cx,
             rect.y + 262 + i * 26, "center")


def _draw_one_sided(surface, state, played, missing):
    """Only one mode has been played: show it, and invite the other."""
    _draw_played_card(surface, played, state.metrics[played], {})
    _draw_missing_card(surface, missing, f"{missing.upper()} NOT PLAYED YET",
                       ["Play one shift on the same level",
                        "to see the comparison."])
    PLAY_OTHER.rect.center = (CARDS[missing].centerx,
                              CARDS[missing].y + 368)
    PLAY_OTHER.label = f"Play {missing} shift"
    PLAY_OTHER.draw(surface)
    _vs_badge(surface)
    _view["missing"] = missing


def _vs_badge(surface):
    sidebar.dot(surface, (640, 366), 27, sidebar.PANEL_EDGE)
    sidebar.dot(surface, (640, 366), 25, theme.BACKGROUND)
    _say(surface, _face("impact", 22), "VS", (148, 163, 184), 640, 366,
         "center")


def _draw_comparison(surface, state):
    _heading(surface, "PERFORMANCE COMPARISON", 64, 77, 44, theme.ORANGE)
    x = 64 + _heads[("PERFORMANCE COMPARISON", 44, theme.ORANGE,
                     2)].get_width() + 28
    text = str(state.difficulty).upper()
    chip = pygame.Rect(x, 57, theme.get_font(17, True).size(text)[0] + 40, 40)
    surface.blit(sidebar.ring(chip.w, chip.h, 20, sidebar.LINE, 1.5),
                 chip.topleft)
    sidebar.put(surface, text, 17, theme.TEXT, chip.centerx, chip.centery,
                True, "center")

    metrics = state.metrics or {}
    played = [m for m in ("Human", "AI") if metrics.get(m)]
    _view["missing"] = None
    if len(played) == 2:
        both = {m: metrics[m] for m in ("Human", "AI")}
        wins = _winners(both)
        for side in ("Human", "AI"):
            _draw_played_card(surface, side, both[side], wins)
        _vs_badge(surface)
    elif len(played) == 1:
        _draw_one_sided(surface, state, played[0],
                        "AI" if played[0] == "Human" else "Human")
    else:
        for side in ("Human", "AI"):
            _draw_missing_card(surface, side, f"{side.upper()} NOT PLAYED",
                               ["Finish one shift in each mode",
                                "to compare them here."])
        _vs_badge(surface)
    BACK.draw(surface)


YELLOW = (250, 204, 21)
RED_TEXT = (248, 113, 113)
GRADES = [(90, "S", GREEN), (75, "A", GREEN), (50, "B", YELLOW),
          (25, "C", (251, 146, 60)), (0, "D", RED_TEXT)]
_rings = {}


def _grade(rate):
    """(letter, colour) for the on-time rate."""
    if rate is None:
        return "-", theme.GRAY
    for floor, letter, color in GRADES:
        if rate >= floor:
            return letter, color
    return "D", RED_TEXT


def _arc_ring(outer, width, fraction, color):
    """A smooth ring with a coloured arc that starts at the top."""
    key = (outer, width, round(fraction, 3), color)
    if key not in _rings:
        S = 4
        box = (outer * 2 + 4) * S
        big = pygame.Surface((box, box), pygame.SRCALPHA)
        mid = box / 2
        pygame.draw.circle(big, (36, 52, 84), (mid, mid), outer * S,
                           width * S)
        if fraction > 0:
            r_out, r_in = outer * S, (outer - width) * S
            steps = max(2, int(180 * min(1, fraction)))
            start, sweep = -math.pi / 2, 2 * math.pi * min(1, fraction)
            angles = [start + sweep * i / steps for i in range(steps + 1)]
            ring = [(mid + r_out * math.cos(a), mid + r_out * math.sin(a))
                    for a in angles]
            ring += [(mid + r_in * math.cos(a), mid + r_in * math.sin(a))
                     for a in reversed(angles)]
            pygame.draw.polygon(big, color, ring)
            cap = (r_out + r_in) / 2
            for a in (angles[0], angles[-1]):
                pygame.draw.circle(big, color,
                                   (mid + cap * math.cos(a),
                                    mid + cap * math.sin(a)),
                                   width * S / 2)
        _rings[key] = pygame.transform.smoothscale(big, (box // S, box // S))
    return _rings[key]


def _seconds_text(value):
    if isinstance(value, float):
        return f"{value:.1f}s"
    if isinstance(value, int):
        return f"{value}s"
    return str(value)


def _draw_summary(surface, state):
    results = state.results or {}
    total = results.get("total_orders")
    on_time = results.get("on_time", 0)
    rate = 100 * on_time / total if total else None
    letter, grade_color = _grade(rate)

    # title row
    _heading(surface, "SHIFT COMPLETE", 64, 77, 48, theme.ORANGE)
    x = 64 + _heads[("SHIFT COMPLETE", 48, theme.ORANGE, 2)].get_width() + 32
    font = theme.get_font(17, True)
    labels = [f"{state.mode} MODE".upper(), str(state.difficulty).upper()]
    if str(state.mode).upper() != "HUMAN":     # Human Mode switches freely
        labels.append(str(state.algorithm).upper())
    for i, text in enumerate(labels):
        chip = pygame.Rect(x, 57, font.size(text)[0] + 40, 40)
        if i == 0:
            surface.blit(sidebar.rbox(chip.w, chip.h, 20, theme.ORANGE),
                         chip.topleft)
            ink = (43, 20, 3)
        else:
            surface.blit(sidebar.ring(chip.w, chip.h, 20, sidebar.LINE, 1.5),
                         chip.topleft)
            ink = theme.TEXT
        sidebar.put(surface, text, 17, ink, chip.centerx, chip.centery,
                    True, "center")
        x = chip.right + 10

    # left card: score and rating
    card = pygame.Rect(64, 134, 432, 464)
    sidebar.box(surface, card, 18, sidebar.PANEL_FILL, sidebar.PANEL_EDGE)
    pic = sidebar.spaced("FINAL SCORE", 14, theme.GRAY, 3)
    surface.blit(pic, pic.get_rect(center=(card.centerx, card.y + 42)))
    score = results.get("score", state.score)
    color = theme.TEXT
    if isinstance(score, (int, float)):
        if score > 0:
            color = GREEN
        elif 0 > score:
            color = RED_TEXT
    _say(surface, _face("impact", 104), score, color, card.centerx,
         card.y + 118, "center")
    ring_y = card.y + 308
    fraction = 0 if rate is None else rate / 100
    ring = _arc_ring(78, 16, fraction, grade_color)
    surface.blit(ring, ring.get_rect(center=(card.centerx, ring_y)))
    _say(surface, _face("impact", 56), letter, theme.TEXT, card.centerx,
         ring_y, "center")
    pic = sidebar.spaced("RATING", 14, theme.GRAY, 3)
    surface.blit(pic, pic.get_rect(center=(card.centerx, card.bottom - 36)))

    # stat tiles
    undelivered = results.get("undelivered", 0)
    tiles = [("TOTAL ORDERS", results.get("total_orders", "-"), theme.TEXT),
             ("ON TIME", on_time, GREEN),
             ("LATE", results.get("late", 0), YELLOW),
             ("UNDELIVERED", undelivered,
              RED_TEXT if undelivered else theme.TEXT),
             ("AVG DELIVERY",
              _seconds_text(results.get("avg_delivery_time", "-")),
              theme.TEXT),
             ("DISTANCE", results.get("distance", "-"), theme.TEXT)]
    for i, (label, value, tint) in enumerate(tiles):
        tile = pygame.Rect(528 + (i % 3) * 234, 134 + (i // 3) * 166,
                           220, 150)
        sidebar.box(surface, tile, 16, sidebar.PANEL_FILL, sidebar.PANEL_EDGE)
        _say(surface, _face("bahnschrift", 52, True), value, tint,
             tile.centerx, tile.y + 62, "center")
        pic = sidebar.spaced(label, 14, theme.GRAY, 2)
        surface.blit(pic, pic.get_rect(center=(tile.centerx, tile.y + 114)))

    # on-time rate with a bar split into on time / late / undelivered
    wide = pygame.Rect(528, 466, 688, 132)
    sidebar.box(surface, wide, 16, sidebar.PANEL_FILL, sidebar.PANEL_EDGE)
    pic = sidebar.spaced("ON-TIME RATE", 14, theme.GRAY, 2)
    surface.blit(pic, pic.get_rect(midleft=(wide.x + 26, wide.y + 32)))
    text = f"{rate:.1f}%" if rate is not None else "-"
    _say(surface, _face("bahnschrift", 32, True), text, grade_color,
         wide.right - 26, wide.y + 32, "right")
    track = pygame.Rect(wide.x + 26, wide.y + 62, wide.w - 52, 18)
    surface.blit(sidebar.rbox(track.w, track.h, 9, (30, 42, 68)),
                 track.topleft)
    parts = [(on_time, GREEN), (results.get("late", 0), YELLOW),
             (undelivered, (239, 68, 68))]
    count = sum(n for n, _ in parts)
    if count:
        bar = pygame.Surface(track.size, pygame.SRCALPHA)
        pos = 0
        for n, tint in parts:
            width = round(track.w * n / count)
            pygame.draw.rect(bar, tint, (pos, 0, width, track.h))
            pos += width
        mask = sidebar.rbox(track.w, track.h, 9, (255, 255, 255))
        bar.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        surface.blit(bar, track.topleft)
    legend = [("On time", GREEN), ("Late", YELLOW),
              ("Undelivered", (239, 68, 68))]
    lx = wide.x + 26
    for name, tint in legend:
        sidebar.dot(surface, (lx + 5, wide.y + 104), 5, tint)
        rect = _say(surface, theme.get_font(14), name, theme.GRAY,
                    lx + 18, wide.y + 104)
        lx = rect.right + 24


def draw_results_screen(surface, state):
    surface.fill(theme.BACKGROUND)
    if _view["comparing"] or state.screen == "comparison":
        _draw_comparison(surface, state)
        return
    _draw_summary(surface, state)
    for button in (AGAIN, COMPARE, HOME):
        button.draw(surface)


def handle_results_event(event, state):
    if _view["comparing"] or state.screen == "comparison":
        if _view["missing"] and PLAY_OTHER.handle_event(event):
            _view["comparing"] = False      # start the other shift
            return {"action": "restart_game", "mode": _view["missing"]}
        if BACK.handle_event(event):
            _view["comparing"] = False
            if state.screen == "comparison":
                return {"action": "go_home"}
        return None
    if COMPARE.handle_event(event):
        _view["comparing"] = True
        return None
    return AGAIN.handle_event(event) or HOME.handle_event(event)