"""Colors, fonts and small drawing helpers used by every screen."""
import pygame

# ---------- Official colors (team PDF, section 6) ----------
BACKGROUND = (15, 23, 42)           # #0F172A
PANEL = (30, 41, 59)                # #1E293B
ORANGE = (249, 115, 22)             # #F97316
TEXT = (248, 250, 252)              # #F8FAFC
GRAY = (148, 163, 184)              # #94A3B8
BORDER = (51, 65, 85)               # #334155
BFS_COLOR = (56, 189, 248)          # #38BDF8
DFS_COLOR = (234, 179, 8)           # #EAB308
ASTAR_COLOR = (34, 197, 94)         # #22C55E
TRAFFIC_COLOR = (239, 68, 68)       # #EF4444
RESTAURANT_COLOR = (251, 146, 60)   # #FB923C
CUSTOMER_COLOR = (129, 140, 248)    # #818CF8

# ---------- Text sizes ----------
TITLE_SIZE = 64
HEADING_SIZE = 28
BODY_SIZE = 20
SMALL_SIZE = 16
FONT_NAME = "segoeui"
RADIUS = 12                         # how round the corners are

_fonts = {}                         # fonts we have already made


def get_font(size, bold=False):
    """Make a font once, then reuse it."""
    key = (size, bold)
    if key not in _fonts:
        _fonts[key] = pygame.font.SysFont(FONT_NAME, size, bold=bold)
    return _fonts[key]


def draw_text(surface, text, position, size=BODY_SIZE, color=TEXT,
              bold=False, center=False):
    """Write text. position is the top-left corner, or the middle if center=True."""
    image = get_font(size, bold).render(str(text), True, color)
    rect = image.get_rect()
    if center:
        rect.center = position
    else:
        rect.topleft = position
    surface.blit(image, rect)
    return rect


def draw_panel(surface, rect, color=PANEL, border=BORDER):
    """Draw a rounded box with a thin border."""
    pygame.draw.rect(surface, color, rect, border_radius=RADIUS)
    pygame.draw.rect(surface, border, rect, width=2, border_radius=RADIUS)