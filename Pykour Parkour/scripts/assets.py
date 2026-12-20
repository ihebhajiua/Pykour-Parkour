import os
import pygame
from scripts.utils import BASE_IMG_PATH, load_image, load_images
from scripts.animation import Animation

def load_cloud_sprites(folder_path, target_height=56):
    raw_imgs = load_images(folder_path)
    scaled_imgs = []
    for img in raw_imgs:
        bounds = img.get_bounding_rect()
        if bounds.width > 0 and bounds.height > 0:
            img = img.subsurface(bounds).copy()

        w, h = img.get_size()
        ratio = target_height / h
        new_size = (max(1, int(w * ratio)), target_height)
        scaled_imgs.append(pygame.transform.scale(img, new_size))
    return scaled_imgs

def extract_sprites_from_sheet(img):
    """Finds each individual sprite column-by-column using transparent gaps."""
    w, h = img.get_size()
    mask = pygame.mask.from_surface(img)
    sprites = []
    in_sprite = False
    start_x = 0

    for x in range(w):
        has_pixels = any(mask.get_at((x, y)) for y in range(h))
        if has_pixels and not in_sprite:
            in_sprite = True
            start_x = x
        elif not has_pixels and in_sprite:
            in_sprite = False
            sub = img.subsurface((start_x, 0, x - start_x, h)).copy()
            bounds = sub.get_bounding_rect()
            if bounds.width > 0 and bounds.height > 0:
                sprites.append(sub.subsurface(bounds).copy())

    if in_sprite:
        sub = img.subsurface((start_x, 0, w - start_x, h)).copy()
        bounds = sub.get_bounding_rect()
        if bounds.width > 0 and bounds.height > 0:
            sprites.append(sub.subsurface(bounds).copy())

    return sprites if sprites else [img]

def prepare_player_frames(imgs, target_height=18):
    frames = []
    for img in imgs:
        w, h = img.get_size()
        if w > h * 1.3:
            raw_list = extract_sprites_from_sheet(img)
        else:
            bounds = img.get_bounding_rect()
            raw_list = [img.subsurface(bounds).copy()] if (bounds.width > 0 and bounds.height > 0) else [img]

        for frame in raw_list:
            fw, fh = frame.get_size()
            ratio = target_height / fh
            new_size = (max(1, int(fw * ratio)), target_height)
            frames.append(pygame.transform.scale(frame, new_size))

    return frames

def load_player_animations(folder_candidates, target_height=18):
    entities_root = os.path.join(BASE_IMG_PATH, 'entities')
    chosen = None
    for name in folder_candidates:
        if os.path.isdir(os.path.join(entities_root, name)):
            chosen = name
            break
    if not chosen:
        raise FileNotFoundError(f"Could not find {folder_candidates} in {entities_root}")

    base = f'entities/{chosen}'
    full_base = os.path.join(BASE_IMG_PATH, base)
    entries = sorted(os.listdir(full_base))
    subdirs = [d for d in entries if os.path.isdir(os.path.join(full_base, d))]
    files = [f for f in entries if os.path.isfile(os.path.join(full_base, f))]

    def get_anim(keywords, dur):
        # 1. Check for matching subfolder name (e.g., 'idle', '01_idle', 'player_run')
        for d in subdirs:
            if any(k in d.lower() for k in keywords):
                raw = load_images(f"{base}/{d}")
                if raw:
                    return Animation(prepare_player_frames(raw, target_height=target_height), img_dur=dur)

        # 2. Check for matching PNG filenames directly in player folder (e.g., 'idle.png', 'run_1.png')
        matched_files = [
            load_image(f"{base}/{f}")
            for f in files
            if any(k in f.lower() for k in keywords)
        ]
        if matched_files:
            return Animation(prepare_player_frames(matched_files, target_height=target_height), img_dur=dur)

        raise FileNotFoundError(
            f"Could not find animation matching {keywords} in '{full_base}'. Found folders={subdirs}, files={files}"
        )

    return {
        'idle': get_anim(['idle', 'stand'], dur=6),
        'run': get_anim(['run', 'walk'], dur=4),
        'jump': get_anim(['jump', 'air', 'fall'], dur=5),
    }

def load_game_assets():
    bg_size = (480, 360)
    goal_imgs = load_images('goal')

    p1_anims = load_player_animations(['player1', 'player', 'player_1'], target_height=18)
    p2_anims = load_player_animations(['player2', 'player_2', 'player'], target_height=18)

    assets = {
        'background_menu': pygame.transform.scale(load_image('background.png'), bg_size),
        'background_1': pygame.transform.scale(load_image('background_1.png'), bg_size),
        'background_2': pygame.transform.scale(load_image('background_2.png'), bg_size),
        'background_3': pygame.transform.scale(load_image('background_3.png'), bg_size),

        'clouds_menu': load_cloud_sprites('clouds', target_height=34),
        'clouds_1': load_cloud_sprites('clouds/dolfin', target_height=54),
        'clouds_2': load_cloud_sprites('clouds/burger', target_height=58),
        'clouds_3': load_cloud_sprites('clouds/ice cream', target_height=58),

        'saw': pygame.transform.scale(load_image('hazards/saw.png'), (20, 20)),
        'goal_1': goal_imgs[0],
        'goal_2': goal_imgs[1 % len(goal_imgs)],
        'goal_3': goal_imgs[2 % len(goal_imgs)],

        'player1/idle': p1_anims['idle'],
        'player1/run': p1_anims['run'],
        'player1/jump': p1_anims['jump'],

        'player2/idle': p2_anims['idle'],
        'player2/run': p2_anims['run'],
        'player2/jump': p2_anims['jump'],
    }

    return assets
