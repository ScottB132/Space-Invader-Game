import pygame
import sys
import random
from game import Game

# ── Constants ──────────────────────────────────────────────────────────────────

SCREEN_WIDTH  = 750
SCREEN_HEIGHT = 700
OFFSET        = 50
FPS           = 60

GREY   = (16,  16,  16)
YELLOW = (243, 216, 63)

FONT_PATH = "Font/monogram.ttf"
FONT_SIZE  = 40

# UI layout positions
SCORE_LABEL_POS      = (50,  15)
SCORE_VALUE_POS      = (50,  40)
HIGHSCORE_LABEL_POS  = (550, 15)
HIGHSCORE_VALUE_POS  = (625, 40)
STATUS_LABEL_POS     = (570, 740)
LIVES_START_X        = 50
LIVES_Y              = 745
LIVES_SPACING        = 50
BORDER_RECT          = (10, 10, 780, 780)
DIVIDER_START        = (25,  730)
DIVIDER_END          = (775, 730)

ALIEN_SHOOT_INTERVAL = 300          # ms
MYSTERY_SHIP_MIN     = 4000         # ms
MYSTERY_SHIP_MAX     = 8000         # ms

SHOOT_LASER = pygame.USEREVENT
MYSTERYSHIP = pygame.USEREVENT + 1
BASE_ALIEN_SHOOT_INTERVAL = 300
ALIEN_SHOOT_SPEED_UP      = 50
MIN_ALIEN_SHOOT_INTERVAL   = 100


# ── Helpers ────────────────────────────────────────────────────────────────────

def load_font(path: str, size: int) -> pygame.font.Font:
    try:
        return pygame.font.Font(path, size)
    except FileNotFoundError:
        print(f"Warning: font '{path}' not found, using system default.")
        return pygame.font.SysFont("monospace", size)


def make_label(font: pygame.font.Font, text: str) -> pygame.Surface:
    return font.render(text, False, YELLOW)


def schedule_mystery_ship():
    pygame.time.set_timer(MYSTERYSHIP, random.randint(MYSTERY_SHIP_MIN, MYSTERY_SHIP_MAX))


# ── Drawing ────────────────────────────────────────────────────────────────────

def draw_ui(screen, font, game, static_surfaces):
    game_over_surface, score_label, highscore_label = static_surfaces

    # Border & divider
    pygame.draw.rect(screen, YELLOW, BORDER_RECT, 2, 0, 60, 60, 60, 60)
    pygame.draw.line(screen, YELLOW, DIVIDER_START, DIVIDER_END, 3)

    # Status label (LEVEL 01 / GAME OVER)
    label = font.render(f"LEVEL {game.level:02}", False, YELLOW) if game.run else game_over_surface
    screen.blit(label, STATUS_LABEL_POS)

    # Lives
    ship_image = game.spaceship_group.sprite.image
    for i in range(game.lives):
        screen.blit(ship_image, (LIVES_START_X + i * LIVES_SPACING, LIVES_Y))

    # Score
    screen.blit(score_label, SCORE_LABEL_POS)
    screen.blit(font.render(str(game.score).zfill(5), False, YELLOW), SCORE_VALUE_POS)

    # High score
    screen.blit(highscore_label, HIGHSCORE_LABEL_POS)
    screen.blit(font.render(str(game.highscore).zfill(5), False, YELLOW), HIGHSCORE_VALUE_POS)


def draw_game(screen, game):
    game.spaceship_group.draw(screen)
    game.spaceship_group.sprite.lasers_group.draw(screen)
    for obstacle in game.obstacles:
        obstacle.draw(screen)
    game.aliens_group.draw(screen)
    game.alien_lasers_group.draw(screen)
    game.mystery_ship_group.draw(screen)

def get_shoot_interval(level: int) -> int:
    reduction = ALIEN_SHOOT_SPEED_UP * (level - 1)
    return max(BASE_ALIEN_SHOOT_INTERVAL - reduction, MIN_ALIEN_SHOOT_INTERVAL)


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    pygame.init()

    screen = pygame.display.set_mode((SCREEN_WIDTH + OFFSET, SCREEN_HEIGHT + 2 * OFFSET))
    pygame.display.set_caption("Python Space Invaders")
    clock = pygame.time.Clock()

    font = load_font(FONT_PATH, FONT_SIZE)


# Pre-render static surfaces once
    static_surfaces = (
        make_label(font, "GAME OVER"),
        make_label(font, "SCORE"),
        make_label(font, "HIGH-SCORE"),
    )

    game = Game(SCREEN_WIDTH, SCREEN_HEIGHT, OFFSET)

    pygame.time.set_timer(SHOOT_LASER, ALIEN_SHOOT_INTERVAL)
    schedule_mystery_ship()

    while True:
        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == SHOOT_LASER and game.run:
                game.alien_shoot_laser()

            if event.type == MYSTERYSHIP and game.run:
                print("Mystery ship event fired!")
                game.create_mystery_ship()
                print(f"Mystery ship group size: {len(game.mystery_ship_group)}")
                schedule_mystery_ship()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE] and not game.run:
            game.reset()

        # Update
        if game.run:
            game.spaceship_group.update()
            game.move_aliens()
            game.alien_lasers_group.update()
            game.mystery_ship_group.update()
            game.check_for_collisions()

            if game.check_for_level_clear():
                pygame.time.set_timer(
                    SHOOT_LASER, get_shoot_interval(game.level)
                )

        # Draw
        screen.fill(GREY)
        draw_ui(screen, font, game, static_surfaces)
        draw_game(screen, game)
        pygame.display.update()
        clock.tick(FPS)


if __name__ == "__main__":
    main()