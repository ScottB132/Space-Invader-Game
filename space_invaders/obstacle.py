import pygame

BLOCK_SIZE = 3
BLOCK_COLOR = (243, 216, 63)

# Kept as a module-level constant but named clearly and moved to top
OBSTACLE_GRID = [
    [0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0],
    [0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0],
    [0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0],
    [0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1],
    [1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1],
    [1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1],
]


class Block(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int, size: int = BLOCK_SIZE, color: tuple = BLOCK_COLOR):
        super().__init__()
        self.image = pygame.Surface((size, size))
        self.image.fill(color)
        self.rect = self.image.get_rect(topleft=(x, y))


class Obstacle:
    def __init__(self, x: int, y: int, grid: list = OBSTACLE_GRID):
        self.blocks_group = pygame.sprite.Group()
        self._build(x, y, grid)

    def _build(self, x: int, y: int, grid: list):
        """Populate blocks_group from the grid layout."""
        num_cols = len(grid[0])
        for row_idx, row in enumerate(grid):
            if len(row) != num_cols:
                raise ValueError(f"Inconsistent grid row length at row {row_idx}")
            for col_idx, cell in enumerate(row):
                if cell == 1:
                    pos_x = x + col_idx * BLOCK_SIZE
                    pos_y = y + row_idx * BLOCK_SIZE
                    self.blocks_group.add(Block(pos_x, pos_y))

    def draw(self, surface: pygame.Surface):
        """Draw all blocks onto the given surface."""
        self.blocks_group.draw(surface)

    def update(self):
        """Update all blocks (e.g. for animation or collision aftermath)."""
        self.blocks_group.update()
    
   
