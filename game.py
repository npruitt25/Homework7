# Name: Natalie Pruitt
# Description: Porting A4/A6 to Python
# Date: 5/1/25

import pygame
import time
import json

from pygame.locals import*
from time import sleep

class Sprite():
    grid_size = 40

    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.px = x
        self.py = y
        self.is_valid = True
    
    def is_mario(self):
        return False
    
    def is_brick(self):
        return False
    
    def is_goomba(self):
        return False
    
    def is_mushroom(self):
        return False
    
    def is_drybones(self):
        return False
    
    def is_fireball(self):
        return False
    
    def sprite_clicked(self, x, y):
        return x >= self.x and x <= (self.x + self.w) and y >= self.y and y <= (self.y + self.h)
    
    def contains(self, x, y):
        return x >= self.x and x < self.x + self.w and y >= self.y and y < self.y + self.h
    
    def save_prev(self):
        self.px = self.x
        self.py = self.y

    def update(self):
        pass

    def draw_yourself(self, screen, scroll):
        pass

    def load_json(cls, data):
        return cls(data["x"], data["y"], data["w"], data["h"])
    
    def save_json(self):
        return { "x": self.x, "y": self.y, "w": self.w, "h": self.h}

class Luigi(Sprite):

    def __init__(self, x, y,):
        super().__init__(x, y, 40, 40)
        self.mario_images = []
        self.speed = 8
        self.flip = False
        self.isBig = False
        self.index = 0
        self.frame = 0
        self.ground_level = 370
        self.jump_frames = 0
        self.vert_velocity = 0.0
        self.px = x
        self.py = y
        self.scroll_x = 0
        self.is_valid = True

        if not self.mario_images:
            self.load_mario_images()


    def load_mario_images(self):
        for i in range(5):
            image = pygame.image.load(f"mario{i + 1}.png")
            self.mario_images.append(image)

    def is_mario(self):
        return True

    def move_left(self):
        self.x -= self.speed
        self.flip = True
        self.index = (self.index + 1) % len(self.mario_images)
        if self.x < 0:
            self.x = 0

    def move_right(self):
        self.x += self.speed
        self.flip = False
        self.index = (self.index + 1) % len(self.mario_images)
        if self.x > 4000 - self.w :
            self.x = 4000 - self.w

    def grow_shrink(self):
        # go from small to big
        if not self.isBig:
            self.y -= self.h
            self.ground_level -= 40
            self.h *= 2
            self.w *= 2
            self.isBig = True
            if self.y > self.ground_level:
                self.y = self.ground_level
        # go from big to small
        elif self.isBig:
            self.h *= 0.5
            self.w *= 0.5
            self.ground_level += 40
            self.y += self.h
            self.isBig = False
    
    def save_prev(self):
        return super().save_prev()
    
    def draw_yourself(self, screen, scroll):
        if self.mario_images[self.index]:
            if not self.flip:
                screen.blit(pygame.transform.scale(self.mario_images[self.index], (self.w, self.h)), (self.x - scroll, self.y))
            else:
                SCALED_IMAGE = pygame.transform.scale(self.mario_images[self.index], (self.w, self.h))
                screen.blit(pygame.transform.flip(SCALED_IMAGE, self.flip, False), (self.x - scroll, self.y))

    def update(self):
        self.vert_velocity += 1.2
        self.y += self.vert_velocity
        if self.y > self.ground_level:
            self.y = self.ground_level
            self.vert_velocity = 0.0
            self.jump_frames = 0
        return self.is_valid
    
    def jump(self):
        if self.jump_frames < 5:
            self.vert_velocity -= 5
            self.jump_frames += 1

    def get_mario_out_of_brick(self, brick):
        # if toes > top
        if self.py + self.h <= brick.y and self.y + self.h > brick.y and self.vert_velocity > 0.0:
            self.y = brick.y - self.h  # Place Mario on top of the brick
            self.vert_velocity = 0.0
            self.jump_frames = 0  # Reset jump counter
        # if head > bottom
        elif self.py >= brick.y + brick.h and self.y < brick.y + brick.h:
            self.y = brick.y + brick.h  # Place Mario below the brick
            self.vert_velocity = 0.0  # Stop upward movement
        elif self.y + self.h > brick.y and self.y < brick.y + brick.h:
            if self.px + self.w <= brick.x and self.x + self.w > brick.x:
                self.x = brick.x - self.w
            elif self.px >= brick.x + brick.w and self.x < brick.x + brick.w:
                self.x = brick.x + brick.w


