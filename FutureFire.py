"""
FUTURE FIRE 3D - A Premium 3D Futuristic Battle Game
A high-quality 3D game inspired by Free Fire with stunning 3D graphics and smooth gameplay
"""

from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random
import math
from enum import Enum
from dataclasses import dataclass
from typing import List

# Create app
app = Ursina(title="FUTURE FIRE 3D", borderless=False, fullscreen=False, vsync=True)
camera.position = (0, 10, -25)

# ==================== CONSTANTS ====================
WORLD_SIZE = 100
PLAYER_SPEED = 30
CAMERA_HEIGHT = 1.7
BULLET_SPEED = 100
BULLET_SIZE = 0.3
ENEMY_SPEED = 15
ENEMY_SIZE = 1.5

# Colors - Futuristic Palette
COLOR_PRIMARY = color.cyan
COLOR_SECONDARY = color.magenta
COLOR_ACCENT = color.blue
COLOR_DANGER = color.red
COLOR_SUCCESS = color.green
COLOR_NEON_CYAN = color.rgb(0, 255, 200)
COLOR_NEON_PINK = color.rgb(255, 0, 150)
COLOR_NEON_BLUE = color.rgb(0, 150, 255)

# ==================== ENUMS ====================
class GameState(Enum):
    LOADING = 1
    PLAYING = 2
    GAME_OVER = 3
    PAUSED = 4

class WeaponType(Enum):
    PLASMA = 1
    LASER = 2
    RAIL_GUN = 3

# ==================== 3D MODELS ====================
class Player3D:
    """3D Player character"""
    def __init__(self):
        # Create player model (cylinder for now, looks futuristic)
        self.model = Entity(
            model='cube',
            color=COLOR_NEON_CYAN,
            scale=(0.8, 2, 0.8),
            position=(0, 1, 0),
            collider='box'
        )
        
        # Add glowing effect
        self.glow = Entity(
            model='cube',
            color=color.rgba(0, 255, 200, 100),
            scale=(0.9, 2.1, 0.9),
            position=self.model.position,
            opacity=0.3
        )
        
        # Stats
        self.health = 100
        self.max_health = 100
        self.shield = 50
        self.max_shield = 50
        self.score = 0
        self.level = 1
        self.kills = 0
        self.velocity = Vec3(0, 0, 0)
        self.weapon = WeaponType.PLASMA
        self.shoot_cooldown = 0
        
        # Weapon visual (rotating cube on top)
        self.weapon_model = Entity(
            model='cube',
            color=COLOR_NEON_PINK,
            scale=(0.3, 0.3, 1.5),
            parent=self.model,
            y=1.2
        )
        
    def update(self, keys):
        # Movement with smooth physics
        movement = Vec3(0, 0, 0)
        
        if keys['w']: movement.z += 1
        if keys['s']: movement.z -= 1
        if keys['a']: movement.x -= 1
        if keys['d']: movement.x += 1
        
        if movement.length() > 0:
            movement = movement.normalized()
        
        self.velocity = movement * PLAYER_SPEED
        self.model.position += self.velocity * time.dt()
        self.glow.position = self.model.position
        
        # Bounds checking
        self.model.position.x = max(-WORLD_SIZE, min(WORLD_SIZE, self.model.position.x))
        self.model.position.z = max(-WORLD_SIZE, min(WORLD_SIZE, self.model.position.z))
        
        # Rotate weapon based on mouse
        mouse_pos = mouse.position()
        if mouse_pos:
            self.weapon_model.rotation_y = mouse_pos[0] * 2
            self.weapon_model.rotation_x = mouse_pos[1] * 2
        
        # Update cooldown
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= time.dt()
    
    def take_damage(self, damage):
        if self.shield > 0:
            shield_damage = min(self.shield, damage)
            self.shield -= shield_damage
            damage -= shield_damage
        
        if damage > 0:
            self.health -= damage
            # Create damage effect
            create_explosion(self.model.position, COLOR_DANGER, 0.3)
    
    def can_shoot(self):
        return self.shoot_cooldown <= 0
    
    def shoot(self):
        if self.can_shoot():
            # Set cooldown based on weapon
            if self.weapon == WeaponType.PLASMA:
                self.shoot_cooldown = 0.3
                damage = 10
            elif self.weapon == WeaponType.LASER:
                self.shoot_cooldown = 0.2
                damage = 15
            else:  # RAIL_GUN
                self.shoot_cooldown = 0.8
                damage = 25
            
            # Create muzzle flash
            create_explosion(self.weapon_model.world_position(), COLOR_NEON_CYAN, 0.2)
            
            return Bullet3D(
                self.model.position + Vec3(0, 1.2, 0),
                camera.forward(),
                self.weapon,
                damage
            )
        return None
    
    def switch_weapon(self, weapon_type):
        self.weapon = weapon_type
        colors = {
            WeaponType.PLASMA: COLOR_NEON_CYAN,
            WeaponType.LASER: COLOR_DANGER,
            WeaponType.RAIL_GUN: COLOR_NEON_BLUE
        }
        self.weapon_model.color = colors[weapon_type]
    
    def upgrade(self):
        self.level += 1
        self.max_health = min(200, self.max_health + 10)
        self.max_shield = min(100, self.max_shield + 10)
        self.health = self.max_health
        self.shield = self.max_shield
        create_explosion(self.model.position, COLOR_SUCCESS, 0.5)
    
    def is_alive(self):
        return self.health > 0

