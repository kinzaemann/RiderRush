import pygame
import ui

from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE
from game.game_state import GameState
from game.game_manager import handle_action, update_game
from navigation.city_map import create_city


def main():

    pygame.init()

    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )

    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    state = GameState()
    state.city = create_city()
    state.metrics_difficulty = None

    drawers = {
        "home": ui.draw_home_screen,
        "help": ui.draw_help_screen,
        "setup": ui.draw_setup_screen,
        "game": ui.draw_game_screen,
        "results": ui.draw_results_screen,
        "comparison": ui.draw_results_screen
    }

    running = True

    while running:

        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
                break

            action = ui.handle_event(event, state)

            if action:

                if action["action"] == "exit_game":
                    running = False
                    break

                handle_action(state, action)

        if not running:
            break

        update_game(state, dt)

        drawers[state.screen](screen, state)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