# Mushroom class
class Mushroom(Sprite):
    def __init__(self, x, y, w, h):
        super().__init__(x, y, w, h)
        self.px = x
        self.py = y
        self.vert_velocity = 0.0
        self.is_valid = True
        self.mushroom_image = None

        if self.mushroom_image == None:
            self.load_mushroom_image()

    def load_mushroom_image(self):
        self.mushroom_image = pygame.image.load("mushroom.png")

    def is_mushroom(self):
        return True
    
    def draw_yourself(self, screen, scroll):
        if self.mushroom_image:
            screen.blit(pygame.transform.scale(self.mushroom_image, (self.w, self.h)), (self.x - scroll, self.y))
    
    def save_prev(self):
        return super().save_prev()
    
    def eaten(self):
        self.is_valid = False

    def update(self):
        self.vert_velocity += 1.2
        self.y += self.vert_velocity
        if self.y > 380:
            self.y = 380
            self.vert_velocity = 0.0
        return self.is_valid
    
    def get_mushroom_out_of_brick(self, brick):
        # if toes > top
        if self.py + self.h <= brick.y and self.y + self.h > brick.y and self.vert_velocity > 0.0:
            self.y = brick.y - self.h
            self.vert_velocity = 0.0
    
    @classmethod
    def load_json(cls, data):
        return cls(data["x"], data["y"], data["w"], data["h"])
    
    def save_json(self):
        return { "x": self.x, "y": self.y, "w": self.w, "h": self.h}
    
# Goomba class
class Goomba(Sprite):
    def __init__(self, x, y, w, h):
        super().__init__(x, y, w, h)
        self.goomba_images = None
        self.fire_images = None
        self.speed = 8
        self.timer = 0
        self.flip = False
        self.moving_left = True
        self.on_fire = False
        self.vert_velocity = 0.0
        self.px = x
        self.py = y

        if self.goomba_images == None:
            self.load_goomba_images()

    def load_goomba_images(self):
        self.goomba_images = pygame.image.load("goomba.png")
        self.fire_images = pygame.image.load("goomba_fire.png")

    def is_goomba(self):
        return True
    
    def move_left(self):
        self.x -= self.speed
        self.flip = False
        if self.x <= 0:
            self.moving_left = False

    def move_right(self):
        self.x += self.speed
        self.flip = True
        if self.x >= 4000 - self.w:
            self.moving_left = True
    
    def catch_fire(self):
        self.on_fire = True
        self.timer = 0
        self.speed = 0
    
    def update(self):
        if self.on_fire:
            self.timer += 1
            if self.timer > 10:
                self.is_valid = False
            return self.is_valid
        
        self.vert_velocity += 1.2
        self.y += self.vert_velocity

        if self.y > 380:
            self.y = 380
            self.vert_velocity = 0.0

        if self.vert_velocity == 0.0:
            if self.moving_left:
                self.move_left()
            else:
                self.move_right()
        return self.is_valid

    def save_prev(self):
        return super().save_prev()
    
    def get_goomba_out_of_brick(self, brick):
        # if toes > top
        if self.py + self.h <= brick.y and self.y + self.h > brick.y and self.vert_velocity > 0.0:
            self.y = brick.y - self.h
            self.vert_velocity = 0.0
            self.move_left()
        
        # if head > bottom
        elif self.py >= brick.y + brick.h and self.y < brick.y + brick.h:
            self.y = brick.y + brick.h
            self.vert_velocity = 0.0

        elif self.y + self.h > brick.y and self.y < brick.y + brick.h:
            # if Gright touches Bleft
            if self.px + self.w <= brick.x and self.x + self.w > brick.x:
                self.x = brick.x - self.w
                self.moving_left = not self.moving_left
                self.flip = self.moving_left
            # if Gleft touches Bright
            elif self.px >= brick.x + brick.w and self.x < brick.x + brick.w:
                self.x = brick.x + brick.w
                self.moving_left = not self.moving_left
                self.flip = self.moving_left
    
    def draw_yourself(self, screen, scroll):
        if self.on_fire:
            screen.blit(pygame.transform.scale(self.fire_images, (self.w, self.h)), (self.x - scroll, self.y)) 
        else:
            if self.goomba_images:
                if not self.flip:
                    screen.blit(pygame.transform.scale(self.goomba_images, (self.w, self.h)), (self.x - scroll, self.y))
                else:
                    SCALED_IMAGE = pygame.transform.scale(self.goomba_images, (self.w, self.h))
                    screen.blit(pygame.transform.flip(SCALED_IMAGE, self.flip, False), (self.x - scroll, self.y))

    @classmethod
    def load_json(cls, data):
        return cls(data["x"], data["y"], data["w"], data["h"])
    
    def save_json(self):
        return { "x": self.x, "y": self.y, "w": self.w, "h": self.h}

