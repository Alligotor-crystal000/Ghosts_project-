import math
import pygame

from game.settings import *
from game.assets import souls_lantern_image
from game.drawing import pixel_rect, text, FONT_SMALL
from game.ghosts import ghost_visual_y
from game.field import cell_x

# ПУШКИ
class Cannon:

    def __init__(self, row, col):

        self.row = row
        self.col = col

        self.x = cell_x(row, col) + CELL_W // 2

        self.y = LANE_CENTERS[row]

        self.cooldown = 0.1

        self.health = 5
        self.max_health = 5

def draw_cannon(surface, cannon, elapsed_time, ghosts):

    targets = [
        g for g in ghosts
        if not g.dying
        and g.lane == cannon.row
        and g.x > cannon.x
    ]

    target = min(
        targets,
        key=lambda g: g.x
    ) if targets else None

    angle = (
        math.atan2(
            ghost_visual_y(target, elapsed_time) - cannon.y,
            target.x - cannon.x
        )
        if target else 0
    )

    x = cannon.x
    y = cannon.y

    # Тень
    pixel_rect(
        surface,
        (28, 39, 29),
        x - 13, y + 9, 28, 5
    )

    # Основание
    pixel_rect(
        surface,
        (65, 59, 62),
        x - 12, y + 3, 24, 9
    )

    pixel_rect(
        surface,
        (111, 99, 82),
        x - 9, y, 18, 5
    )

    # Корпус
    pixel_rect(
        surface,
        (80, 79, 90),
        x - 9, y - 13, 18, 16
    )

    pixel_rect(
        surface,
        (145, 145, 153),
        x - 6, y - 11, 12, 11
    )

    # Ствол
    bx = x + math.cos(angle) * 16
    by = y - 7 + math.sin(angle) * 16

    pygame.draw.line(
        surface,
        (47, 45, 55),
        (x, y - 7),
        (int(bx), int(by)),
        7
    )

    pygame.draw.line(
        surface,
        (172, 171, 175),
        (x, y - 7),
        (int(bx), int(by)),
        3
    )

    pixel_rect(
        surface,
        (62, 58, 69),
        int(bx) - 3,
        int(by) - 2,
        7, 5
    )

# ПЫЛЕСОСЫ
class VacuumTrap:

    def __init__(self, row, col):

        self.row = row
        self.col = col

        self.x = cell_x(row, col) + CELL_W // 2

        self.y = LANE_CENTERS[row]

        self.cooldown = 0.0
        self.max_cooldown = VACUUM_COOLDOWN

        self.health = 5
        self.max_health = 5

    def update(self, dt):

        self.cooldown = max(
            0,
            self.cooldown - dt
        )

def draw_vacuum_trap(surface, trap, elapsed_time):

    ready = trap.cooldown <= 0

    body = (
        (111, 77, 126)
        if ready else (104, 49, 57)
    )

    indicator = (
        (95, 230, 130)
        if ready else (237, 65, 65)
    )

    x = trap.x
    y = trap.y

    # Тень
    pixel_rect(
        surface,
        (27, 37, 30),
        x - 14, y + 11, 29, 4
    )

    # Основание
    pixel_rect(
        surface,
        (68, 57, 77),
        x - 12, y + 5, 24, 7
    )

    # Корпус
    pixel_rect(
        surface,
        body,
        x - 11, y - 10, 22, 17
    )

    pixel_rect(
        surface,
        (180, 157, 183),
        x - 9, y - 8, 18, 3
    )

    # Отверстие
    pixel_rect(
        surface,
        (28, 24, 36),
        x - 7, y - 5, 14, 12
    )

    # Лопасти
    rotation = elapsed_time * 5 if ready else elapsed_time * 1.5

    for i in range(4):

        angle = rotation + i * math.pi / 2

        ex = x + math.cos(angle) * 6
        ey = y + math.sin(angle) * 4

        pygame.draw.line(
            surface,
            (185, 169, 192),
            (x, y),
            (int(ex), int(ey)),
            2
        )

    # Индикатор
    pixel_rect(
        surface,
        (29, 24, 34),
        x - 3, y - 15, 7, 5
    )

    pixel_rect(
        surface,
        indicator,
        x - 1, y - 14, 3, 3
    )

    # Перезарядка
    if not ready:

        text(
            surface,
            math.ceil(trap.cooldown),
            FONT_SMALL,
            (255, 160, 160),
            (x, y + 21)
        )

# ДОРОЖКА ИЗ СОЛИ

class SaltTrail:

    def __init__(self, row, col):

        self.row = row
        self.col = col

        self.x = cell_x(row, col) + CELL_W // 2
        self.y = LANE_CENTERS[row]

        self.health = 50
        self.max_health = 50

        self.attack_timer = 0.0
        self.attack_interval = 1.0

def draw_salt_trail(surface, salt):

    x = salt.x
    y = salt.y

    # Тень на земле
    pixel_rect(
        surface,
        (31, 43, 31),
        x - 18, y + 9, 36, 4
    )

    # Основа дорожки
    pixel_rect(
        surface,
        (135, 137, 132),
        x - 17, y + 2, 34, 9
    )

    # Белая соль
    pixel_rect(
        surface,
        (225, 226, 218),
        x - 15, y + 3, 30, 6
    )

    # Светлые кристаллы
    pixel_rect(
        surface,
        (255, 255, 242),
        x - 11, y + 1, 5, 3
    )

    pixel_rect(
        surface,
        (255, 255, 242),
        x + 3, y, 6, 4
    )

    pixel_rect(
        surface,
        (190, 196, 190),
        x + 10, y + 5, 4, 2
    )


# ЧЕСНОЧНАЯ БОМБА

class GarlicBomb:

    def __init__(self, row, col):
        self.row = row
        self.col = col

        self.x = cell_x(row, col) + CELL_W // 2
        self.y = LANE_CENTERS[row]

        self.timer = 1.0
        self.red_timer = 0.2

        self.exploded = False

# ФОНАРЬ ИЗГНАНИЯ

class SoulsLantern:

    def __init__(self, row, col):

        self.row = row
        self.col = col

        self.x = cell_x(row, col) + CELL_W // 2
        self.y = LANE_CENTERS[row]

        self.radius = 70
        self.slow_factor = 0.6

def draw_souls_lantern_aura(surface, lantern):

    radius = lantern.radius // 2

    aura = pygame.Surface(
        (radius * 2, radius * 2),
        pygame.SRCALPHA
    )

    pygame.draw.circle(
        aura,
        (145, 65, 210, 45),
        (radius, radius),
        radius
    )

    pygame.draw.circle(
        aura,
        (185, 115, 245, 110),
        (radius, radius),
        radius,
        2
    )

    aura = pygame.transform.scale(
        aura,
        (lantern.radius * 2, lantern.radius * 2)
    )

    surface.blit(
        aura,
        (
            int(lantern.x - lantern.radius),
            int(lantern.y - lantern.radius)
        )
    )

def draw_souls_lantern(surface, lantern):

    image = souls_lantern_image

    surface.blit(
        image,
        (
            int(lantern.x - image.get_width() // 2),
            int(lantern.y - image.get_height() // 2)
        )
    )