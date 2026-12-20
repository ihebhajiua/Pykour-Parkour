import pygame
import random

class cloud:
    def __init__(self, pos, img, speed, depth):
        self.pos = list(pos)
        self.img = img
        self.speed = speed
        self.depth = depth

    def update(self):
        self.pos[0] -= self.speed

    def render(self, surf, offset=(0, 0)):
        wrap_w = surf.get_width() + self.img.get_width() + 50
        render_x = (self.pos[0] - offset[0] * self.depth) % wrap_w - self.img.get_width()
        render_y = self.pos[1] - offset[1] * self.depth

        surf.blit(self.img, (render_x, render_y))

class Clouds:
    def __init__(self, cloud_images, count=5, scale=1.6):
        self.clouds = []

        scaled_images = []
        for img in cloud_images:
            new_size = (int(img.get_width() * scale), int(img.get_height() * scale))
            scaled_images.append(pygame.transform.scale(img, new_size))

        img_pool = scaled_images[:]
        random.shuffle(img_pool)

        # Spread across the 480x360 sky with alternating vertical bands
        total_span = 540
        step_x = total_span / max(1, count)
        y_bands = [(20, 80), (110, 170), (200, 260)]
        random.shuffle(y_bands)

        for i in range(count):
            img = img_pool[i % len(img_pool)]
            x = i * step_x + random.uniform(-12, 18)
            band_min, band_max = y_bands[i % len(y_bands)]
            y = random.uniform(band_min, band_max)
            speed = random.uniform(0.04, 0.08)
            depth = random.uniform(0.12, 0.24)

            self.clouds.append(cloud((x, y), img, speed, depth))

        self.clouds.sort(key=lambda x: x.depth)

    def update(self):
        for cloud in self.clouds:
            cloud.update()

    def render(self, surf, offset=(0, 0)):
        for cloud in self.clouds:
            cloud.render(surf, offset=offset)
