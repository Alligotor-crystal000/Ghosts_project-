import math
import random

from game.settings import (
    GRID_ROWS,
    SW,
    LANE_CENTERS,
    KNIGHT_HEALTH,
    CONE_HEALTH,
    GHOST_HEALTH,
    CELL_W,
    GHOST_WHITE
)

from game.drawing import pixel_rect

def ghost_visual_y(ghost, elapsed_time):

    return int(
        ghost.y + math.sin(
            elapsed_time * 2.7 + ghost.phase
        ) * 3
    )


class Ghost:

    def __init__(self, elapsed_time):

        self.lane = random.randrange(GRID_ROWS)

        self.x = SW + random.randint(12, 50)

        self.y = (
            LANE_CENTERS[self.lane]
            + random.randint(-3, 3)
        )

        self.size = random.randint(17, 21)

        difficulty = min(
            1.8,
            1.0 + elapsed_time * 0.0035
        )

        self.speed = random.uniform(12, 17) * difficulty

        self.phase = random.uniform(0, math.tau)

        roll = random.random()

        if elapsed_time >= 100 and roll < 0.15:
            self.kind = "attacker"
            self.health = 20

        elif elapsed_time >= 65 and roll < 0.18:
            self.kind = "knight"
            self.health = KNIGHT_HEALTH

        elif elapsed_time >= 35 and roll < 0.43:
            self.kind = "cone"
            self.health = CONE_HEALTH

        else:
            self.kind = "normal"
            self.health = GHOST_HEALTH
        self.hit_flash = 0.0

        self.attack_timer = 1.0
        self.attack_interval = 1.0
        self.salt_target = None
        
        self.projectiles = []

        self.dying = False
        self.death_timer = 0.0
        self.death_duration = 0.7

    def update(self, dt, speed_multiplier=1.0):

        if self.dying:
            self.death_timer += dt
            return

        if self.salt_target is None:
            self.x -= self.speed * speed_multiplier * dt

        self.hit_flash = max(
            0,
            self.hit_flash - dt
        )

def get_salt_blocking_ghost(ghost, salt_trails):

    for salt in salt_trails:

        if salt.row != ghost.lane:
            continue

        if salt.x < ghost.x and ghost.x - salt.x <= CELL_W:
            return salt

    return None

def update_ghost_attack(ghost, cannons, vacuum_traps, salt_trails, dt):

    if ghost.dying:
        return

    if ghost.kind != "attacker" and ghost.salt_target is None:
        return

    ghost.attack_timer -= dt

    if ghost.attack_timer <= 0:

        if ghost.salt_target is not None and ghost.kind != "attacker":

            ghost.salt_target.health -= 1

            ghost.attack_timer = ghost.attack_interval
            return

        targets = [
            obj for obj in cannons + vacuum_traps + salt_trails
            if obj.row == ghost.lane
            and obj.x < ghost.x
        ]

        if targets:

            target = max(
                targets,
                key=lambda obj: obj.x
            )

            mouth_x = ghost.x
            mouth_y = ghost_visual_y(ghost, 0) + 9

            ghost.projectiles.append(
                GhostProjectile(
                    mouth_x,
                    mouth_y,
                    target
                )
            )

        ghost.attack_timer = ghost.attack_interval

