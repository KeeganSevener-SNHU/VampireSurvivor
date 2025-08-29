from settings import *

class AllSprites(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.screen = pygame.display.get_surface()
        self.offset = pygame.Vector2()

    def draw(self, target_pos):
        self.offset.x = -(target_pos[0] - WINDOW_WIDTH / 2)
        self.offset.y = -(target_pos[1] - WINDOW_HEIGHT / 2)

        # Separate ground sprites from object sprites
        ground_sprites = [sprite for sprite in self if hasattr(sprite, 'ground')]
        obj_sprites = [sprite for sprite in self if not hasattr(sprite, 'ground')]

        # Outer for loop checks if we are on a ground or object sprite
        for layer in [ground_sprites, obj_sprites]:
            # Inner for loop runs through the groud sprites first, and then the object sprites
            for sprite in sorted(layer, key = lambda sprite:sprite.rect.centery):
                # Add the offset and then print to screen.
                self.screen.blit(sprite.image, sprite.rect.topleft + self.offset)