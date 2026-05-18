import pygame
from laser import Laser

LASER_SPEED = 5
LASER_DELAY = 200  # milliseconds
LASER_SOUND_VOLUME = 0.5


class Spaceship(pygame.sprite.Sprite):
    def __init__(self, screen_width: int, screen_height: int, offset: int):
        super().__init__()
        self.offset = offset
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.speed = 6
        self.laser_ready = True
        self.laser_time = 0
        self.laser_delay = LASER_DELAY
        self.lasers_group = pygame.sprite.Group()

        self.image = self._load_image("spaceimages/spaceship.png")
        self.rect = self.image.get_rect(midbottom=self._start_position())
        self.laser_sound = self._load_sound("Sounds/laser.ogg", LASER_SOUND_VOLUME)

    # ── private helpers ────────────────────────────────────────────────────

    def _start_position(self) -> tuple[int, int]:
        """Return the spawn position for the spaceship."""
        return (self.screen_width + self.offset) // 2, self.screen_height

    @staticmethod
    def _load_image(path: str) -> pygame.Surface:
        try:
            return pygame.image.load(path).convert_alpha()
        except FileNotFoundError:
            raise FileNotFoundError(f"Spaceship image not found: '{path}'")

    @staticmethod
    def _load_sound(path: str, volume: float) -> pygame.mixer.Sound:
        try:
            sound = pygame.mixer.Sound(path)
            sound.set_volume(volume)
            return sound
        except FileNotFoundError:
            raise FileNotFoundError(f"Sound file not found: '{path}'")

    # ── input & movement ───────────────────────────────────────────────────

    def _get_user_input(self):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed
        if keys[pygame.K_SPACE] and self.laser_ready:
            self._shoot()

    def _shoot(self):
        self.laser_ready = False
        laser = Laser(self.rect.center, LASER_SPEED, self.screen_height)
        self.lasers_group.add(laser)
        self.laser_time = pygame.time.get_ticks()
        self.laser_sound.play()

    def _constrain_movement(self):
        self.rect.right = min(self.rect.right, self.screen_width)
        self.rect.left = max(self.rect.left, self.offset)

    def _recharge_laser(self):
        if not self.laser_ready:
            elapsed = pygame.time.get_ticks() - self.laser_time
            if elapsed >= self.laser_delay:
                self.laser_ready = True

    # ── public interface ───────────────────────────────────────────────────

    def update(self):
        self._get_user_input()
        self._constrain_movement()
        self.lasers_group.update()
        self._recharge_laser()

    def reset(self):
        self.rect.midbottom = self._start_position()
        self.lasers_group.empty()