def draw_ghost(surface, ghost, elapsed_time):

    x = int(ghost.x)
    y = ghost_visual_y(ghost, elapsed_time)

    progress = (
        min(1.0, ghost.death_timer / ghost.death_duration)
        if ghost.dying else 0
    )

    scale = 1.0 - progress * 0.48

    w = max(2, int(22 * scale))
    h = max(2, int(29 * scale))

    alpha_color = (
        (255, 105, 105)
        if ghost.hit_flash > 0 and not ghost.dying
        else GHOST_WHITE
    )

    # Тень
    pixel_rect(
        surface,
        (29, 39, 31),
        x - w // 2,
        y + h // 2 - 2,
        w + 5,
        3
    )

    # Основное тело
    pixel_rect(
        surface,
        (157, 165, 181),
        x - w // 2 - 1,
        y - h // 2 + 2,
        w + 2,
        h - 2
    )

    pixel_rect(
        surface,
        alpha_color,
        x - w // 2 + 2,
        y - h // 2,
        w - 4,
        h - 5
    )

    # Фиолетовая магическая обводка атакующего призрака
    if ghost.kind == "attacker" and not ghost.dying:

        purple = (164, 83, 220)

        pixel_rect(
            surface,
            purple,
            x - w // 2 - 2,
            y - h // 2,
            2,
            h - 5
        )

        pixel_rect(
            surface,
            purple,
            x + w // 2,
            y - h // 2,
            2,
            h - 5
        )

        pixel_rect(
            surface,
            purple,
            x - w // 2 + 2,
            y - h // 2 - 2,
            w - 4,
            2
        )

    # Нижние складки
    for offset in (-w // 3, 0, w // 3):
        pixel_rect(
            surface,
            alpha_color,
            x + offset - 3,
            y + h // 2 - 6,
            6,
            5
        )

    # Глаза
    pixel_rect(
        surface,
        (20, 19, 31),
        x - 6, y - 4, 3, 7
    )

    pixel_rect(
        surface,
        (20, 19, 31),
        x + 3, y - 4, 3, 7
    )

    # Рот
    pixel_rect(
        surface,
        (20, 19, 31),
        x - 3, y + 6, 6, 6
    )

    # Призрак с дорожным конусом
    if ghost.kind == "cone":

        pixel_rect(
            surface,
            (186, 80, 37),
            x - 10, y - h // 2 - 3,
            20, 5
        )

        pixel_rect(
            surface,
            (235, 117, 47),
            x - 7, y - h // 2 - 12,
            14, 10
        )

        pixel_rect(
            surface,
            (250, 226, 194),
            x - 5, y - h // 2 - 7,
            10, 2
        )

    # Рыцарь
    elif ghost.kind == "knight":

        hy = y - h // 2

        # Верх шлема
        pixel_rect(
            surface,
            (83, 91, 109),
            x - 13, hy - 5, 26, 12
        )

        pixel_rect(
            surface,
            (177, 183, 193),
            x - 10, hy - 8, 20, 9
        )

        # Закрытая лицевая часть
        pixel_rect(
            surface,
            (113, 123, 141),
            x - 11, hy + 5, 22, 17
        )

        pixel_rect(
            surface,
            (195, 199, 207),
            x - 10, hy + 5, 20, 3
        )

        # Прорезь
        pixel_rect(
            surface,
            (27, 28, 40),
            x - 7, hy + 11, 14, 3
        )

        # Металлическая полоса
        pixel_rect(
            surface,
            (205, 209, 215),
            x - 1, hy - 5, 3, 27
        )

        # Боковые пластины
        pixel_rect(
            surface,
            (91, 99, 117),
            x - 13, hy + 9, 3, 9
        )

        pixel_rect(
            surface,
            (91, 99, 117),
            x + 10, hy + 9, 3, 9
        )

    # Исчезновение
    if ghost.dying:
        pixel_rect(
            surface,
            (110, 113, 137),
            x - 5, y - 2, 3, 3
        )

class GhostProjectile:

    def __init__(self, x, y, target):

        self.x = x
        self.y = y

        self.target = target

        self.speed = 110
        self.radius = 3

        self.active = True

def draw_ghost_projectile(surface, projectile):

    x = int(projectile.x)
    y = int(projectile.y)

    pixel_rect(
        surface,
        (45, 24, 43),
        x - 4, y - 4, 9, 9
    )

    pixel_rect(
        surface,
        (183, 75, 105),
        x - 3, y - 3, 7, 7
    )

    pixel_rect(
        surface,
        (255, 177, 184),
        x - 1, y - 1, 3, 3
    )

def update_ghost_projectiles(
    ghosts,
    cannons,
    vacuum_traps,
    salt_trails,
    garlic_bombs,
    dt
):

    for ghost in ghosts:

        for projectile in ghost.projectiles[:]:

            if ghost.dying:
                ghost.projectiles.clear()
                break

            target = projectile.target

            if (
                target not in cannons
                and target not in vacuum_traps
                and target not in salt_trails
                and target not in garlic_bombs
            ):
                ghost.projectiles.remove(projectile)
                continue

            dx = target.x - projectile.x
            dy = target.y - projectile.y

            distance = math.hypot(dx, dy)

            if distance > 0:

                step = min(
                    projectile.speed * dt,
                    distance
                )

                projectile.x += dx / distance * step
                projectile.y += dy / distance * step

            if distance <= projectile.speed * dt + projectile.radius:

                target.health -= 1

                ghost.projectiles.remove(projectile)

            if target.health <= 0:

                if target in cannons:
                    cannons.remove(target)

                elif target in vacuum_traps:
                    vacuum_traps.remove(target)

                elif target in salt_trails:
                    salt_trails.remove(target)