# ==================== BULLET CLASS ====================
class Bullet3D:
    def __init__(self, position, direction, weapon_type, damage):
        self.direction = direction.normalized()
        self.damage = damage
        
        # Create bullet model
        size_map = {
            WeaponType.PLASMA: 0.2,
            WeaponType.LASER: 0.15,
            WeaponType.RAIL_GUN: 0.35
        }
        color_map = {
            WeaponType.PLASMA: COLOR_NEON_CYAN,
            WeaponType.LASER: COLOR_DANGER,
            WeaponType.RAIL_GUN: COLOR_NEON_BLUE
        }
        
        size = size_map[weapon_type]
        self.model = Entity(
            model='sphere',
            color=color_map[weapon_type],
            scale=size,
            position=position,
            collider='sphere'
        )
        
        # Add glow
        self.glow = Entity(
            model='sphere',
            color=color_map[weapon_type],
            scale=size * 1.5,
            parent=self.model,
            opacity=0.2
        )
        
        self.speed = BULLET_SPEED
        self.active = True
        self.lifetime = 10
    
    def update(self):
        self.model.position += self.direction * self.speed * time.dt()
        self.lifetime -= time.dt()
        
        # Out of bounds check
        if abs(self.model.position.x) > WORLD_SIZE * 1.5 or abs(self.model.position.z) > WORLD_SIZE * 1.5:
            self.destroy()
        
        if self.lifetime <= 0:
            self.destroy()
    
    def destroy(self):
        self.active = False
        destroy(self.model)
        destroy(self.glow)

# ==================== ENEMY CLASS ====================
class Enemy3D:
    def __init__(self, position, level=1):
        self.level = level
        self.health = 20 + level * 5
        self.max_health = self.health
        self.damage = 5 + level * 2
        self.speed = ENEMY_SPEED + level * 0.5
        
        # Create enemy model (pyramid shape for evil look)
        color_map = {
            1: color.rgb(100, 100, 255),
            2: color.rgb(150, 100, 255),
            3: color.rgb(200, 100, 255),
            4: color.rgb(255, 100, 100),
            5: color.rgb(255, 50, 50)
        }
        enemy_color = color_map.get(min(level, 5), COLOR_DANGER)
        
        self.model = Entity(
            model='cone',
            color=enemy_color,
            scale=(1, 1.5, 1),
            position=position,
            collider='box'
        )
        
        # Add glow
        self.glow = Entity(
            model='cone',
            color=enemy_color,
            scale=(1.15, 1.65, 1.15),
            parent=self.model,
            opacity=0.2
        )
        
        # Health bar background
        self.health_bar_bg = Entity(
            model='quad',
            color=color.dark_gray,
            scale=(2, 0.2, 1),
            position=position + Vec3(0, 2.5, 0),
            billboard=True
        )
        
        # Health bar fill
        self.health_bar = Entity(
            model='quad',
            color=COLOR_SUCCESS,
            scale=(2, 0.2, 1),
            position=position + Vec3(0, 2.5, 0),
            billboard=True,
            z=0.1
        )
        
        self.shoot_cooldown = random.uniform(1, 2)
    
    def update(self, player_pos):
        # Move towards player
        direction = (player_pos - self.model.position).normalized()
        self.model.position += direction * self.speed * time.dt()
        
        # Bounds checking
        self.model.position.x = max(-WORLD_SIZE, min(WORLD_SIZE, self.model.position.x))
        self.model.position.z = max(-WORLD_SIZE, min(WORLD_SIZE, self.model.position.z))
        
        self.glow.position = self.model.position
        self.health_bar_bg.position = self.model.position + Vec3(0, 2.5, 0)
        self.health_bar.position = self.model.position + Vec3(0, 2.5, 0)
        
        # Update health bar
        health_width = (self.health / self.max_health) * 2
        self.health_bar.scale_x = health_width
        
        self.shoot_cooldown -= time.dt()
    
    def can_shoot(self):
        return self.shoot_cooldown <= 0
    
    def shoot(self):
        if self.can_shoot():
            self.shoot_cooldown = random.uniform(1.5, 2.5)
            direction = Vec3(random.uniform(-0.3, 0.3), 0, random.uniform(-0.3, 0.3)).normalized()
            create_explosion(self.model.position + Vec3(0, 0.8, 0), COLOR_NEON_CYAN, 0.15)
            return EnemyBullet3D(self.model.position + Vec3(0, 1, 0), direction, self.damage)
        return None
    
    def take_damage(self, damage):
        self.health -= damage
        create_explosion(self.model.position, COLOR_DANGER, 0.2)
    
    def is_alive(self):
        return self.health > 0
    
    def destroy(self):
        create_explosion(self.model.position, COLOR_SUCCESS, 0.4)
        destroy(self.model)
        destroy(self.glow)
        destroy(self.health_bar_bg)
        destroy(self.health_bar)

