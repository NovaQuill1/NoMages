# game/spells/components.py

# =========================================================
# SPELL COMPONENTS SYSTEM
# =========================================================

# Component data structure:
# {
#   "name": "Component Name",
#   "unlock_level": N,
#   "color": (R, G, B),
#   "base_stat_mod": {"damage": 1.0, "speed": 1.0, "radius": 1.0}
# }

ELEMENTS = {
    "fire": {
        "name": "Fire",
        "unlock_level": 1,
        "color": (255, 120, 40),
        "stat_mod": {"damage": 1.2, "speed": 0.95, "radius": 1.0}
    },
    "ice": {
        "name": "Ice",
        "unlock_level": 1,
        "color": (120, 220, 255),
        "stat_mod": {"damage": 0.9, "speed": 0.8, "radius": 1.3}
    },
    "lightning": {
        "name": "Lightning",
        "unlock_level": 2,
        "color": (255, 255, 120),
        "stat_mod": {"damage": 1.0, "speed": 1.4, "radius": 0.7}
    },
    "arcane": {
        "name": "Arcane",
        "unlock_level": 3,
        "color": (180, 80, 255),
        "stat_mod": {"damage": 1.3, "speed": 1.1, "radius": 0.9}
    },
    "nature": {
        "name": "Nature",
        "unlock_level": 4,
        "color": (100, 200, 80),
        "stat_mod": {"damage": 0.95, "speed": 0.9, "radius": 1.4}
    },
    "light": {
        "name": "Light",
        "unlock_level": 5,
        "color": (255, 250, 180),
        "stat_mod": {"damage": 1.1, "speed": 1.2, "radius": 1.1}
    },
    "dark": {
        "name": "Dark",
        "unlock_level": 6,
        "color": (100, 60, 150),
        "stat_mod": {"damage": 1.4, "speed": 1.0, "radius": 0.9}
    },
    "holy": {
        "name": "Holy",
        "unlock_level": 7,
        "color": (255, 240, 200),
        "stat_mod": {"damage": 1.15, "speed": 1.05, "radius": 1.2}
    },
}

SHAPES = {
    "bolt": {
        "name": "Bolt",
        "unlock_level": 1,
        "stat_mod": {"damage": 1.0, "speed": 1.0, "radius": 1.0}
    },
    "wave": {
        "name": "Wave",
        "unlock_level": 2,
        "stat_mod": {"damage": 0.8, "speed": 1.2, "radius": 1.5}
    },
    "projectile": {
        "name": "Projectile",
        "unlock_level": 1,
        "stat_mod": {"damage": 1.1, "speed": 0.9, "radius": 1.2}
    },
    "beam": {
        "name": "Beam",
        "unlock_level": 3,
        "stat_mod": {"damage": 1.3, "speed": 1.3, "radius": 0.6}
    },
    "sphere": {
        "name": "Sphere",
        "unlock_level": 4,
        "stat_mod": {"damage": 0.9, "speed": 0.7, "radius": 2.0}
    },
    "cone": {
        "name": "Cone",
        "unlock_level": 3,
        "stat_mod": {"damage": 1.0, "speed": 1.0, "radius": 1.8}
    },
    "chain": {
        "name": "Chain",
        "unlock_level": 5,
        "stat_mod": {"damage": 0.7, "speed": 1.1, "radius": 0.9}
    },
    "morph": {
        "name": "Morph",
        "unlock_level": 6,
        "stat_mod": {"damage": 1.2, "speed": 1.0, "radius": 1.3}
    },
}

MODIFIERS = {
    "explosive": {
        "name": "Explosive",
        "unlock_level": 1,
        "stat_mod": {"damage": 1.8, "speed": 0.8, "radius": 1.5}
    },
    "piercing": {
        "name": "Piercing",
        "unlock_level": 2,
        "stat_mod": {"damage": 2.0, "speed": 1.1, "radius": 0.6}
    },
    "healing": {
        "name": "Healing",
        "unlock_level": 4,
        "stat_mod": {"damage": -10, "speed": 0.9, "radius": 1.4}  # Negative damage = healing
    },
    "temporal": {
        "name": "Temporal",
        "unlock_level": 5,
        "stat_mod": {"damage": 1.0, "speed": 0.5, "radius": 1.0}
    },
    "chaotic": {
        "name": "Chaotic",
        "unlock_level": 3,
        "stat_mod": {"damage": 1.5, "speed": 1.5, "radius": 1.2}
    },
    "absorb": {
        "name": "Absorb",
        "unlock_level": 6,
        "stat_mod": {"damage": 0.9, "speed": 0.9, "radius": 1.3}
    },
    "reflect": {
        "name": "Reflect",
        "unlock_level": 5,
        "stat_mod": {"damage": 1.0, "speed": 1.0, "radius": 1.0}
    },
    "cascade": {
        "name": "Cascade",
        "unlock_level": 7,
        "stat_mod": {"damage": 1.3, "speed": 1.0, "radius": 1.1}
    },
}

def get_component(category, component_id):
    """Fetch a component by category and ID"""
    categories = {"element": ELEMENTS, "shape": SHAPES, "modifier": MODIFIERS}
    return categories[category].get(component_id)

def get_all_components(category):
    """Get all components in a category"""
    categories = {"element": ELEMENTS, "shape": SHAPES, "modifier": MODIFIERS}
    return categories[category]