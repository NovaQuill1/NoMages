# game/world.py
import random
from game.enemy import Enemy
from game.rooms.Room import Room

class GameWorld:
    """Manages game state, rooms, enemies, and progression"""
    
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.room_number = 1
        self.current_room = None
        self.enemies = []
        self.obstacles = []
        self.exit_door = None
        self.all_enemies_dead = False
        
        self.initialize_room()
    
    def initialize_room(self):
        """Generate a new room for the current room number"""
        self.current_room = Room(self.room_number, self.width, self.height)
        self.enemies = self.current_room.spawn_enemies()
        self.obstacles = self.current_room.obstacles
        self.all_enemies_dead = False
        self.exit_door = None
        
        print(f"Room {self.room_number} initialized with {len(self.enemies)} enemies")
    
    def next_room(self):
        """Advance to next room"""
        self.room_number += 1
        self.initialize_room()
    
    def update_enemies(self, dt, player):
        """Update all enemies and check if room is clear"""
        for enemy in self.enemies[:]:
            enemy.update(dt, player)
            
            if enemy.dead:
                player.gain_xp(enemy.xp_value)
                self.enemies.remove(enemy)
        
        # Check if all enemies are dead
        if len(self.enemies) == 0 and not self.all_enemies_dead:
            self.all_enemies_dead = True
            self.spawn_exit_door()
    
    def spawn_exit_door(self):
        """Spawn exit door at opposite side of room from player"""
        # Placeholder - will be enhanced when room layout is finalized
        self.exit_door = {"x": self.width - 100, "y": self.height // 2}
    
    def get_difficulty_multiplier(self):
        """Get difficulty multiplier for current room (linear +10% per room)"""
        return 1.0 + (self.room_number - 1) * 0.1

    def resolve_player_collision(self, player):
        """Prevent the player from clipping through room boundaries and obstacles."""
        radius = player.size / 2

        # Keep player inside room boundaries.
        player.x = max(radius, min(self.width - radius, player.x))
        player.y = max(radius, min(self.height - radius, player.y))

        for obstacle in self.obstacles:
            left = obstacle["x"] - obstacle["width"] / 2
            top = obstacle["y"] - obstacle["height"] / 2
            right = obstacle["x"] + obstacle["width"] / 2
            bottom = obstacle["y"] + obstacle["height"] / 2

            closest_x = min(max(player.x, left), right)
            closest_y = min(max(player.y, top), bottom)

            dx = player.x - closest_x
            dy = player.y - closest_y
            distance = (dx * dx + dy * dy) ** 0.5

            if distance < radius and distance > 0:
                overlap = radius - distance
                player.x += dx / distance * overlap
                player.y += dy / distance * overlap
            elif distance == 0:
                # If the player is exactly inside the obstacle center, push them out along the smallest axis.
                x_overlap = min(abs(player.x - left), abs(player.x - right))
                y_overlap = min(abs(player.y - top), abs(player.y - bottom))

                if x_overlap < y_overlap:
                    if player.x - left < right - player.x:
                        player.x = left - radius
                    else:
                        player.x = right + radius
                else:
                    if player.y - top < bottom - player.y:
                        player.y = top - radius
                    else:
                        player.y = bottom + radius


    def get_wall_segments(self):
        """Return all wall segments for the current room, including boundaries and obstacles."""
        segments = []

        # Room boundary segments
        boundary_points = [
            (0, 0),
            (self.width, 0),
            (self.width, self.height),
            (0, self.height)
        ]

        for start, end in zip(boundary_points, boundary_points[1:] + boundary_points[:1]):
            segments.append({
                "start": start,
                "end": end,
                "type": "boundary"
            })

        # Obstacle segments
        for obstacle in self.obstacles:
            left = obstacle["x"] - obstacle["width"] / 2
            top = obstacle["y"] - obstacle["height"] / 2
            right = obstacle["x"] + obstacle["width"] / 2
            bottom = obstacle["y"] + obstacle["height"] / 2

            corners = [
                (left, top),
                (right, top),
                (right, bottom),
                (left, bottom)
            ]

            for start, end in zip(corners, corners[1:] + corners[:1]):
                segments.append({
                    "start": start,
                    "end": end,
                    "type": "obstacle"
                })

        return segments