# Drybones class 
class Drybones(Sprite):
    def __init__(self, x, y, w, h):
        super().__init__(x, y, w, h)
        self.walking_images = []
        self.collapsed_images = []
        self.speed = 4
        self.index = 0
        self.flip = False
        self.moving_left = True
        self.is_collapsing = False
        self.is_reanimating = False
        self.vert_velocity = 0.0
        self.py = y
        self.px = x
        self.timer = 0
        self.is_valid = True

        if not self.walking_images or not self.collapsed_images:
            self.load_drybones_images()

    def load_drybones_images(self):
        self.walking_images = [None] * 8
        self.collapsed_images = [None] * 3

        for i in range(len(self.walking_images)):
            self.walking_images[i] = pygame.image.load(f"drybones{i + 1}.png")

        for i in range(len(self.collapsed_images)):
            self.collapsed_images[i] = pygame.image.load(f"drybones{i + 9}.png")

    def is_drybones(self):
        return True
    
    def move_left(self):
        self.x -= self.speed
        self.flip = False
        self.index = (self.index + 1) % len(self.walking_images)
        if self.x <= 0:
            self.moving_left = False

    def move_right(self):
        self.x += self.speed
        self.flip = True
        self.index = (self.index + 1) % len(self.walking_images)
        if self.x >= 4000 - self.w:
            self.moving_left = True

    def collapse(self):
        if not self.is_collapsing and not self.is_reanimating:
            self.is_collapsing = True
            self.timer = 180

    def update(self):
        if self.is_collapsing:
            self.timer -= 1
            if self.timer <= 0:
                self.is_collapsing = False
                self.is_reanimating = True
                self.timer = 10
            return self.is_valid
        
        if self.is_reanimating:
            self.timer -= 1
            if self.timer <= 0:
                self.is_reanimating = False
            return self.is_valid
        
        self.vert_velocity += 1.2
        self.y += self.vert_velocity

        if self.y > 370:
            self.y = 370
            self.vert_velocity = 0.0

        if self.vert_velocity == 0.0:
            if self.moving_left:
                self.move_left()
            else:
                self.move_right()
        
        return self.is_valid
    
    def save_prev(self):
        return super().save_prev()
    
    
    def get_drybones_out_of_brick(self, brick):
        # if toes > top
        if self.py + self.h <= brick.y and self.y + self.h > brick.y and self.vert_velocity > 0.0:
            self.y = brick.y - self.h
            self.vert_velocity = 0.0
            self.move_left()

        # if head > bottom
        elif self.py >= brick.y + brick.h and self.y < brick.y + brick.h:
            self.y = brick.y + brick.h
            self.vert_velocity = 0.0

        elif self.y + self.h > brick.y and self.y < brick.y + brick.h:
            # if Dright touches Bleft
            if self.px + self.w <= brick.x and self.x + self.w > brick.x:
                self.x = brick.x - self.w
                self.moving_left = not self.moving_left
                self.flip = self.moving_left
            # if Dleft touches Bright
            elif self.px >= brick.x + brick.w and self.x < brick.x + brick.w:
                self.x = brick.x + brick.w
                self.moving_left = not self.moving_left
                self.flip = self.moving_left

    def draw_yourself(self, screen, scroll):
        if self.is_collapsing:
            screen.blit(pygame.transform.scale(self.collapsed_images[2], (self.w, self.h)), (self.x - scroll, self.y))
        elif self.is_reanimating:
            screen.blit(pygame.transform.scale(self.collapsed_images[1], (self.w, self.h)), (self.x - scroll, self.y))
        else:
            if not self.walking_images[self.index] == None:
                    if not self.flip:
                        screen.blit(pygame.transform.scale(self.walking_images[self.index], (self.w, self.h)), (self.x - scroll, self.y))
                    else:
                        SCALED_IMAGE = pygame.transform.scale(self.walking_images[self.index], (self.w, self.h))
                        screen.blit(pygame.transform.flip(SCALED_IMAGE, self.flip, False), (self.x - scroll, self.y))
    
    @classmethod
    def load_json(cls, data):
        return cls(data["x"], data["y"], data["w"], data["h"])
    
    def save_json(self):
        return { "x": self.x, "y": self.y, "w": self.w, "h": self.h}

