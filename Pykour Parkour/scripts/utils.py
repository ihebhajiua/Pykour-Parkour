import os
import pygame

BASE_IMG_PATH = 'data/images/'
# Helper function to load a single image with proper alpha handling
def load_image(path):
    raw = pygame.image.load(BASE_IMG_PATH + path)
    if raw.get_alpha() is not None:
        img = raw.convert_alpha()
    else:
        img = raw.convert()
        top_left = img.get_at((0, 0))[:3]
        if top_left in ((0, 0, 0), (255, 255, 255)):
            img.set_colorkey(top_left)
    return img
# Helper function to load all images in a folder, sorted by filename
def load_images(path):
    images = []
    full_dir = BASE_IMG_PATH + path
    for image_name in sorted(os.listdir(full_dir)):
        if os.path.isfile(os.path.join(full_dir, image_name)):
            images.append(load_image(path + '/' + image_name))
    return images
