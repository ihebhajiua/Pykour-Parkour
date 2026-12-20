import pygame

class Saw:
    def __init__(self, game, pos, move_range=0, speed=1.0, radius=10, axis='x'):
        self.game = game
        self.start_pos = list(pos)
        self.pos = list(pos)
        self.speed = float(speed)
        self.radius = radius
        self.direction = 1
        self.angle = 0

        # Support either tuple (range_x, range_y) from levels.py OR single number + axis from Tiled
        if isinstance(move_range, (tuple, list)):
            self.range_x = float(move_range[0])
            self.range_y = float(move_range[1])
        else:
            val = float(move_range)
            if str(axis).lower() == 'y':
                self.range_x = 0.0
                self.range_y = val
            else:
                self.range_x = val
                self.range_y = 0.0

    def rect(self):
        return pygame.Rect(
            self.pos[0] - self.radius,
            self.pos[1] - self.radius,
            self.radius * 2,
            self.radius * 2
        )

    def update(self):
        self.angle = (self.angle + 8) % 360

        if self.range_x > 0:
            self.pos[0] += self.speed * self.direction
            if self.pos[0] >= self.start_pos[0] + self.range_x:
                self.pos[0] = self.start_pos[0] + self.range_x
                self.direction = -1
            elif self.pos[0] <= self.start_pos[0] - self.range_x:
                self.pos[0] = self.start_pos[0] - self.range_x
                self.direction = 1

        elif self.range_y > 0:
            self.pos[1] += self.speed * self.direction
            if self.pos[1] >= self.start_pos[1] + self.range_y:
                self.pos[1] = self.start_pos[1] + self.range_y
                self.direction = -1
            elif self.pos[1] <= self.start_pos[1] - self.range_y:
                self.pos[1] = self.start_pos[1] - self.range_y
                self.direction = 1

    def render(self, surf, offset=(0, 0)):
        img = self.game.assets['saw']
        rotated_img = pygame.transform.rotate(img, self.angle)
        rect = rotated_img.get_rect(
            center=(int(self.pos[0] - offset[0]), int(self.pos[1] - offset[1]))
        )
        surf.blit(rotated_img, rect.topleft)
