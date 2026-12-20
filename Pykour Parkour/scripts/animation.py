import pygame

def load_strip(path, frame_count, scale=0.8):
    """Slices a horizontal sprite sheet, removes white background if needed, trims padding, and scales."""
    raw_sheet = pygame.image.load(path)
    sheet = pygame.Surface(raw_sheet.get_size(), pygame.SRCALPHA)
    sheet.blit(raw_sheet, (0, 0))

    # If top-left pixel is solid white, key out white pixels as transparent
    if sheet.get_at((0, 0)) == (255, 255, 255, 255):
        sheet.set_colorkey((255, 255, 255))
        clean_sheet = pygame.Surface(sheet.get_size(), pygame.SRCALPHA)
        clean_sheet.blit(sheet, (0, 0))
        sheet = clean_sheet

    frame_w = sheet.get_width() // frame_count
    frame_h = sheet.get_height()

    raw_frames = []
    for i in range(frame_count):
        rect = pygame.Rect(i * frame_w, 0, frame_w, frame_h)
        raw_frames.append(sheet.subsurface(rect).copy())

    min_x, min_y = frame_w, frame_h
    max_x, max_y = 0, 0
    for f in raw_frames:
        bounds = f.get_bounding_rect()
        if bounds.width > 0 and bounds.height > 0:
            min_x = min(min_x, bounds.left)
            min_y = min(min_y, bounds.top)
            max_x = max(max_x, bounds.right)
            max_y = max(max_y, bounds.bottom)

    crop_rect = pygame.Rect(min_x, min_y, max(1, max_x - min_x), max(1, max_y - min_y))

    frames = []
    for f in raw_frames:
        cropped = f.subsurface(crop_rect).copy()
        new_size = (max(1, int(cropped.get_width() * scale)), max(1, int(cropped.get_height() * scale)))
        frames.append(pygame.transform.scale(cropped, new_size))

    return frames

class Animation:
    def __init__(self, images, img_dur=5, loop=True):
        self.images = images
        self.img_duration = img_dur
        self.loop = loop
        self.done = False
        self.frame = 0

    def copy(self):
        return Animation(self.images, self.img_duration, self.loop)

    def update(self):
        if self.loop:
            self.frame = (self.frame + 1) % (self.img_duration * len(self.images))
        else:
            self.frame = min(self.frame + 1, self.img_duration * len(self.images) - 1)
            if self.frame >= self.img_duration * len(self.images) - 1:
                self.done = True

    def img(self):
        return self.images[int(self.frame / self.img_duration)]
