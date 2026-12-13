import sys
import pygame
import math
from game.settings import *

pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
canvas = pygame.Surface((SW, SH))
from game.assets import *
from game.drawing import *
from game.ghosts import *
from game.weapons import *
from game.projectiles import *
from game.field import *
from game.world import *
from game.effects import *
from game.interface import *

pygame.display.set_caption("DEFEND YOUR MANOR FROM UNINVITED GUESTS")

clock = pygame.time.Clock()

game_state = "menu"
game_paused = False

# СБРОС ИГРЫ
def reset_game():

    return (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        0.0,
        0.0,
        0,
        0,
        START_COINS,
        False,
        None,
        None
    )


(
    ghosts,
    cannons,
    vacuum_traps,
    salt_trails,
    garlic_bombs,
    souls_lanterns,
    bullets,
    sparks,
    coin_popups,
    elapsed_time,
    spawn_timer,
    escaped_count,
    killed_count,
    coins,
    game_over,
    dragging,
    dragging_kind
) = reset_game()


# ГЛАВНЫЙ ЦИКЛ
running = True

while running:

    dt = min(clock.tick(FPS) / 1000.0, 0.05)

    # КНОПОЧКИ И ИХ РАБОТА
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if game_state == "menu":

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):

                mouse_pos = (
                    event.pos[0] // SCALE,
                    event.pos[1] // SCALE
                )

                if START_RECT.collidepoint(mouse_pos):
                    pygame.mixer.music.stop()
                    (
                        ghosts,
                        cannons,
                        vacuum_traps,
                        salt_trails,
                        garlic_bombs,
                        souls_lanterns,
                        bullets,
                        sparks,
                        coin_popups,
                        elapsed_time,
                        spawn_timer,
                        escaped_count,
                        killed_count,
                        coins,
                        game_over,
                        dragging,
                        dragging_kind
                    ) = reset_game()

                    game_state = "game"

                elif EXIT_RECT.collidepoint(mouse_pos):
                    running = False

            continue

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_r and game_over:

                (
                    ghosts,
                    cannons,
                    vacuum_traps,
                    salt_trails,
                    garlic_bombs,
                    souls_lanterns,
                    bullets,
                    sparks,
                    coin_popups,
                    elapsed_time,
                    spawn_timer,
                    escaped_count,
                    killed_count,
                    coins,
                    game_over,
                    dragging,
                    dragging_kind
                ) = reset_game()

        if not game_over:

            mouse_pos = (
                event.pos[0] // SCALE,
                event.pos[1] // SCALE
            ) if hasattr(event, "pos") else None

            # Обработка кнопки паузы
            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and game_state == "game"
            ):

                if game_paused:

                    if PAUSE_CLOSE_RECT.collidepoint(mouse_pos):
                        game_paused = False

                    elif PAUSE_RESTART_RECT.collidepoint(mouse_pos):

                        (
                            ghosts,
                            cannons,
                            vacuum_traps,
                            salt_trails,
                            garlic_bombs,
                            souls_lanterns,
                            bullets,
                            sparks,
                            coin_popups,
                            elapsed_time,
                            spawn_timer,
                            escaped_count,
                            killed_count,
                            coins,
                            game_over,
                            dragging,
                            dragging_kind
                        ) = reset_game()

                        game_paused = False

                    elif PAUSE_LEAVE_RECT.collidepoint(mouse_pos):
                        game_state = "menu"
                        pygame.mixer.music.play(-1)
                        game_paused = False


                    continue

                elif PAUSE_BUTTON_RECT.collidepoint(mouse_pos):
                    game_paused = True
                    dragging = None
                    dragging_kind = None
                    continue

            # Начало перетаскивания
            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):

                if (
                    pygame.Rect(105, 5, 34, 32).collidepoint(mouse_pos)
                    and coins >= CANNON_COST
                ):

                    dragging = mouse_pos
                    dragging_kind = "cannon"

                elif (
                    pygame.Rect(143, 5, 34, 32).collidepoint(mouse_pos)
                    and coins >= VACUUM_COST
                ):

                    dragging = mouse_pos
                    dragging_kind = "vacuum"

                elif (
                    pygame.Rect(181, 5, 34, 32).collidepoint(mouse_pos)
                    and coins >= SALT_COST
                ):

                    dragging = mouse_pos
                    dragging_kind = "salt"

                elif (
                    pygame.Rect(219, 5, 34, 32).collidepoint(mouse_pos)
                    and coins >= GARLIC_COST
                ):

                    dragging = mouse_pos
                    dragging_kind = "garlic"

                elif (
                    pygame.Rect(256, 5, 34, 32).collidepoint(mouse_pos)
                    and coins >= SOULS_LANTERN_COST
                ):

                    dragging = mouse_pos
                    dragging_kind = "lantern"

            # Движение карточки
            elif (
                event.type == pygame.MOUSEMOTION
                and dragging is not None
            ):

                dragging = mouse_pos

            # Установка оружия
            elif (
                event.type == pygame.MOUSEBUTTONUP
                and event.button == 1
                and dragging is not None
            ):

                cell = cell_from_mouse(mouse_pos)

                if cell is not None:

                    row, col = cell

                    occupied = cell_is_occupied(
                        row,
                        col,
                        cannons,
                        vacuum_traps,
                        salt_trails,
                        garlic_bombs,
                        souls_lanterns
                    )

                    if not occupied:
                        placed = False

                        if (
                            dragging_kind == "cannon"
                            and coins >= CANNON_COST
                        ):

                            cannons.append(
                                Cannon(row, col)
                            )

                            coins -= CANNON_COST
                            placed = True

                        elif (
                            dragging_kind == "vacuum"
                            and coins >= VACUUM_COST
                        ):

                            vacuum_traps.append(
                                VacuumTrap(row, col)
                            )

                            coins -= VACUUM_COST
                            placed = True

                        elif (
                            dragging_kind == "salt"
                            and coins >= SALT_COST
                        ):

                            salt_trails.append(
                                SaltTrail(row, col)
                            )

                            coins -= SALT_COST
                            placed = True

                        elif (
                            dragging_kind == "garlic"
                            and coins >= GARLIC_COST
                        ):

                            garlic_bombs.append(
                                GarlicBomb(row, col)
                            )

                            coins -= GARLIC_COST
                            placed = True

                        elif (
                            dragging_kind == "lantern"
                            and coins >= SOULS_LANTERN_COST
                        ):

                            souls_lanterns.append(
                                SoulsLantern(row, col)
                            )

                            coins -= SOULS_LANTERN_COST
                            placed = True

                    if placed:
                        sound_creating.play()
                        
                dragging = None
                dragging_kind = None

    # ИГРОВАЯ ЛОГИКА
    if game_state == "game" and not game_over and not game_paused:

        elapsed_time += dt
        spawn_timer += dt

        coins, killed_count = update_garlic_bombs(
            garlic_bombs,
            ghosts,
            coins,
            coin_popups,
            sparks,
            killed_count,
            dt
        )

        # Частота появления призраков
        spawn_interval = max(
            0.85,
            2.8 - elapsed_time * 0.014
        )

        if spawn_timer >= spawn_interval:

            ghosts.append(
                Ghost(elapsed_time)
            )

            spawn_timer = 0

        # Движение призраков и их атака
        for ghost in ghosts:
            ghost.salt_target = get_salt_blocking_ghost(ghost, salt_trails)

            slowed = any(
                math.hypot(
                    ghost.x - lantern.x,
                    ghost.y - lantern.y
                ) <= lantern.radius
                for lantern in souls_lanterns
            )

            ghost.update(
                dt,
                speed_multiplier=0.6 if slowed else 1.0
            )

            update_ghost_attack(
                ghost,
                cannons,
                vacuum_traps,
                salt_trails,
                dt
            )

        salt_trails[:] = [
            salt for salt in salt_trails
            if salt.health > 0
        ]

        # Удаление исчезнувших
        ghosts[:] = [
            g for g in ghosts
            if not g.dying or g.death_timer < g.death_duration
        ]

        # ПЫЛЕСОСЫ
        for trap in vacuum_traps:

            trap.update(dt)

            if trap.cooldown <= 0:

                for ghost in ghosts:

                    if (
                        not ghost.dying
                        and ghost.lane == trap.row
                        and trap.x - 22 < ghost.x <= trap.x + 11
                    ):

                        coins, killed_count = destroy_ghost(
                            ghost,
                            coins,
                            coin_popups,
                            sparks,
                            killed_count
                        )

                        trap.cooldown = trap.max_cooldown

                        break

        # ПУШКИ
        for cannon in cannons:

            cannon.cooldown = max(
                0,
                cannon.cooldown - dt
            )

            targets = [
                g for g in ghosts
                if not g.dying
                and g.lane == cannon.row
                and g.x > cannon.x
            ]

            if targets and cannon.cooldown <= 0:

                target = min(
                    targets,
                    key=lambda g: g.x
                )

                bullets.append(
                    Bullet(
                        cannon.x + 12,
                        cannon.y - 7,
                        target
                    )
                )

                cannon.cooldown = 1.15
                sound_shoot.play()

        coins, killed_count = update_bullets(
            bullets,
            elapsed_time,
            dt,
            sparks,
            destroy_ghost,
            coins,
            coin_popups,
            killed_count
        )

        update_ghost_projectiles(
            ghosts,
            cannons,
            vacuum_traps,
            salt_trails,
            garlic_bombs,
            dt
        )

        update_effects(dt, coin_popups, sparks)

        # ПРОИГРЫШ
        for ghost in ghosts:

            if (
                not ghost.dying
                and ghost.x - ghost.size * 0.55 <= MANOR_LIMIT
            ):

                escaped_count += 1
                game_over = True
                sound_game_over.play()
                break

    # ОТРИСОВКА
    draw_background(canvas, elapsed_time)

    draw_manor(canvas)

    draw_grid(
        canvas,
        dragging is not None
    )

    # Оружие и призраки с учётом глубины
    draw_world_objects(
        canvas,
        ghosts,
        cannons,
        vacuum_traps,
        salt_trails,
        garlic_bombs,
        souls_lanterns,
        elapsed_time
    )

    # Снаряды
    for bullet in bullets:
        draw_bullet(canvas, bullet)

    # Частицы
    for spark in sparks:

        if isinstance(spark, GarlicSmoke):
            draw_garlic_smoke(canvas, spark)

        else:
            draw_spark(canvas, spark)

    # Всплывающие монеты
    for popup in coin_popups:
        draw_coin_popup(canvas, popup)

    # Интерфейс
    draw_hud(
        canvas,
        elapsed_time,
        killed_count,
        coins
    )

    draw_dragging_preview(
        canvas,
        dragging,
        dragging_kind,
        elapsed_time,
        ghosts,
        cannons,
        vacuum_traps,
        salt_trails,
        garlic_bombs,
        souls_lanterns
    )

    # Подпись
    text(
        canvas,
        "DEFEND YOUR MANOR FROM UNINVITED GUESTS...",
        FONT_SMALL,
        (171, 159, 165),
        (285, 318)
    )

    # ЭКРАН ПАУЗЫ
    if game_paused and game_state == "game":
        draw_pause_overlay(canvas)

    # ГЛАВНОЕ МЕНЮ
    if game_state == "menu":
        draw_menu(canvas)

    # ЭКРАН ПРОИГРЫША
    if game_over:
        draw_game_over(
            canvas,
            elapsed_time,
            killed_count
        )

    # ЭКРАН
    pygame.transform.scale(
        canvas,
        (WIDTH, HEIGHT),
        screen
    )

    pygame.display.flip()

pygame.quit()
sys.exit()