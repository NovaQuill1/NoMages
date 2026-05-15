import math
import pygame

# =========================================================
# PROJECTILE
# =========================================================

class Projectile:

    def __init__(
        self,
        x,
        y,
        velocity_x,
        velocity_y,
        color,
        damage=10,
        speed=700,
        radius=8,
        lifetime=2.0
    ):

        # Position
        self.x = float(x)
        self.y = float(y)

        # Movement
        self.velocity_x = velocity_x
        self.velocity_y = velocity_y

        self.speed = speed

        # Combat
        self.damage = damage

        # Lifetime
        self.lifetime = lifetime
        self.dead = False

        # Visuals
        self.radius = radius
        self.color = color

    # -----------------------------------------------------
    # UPDATE
    # -----------------------------------------------------
    def update(self, dt):

        if self.dead:
            return

        # Move
        self.x += self.velocity_x * self.speed * dt
        self.y += self.velocity_y * self.speed * dt

        # Lifetime
        self.lifetime -= dt

        if self.lifetime <= 0:
            self.dead = True

    # -----------------------------------------------------
    # DRAW
    # -----------------------------------------------------
    def draw(self, screen):

        # Glow
        pygame.draw.circle(
            screen,
            (
                min(self.color[0] + 60, 255),
                min(self.color[1] + 60, 255),
                min(self.color[2] + 60, 255)
            ),
            (int(self.x), int(self.y)),
            self.radius + 4
        )

        # Core
        pygame.draw.circle(
            screen,
            self.color,
            (int(self.x), int(self.y)),
            self.radius
        )


# =========================================================
# SPELL
# =========================================================

class Spell:

    def __init__(self, element, shape, modifier):

        self.element = element
        self.shape = shape
        self.modifier = modifier

        # ---------------------------------------------
        # LOAD COMPONENT DATA
        # ---------------------------------------------
        from game.spells.components import get_component
        
        self.element_data = get_component("element", element)
        self.shape_data = get_component("shape", shape)
        self.modifier_data = get_component("modifier", modifier)

        # ---------------------------------------------
        # CALCULATE STATS
        # ---------------------------------------------
        self.damage = 10
        self.speed = 700
        self.radius = 8
        self.lifetime = 2.0

        # Apply component modifiers
        self.apply_component_stats()

        # ---------------------------------------------
        # VISUALS
        # ---------------------------------------------
        self.color = self.element_data["color"]

    # -------------------------------------------------
    # APPLY COMPONENT STATS
    # -------------------------------------------------
    def apply_component_stats(self):

        # Element modifiers
        if self.element_data:
            self.damage *= self.element_data["stat_mod"]["damage"]
            self.speed *= self.element_data["stat_mod"]["speed"]
            self.radius *= self.element_data["stat_mod"]["radius"]

        # Shape modifiers
        if self.shape_data:
            self.damage *= self.shape_data["stat_mod"]["damage"]
            self.speed *= self.shape_data["stat_mod"]["speed"]
            self.radius *= self.shape_data["stat_mod"]["radius"]

        # Modifier adjustments
        if self.modifier_data:
            self.damage *= self.modifier_data["stat_mod"]["damage"]
            self.speed *= self.modifier_data["stat_mod"]["speed"]
            self.radius *= self.modifier_data["stat_mod"]["radius"]

        # Convert to integers
        self.damage = int(self.damage)
        self.speed = int(self.speed)
        self.radius = int(self.radius)

    # -------------------------------------------------
    # CAST
    # -------------------------------------------------
    def cast(self, start_x, start_y, target_x, target_y):

        # Direction
        dx = target_x - start_x
        dy = target_y - start_y

        distance = math.hypot(dx, dy)

        if distance == 0:
            return None

        # Normalize
        dx /= distance
        dy /= distance

        # ---------------------------------------------
        # SHAPE LOGIC
        # ---------------------------------------------
        if self.shape == "bolt":

            return Projectile(
                start_x,
                start_y,
                dx,
                dy,
                color=self.color,
                damage=self.damage,
                speed=self.speed,
                radius=self.radius,
                lifetime=self.lifetime
            )

        elif self.shape == "wave":

            # Create multiple projectiles in a spread
            projectiles = []
            spread_angle = 0.3  # radians
            
            for i in range(3):
                angle_offset = (i - 1) * spread_angle
                cos_offset = math.cos(angle_offset)
                sin_offset = math.sin(angle_offset)
                
                proj_dx = dx * cos_offset - dy * sin_offset
                proj_dy = dx * sin_offset + dy * cos_offset
                
                projectiles.append(Projectile(
                    start_x,
                    start_y,
                    proj_dx,
                    proj_dy,
                    color=self.color,
                    damage=int(self.damage * 0.7),
                    speed=int(self.speed * 1.2),
                    radius=int(self.radius * 1.3),
                    lifetime=self.lifetime
                ))
            
            return projectiles

        elif self.shape == "projectile":

            return Projectile(
                start_x,
                start_y,
                dx,
                dy,
                color=self.color,
                damage=int(self.damage * 1.1),
                speed=int(self.speed * 0.9),
                radius=int(self.radius * 1.2),
                lifetime=self.lifetime
            )

        elif self.shape == "beam":

            return Projectile(
                start_x,
                start_y,
                dx,
                dy,
                color=self.color,
                damage=int(self.damage * 1.3),
                speed=int(self.speed * 1.3),
                radius=int(self.radius * 0.6),
                lifetime=self.lifetime * 1.5
            )

        elif self.shape == "sphere":

            return Projectile(
                start_x,
                start_y,
                dx,
                dy,
                color=self.color,
                damage=int(self.damage * 0.9),
                speed=int(self.speed * 0.7),
                radius=int(self.radius * 2.0),
                lifetime=self.lifetime
            )

        elif self.shape == "cone":

            # Create projectiles in a cone pattern
            projectiles = []
            num_projectiles = 5
            cone_angle = 0.8  # radians total spread
            
            for i in range(num_projectiles):
                angle_offset = (i - num_projectiles//2) * (cone_angle / num_projectiles)
                cos_offset = math.cos(angle_offset)
                sin_offset = math.sin(angle_offset)
                
                proj_dx = dx * cos_offset - dy * sin_offset
                proj_dy = dx * sin_offset + dy * cos_offset
                
                projectiles.append(Projectile(
                    start_x,
                    start_y,
                    proj_dx,
                    proj_dy,
                    color=self.color,
                    damage=self.damage,
                    speed=self.speed,
                    radius=self.radius,
                    lifetime=self.lifetime
                ))
            
            return projectiles

        elif self.shape == "chain":

            # Chain lightning effect (placeholder - single projectile for now)
            return Projectile(
                start_x,
                start_y,
                dx,
                dy,
                color=self.color,
                damage=int(self.damage * 0.7),
                speed=int(self.speed * 1.1),
                radius=int(self.radius * 0.9),
                lifetime=self.lifetime
            )

        elif self.shape == "morph":

            # Morphing projectile (placeholder - single projectile for now)
            return Projectile(
                start_x,
                start_y,
                dx,
                dy,
                color=self.color,
                damage=int(self.damage * 1.2),
                speed=self.speed,
                radius=int(self.radius * 1.3),
                lifetime=self.lifetime
            )

        return None