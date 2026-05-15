import math
import pygame


class RaycastHit:
    def __init__(self, point, distance, segment_type):
        self.point = point
        self.distance = distance
        self.segment_type = segment_type


class Renderer:

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.half_height = height // 2
        self.fov = math.radians(70)
        self.num_rays = 240
        self.max_depth = 1200
        self.slice_width = self.width / self.num_rays
        self.ceiling_color = (15, 15, 20)
        self.floor_color = (40, 40, 60)
        self.boundary_color = (150, 150, 150)
        self.obstacle_color = (120, 120, 170)  # More neutral, less blue
        self.door_color = (0, 255, 0)
        self.enemy_color = (255, 70, 70)
        self.minimap_size = 220
        self.minimap_padding = 20
        self.ray_distances = [self.max_depth] * self.num_rays

    def normalize_angle(self, angle):
        return angle % (2 * math.pi)

    def cast_ray(self, origin, angle, segments):
        ox, oy = origin
        dx = math.cos(angle)
        dy = math.sin(angle)

        closest_hit = None
        closest_distance = self.max_depth

        for segment in segments:
            x1, y1 = segment["start"]
            x2, y2 = segment["end"]

            denom = (ox - (ox + dx)) * (y1 - y2) - (oy - (oy + dy)) * (x1 - x2)
            if abs(denom) < 1e-6:
                continue

            t = ((ox - x1) * (y1 - y2) - (oy - y1) * (x1 - x2)) / denom
            u = -((ox - (ox + dx)) * (oy - y1) - (oy - (oy + dy)) * (ox - x1)) / denom

            if t > 0 and 0 <= u <= 1:
                distance = t
                if distance < closest_distance:
                    closest_distance = distance
                    hit_x = ox + dx * distance
                    hit_y = oy + dy * distance
                    closest_hit = RaycastHit((hit_x, hit_y), distance, segment["type"])

        return closest_hit

    def render(self, screen, world, player, projectiles=None):
        screen.fill(self.ceiling_color)
        pygame.draw.rect(screen, self.floor_color, (0, self.half_height, self.width, self.half_height))

        wall_segments = world.get_wall_segments()
        self.ray_distances = []

        for ray_index in range(self.num_rays):
            ray_angle = player.angle - self.fov / 2 + ray_index * (self.fov / self.num_rays)
            ray_angle = self.normalize_angle(ray_angle)
            hit = self.cast_ray((player.x, player.y), ray_angle, wall_segments)

            if hit is None:
                distance = self.max_depth
                segment_type = "boundary"
            else:
                difference = ray_angle - player.angle
                difference = math.atan2(math.sin(difference), math.cos(difference))
                distance = hit.distance * math.cos(difference)
                segment_type = hit.segment_type

            self.ray_distances.append(distance)

            if distance <= 0:
                distance = 0.0001

            wall_height = min(self.height * 2, int(self.height * 300 / distance))
            wall_top = max(0, self.half_height - wall_height // 2)
            wall_bottom = min(self.height, self.half_height + wall_height // 2)

            shade = 255 - min(230, int(distance * 0.13))
            color = self.boundary_color if segment_type == "boundary" else self.obstacle_color
            color = (max(20, min(255, int(color[0] * shade / 255))),
                     max(20, min(255, int(color[1] * shade / 255))),
                     max(20, min(255, int(color[2] * shade / 255))))

            rect = pygame.Rect(int(ray_index * self.slice_width), wall_top, int(self.slice_width) + 1, wall_bottom - wall_top)
            pygame.draw.rect(screen, color, rect)

        self.draw_projectiles(screen, world, player, projectiles or [])
        self.draw_enemies(screen, world, player)
        self.draw_door(screen, world, player)
        self.draw_minimap(screen, world, player)

    def draw_door(self, screen, world, player):
        if getattr(world, "exit_door", None):
            dx = world.exit_door["x"] - player.x
            dy = world.exit_door["y"] - player.y
            distance = math.hypot(dx, dy)
            door_angle = math.atan2(dy, dx)
            delta_angle = math.atan2(math.sin(door_angle - player.angle), math.cos(door_angle - player.angle))
            if abs(delta_angle) > self.fov / 2:
                return
            screen_x = int((delta_angle + self.fov / 2) / self.fov * self.width)
            if screen_x < 0 or screen_x >= self.width:
                return
            size = max(16, min(60, int(900 / max(distance, 1))))
            top = max(0, self.half_height - size)
            left = max(0, screen_x - size // 2)
            door_rect = pygame.Rect(left, top, size, size)
            pygame.draw.rect(screen, self.door_color, door_rect)
            pygame.draw.rect(screen, (255,255,255), door_rect, 2)

    def draw_enemies(self, screen, world, player):
        visible_enemies = []

        for enemy in world.enemies:
            dx = enemy.x - player.x
            dy = enemy.y - player.y
            distance = math.hypot(dx, dy)

            if distance <= 0:
                continue

            enemy_angle = math.atan2(dy, dx)
            delta_angle = math.atan2(math.sin(enemy_angle - player.angle), math.cos(enemy_angle - player.angle))

            if abs(delta_angle) > self.fov / 2:
                continue

            visible_enemies.append((distance, delta_angle, enemy))

        visible_enemies.sort(key=lambda item: item[0], reverse=True)

        for distance, delta_angle, enemy in visible_enemies:
            screen_x = int((delta_angle + self.fov / 2) / self.fov * self.width)
            if screen_x < 0 or screen_x >= self.width:
                continue

            ray_index = int(screen_x / self.slice_width)
            if 0 <= ray_index < len(self.ray_distances) and distance > self.ray_distances[ray_index] * 0.95:
                continue

            size = max(12, min(220, int(1800 / max(distance, 1))))
            top = max(0, self.half_height - size)
            left = max(0, screen_x - size // 2)
            enemy_rect = pygame.Rect(left, top, size, size)

            alpha_surface = pygame.Surface((enemy_rect.width, enemy_rect.height), pygame.SRCALPHA)
            alpha_surface.fill((*self.enemy_color, 190))
            screen.blit(alpha_surface, (enemy_rect.x, enemy_rect.y))

            pygame.draw.rect(screen, (255, 255, 255), enemy_rect, 2)

    def draw_projectiles(self, screen, world, player, projectiles):
        visible_projectiles = []

        for projectile in projectiles:
            dx = projectile.x - player.x
            dy = projectile.y - player.y
            distance = math.hypot(dx, dy)

            if distance <= 0:
                continue

            projectile_angle = math.atan2(dy, dx)
            delta_angle = math.atan2(math.sin(projectile_angle - player.angle), math.cos(projectile_angle - player.angle))

            if abs(delta_angle) > self.fov / 2:
                continue

            visible_projectiles.append((distance, delta_angle, projectile))

        visible_projectiles.sort(key=lambda item: item[0], reverse=True)

        for distance, delta_angle, projectile in visible_projectiles:
            screen_x = int((delta_angle + self.fov / 2) / self.fov * self.width)
            if screen_x < 0 or screen_x >= self.width:
                continue

            ray_index = int(screen_x / self.slice_width)
            if 0 <= ray_index < len(self.ray_distances) and distance > self.ray_distances[ray_index] * 0.95:
                continue

            size = max(4, min(18, int(180 / max(distance, 1))))
            top = max(0, self.half_height - size)
            left = max(0, screen_x - size // 2)
            pygame.draw.circle(screen, projectile.color, (left + size // 2, top + size // 2), size)

    def draw_minimap(self, screen, world, player):
        map_x = self.width - self.minimap_size - self.minimap_padding
        map_y = self.minimap_padding
        map_width = self.minimap_size
        map_height = self.minimap_size

        pygame.draw.rect(screen, (10, 10, 20), (map_x - 8, map_y - 8, map_width + 16, map_height + 16))
        pygame.draw.rect(screen, (40, 40, 60), (map_x, map_y, map_width, map_height))

        view_radius = 280
        scale = map_width / (view_radius * 2)
        center_x = max(view_radius, min(world.width - view_radius, player.x))
        center_y = max(view_radius, min(world.height - view_radius, player.y))

        def world_to_minimap(wx, wy):
            return (
                map_x + map_width / 2 + (wx - center_x) * scale,
                map_y + map_height / 2 + (wy - center_y) * scale
            )

        # Draw obstacles
        for obstacle in world.obstacles:
            left = obstacle["x"] - obstacle["width"] / 2
            top = obstacle["y"] - obstacle["height"] / 2
            right = obstacle["x"] + obstacle["width"] / 2
            bottom = obstacle["y"] + obstacle["height"] / 2

            top_left = world_to_minimap(left, top)
            bottom_right = world_to_minimap(right, bottom)
            rect = pygame.Rect(
                top_left[0],
                top_left[1],
                bottom_right[0] - top_left[0],
                bottom_right[1] - top_left[1]
            )
            pygame.draw.rect(screen, (120, 120, 170), rect)

        # Draw enemies
        for enemy in world.enemies:
            enemy_pos = world_to_minimap(enemy.x, enemy.y)
            if map_x <= enemy_pos[0] <= map_x + map_width and map_y <= enemy_pos[1] <= map_y + map_height:
                pygame.draw.circle(screen, (255, 80, 80), (int(enemy_pos[0]), int(enemy_pos[1])), 4)

        # Draw exit door if present
        if getattr(world, "exit_door", None):
            door = world.exit_door
            door_pos = world_to_minimap(door["x"], door["y"])
            if map_x <= door_pos[0] <= map_x + map_width and map_y <= door_pos[1] <= map_y + map_height:
                door_rect = pygame.Rect(door_pos[0] - 6, door_pos[1] - 6, 12, 12)
                pygame.draw.rect(screen, (0, 200, 0), door_rect)

        # Draw player in the center of minimap
        player_pos = (map_x + map_width / 2, map_y + map_height / 2)
        pygame.draw.circle(screen, (60, 200, 255), (int(player_pos[0]), int(player_pos[1])), 5)

        pointer_length = 16
        px = player_pos[0]
        py = player_pos[1]
        dx = math.cos(player.angle) * pointer_length
        dy = math.sin(player.angle) * pointer_length
        pygame.draw.line(screen, (255, 255, 255), (px, py), (px + dx, py + dy), 2)
