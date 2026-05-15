import pygame
import math
import random

# -----------------------------------------
# ROOM
# -----------------------------------------

ROOM_WIDTH = 1280
ROOM_HEIGHT = 720

class Room:
    """Procedurally generated room"""
    
    def __init__(self, room_number, width, height):
        self.room_number = room_number
        self.width = width
        self.height = height
        self.obstacles = []
        self.difficulty_multiplier = 1.0 + (room_number - 1) * 0.1
        
        self.generate_obstacles()
    
    def generate_obstacles(self):
        """Generate random obstacles and special room features"""
        # Room shape: rectangle, cross, or open
        shape_type = random.choices(["rect", "cross", "open"], weights=[0.6, 0.3, 0.1])[0]
        max_obstacles = max(0, int(self.room_number * 0.5))
        num_obstacles = random.randint(0, max_obstacles)
        margin = 150

        if shape_type == "cross":
            # Add a cross in the center
            cx, cy = self.width // 2, self.height // 2
            for i in range(-2, 3):
                self.obstacles.append({
                    "x": cx + i * 90,
                    "y": cy,
                    "width": 60,
                    "height": 180
                })
                self.obstacles.append({
                    "x": cx,
                    "y": cy + i * 90,
                    "width": 180,
                    "height": 60
                })
        elif shape_type == "rect":
            # Add random rectangles
            for _ in range(num_obstacles):
                x = random.randint(margin, self.width - margin)
                y = random.randint(margin, self.height - margin)
                size = random.randint(40, 100)
                self.obstacles.append({
                    "x": x,
                    "y": y,
                    "width": size,
                    "height": size
                })
        # 10% chance for a special room: open with a central pillar
        if shape_type == "open" and random.random() < 0.5:
            self.obstacles.append({
                "x": self.width // 2,
                "y": self.height // 2,
                "width": 80,
                "height": 80
            })
    
    def spawn_enemies(self):
        """Spawn enemies for this room"""
        from game.enemy import Enemy
        
        # Calculate enemy count: 1 base + 0.1 per room
        base_count = 1
        enemy_count = max(1, int(base_count + (self.room_number - 1) * 0.1))
        
        # Calculate enemy health multiplier
        health_multiplier = self.difficulty_multiplier
        
        enemies = []
        margin = 200
        min_distance_from_player = 300
        
        for _ in range(enemy_count):
            # Find valid spawn position (away from obstacles and player)
            valid_spawn = False
            attempts = 0
            
            while not valid_spawn and attempts < 10:
                x = random.randint(margin, self.width - margin)
                y = random.randint(margin, self.height - margin)
                
                # Check distance from player (center)
                player_x, player_y = self.width // 2, self.height // 2
                dist_to_player = math.hypot(x - player_x, y - player_y)
                
                if dist_to_player > min_distance_from_player:
                    # Check not overlapping with obstacles
                    collision = False
                    for obs in self.obstacles:
                        if (abs(x - obs["x"]) < 60 and abs(y - obs["y"]) < 60):
                            collision = True
                            break
                    
                    if not collision:
                        valid_spawn = True
                
                attempts += 1
            
            if valid_spawn:
                enemy = Enemy(x, y)
                # Scale health by difficulty
                enemy.health = int(enemy.max_health * health_multiplier)
                enemy.max_health = enemy.health
                # Scale XP reward
                enemy.xp_value = int(10 * health_multiplier)
                
                enemies.append(enemy)
        
        return enemies