"""The one doorway the rest of the game uses to reach the GUI."""
from ui.game_screen import draw_game_screen, handle_game_event, warm_up
from ui.help_screen import draw_help_screen, handle_help_event
from ui.home_screen import draw_home_screen as _draw_home
from ui.home_screen import handle_home_event
from ui.results_screen import draw_results_screen, handle_results_event
from ui.setup_screen import draw_setup_screen as _draw_setup
from ui.setup_screen import handle_setup_event


def draw_home_screen(surface, state):
    _draw_home(surface, state)
    warm_up(state)      # once: gets the game screen ready while menus show


def draw_setup_screen(surface, state):
    _draw_setup(surface, state)
    warm_up(state)


def handle_event(event, state):
    """Return an action dictionary for the current screen, or None."""
    if state.screen == "home":
        return handle_home_event(event)
    if state.screen == "help":
        return handle_help_event(event)
    if state.screen == "setup":
        return handle_setup_event(event, state)
    if state.screen == "game":
        return handle_game_event(event, state)
    if state.screen in ("results", "comparison"):
        return handle_results_event(event, state)
    return None