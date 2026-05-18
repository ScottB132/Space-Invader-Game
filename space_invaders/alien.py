import pygame
import random

MYSTERY_SHIP_SPEED = 3
MYSTERY_SHIP_Y     = 90


class Alien(pygame.sprite.Sprite):
    def __init__(self, alien_type: int, x: int, y: int):
        super().__init__()
        self.type = alien_type
        self.image = self._load_image(alien_type)
        self.rect  = self.image.get_rect(topleft=(x, y))

    @staticmethod
    def _load_image(alien_type: int) -> pygame.Surface:
        path = f"spaceimages/alien_{alien_type}.png"
        try:
            return pygame.image.load(path).convert_alpha()
        except FileNotFoundError:
            raise FileNotFoundError(f"Alien image not found: '{path}'")

    def update(self, direction: int):
        self.rect.x += direction


class MysteryShip(pygame.sprite.Sprite):
    def __init__(self, screen_width: int, offset: int):
        super().__init__()
        self.screen_width = screen_width
        self.offset       = offset

        self.image = self._load_image()
        self.speed, start_x = self._pick_spawn_side()
        self.rect = self.image.get_rect(topleft=(start_x, MYSTERY_SHIP_Y))

    @staticmethod
    def _load_image() -> pygame.Surface:
        path = "spaceimages/mystery.png"
        try:
            return pygame.image.load(path).convert_alpha()
        except FileNotFoundError:
            raise FileNotFoundError(f"Mystery ship image not found: '{path}'")

    def _pick_spawn_side(self) -> tuple[int, int]:
        """Return (speed, start_x) based on a randomly chosen side."""
        if random.choice((True, False)):
            # Spawn off the left edge, move right
            return MYSTERY_SHIP_SPEED, -self.image.get_width()
        else:
            # Spawn off the right edge, move left
            return -MYSTERY_SHIP_SPEED, self.screen_width

    def update(self):
        self.rect.x += self.speed
        if self.rect.right < 0:
            self.kill()
        elif self.rect.left > self.screen_width:
            self.kill()
    
       