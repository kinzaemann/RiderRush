import pygame
from config import WIDTH, HEIGHT, FPS, TITLE, BACKGROUND, ORANGE, GRAY

# Initialize Pygame
pygame.init()

# Create the game window
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(TITLE)

# Control frame rate
clock = pygame.time.Clock()

# Create fonts
titleFont = pygame.font.SysFont("Arial", 72, bold=True)
subtitleFont = pygame.font.SysFont("Arial", 24)

running = True

# Main game loop
while running:

    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Fill the background
    screen.fill(BACKGROUND)

    # Create title text
    titleText = titleFont.render("RIDER RUSH", True, ORANGE)

    titleRect = titleText.get_rect(
        center=(WIDTH // 2, HEIGHT // 2 - 40)
    )

    # Create subtitle text
    subtitleText = subtitleFont.render(
        "Human vs AI Delivery Management Game",
        True,
        GRAY
    )

    subtitleRect = subtitleText.get_rect(
        center=(WIDTH // 2, HEIGHT // 2 + 40)
    )

    # Display text
    screen.blit(titleText, titleRect)
    screen.blit(subtitleText, subtitleRect)

    # Update the display
    pygame.display.flip()

    # Maintain frame rate
    clock.tick(FPS)

pygame.quit()