# ==================== ENEMY BULLET CLASS ====================
class EnemyBullet3D:
    def __init__(self, position, direction, damage):
        self.direction = direction.normalized()
        self.damage = damage
        self.model = Entity(
            model='sphere',
            color=COLOR_NEON_CYAN,
            scale=0.15,
            position=position,
            collider='sphere'
        )
        self.speed = BULLET_SPEED * 0.7
        self.active = True
        self.lifetime = 8
    
    def update(self):
        self.model.position += self.direction * self.speed * time.dt()
        self.lifetime -= time.dt()
        
        if abs(self.model.position.x) > WORLD_SIZE * 1.5 or abs(self.model.position.z) > WORLD_SIZE * 1.5:
            self.destroy()
        
        if self.lifetime <= 0:
            self.destroy()
    
    def destroy(self):
        self.active = False
        destroy(self.model)

# ==================== PARTICLE EFFECTS ====================
def create_explosion(position, color, scale=0.3):
    """Create a particle explosion effect"""
    for _ in range(10):
        particle = Entity(
            model='sphere',
            color=color,
            scale=scale * random.uniform(0.5, 1),
            position=position + Vec3(random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)),
        )
        
        direction = (particle.position - position).normalized()
        speed = random.uniform(10, 30)
        
        def particle_update(particle=particle, direction=direction, speed=speed, lifetime=[0.5]):
            lifetime[0] -= time.dt()
            particle.position += direction * speed * time.dt()
            particle.position.y -= 10 * time.dt()  # Gravity
            particle.opacity = lifetime[0] / 0.5
            
            if lifetime[0] <= 0:
                destroy(particle)
        
        particle.update = particle_update

