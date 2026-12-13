import pygame
import random

from game.settings import GRID_X, ROW_SKEW, CELL_W
from game.assets import sound_garlic_explode
from game.effects import GarlicSmoke
from game.assets import garlic_image, sound_ghost_death
from game.effects import CoinPopup, Spark
from game.ghosts import *
from game.weapons import *
from game.field import *

def draw_world_objects(surface, ghosts, cannons, traps, salt_trails, garlic_bombs, souls_lanterns, elapsed_time):

    objects = []

    for bomb in garlic_bombs:
        objects.append((bomb.y, "garlic", bomb))

    for lantern in souls_lanterns:
        objects.append((lantern.y, "lantern", lantern))

    for cannon in cannons:
        objects.append((cannon.y, "cannon", cannon))

    for trap in traps:
        objects.append((trap.y, "trap", trap))

    for salt in salt_trails:
        objects.append((salt.y + 10, "salt", salt))

    for ghost in ghosts:
        objects.append((
            ghost_visual_y(ghost, elapsed_time),
            "ghost",
            ghost
        ))

    objects.sort(key=lambda item: item[0])

    # Фиолетовая зона действия фонарей
    for lantern in souls_lanterns:
        draw_souls_lantern_aura(surface, lantern)

    for _, kind, obj in objects:
        
        if kind == "cannon":
            draw_cannon(
                surface,
                obj,
                elapsed_time,
                ghosts
            )

        elif kind == "trap":
            draw_vacuum_trap(
                surface,
                obj,
                elapsed_time
            )

        elif kind == "salt":
            draw_salt_trail(
                surface,
                obj
            )

        elif kind == "garlic":

            image = garlic_image

            if obj.timer <= obj.red_timer:
                image = garlic_image.copy()
                image.fill(
                    (255, 70, 70, 255),
                    special_flags=pygame.BLEND_RGBA_MULT
                )

            surface.blit(
                image,
                (
                    int(obj.x - image.get_width() // 2),
                    int(obj.y - image.get_height() // 2)
                )
            )

        elif kind == "lantern":
            draw_souls_lantern(
                surface,
                obj
            )

        elif kind == "ghost":
            draw_ghost(
                surface,
                obj,
                elapsed_time
            )

            if not obj.dying:

                for projectile in obj.projectiles:
                    draw_ghost_projectile(
                        surface,
                        projectile
                    )

# УНИЧТОЖЕНИЕ ПРИЗРАКА

def destroy_ghost(ghost, coins, coin_popups, sparks, killed_count):

    if ghost.dying:
        return coins, killed_count

    ghost.dying = True
    ghost.death_timer = 0
    sound_ghost_death.play()

    coins += 10
    killed_count += 1

    coin_popups.append(
        CoinPopup(ghost.x, ghost.y)
    )

    for _ in range(18):
        sparks.append(
            Spark(ghost.x, ghost.y)
        )

    return coins, killed_count

# ВЗРЫВ ЧЕСНОКА

def update_garlic_bombs(
    garlic_bombs,
    ghosts,
    coins,
    coin_popups,
    sparks,
    killed_count,
    dt
):

    for bomb in garlic_bombs[:]:

        bomb.timer -= dt

        if bomb.timer <= 0:
            sound_garlic_explode.play()

            for ghost in ghosts:

                if ghost.dying:
                    continue

                ghost_col = int(
                    (ghost.x - GRID_X - ghost.lane * ROW_SKEW)
                    // CELL_W
                )

                hit = (
                    (
                        ghost.lane == bomb.row
                        and ghost_col == bomb.col
                    )
                    or
                    (
                        ghost_col == bomb.col
                        and abs(ghost.lane - bomb.row) == 1
                    )
                    or
                    (
                        ghost.lane == bomb.row
                        and abs(ghost_col - bomb.col) == 1
                    )
                )

                if hit:

                    coins, killed_count = destroy_ghost(
                        ghost,
                        coins,
                        coin_popups,
                        sparks,
                        killed_count
                    )

            for _ in range(30):

                sparks.append(
                    GarlicSmoke(
                        bomb.x + random.randint(-12, 12),
                        bomb.y + random.randint(-12, 12)
                    )
                )

            garlic_bombs.remove(bomb)

    return coins, killed_count