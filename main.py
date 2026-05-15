import pygame
import sys
import math
from game.player import Player
from game.world import GameWorld
from game.spells.spell import Spell
from game.renderer import Renderer

# TODO STATUS:
# [x] After the enemies die, build next room
# [x] Build obstacles
# [ ] Add healing potions
# [x] Spawn enemies (ensure they're not on obstacles and away from player)
# [x] Don't check collisions for dead enemies (handled in world update)
# [ ] If the player levels up, add a screen to get new spell components
# [ ] Add a spellcrafting menu and system
# [ ] Add a transition animation when going to the next room
#     • Spawn a door at the opposite side of the room
#     • When the player goes through it, make the screen white and
#       spawn the next room and move the player to the opposite side
# [ ] Add a main menu and pause menu
# [ ] Add a game over screen with the option to restart or quit
# [ ] Add logic for when the player's health reaches 0
# [ ] Fix UI clutter
# [x] Lower player speed and adjust drag

# LATER: Add music
# LATER: Add sound effects in a seperate folder
# LATER: Add a boss every 5 rooms with a unique spell component as a reward
# LATER: Add a recovery spell component that heals the player
# LATER: Add a mana system that limits how many spells the player can cast before needing to recharge
# LATER: Add a save system that saves every room on a win or lose
# LATER: Add different enemy types with different behaviors and weaknesses to certain spell components
# LATER: Add a variety of spell components with different effects and interactions
# LATER: Add better graphics and animations, with a folder for art assets

# -----------------------------
# SETTINGS
# -----------------------------
WIDTH = 1280
HEIGHT = 720
FPS = 60

BACKGROUND_COLOR = (15, 15, 20)

# -----------------------------
# INIT
# -----------------------------
pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("No Mages Were Harmed - Custom Spells Rougelike")

clock = pygame.time.Clock()

# -----------------------------
# GAME OBJECTS
# -----------------------------
player = Player(WIDTH // 2, HEIGHT // 2)
world = GameWorld(WIDTH, HEIGHT)
renderer = Renderer(WIDTH, HEIGHT)

projectiles = []

# Create initial spell from equipped components
current_spell = Spell(
    player.equipped_spell["element"],
    player.equipped_spell["shape"],
    player.equipped_spell["modifier"]
)

# -----------------------------
# MAIN LOOP
# -----------------------------
running = True

while running:

    # Delta time
    dt = clock.tick(FPS) / 1000

    # -------------------------
    # EVENTS
    # -------------------------
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Left click casts spell (cast along player's facing angle)
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                # Cast forward along the player's current view angle
                target_x = player.x + math.cos(player.angle) * 2000
                target_y = player.y + math.sin(player.angle) * 2000

                projectile = current_spell.cast(
                    player.x,
                    player.y,
                    target_x,
                    target_y
                )

                if projectile:
                    # Handle multiple projectiles (for shapes like wave/cone)
                    if isinstance(projectile, list):
                        projectiles.extend(projectile)
                    else:
                        projectiles.append(projectile)

    # -------------------------
    # UPDATE
    # -------------------------
    player.update(dt)
    world.resolve_player_collision(player)

    # Update world (enemies, room progression)
    world.update_enemies(dt, player)

    # Check for room completion
    if world.all_enemies_dead and world.exit_door:
        # Check if player touches exit door
        door_x, door_y = world.exit_door["x"], world.exit_door["y"]
        distance_to_door = ((player.x - door_x) ** 2 + (player.y - door_y) ** 2) ** 0.5
        if distance_to_door < 50:
            world.next_room()
            player.x = WIDTH // 2
            player.y = HEIGHT // 2
            # Remove projectiles on room transition
            projectiles.clear()

    for projectile in projectiles[:]:

        projectile.update(dt)

        # -------------------------
        # WALL COLLISION
        # -------------------------
        if not projectile.dead:
            segments = world.get_wall_segments()
            for seg in segments:
                x1, y1 = seg["start"]
                x2, y2 = seg["end"]

                # Project point onto segment
                px, py = projectile.x, projectile.y
                dx = x2 - x1
                dy = y2 - y1
                denom = dx * dx + dy * dy
                if denom == 0:
                    continue

                t = ((px - x1) * dx + (py - y1) * dy) / denom
                t = max(0, min(1, t))
                closest_x = x1 + t * dx
                closest_y = y1 + t * dy

                dist = math.hypot(px - closest_x, py - closest_y)

                if dist < projectile.radius:
                    projectile.dead = True
                    break

        # -------------------------
        # ENEMY COLLISION
        # -------------------------
        for enemy in world.enemies:

            if enemy.dead:
                continue

            dx = projectile.x - enemy.x
            dy = projectile.y - enemy.y

            distance = (dx * dx + dy * dy) ** 0.5

            collision_distance = (
                projectile.radius +
                enemy.size // 2
            )

            if distance < collision_distance:

                enemy.damage(projectile.damage)

                # Small knockback
                enemy.knockback(
                    projectile.velocity_x * 10,
                    projectile.velocity_y * 10
                )

                projectile.dead = True

                break

        # Remove dead projectiles
        if projectile.dead:
            projectiles.remove(projectile)

    # -------------------------
    # DRAW
    # -------------------------
    renderer.render(screen, world, player, projectiles)

    # -------------------------
    # DEBUG TEXT
    # -------------------------
    font = pygame.font.SysFont("consolas", 18)

    debug_text = [
        f"FPS: {int(clock.get_fps())}",
        f"Projectiles: {len(projectiles)}",
        f"Enemies: {len(world.enemies)}",
        f"Room: {world.room_number}",
        f"Spell: {current_spell.element} / {current_spell.shape} / {current_spell.modifier}",
        f"Level: {player.level}",
        f"XP: {player.xp}/{player.xp_to_next}",
        f"Health: {player.health}/{player.max_health}",
        f"Unlocked Elements: {', '.join(player.unlocked_components['element'])}",
        f"Unlocked Shapes: {', '.join(player.unlocked_components['shape'])}",
        f"Unlocked Modifiers: {', '.join(player.unlocked_components['modifier'])}",
    ]

    for i, text in enumerate(debug_text):

        surface = font.render(text, True, (255, 255, 255))

        screen.blit(surface, (10, 10 + i * 22))

    pygame.display.flip()

# -----------------------------
# QUIT
# -----------------------------
pygame.quit()
sys.exit()