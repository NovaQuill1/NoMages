import pygame
import math
import random
import random

# -----------------------------
# PLAYER SETTINGS
# -----------------------------
PLAYER_SIZE = 40

PLAYER_COLOR = (80, 200, 255)

PLAYER_SPEED = 220

FRICTION = 0.82


class Player:
    # -------------------------
    # GAIN XP
    # -------------------------
    def gain_xp(self, amount):

        self.xp += amount

        # Level up check
        while self.xp >= self.xp_to_next:

            self.xp -= self.xp_to_next

            self.level_up()


    # -------------------------
    # LEVEL UP
    # -------------------------
    def level_up(self):

        self.level += 1

        # Increase next level requirement
        self.xp_to_next = int(self.xp_to_next * 1.35)

        print(f"LEVEL UP! -> Level {self.level}")

        # Temporary bonuses
        self.max_health += 10
        self.health = self.max_health
        
        # Unlock new spell components
        self.unlock_new_components()

    def unlock_new_components(self):
        """Unlock new spell components when leveling up"""
        from game.spells.components import ELEMENTS, SHAPES, MODIFIERS
        
        # Get all available components for each category
        available_elements = [k for k, v in ELEMENTS.items() if v["unlock_level"] <= self.level and k not in self.unlocked_components["element"]]
        available_shapes = [k for k, v in SHAPES.items() if v["unlock_level"] <= self.level and k not in self.unlocked_components["shape"]]
        available_modifiers = [k for k, v in MODIFIERS.items() if v["unlock_level"] <= self.level and k not in self.unlocked_components["modifier"]]
        
        # Unlock one random component from each category if available
        if available_elements:
            new_element = random.choice(available_elements)
            self.unlocked_components["element"].append(new_element)
            print(f"Unlocked new element: {ELEMENTS[new_element]['name']}")
        
        if available_shapes:
            new_shape = random.choice(available_shapes)
            self.unlocked_components["shape"].append(new_shape)
            print(f"Unlocked new shape: {SHAPES[new_shape]['name']}")
        
        if available_modifiers:
            new_modifier = random.choice(available_modifiers)
            self.unlocked_components["modifier"].append(new_modifier)
            print(f"Unlocked new modifier: {MODIFIERS[new_modifier]['name']}")
    
    def __init__(self, x, y):

        # Position
        self.x = float(x)
        self.y = float(y)

        # Velocity
        self.velocity_x = 0
        self.velocity_y = 0

        # Stats
        self.speed = PLAYER_SPEED
        self.health = 100
        self.max_health = 100

        # Progression
        self.level = 1

        self.xp = 0
        self.xp_to_next = 50

        # Spell Components (unlocked via leveling)
        self.unlocked_components = {
            "element": ["fire"],      # Start with Fire
            "shape": ["bolt"],         # Start with Bolt
            "modifier": ["explosive"]  # Start with Explosive
        }
        
        # Current equipped spell components
        self.equipped_spell = {
            "element": "fire",
            "shape": "bolt",
            "modifier": "explosive"
        }
        
        # Level up state for component selection
        self.pending_level_up = False
        self.level_up_components_offered = []

        # Combat
        self.cast_cooldown = 0

        # Visual
        self.size = PLAYER_SIZE
        self.color = PLAYER_COLOR

        # First-person orientation
        self.angle = 0.0
        # Lower turn sensitivity
        self.turn_speed = 1.8

    # -------------------------
    # UPDATE
    # -------------------------
    def update(self, dt):

        keys = pygame.key.get_pressed()

        forward = 0
        strafe = 0

        # ---------------------
        # INPUT
        # ---------------------
        if keys[pygame.K_w]:
            forward += 1

        if keys[pygame.K_s]:
            forward -= 1

        if keys[pygame.K_d]:
            strafe += 1

        if keys[pygame.K_a]:
            strafe -= 1

        if keys[pygame.K_RIGHT] or keys[pygame.K_e]:
            self.angle += self.turn_speed * dt

        if keys[pygame.K_LEFT] or keys[pygame.K_q]:
            self.angle -= self.turn_speed * dt

        # Normalize angle
        self.angle %= (2 * math.pi)

        # ---------------------
        # MOVE RELATIVE TO VIEW ANGLE
        # ---------------------
        dx = math.cos(self.angle) * forward - math.sin(self.angle) * strafe
        dy = math.sin(self.angle) * forward + math.cos(self.angle) * strafe

        magnitude = math.hypot(dx, dy)

        if magnitude > 0:
            dx /= magnitude
            dy /= magnitude

        self.velocity_x += dx * self.speed
        self.velocity_y += dy * self.speed

        # ---------------------
        # APPLY FRICTION
        # ---------------------
        self.velocity_x *= FRICTION
        self.velocity_y *= FRICTION

        # ---------------------
        # UPDATE POSITION
        # ---------------------
        self.x += self.velocity_x * dt
        self.y += self.velocity_y * dt

        # ---------------------
        # COOLDOWNS
        # ---------------------
        if self.cast_cooldown > 0:
            self.cast_cooldown -= dt

    # -------------------------
    # DRAW
    # -------------------------
    def draw(self, screen):

        pygame.draw.circle(
            screen,
            self.color,
            (int(self.x), int(self.y)),
            self.size // 2
        )

        # ---------------------
        # LOOK DIRECTION LINE
        # ---------------------
        mouse_x, mouse_y = pygame.mouse.get_pos()

        dx = mouse_x - self.x
        dy = mouse_y - self.y

        distance = math.hypot(dx, dy)

        if distance > 0:

            dx /= distance
            dy /= distance

            # Draw direction line
            line_length = 50
            end_x = self.x + dx * line_length
            end_y = self.y + dy * line_length

            pygame.draw.line(
                screen,
                (255, 255, 255),
                (int(self.x), int(self.y)),
                (int(end_x), int(end_y)),
                3
            )

        # ---------------------
        # HEALTH BAR
        # ---------------------
        bar_width = 60
        bar_height = 8

        health_ratio = self.health / self.max_health

        bar_x = self.x - bar_width // 2
        bar_y = self.y - 40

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

        if self.health < 0:
            self.health = 0

    # -------------------------
    # HEAL
    # -------------------------
    def heal(self, amount):

        self.health += amount

        if self.health > self.max_health:
            self.health = self.max_health