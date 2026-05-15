import pygame
import sys
from game.player import Player
from game.enemy import Enemy
from game.spells.spell import Spell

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
pygame.display.set_caption("Spell Roguelike")

clock = pygame.time.Clock()

# -----------------------------
# GAME OBJECTS
# -----------------------------
player = Player(WIDTH // 2, HEIGHT // 2)

enemies = [
    Enemy(200, 200),
    Enemy(1000, 500),
]

projectiles = []

# Temporary test spell
test_spell = Spell(
    element="fire",
    shape="bolt",
    modifier="explosive"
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

        # Left click casts spell
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                mouse_x, mouse_y = pygame.mouse.get_pos()

                projectile = test_spell.cast(
                    player.x,
                    player.y,
                    mouse_x,
                    mouse_y
                )

                if projectile:
                    projectiles.append(projectile)

    # -------------------------
    # UPDATE
    # -------------------------
    player.update(dt)

    for enemy in enemies:
        enemy.update(dt, player)

    for projectile in projectiles[:]:

        projectile.update(dt)

        # Remove dead projectiles
        if projectile.dead:
            projectiles.remove(projectile)

    # -------------------------
    # DRAW
    # -------------------------
    screen.fill(BACKGROUND_COLOR)

    # Draw player
    player.draw(screen)

    # Draw enemies
    for enemy in enemies:
        enemy.draw(screen)

    # Draw projectiles
    for projectile in projectiles:
        projectile.draw(screen)

    # -------------------------
    # DEBUG TEXT
    # -------------------------
    font = pygame.font.SysFont("consolas", 18)

    debug_text = [
        f"FPS: {int(clock.get_fps())}",
        f"Projectiles: {len(projectiles)}",
        f"Enemies: {len(enemies)}",
        f"Spell: {test_spell.element} / {test_spell.shape} / {test_spell.modifier}"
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