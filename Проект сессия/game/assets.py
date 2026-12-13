
import os
import pygame

from game.settings import SW, SH

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")

sound_creating = pygame.mixer.Sound(
    os.path.join(SOUNDS_DIR, "Creating_weapons.wav")
)
sound_creating.set_volume(0.25)

sound_game_over = pygame.mixer.Sound(
    os.path.join(SOUNDS_DIR, "game_over.wav")
)

sound_garlic_explode = pygame.mixer.Sound(
    os.path.join(SOUNDS_DIR, "Garlic_explode.wav")
)
sound_garlic_explode.set_volume(0.20)

sound_ghost_death = pygame.mixer.Sound(
    os.path.join(SOUNDS_DIR, "GhostsDeath.wav")
)
sound_ghost_death.set_volume(0.20)

sound_ghost_hit = pygame.mixer.Sound(
    os.path.join(SOUNDS_DIR, "hitting_a_ghost.mp3")
)
sound_ghost_hit.set_volume(0.05)

sound_shoot = pygame.mixer.Sound(
    os.path.join(SOUNDS_DIR, "shoot_sound.wav")
)
sound_shoot.set_volume(0.10)

pygame.mixer.music.load(
    os.path.join(SOUNDS_DIR, "MainMenuMUSIC8bit.mp3")
)
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

menu_image = pygame.image.load(
    os.path.join(IMAGES_DIR, "main_menu.png")
).convert()

menu_image = pygame.transform.scale(menu_image, (SW, SH))

garlic_image = pygame.image.load(
    os.path.join(IMAGES_DIR, "garlic_bomb.png")
).convert_alpha()

garlic_image = pygame.transform.scale(garlic_image, (30, 30))

souls_lantern_image = pygame.image.load(
    os.path.join(IMAGES_DIR, "souls_lantern.png")
).convert_alpha()

souls_lantern_image = pygame.transform.scale(
    souls_lantern_image,
    (30, 30)
)