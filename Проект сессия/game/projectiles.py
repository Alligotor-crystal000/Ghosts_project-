import pygame

from game.drawing import pixel_rect
from game.ghosts import ghost_visual_y
from game.effects import Spark
from game.assets import sound_ghost_hit
from game.settings import SW

# СНАРЯДЫ

class Bullet:

    def __init__(self, x, y, target):

        self.x = x
        self.y = y

        self.target = target

        self.speed = 230
        self.radius = 3


def draw_bullet(surface, bullet):

    x = int(bullet.x)
    y = int(bullet.y)

    pixel_rect(
        surface,
        (43, 41, 50),
        x - 4, y - 3, 9, 7
    )

    pixel_rect(
        surface,
        (159, 165, 178),
        x - 3, y - 2, 7, 5
    )

    pixel_rect(
        surface,
        (222, 224, 229),
        x - 2, y - 2, 3, 2
    )

def update_bullets(
    bullets,
    elapsed_time,
    dt,
    sparks,
    destroy_ghost,
    coins,
    coin_popups,
    killed_count
):

    for bullet in bullets[:]:

        if bullet.target.dying:
            bullets.remove(bullet)
            continue

        bullet.x += bullet.speed * dt

        target_y = ghost_visual_y(
            bullet.target,
            elapsed_time
        )

        if (
            abs(bullet.x - bullet.target.x)
            < bullet.target.size * 0.55 + bullet.radius

            and

            abs(bullet.y - target_y)
            < bullet.target.size * 0.65 + bullet.radius
        ):

            target = bullet.target

            target.health -= 1
            target.hit_flash = 0.5
            sound_ghost_hit.play()
            bullets.remove(bullet)

            for _ in range(5):
                sparks.append(
                    Spark(target.x, target_y)
                )

            if target.health <= 0:

                coins, killed_count = destroy_ghost(
                    target,
                    coins,
                    coin_popups,
                    sparks,
                    killed_count
                )

        elif bullet.x > SW + 20:
            bullets.remove(bullet)

    return coins, killed_count