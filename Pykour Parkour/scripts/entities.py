import pygame

class PhysicsEntity:
    def __init__(self, game, e_type, pos, size):
        self.game = game
        self.type = e_type
        self.pos = list(pos)
        self.size = size
        self.velocity = [0, 0]
        self.collisions = {'up': False, 'down': False, 'right': False, 'left': False}
        
        self.action = ''
        self.anim_offset = (0, 0)
        self.flip = False
        self.set_action('idle')
    # hitbox rectangle for collision detection   
    def rect(self):
        return pygame.Rect(self.pos[0], self.pos[1], self.size[0], self.size[1])
        
    def set_action(self, action):
        if action != self.action:
            self.action = action
            self.animation = self.game.assets[self.type + '/' + self.action].copy()
        
    def update(self, tilemap, movement=(0, 0)):
        self.collisions = {'up': False, 'down': False, 'right': False, 'left': False}
        
        frame_movement = (movement[0] + self.velocity[0], movement[1] + self.velocity[1])
        
        self.pos[0] += frame_movement[0]
        entity_rect = self.rect()
        for rect in tilemap.physics_rects_around(self.pos):
            if entity_rect.colliderect(rect):
                if frame_movement[0] > 0:
                    entity_rect.right = rect.left
                    self.collisions['right'] = True
                elif frame_movement[0] != 0:
                    entity_rect.left = rect.right
                    self.collisions['left'] = True
                self.pos[0] = entity_rect.x
                
        self.pos[1] += frame_movement[1]
        entity_rect = self.rect()
        for rect in tilemap.physics_rects_around(self.pos):
            if entity_rect.colliderect(rect):
                if frame_movement[1] > 0:
                    entity_rect.bottom = rect.top
                    self.collisions['down'] = True
                elif frame_movement[1] != 0:
                    entity_rect.top = rect.bottom
                    self.collisions['up'] = True
                self.pos[1] = entity_rect.y
                
        if movement[0] > 0:
            self.flip = False
        elif movement[0] != 0:
            self.flip = True
            
        self.velocity[1] = min(5, self.velocity[1] + 0.1)
        
        if self.collisions['down'] or self.collisions['up']:
            self.velocity[1] = 0
            
        self.animation.update()
        
    def render(self, surf, offset=(0, 0)):
        img = pygame.transform.flip(self.animation.img(), self.flip, False)
        hitbox = self.rect()
        draw_x = hitbox.centerx - img.get_width() // 2 + self.anim_offset[0]
        draw_y = hitbox.bottom - img.get_height() + self.anim_offset[1]
        surf.blit(img, (draw_x - offset[0], draw_y - offset[1]))

class Player(PhysicsEntity):
    def __init__(self, game, pos, size, e_type='player1', player_num=1, speed_mult=1.45):
        super().__init__(game, e_type, pos, size)
        self.player_num = player_num
        self.speed_mult = speed_mult
        self.air_time = 0
        self.jumps = 1
        self.wall_slide = False

        # Encapsulated gameplay state
        self.move = [False, False]
        self.alive = True
        self.finished = False
        self.finish_time = None

    def is_active(self):
        return self.alive and not self.finished

    def is_done(self):
        return (not self.alive) or self.finished

    def stop_moving(self):
        self.move = [False, False]

    def set_move_left(self, pressed):
        self.move[0] = pressed

    def set_move_right(self, pressed):
        self.move[1] = pressed

    def die(self):
        if self.alive:
            self.alive = False
            self.stop_moving()
            return True
        return False

    def finish(self, elapsed_time):
        if not self.finished:
            self.finished = True
            self.finish_time = elapsed_time
            self.stop_moving()
            return True
        return False

    def update(self, tilemap, movement=(0, 0)):
        move_x = (self.move[1] - self.move[0]) * self.speed_mult
        super().update(tilemap, (move_x, movement[1]))
        
        self.air_time += 1
        if self.collisions['down']:
            self.air_time = 0
            self.jumps = 1

        self.wall_slide = False
        if (self.collisions['right'] or self.collisions['left']) and self.air_time > 4:
            self.wall_slide = True
            self.velocity[1] = min(self.velocity[1], 0.5)
            if self.collisions['right']:
                self.flip = False
            else:
                self.flip = True
            self.set_action('jump')

        if not self.wall_slide:
            if self.air_time > 4:
                self.set_action('jump')
            elif move_x != 0:
                self.set_action('run')
            else:
                self.set_action('idle')

        if self.velocity[0] > 0:
            self.velocity[0] = max(self.velocity[0] - 0.1, 0)
        elif self.velocity[0] != 0:
            self.velocity[0] = min(self.velocity[0] + 0.1, 0)
            
    def jump(self):
        if self.wall_slide:
            if self.flip and self.move[0]:
                self.velocity[0] = 3.5
                self.velocity[1] = -2.5
                self.air_time = 5
                self.jumps = max(0, self.jumps - 1)
                return True
            elif not self.flip and self.move[1]:
                self.velocity[0] = -3.5
                self.velocity[1] = -2.5
                self.air_time = 5
                self.jumps = max(0, self.jumps - 1)
                return True

        if self.jumps:
            self.velocity[1] = -3
            self.jumps -= 1
            self.air_time = 5
            return True
        return False