# Fireball class
class Fireball(Sprite):
    def __init__(self, x, y, w, h):
        super().__init__(x, y, w, h)
        self.fireball_image = None
        self.speed = 10
        self.ground_level = 390
        self.vert_velocity = 0.0
        self.px = x
        self.py = y
        self.is_valid = True

        if self.fireball_image == None:
            self.load_fireball_image()

    def load_fireball_image(self):
        self. fireball_image = pygame.image.load("fireball.png")

    def is_fireball(self):
        return True
    
    def set_speed(self, s):
        self.speed = s
    
    def update(self):
        self.x += self.speed
        self.vert_velocity += 1.2
        self.y += self.vert_velocity

        if self.y > self.ground_level:
            self.y = self.ground_level
            self.vert_velocity = -self.vert_velocity

        if self.x > 4000 or self.x < 0:
            self.is_valid = False
        
        return self.is_valid
    
    def draw_yourself(self, screen, scroll):
        screen.blit(pygame.transform.scale(self.fireball_image, (self.w, self.h)), (self.x - scroll, self.y))
    

# Brick class
class Brick(Sprite):
    def __init__(self, x, y, w, h):
        snap_x = (x // Sprite.grid_size) * Sprite.grid_size
        snap_y = (y // Sprite.grid_size) * Sprite.grid_size
        super().__init__(snap_x, snap_y, w, h)
        self.brick_image = None

        if self.brick_image == None:
            self.load_brick_image()
        
    def load_brick_image(self):
        self.brick_image = pygame.image.load("brick.png")
    
    def is_brick(self):
        return True
    
    def update(self):
        return True
    
    def draw_yourself(self, screen, scroll):
        screen.blit(pygame.transform.scale(self.brick_image, (self.w, self.h)), (self.x - scroll, self.y))
    
    @classmethod
    def load_json(cls, data):
        return cls(data["x"], data["y"], data["w"], data["h"])
    
    def save_json(self):
        return { "x": self.x, "y": self.y, "w": self.w, "h": self.h}

class Model():
    def __init__(self):
        self.edit_mode = False
        self.add_mode = True
        self.remove_mode = False
        self.item_num = 0

        self.items_i_can_add = []
        self.items_i_can_add.append(Brick(70, 70, 100, 100))
        self.items_i_can_add.append(Goomba(50, 50, 100, 100))
        self.items_i_can_add.append(Mushroom(50, 50, 100, 100))
        self.items_i_can_add.append(Drybones(50, 50, 100, 100))

        self.sprites = []
        self.mario = Luigi(0, 370) 
        self.sprites.append(self.mario)


    def set_edit_mode(self):
            self.edit_mode = not self.edit_mode

    def set_add_mode(self):
        self.add_mode = True
        self.remove_mode = False
    
    def set_remove_mode(self):
        self.add_mode = False
        self.remove_mode = True
    
    def set_item_num(self):
        self.item_num = (self.item_num + 1) % len(self.items_i_can_add)

    def add_sprite(self, x, y):
        if x >= 0 and x <= 200 and y >= 0 and y <= 200:
            print("Can't place sprite in edit box")
            return
        
        selected = self.items_i_can_add[self.item_num]

        if selected.is_brick():
            self.sprites.append(Brick(x, y, 40, 40))
        elif selected.is_goomba():
            self.sprites.append(Goomba(x, y, 30, 30))
        elif selected.is_mushroom():
            self.sprites.append(Mushroom(x, y, 30, 30))
        elif selected.is_drybones():
            self.sprites.append(Drybones(x, y, 40, 40))
            return
    
    def remove_sprite(self, x, y):
        i = len(self.sprites) - 1
        while i >= 0:
            s = self.sprites[i]
            if not s.is_mario() and s.sprite_clicked(x, y):
                del self.sprites[i]
                return
            i -= 1

            
    def clear_sprites(self):
        self.sprites = [self.mario]
    
    def does_collide(self, a, b):
        x_overlap = a.x < b.x + b.w and a.x + a.w > b.x
        y_overlap = a.y < b.y + b.h and a.y + a.h > b.y

        return x_overlap and y_overlap
    
    def theres_a_sprite_there(self, x, y, w, h):
        for s in self.sprites:
            x_overlap = x < s.x + s.w and x + w > s.x
            y_overlap = y < s.y + s.h and y + h > s.y
        if x_overlap and y_overlap:
            return True
        return False

    def save_sprite_prev(self):
        for s in self.sprites:
            s.save_prev()

    def throw_fireball(self):
        fireball_x = self.mario.x
        fireball_y = self.mario.y
        fireball = Fireball(fireball_x, fireball_y, 20, 20)

        if self.mario.flip:
            fireball.set_speed(-10)
        
        self.sprites.append(fireball)
            
    def update(self):
        new_list = []
        for s in self.sprites:
            if s.update():
                new_list.append(s)
        self.sprites = new_list
        
        for a in self.sprites:
            for b in self.sprites:
                if a == b:
                    continue
                if self.does_collide(a, b):
                    if a.is_mario() and b.is_brick():
                        a.get_mario_out_of_brick(b)
                    elif a.is_goomba() and b.is_brick():
                        a.get_goomba_out_of_brick(b)
                    elif a.is_mushroom() and b.is_brick():
                        a.get_mushroom_out_of_brick(b)
                    elif a.is_mario() and b.is_mushroom():
                        b.eaten()
                        a.grow_shrink()
                    elif a.is_drybones() and b.is_brick():
                        a.get_drybones_out_of_brick(b)
                    elif a.is_mario() and b.is_drybones():
                        b.collapse()
                    elif a.is_fireball() and b.is_goomba() and not b.on_fire:
                        b.catch_fire()
                        a.is_valid = False
                    elif a.is_fireball() and b.is_drybones() and not b.is_collapsing:
                        b.collapse()
                        a.is_valid = False

    def marshal(self):
        ob = {"bricks": [], "goomba": [], "mushroom": [], "drybones": []}

        for s in self.sprites:
            if s.is_brick():
                ob["bricks"].append(s.save_json())
            if s.is_goomba():
                ob["goomba"].append(s.save_json())
            if s.is_mushroom():
                ob["mushroom"].append(s.save_json())
            if s.is_drybones():
                ob["drybones"].append(s.save_json())

        return ob
    
    def unmarshal(self, ob):
        self.clear_sprites()

        if "bricks" in ob:
            for b in ob["bricks"]:
                self.sprites.append(Brick(b["x"], b["y"], b["w"], b["h"]))

        if "goomba" in ob:
            for g in ob["goomba"]:
                self.sprites.append(Goomba(g["x"], g["y"], g["w"], g["h"]))

        if "mushroom" in ob:
            for m in ob["mushroom"]:
                self.sprites.append(Mushroom(m["x"], m["y"], m["w"], m["h"]))

        if "drybones" in ob:
            for d in ob["drybones"]:
                self.sprites.append(Drybones(d["x"], d["y"], d["w"], d["h"]))

class View():
    def __init__(self, model):
        screen_size = (800, 600)
        self.screen = pygame.display.set_mode(screen_size, 32)
        self.model = model
        self.cam_pos = 0
        self.ground_image = pygame.image.load("ground.png")

    def update(self):
        self.screen.fill([128, 255, 175])
        new_ground = pygame.transform.scale(self.ground_image, (4000,200))
        self.screen.blit(new_ground, (0, 410))
        for sprite in self.model.sprites:
            sprite.draw_yourself(self.screen, self.cam_pos)

        if self.model.edit_mode:
            if self.model.remove_mode:
                pygame.draw.rect(self.screen, (255, 0, 0), (0, 0, 200, 200))
                self.model.items_i_can_add[self.model.item_num].draw_yourself(self.screen, 0)
            else:
                pygame.draw.rect(self.screen, (0, 255, 0), (0, 0, 200, 200))
                self.model.items_i_can_add[self.model.item_num].draw_yourself(self.screen, 0)
        pygame.display.flip()
        
        self.new_cam_pos()

    def new_cam_pos(self):
        mario_x = self.model.mario.x
        self.cam_pos = mario_x - self.screen.get_width()/2

        if self.cam_pos < 0:
            self.cam_pos = 0
        elif self.cam_pos > 4000 - self.screen.get_width():
            self.cam_pos = 4000 - self.screen.get_width()

class Controller():
    def __init__(self, model, view):
        self.model = model
        self.view = view
        self.keep_going = True

        self.key_left = False
        self.key_right = False
        self.key_up = False
        self.key_down = False
        self.key_space = False
        self.down_pressed = False

    def update(self):
        for event in pygame.event.get():
            if event.type == QUIT:
                self.keep_going = False
            elif event.type == KEYDOWN:
                    if event.key == K_ESCAPE or event.key == K_q:
                        self.keep_going = False
                    elif event.key == K_RIGHT:
                        self.key_right = True
                    elif event.key == K_LEFT:
                        self.key_left = True
                    elif event.key == K_UP:
                        self.key_up = True
                    elif event.key == K_DOWN:
                        self.key_down = True
                    elif event.key == K_SPACE:
                        self.key_space = True
                    elif event.key == pygame.K_e: # toggle edit mode
                        self.model.set_edit_mode()
                    elif self.model.edit_mode:
                        if event.key == pygame.K_a: # enter add mode
                            self.model.set_add_mode()
                        elif event.key == pygame.K_r: # enter remove mode
                            self.model.set_remove_mode()
                        elif event.key == pygame.K_c:
                            self.model.clear_sprites()
                    if event.key == pygame.K_s: # save map
                        with open("map.json", "w") as file:
                            json.dump(self.model.marshal(), file)
                        print("File saved.")
                    elif event.key == pygame.K_l: # load map
                        with open("map.json", "r") as file:
                            ob = json.load(file)
                            self.model.unmarshal(ob)
                        print("File loaded.")
            elif event.type == pygame.MOUSEBUTTONUP:
                    # edit mode abilities
                    x, y = pygame.mouse.get_pos()
                    if self.model.edit_mode:
                        if x >= 0 and x < 200 and y >= 0 and y < 200:
                            self.model.set_item_num()
                        else:
                            x += self.view.cam_pos
                            ground_y = self.view.screen.get_height() - 190
                            if self.model.add_mode:
                                if y + 40 <= ground_y and not self.model.theres_a_sprite_there(x, y, 30, 30):
                                    self.model.add_sprite(x, y)
                            elif self.model.remove_mode:
                                remove_sprite = self.model.items_i_can_add[self.model.item_num]
                                for s in self.model.sprites:
                                    if s.contains(x, y):
                                        if (remove_sprite.is_brick() and s.is_brick()) or \
                                        (remove_sprite.is_goomba() and s.is_goomba()) or \
                                        (remove_sprite.is_mushroom() and s.is_mushroom()) or \
                                        (remove_sprite.is_drybones() and s.is_drybones()):
                                            self.model.remove_sprite(x, y)
                                            break
            elif event.type == pygame.KEYUP: #this is keyReleased!
                    if event.key == K_RIGHT:
                        self.key_right = False
                    elif event.key == K_LEFT:
                        self.key_left = False
                    elif event.key == K_UP:
                        self.key_up = False
                    elif event.key == K_DOWN:
                        self.key_down = False
                        self.down_pressed = False
                    elif event.key == K_SPACE:
                        self.key_space = False

        self.model.save_sprite_prev()

        # mario's motion
        keys = pygame.key.get_pressed()
        if keys[K_LEFT]:
            self.model.mario.move_left()
        if keys[K_RIGHT]:
            self.model.mario.move_right()
        if keys[K_SPACE]:
            self.model.mario.jump()
        if keys[K_DOWN] and not self.down_pressed:
            self.model.throw_fireball()
            self.down_pressed = True

print("Use the left and right arrow keys to move. Press SPACE to jump and the down arrow to throw a fireball. Press 'e' to enter and exit edit mode and 'a'/'r' to add or remove items at mouse click. Press 'c' to clear the screen, 's' to save a map, 'l' to load a map, and Esc to quit.")
pygame.init()
m = Model()
v = View(m)
c = Controller(m, v)
while c.keep_going:
	c.update()
	m.update()
	v.update()
	sleep(0.04)
print("Goodbye")

