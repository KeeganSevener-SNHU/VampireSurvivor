import pygame
from pygame.examples.aliens import load_image

from settings import *
from os.path import join

# Player class
class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, collisionSprites):
        super().__init__(groups)
        # Array for walking animation
        self.frames = {"left": [], "right": [],"up": [],"down": []}
        self.loadImages()

        # self.Down_frames = []
        # self.Up_frames = []
        # self.Right_frames = []
        # self.Left_frames = []
        # for i in range(4):
        #     self.Down_frames.append(pygame.image.load(join('../', 'images', 'player', 'down', f'{i}.png')).convert_alpha())
        #     self.Up_frames.append(pygame.image.load(join('../', 'images', 'player', 'up', f'{i}.png')).convert_alpha())
        #     self.Right_frames.append(pygame.image.load(join('../', 'images', 'player', 'right', f'{i}.png')).convert_alpha())
        #     self.Left_frames.append(pygame.image.load(join('../', 'images', 'player', 'left', f'{i}.png')).convert_alpha())

        self.state = 'down'
        self.index = 0
        self.image = self.frames[self.state][self.index]
        self.rect = self.image.get_frect(midbottom = pos)
        self.hitbox_rect = self.rect.inflate(-90,-50)

        # Movement
        self.direction = pygame.math.Vector2(0,0)
        self.speed = 500
        self.collision_sprites = collisionSprites

    # For loading images into the dictionary
    def loadImages(self):
        for state in self.frames.keys():
            for folder_path, sub_folders, file_names in walk(join('../', 'images', 'player', state)):
                if file_names:
                    for file_name in sorted(file_names, key= lambda name: int(name.split('.')[0])):
                        full_path = join(folder_path, file_name)
                        surf = pygame.image.load(full_path).convert_alpha()
                        self.frames[state].append(surf)


    # Function for animations
    def animate(self, dt):
        # if self.index < 4:
        #     if self.direction.y > 0:
        #         self.image = self.Down_frames[int(self.index)]
        #     if self.direction.y < 0:
        #         self.image = self.Up_frames[int(self.index)]
        #     elif self.direction.x < 0:
        #         self.image = self.Left_frames[int(self.index)]
        #     elif self.direction.x > 0:
        #         self.image = self.Right_frames[int(self.index)]
        # else:
        #     self.index = 0

        if self.direction.y > 0:
            self.state = 'down'
        if self.direction.x != 0:
            self.state = 'right' if self.direction.x > 0 else 'left'
        if self.direction.y < 0:
            self.state = 'up'

        self.index += 10 * dt
        self.image = self.frames[self.state][int(self.index) % len(self.frames[self.state])]
        self.rect = self.image.get_frect(center=self.rect.center)

    # Function for movement input
    def move(self, dt):

        # Calculate direction
        keys = pygame.key.get_pressed()
        self.direction.x = int(keys[pygame.K_d]) - int(keys[pygame.K_a])
        self.direction.y = int(keys[pygame.K_s]) - int(keys[pygame.K_w])

        if self.direction:
            # Normalize to keep direction the same speed when moving diagonally.
            self.direction = self.direction.normalize()

            self.hitbox_rect.x += self.direction.x * self.speed * dt
            self.collision('horizontal')
            self.hitbox_rect.y += self.direction.y * self.speed * dt
            self.collision('vertical')
            # Call animation function to update image
            self.animate(dt)
        else:
            self.direction = self.direction
        self.rect.center = self.hitbox_rect.center

    def collision(self, direction):
        for sprite in self.collision_sprites:
            if sprite.rect.colliderect(self.hitbox_rect):
                if direction == 'horizontal':
                    if self.direction.x > 0: self.hitbox_rect.right = sprite.rect.left
                    if self.direction.x < 0: self.hitbox_rect.left = sprite.rect.right
                else:
                    if self.direction.y > 0: self.hitbox_rect.bottom = sprite.rect.top
                    if self.direction.y < 0: self.hitbox_rect.top = sprite.rect.bottom


    # Updates the player class by calling functions.
    def update(self, dt):
        self.move(dt)
        # For testing and viewing something. The player position is greater than the screen dimensions.
        # This is because the player and objects are technically placed off screen, but updated to be on screen for
        # print(self.rect.center)