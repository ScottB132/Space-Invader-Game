import pygame

LASER_WIDTH  = 4
LASER_HEIGHT = 15
LASER_COLOR  = (243, 216, 63)


class Laser(pygame.sprite.Sprite):
    def __init__(
        self,
        position: tuple[int, int],
        speed: int,
        screen_height: int,
        color: tuple[int, int, int] = LASER_COLOR,
    ):
        super().__init__()
        self.image = pygame.Surface((LASER_WIDTH, LASER_HEIGHT))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=position)
        self.speed = speed          # positive = downward, negative = upward
        self.screen_height = screen_height

    def update(self):
        self.rect.y -= self.speed
        if self.rect.top < 0 or self.rect.bottom > self.screen_height:
            self.kill()