# ==================== GAME CLASS ====================
class Game3D:
    def __init__(self):
        self.state = GameState.PLAYING
        self.player = None
        self.enemies: List[Enemy3D] = []
        self.bullets: List[Bullet3D] = []
        self.enemy_bullets: List[EnemyBullet3D] = []
        self.wave = 1
        self.spawn_timer = 0
        
        # Setup environment
        self.setup_environment()
        self.setup_player()
        self.spawn_enemies(self.wave)
        
        # UI
        self.ui_enabled = True
    
    def setup_environment(self):
        """Create the 3D world"""
        # Ground
        ground = Entity(
            model='plane',
            color=color.dark_gray,
            scale=(WORLD_SIZE * 2, WORLD_SIZE * 2, 1),
            texture='white_cube',
            collider='box'
        )
        
        # Skybox
        sky = Entity(
            model='sphere',
            color=color.rgb(10, 10, 30),
            scale=(WORLD_SIZE * 10, WORLD_SIZE * 10, WORLD_SIZE * 10),
            double_sided=True
        )
        
        # Add some obstacles (boxes)
        for i in range(8):
            x = random.uniform(-WORLD_SIZE + 5, WORLD_SIZE - 5)
            z = random.uniform(-WORLD_SIZE + 5, WORLD_SIZE - 5)
            Entity(
                model='cube',
                color=color.rgb(30, 30, 50),
                scale=(random.uniform(3, 8), random.uniform(3, 8), random.uniform(3, 8)),
                position=(x, 0, z),
                collider='box'
            )
        
        # Lighting
        light1 = Light(parent=scene, type='directional', color=color.white)
        light1.rotation = (45, 45, 0)
        
        light2 = PointLight(position=(50, 20, 50), color=COLOR_NEON_CYAN, shadows=True)
        light2.range = 80
        
        light3 = PointLight(position=(-50, 20, -50), color=COLOR_NEON_PINK, shadows=True)
        light3.range = 80
    
    def setup_player(self):
        """Initialize player"""
        self.player = Player3D()
    
    def spawn_enemies(self, count):
        """Spawn enemies for a wave"""
        for _ in range(count + self.wave * 2):
            valid = False
            while not valid:
                x = random.uniform(-WORLD_SIZE + 10, WORLD_SIZE - 10)
                z = random.uniform(-WORLD_SIZE + 10, WORLD_SIZE - 10)
                dist = math.sqrt((x - self.player.model.position.x)**2 + (z - self.player.model.position.z)**2)
                if dist > 20:
                    valid = True
            
            enemy_level = min(10, 1 + self.wave // 2)
            self.enemies.append(Enemy3D(Vec3(x, 1, z), enemy_level))
    
    def update(self):
        """Update game state"""
        if self.state != GameState.PLAYING:
            return
        
        # Input
        keys = {
            'w': held_keys['w'],
            's': held_keys['s'],
            'a': held_keys['a'],
            'd': held_keys['d']
        }
        
        self.player.update(keys)
        
        # Shooting
        if mouse.left:
            bullet = self.player.shoot()
            if bullet:
                self.bullets.append(bullet)
        
        # Weapon switching
        if held_keys['1']: self.player.switch_weapon(WeaponType.PLASMA)
        if held_keys['2']: self.player.switch_weapon(WeaponType.LASER)
        if held_keys['3']: self.player.switch_weapon(WeaponType.RAIL_GUN)
        if held_keys['u']: self.player.upgrade()
        
        # Update bullets
        for bullet in self.bullets[:]:
            bullet.update()
            if not bullet.active:
                self.bullets.remove(bullet)
        
        # Update enemies
        for enemy in self.enemies[:]:
            enemy.update(self.player.model.position)
            
            # Enemy shooting
            new_bullet = enemy.shoot()
            if new_bullet:
                self.enemy_bullets.append(new_bullet)
            
            # Check bullet collisions
            for bullet in self.bullets[:]:
                dist = distance(bullet.model.position, enemy.model.position)
                if dist < 2:
                    enemy.take_damage(bullet.damage)
                    self.player.score += bullet.damage
                    bullet.destroy()
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    
                    if not enemy.is_alive():
                        self.player.kills += 1
                        self.player.score += 50 * enemy.level
                        enemy.destroy()
                        self.enemies.remove(enemy)
            
            # Check enemy collision with player
            dist = distance(enemy.model.position, self.player.model.position)
            if dist < 2:
                self.player.take_damage(1)
        
        # Update enemy bullets
        for bullet in self.enemy_bullets[:]:
            bullet.update()
            if not bullet.active:
                self.enemy_bullets.remove(bullet)
            
            # Check collision with player
            dist = distance(bullet.model.position, self.player.model.position)
            if dist < 1:
                self.player.take_damage(bullet.damage)
                bullet.destroy()
                if bullet in self.enemy_bullets:
                    self.enemy_bullets.remove(bullet)
        
        # Wave management
        if len(self.enemies) == 0:
            self.wave += 1
            self.spawn_enemies(self.wave)
        
        # Check game over
        if not self.player.is_alive():
            self.state = GameState.GAME_OVER
    
    def draw_ui(self):
        """Draw on-screen UI"""
        if not self.ui_enabled:
            return
        
        # Create text info
        info_text = f"Health: {int(self.player.health)}/{int(self.player.max_health)} | Shield: {int(self.player.shield)}/{int(self.player.max_shield)}"
        score_text = f"Score: {int(self.player.score)} | Wave: {self.wave} | Kills: {self.player.kills}"
        weapon_text = f"Weapon: {self.player.weapon.name} | Level: {self.player.level}"
        controls_text = "WASD: Move | Mouse: Aim/Shoot | 1-3: Weapons | U: Upgrade | ESC: Exit"
        
        # This would be drawn by a UI system (could use Ursina UI)

# ==================== MAIN GAME LOOP ====================
game = Game3D()
camera.parent = game.player.model
camera.position = (0, 1.7, -3)
camera.rotation = (0, 0, 0)

def update():
    game.update()
    
    if held_keys['esc']:
        application.quit()

def input(key):
    pass

# Run the game
run()
