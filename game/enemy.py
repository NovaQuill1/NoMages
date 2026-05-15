import pygame
import math
import random

# -----------------------------
# ENEMY SETTINGS
# -----------------------------
ENEMY_SIZE = 32

ENEMY_COLOR = (255, 80, 80)

ENEMY_SPEED = 140

ENEMY_HEALTH = 35

CONTACT_DAMAGE = 10

ATTACK_COOLDOWN = 1.0


class Enemy:

    def __init__(self, x, y):
        # Leveling
        self.xp_value = 10

        # Position
        self.x = float(x)
        self.y = float(y)

        # Movement
        self.speed = ENEMY_SPEED
        self.wobble_timer = random.uniform(0, 10)

        # Stats
        self.health = ENEMY_HEALTH
        self.max_health = ENEMY_HEALTH

        # Combat
        self.contact_damage = CONTACT_DAMAGE
        self.attack_cooldown = 0

        # Visual
        self.size = ENEMY_SIZE

        # Slight random color variation
        self.color = (
            random.randint(220, 255),
            random.randint(50, 90),
            random.randint(50, 90)
        )

        # State
        self.dead = False

    # -------------------------
    # UPDATE
    # -------------------------
    def update(self, dt, player):

        if self.dead:
            return

        # ---------------------
        # COOLDOWNS
        # ---------------------
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt

        # ---------------------
        # MOVE TOWARD PLAYER
        # ---------------------
        dx = player.x - self.x
        dy = player.y - self.y

        distance = math.hypot(dx, dy)

        if distance > 0:

            dx /= distance
            dy /= distance

            self.wobble_timer += dt

            dx += math.sin(self.wobble_timer * 3) * 0.3
            dy += math.cos(self.wobble_timer * 2) * 0.3

            # Re-normalize
            new_distance = math.hypot(dx, dy)

            if new_distance > 0:
                dx /= new_distance
                dy /= new_distance

            self.x += dx * self.speed * dt
            self.y += dy * self.speed * dt

        # ---------------------
        # CONTACT DAMAGE
        # ---------------------
        collision_distance = (
            self.size // 2 +
            player.size // 2
        )

        if distance < collision_distance:

            if self.attack_cooldown <= 0:

                player.damage(self.contact_damage)

                self.attack_cooldown = ATTACK_COOLDOWN

    # -------------------------
    # DRAW
    # -------------------------
    def draw(self, screen):

        if self.dead:
            return

        # Body
        pygame.draw.circle(
            screen,
            self.color,
            (int(self.x), int(self.y)),
            self.size // 2
        )

        # ---------------------
        # EYES
        # ---------------------
        eye_offset_x = 6
        eye_offset_y = -3
        eye_size = 3

        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (
                int(self.x - eye_offset_x),
                int(self.y + eye_offset_y)
            ),
            eye_size
        )

        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (
                int(self.x + eye_offset_x),
                int(self.y + eye_offset_y)
            ),
            eye_size
        )

        # ---------------------
        # HEALTH BAR
        # ---------------------
        bar_width = 40
        bar_height = 5

        health_ratio = self.health / self.max_health

        bar_x = self.x - bar_width // 2
        bar_y = self.y - 30

        # Background
        pygame.draw.rect(
            screen,
            (40, 40, 40),
            (bar_x, bar_y, bar_width, bar_height)
        )

        # Health
        pygame.draw.rect(
            screen,
            (255, 70, 70),
            (
                bar_x,
                bar_y,
                bar_width * health_ratio,
                bar_height
            )
        )

    # -------------------------
    # DAMAGE
    # -------------------------
    def damage(self, amount):

        self.health -= amount

        if self.health <= 0:

            self.health = 0
            self.dead = True

    # -------------------------
    # PUSH BACK
    # -------------------------
    def knockback(self, force_x, force_y):

        self.x += force_x
        self.y += force_y