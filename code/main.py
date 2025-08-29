from settings import *
import pygame
from player import Player
from sprites import *
from pytmx.util_pygame import load_pygame
from groups import AllSprites

from random import randint, choice

# Game class for general setup
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('Vampire Survivor')
        self.running = True
        self.clock = pygame.time.Clock()
        self.load_images()
        self.enemy_spawn = pygame.event.custom_type()
        self.enemy_spawn_point = []

        # Sprite groups
        self.all_sprites = AllSprites()
        self.collision_sprites = pygame.sprite.Group()
        self.bullet_sprites = pygame.sprite.Group()
        self.enemy_sprites = pygame.sprite.Group()
        self.setup()

        # gun timer
        self.can_shoot = True
        self.shoot_time = 0
        self.gun_coolDown = 100

        # Audio
        self.shoot_sound = pygame.mixer.Sound(join('../', 'audio', 'shoot.wav'))
        self.shoot_sound.set_volume(0.4)
        self.impact_sound = pygame.mixer.Sound(join('../', 'audio', 'impact.ogg'))
        self.impact_sound.set_volume(0.5)
        self.music = pygame.mixer.Sound(join('../', 'audio', 'music.wav'))
        self.music.set_volume(0.5)

    def load_images(self):
        self.bullet_surf = pygame.image.load(join('../', 'images', 'gun', 'bullet.png')).convert_alpha()
        self.enemy_frames = {"skeleton": [], "blob": [], "bat": []}
        for state in self.enemy_frames.keys():
            for folder_path, sub_folders, file_names in walk(join('../', 'images', 'enemies', state)):
                if file_names:
                    for file_name in sorted(file_names, key= lambda name: int(name.split('.')[0])):
                        full_path = join(folder_path, file_name)
                        surf = pygame.image.load(full_path).convert_alpha()
                        self.enemy_frames[state].append(surf)

    def input(self):
        if pygame.mouse.get_pressed()[0] and self.can_shoot:
            self.shoot_sound.play()
            pos = self.gun.rect.center + self.gun.player_direction * 50
            Bullet(self.bullet_surf, pos, self.gun.player_direction, (self.all_sprites, self.bullet_sprites))
            self.can_shoot = False
            self.shoot_time = pygame.time.get_ticks()

    def gun_timer(self):
        if not self.can_shoot:
            current_time = pygame.time.get_ticks()
            if current_time - self.shoot_time >= self.gun_coolDown:
                self.can_shoot = True

    # Load the map tiles and objects
    def setup(self):
        map = load_pygame(join('../','data', 'maps', 'world.tmx'))
        for x,y, image in map.get_layer_by_name('Ground').tiles():
            Sprite((x * TILE_SIZE, y * TILE_SIZE), image, self.all_sprites)

        for obj in map.get_layer_by_name('Objects'):
            CollisionSprite((obj.x, obj.y), obj.image, (self.all_sprites, self.collision_sprites))

        for col in map.get_layer_by_name('Collisions'):
            CollisionSprite((col.x, col.y), pygame.Surface((col.width, col.height)), self.collision_sprites)

        for obj in map.get_layer_by_name('Entities'):
            # Get spawn positions
            if obj.name == 'Enemy' or 'None':
                self.enemy_spawn_point.append((obj.x,obj.y))
            # Create a player and gun with the player spawn position
            if obj.name == 'Player':
                self.player = Player((obj.x, obj.y), self.all_sprites, self.collision_sprites)
                self.gun = Gun(self.player, self.all_sprites)

    def player_collision(self):
        if pygame.sprite.spritecollide(self.player, self.enemy_sprites, False, pygame.sprite.collide_mask):
            self.running = False

    def bullet_collision(self):
        if self.bullet_sprites:
            for bullet in self.bullet_sprites:
                collision_sprites = pygame.sprite.spritecollide(bullet, self.enemy_sprites, False, pygame.sprite.collide_mask)
                if collision_sprites:
                    for sprite in collision_sprites:
                        self.impact_sound.play()
                        sprite.destroy()
                    bullet.kill()

    def run(self):
        self.music.play(loops = -1)
        pygame.time.set_timer(self.enemy_spawn, 1000)
        while self.running:
            dt = self.clock.tick() / 1000
            # Event catcher loop
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.running = False
                # Spawn an enemy if 2 seconds have passed
                if event.type == self.enemy_spawn:
                    # Randomly pick an enemy type
                    # result = choice(['skeleton', 'bat', 'blob'])
                    # randomly pick a spawn position
                    # pos = randint(0, (len(self.enemy_spawn_point)-1))
                    # Create an enemy sprite
                    Enemy(choice(self.enemy_spawn_point), self.enemy_frames[choice(['skeleton', 'bat', 'blob'])],
                          (self.all_sprites, self.enemy_sprites), self.collision_sprites, self.player)

            # Update
            self.gun_timer()
            self.input()
            self.all_sprites.update(dt)
            self.bullet_collision()
            self.player_collision()

            # Draw
            self.screen.fill('black')
            self.all_sprites.draw(self.player.rect.center)
            # Always call pygame.display.update() at end of loop
            pygame.display.update()


if __name__ == '__main__':
    game = Game()
    game.run()

pygame.quit()
exit()