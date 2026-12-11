"""A reusable button with hover, selected and disabled looks."""
import pygame

from ui import theme


class Button:
    def __init__(self, x, y, width, height, label, action,
                 color=theme.ORANGE):
        self.rect = pygame.Rect(x, y, width, height)
        self.label = label
        self.action = action        # official action name from the PDF
        self.color = color
        self.selected = False
        self.disabled = False

    def draw(self, surface):
        hovering = self.rect.collidepoint(pygame.mouse.get_pos())
        fill = theme.PANEL
        border = theme.BORDER
        text_color = theme.TEXT

        if self.disabled:
            text_color = theme.BORDER
        elif self.selected:
            fill = self.color
            border = theme.TEXT
            text_color = theme.BACKGROUND
        elif hovering:
            fill = theme.BORDER
            border = self.color

        theme.draw_panel(surface, self.rect, fill, border)
        theme.draw_text(surface, self.label, self.rect.center,
                        color=text_color, bold=True, center=True)

    def handle_event(self, event):
        """Return {'action': ...} if this button was left-clicked, else None."""
        if (not self.disabled
                and event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.rect.collidepoint(event.pos)):
            return {"action": self.action}
        return None