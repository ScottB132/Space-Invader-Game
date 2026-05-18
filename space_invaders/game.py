import pygame
import random
from spaceship import Spaceship
from obstacle import Obstacle, OBSTACLE_GRID
from alien import Alien, MysteryShip
from laser import Laser

# ── Constants ──────────────────────────────────────────────────────────────────

ALIEN_ROWS        = 5
ALIEN_COLS        = 11
ALIEN_X_START     = 75
ALIEN_Y_START     = 110
ALIEN_SPACING     = 55
ALIEN_LASER_SPEED = -6      # negative = downward (see laser.py sign convention)
ALIEN_STEP_DOWN   = 2
OBSTACLE_COUNT    = 4
MYSTERY_SHIP_SCORE = 800
INITIAL_LIVES     = 3
HIGHSCORE_FILE    = "highscore.txt"

BASE_ALIEN_MOVE_SPEED = 1
ALIEN_SPEED_INCREMENT = 1
MAX_ALIEN_ROWS = 8


def _alien_type_for_row(row: int) -> int:
    if row == 0:
        return 3
    if row in (1, 2):
        return 2
    return 1


# ── Game ───────────────────────────────────────────────────────────────────────

class Game:
    def __init__(self, screen_width: int, screen_height: int, offset: int):
        self.screen_width  = screen_width
        self.screen_height = screen_height
        self.offset        = offset

        self.spaceship_group    = pygame.sprite.GroupSingle()
        self.aliens_group       = pygame.sprite.Group()
        self.alien_lasers_group = pygame.sprite.Group()
        self.mystery_ship_group = pygame.sprite.GroupSingle()

        self.aliens_direction = 1
        self.lives  = INITIAL_LIVES
        self.score  = 0
        self.run    = True

        self.highscore = 0
        self._load_highscore()
        self.explosion_sound = self._load_sound("Sounds/explosion.ogg")
        self._start_music("Sounds/music.ogg")
        self.level = 1
        self.alien_rows = ALIEN_ROWS
        self.alien_speed = BASE_ALIEN_MOVE_SPEED

        self.spaceship_group.add(Spaceship(screen_width, screen_height, offset))
        self.obstacles = self._create_obstacles()
        self._create_aliens()

    # ── Setup helpers ──────────────────────────────────────────────────────────

    @staticmethod
    def _load_sound(path: str) -> pygame.mixer.Sound | None:
        try:
            return pygame.mixer.Sound(path)
        except FileNotFoundError:
            print(f"Warning: sound not found: '{path}'")
            return None

    @staticmethod
    def _start_music(path: str):
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.play(-1)
        except FileNotFoundError:
            print(f"Warning: music not found: '{path}'")

    def _create_obstacles(self) -> list[Obstacle]:
        obstacle_width = len(OBSTACLE_GRID[0]) * 3      # was: len(grid[0] * 3) — bug fixed
        gap = (self.screen_width + self.offset - OBSTACLE_COUNT * obstacle_width) / (OBSTACLE_COUNT + 1)
        return [
            Obstacle(int((i + 1) * gap + i * obstacle_width), self.screen_height - 100)
            for i in range(OBSTACLE_COUNT)
        ]

    def _create_aliens(self):
        for row in range(self.alien_rows):
            for col in range(ALIEN_COLS):
                x = ALIEN_X_START + col * ALIEN_SPACING + self.offset // 2
                y = ALIEN_Y_START + row * ALIEN_SPACING
                self.aliens_group.add(Alien(_alien_type_for_row(row), x, y))

    # ── Per-frame updates ──────────────────────────────────────────────────────

    def move_aliens(self):
        self.aliens_group.update(self.aliens_direction)
        for alien in self.aliens_group.sprites():
            if alien.rect.right >= self.screen_width + self.offset // 2:
                self.aliens_direction = -self.alien_speed
                self._alien_move_down(self.alien_speed)
            elif alien.rect.left <= self.offset // 2:
                self.aliens_direction = self.alien_speed
                self._alien_move_down(self.alien_speed)

    def _alien_move_down(self, distance: int):
        for alien in self.aliens_group.sprites():
            alien.rect.y += distance

    def alien_shoot_laser(self):
        if self.aliens_group:
            alien = random.choice(self.aliens_group.sprites())
            self.alien_lasers_group.add(
                Laser(alien.rect.center, ALIEN_LASER_SPEED, self.screen_height)
            )

    def create_mystery_ship(self):
        self.mystery_ship_group.add(MysteryShip(self.screen_width, self.offset))

    # ── Collision detection ────────────────────────────────────────────────────

    def check_for_collisions(self):
        self._handle_player_lasers()
        self._handle_alien_lasers()
        self._handle_alien_contact()

    def _handle_player_lasers(self):
        # Iterate over a copy — kills happen inside the loop
        for laser in list(self.spaceship_group.sprite.lasers_group):
            # FIXED
            aliens_hit = pygame.sprite.spritecollide(laser, self.aliens_group, True)
            if aliens_hit:
                self._play_sound(self.explosion_sound)
                for alien in aliens_hit:
                    self._add_score(alien.type * 250)
                laser.kill()
                continue

            if pygame.sprite.spritecollide(laser, self.mystery_ship_group, True):
                self._add_score(MYSTERY_SHIP_SCORE)
                self._play_sound(self.explosion_sound)
                laser.kill()
                continue

            for obstacle in self.obstacles:
                if pygame.sprite.spritecollide(laser, obstacle.blocks_group, True):
                    laser.kill()
                    break

    def _handle_alien_lasers(self):
        for laser in list(self.alien_lasers_group):
            if pygame.sprite.spritecollide(laser, self.spaceship_group, False):
                laser.kill()
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over()
                continue        # ← moves to next laser

            for obstacle in self.obstacles:
                if pygame.sprite.spritecollide(laser, obstacle.blocks_group, True):
                    laser.kill()
                    break

    def _handle_alien_contact(self):
        for alien in self.aliens_group:
            for obstacle in self.obstacles:
                pygame.sprite.spritecollide(alien, obstacle.blocks_group, True)
            if pygame.sprite.spritecollide(alien, self.spaceship_group, False):
                self.game_over()
                return

    # ── Score & state ──────────────────────────────────────────────────────────

    def _add_score(self, points: int):
        self.score += points
        if self.score > self.highscore:
            self.highscore = self.score
            self._save_highscore()          # write only when highscore changes

    def _play_sound(self, sound: pygame.mixer.Sound | None):
        if sound:
            sound.play()

    def game_over(self):
        self.run = False

    def reset(self):
        self.run    = True
        self.lives  = INITIAL_LIVES
        self.score  = 0
        self.level  = 1
        self.alien_rows  = ALIEN_ROWS
        self.alien_speed = BASE_ALIEN_MOVE_SPEED
        self.aliens_direction = self.alien_speed
        self.spaceship_group.sprite.reset()
        self.aliens_group.empty()
        self.alien_lasers_group.empty()
        self.mystery_ship_group.empty()
        self.obstacles = self._create_obstacles()   # was: self.obsatcles — typo fixed
        self._create_aliens()

    # ── Highscore persistence ──────────────────────────────────────────────────

    def _load_highscore(self):
        try:
            with open(HIGHSCORE_FILE, "r") as f:
                self.highscore = int(f.read().strip())
        except (FileNotFoundError, ValueError):
            self.highscore = 0

    def _save_highscore(self):
        try:
            with open(HIGHSCORE_FILE, "w") as f:
                f.write(str(self.highscore))
        except OSError as e:
            print(f"Warning: could not save highscore: {e}")


    def check_for_level_clear(self):
        """Call this each frame — advances level when all aliens are gone."""
        if not self.aliens_group:
            self.level += 1
            self.alien_rows   = min(self.alien_rows + 1, MAX_ALIEN_ROWS)
            self.alien_speed  = BASE_ALIEN_MOVE_SPEED + ALIEN_SPEED_INCREMENT * (self.level - 1)
            self.aliens_direction = self.alien_speed  # reset direction
            self.alien_lasers_group.empty()
            self._create_aliens()
            return True   # signals main.py to update the shoot timer
        return False
            

