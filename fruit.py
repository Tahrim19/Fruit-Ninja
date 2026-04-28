import random
import cv2
import numpy as np
from renderer import slice_fruit_image, overlay_image

class Fruit:
    GRAVITY = 0.5
    SPAWN_Y_OFFSET = 100
    
    # Speed scaling: increases as game progresses
    BASE_VY = -16  # Min upward velocity
    MAX_VY = -24   # Max upward velocity (fastest toss)
    SPEED_RAMP = 0.15  # How much faster per second of game time
    
    def __init__(self, screen_width, screen_height, fruit_type, assets, game_time=0, is_bomb=False):
        self.screen_w = screen_width
        self.screen_h = screen_height
        self.type = fruit_type
        self.assets = assets
        self.is_bomb = is_bomb
        
        # Physics - scale speed based on game time
        speed_multiplier = 1.0 + (game_time * self.SPEED_RAMP / 60)  # 15% faster per minute
        
        # Physics - bomb moves faster 
        speed_boost = 1.2 if is_bomb else 1.0
        speed_multiplier = speed_boost * (1.0 + (game_time * self.SPEED_RAMP / 60))

        self.x = random.randint(120, screen_width - 120)
        self.y = screen_height + self.SPAWN_Y_OFFSET
        self.vx = random.uniform(-4, 4) * speed_multiplier
        
        # Upward velocity increases with game time (fruits fly higher/faster)
        vy_range = self.BASE_VY - (game_time * self.SPEED_RAMP)
        vy_range = max(vy_range, self.MAX_VY)  # Cap at max speed
        self.vy = random.uniform(vy_range - 3, vy_range)
        
        # Larger size: 90-130 pixels (was 70-100)
        self.size = random.randint(90, 130)
        self.active = True
        self.sliced = False
        
        # # Visuals
        # self.image = assets.get_fruit(fruit_type, self.size)
        # self.half_left = None
        # self.half_right = None
        
        # Sliced physics
        self.left_pos = None
        self.right_pos = None
        self.left_vel = None
        self.right_vel = None
        
        # Bombs are slightly larger
        self.size = random.randint(90, 110) if not is_bomb else random.randint(100, 120)
        self.active = True
        self.sliced = False
        self.missed = False  # Track if fell without slicing
        
        # Visuals
        if is_bomb:
            self.image = assets.get_bomb(self.size)
        else:
            self.image = assets.get_fruit(fruit_type, self.size)
            self.half_left = None
            self.half_right = None  
        
    
    def update(self):
        if not self.sliced:
            self.x += self.vx
            self.y += self.vy
            self.vy += self.GRAVITY
            
            # BOUNCE off left/right walls
            if self.x - self.size//2 < 0:  # Hit left edge
                self.x = self.size//2  # Keep inside
                self.vx = abs(self.vx)  # Bounce right (positive)
            
            elif self.x + self.size//2 > self.screen_w:  # Hit right edge
                self.x = self.screen_w - self.size//2  # Keep inside
                self.vx = -abs(self.vx)  # Bounce left (negative)
            
            if self.y > self.screen_h + 200:
                self.active = False
                if not self.sliced and not self.is_bomb:
                    self.missed = True
        
        elif self.is_bomb:
            # Bomb sliced - just fall off screen (no halves)
            self.y += 5  # Fall down fast
            if self.y > self.screen_h + 200:
                self.active = False
        
        else:
            # Normal fruit halves physics
            self.left_pos[0] += self.left_vel[0]
            self.left_pos[1] += self.left_vel[1]
            self.left_vel[1] += self.GRAVITY
            
            self.right_pos[0] += self.right_vel[0]
            self.right_pos[1] += self.right_vel[1]
            self.right_vel[1] += self.GRAVITY
            
            if (self.left_pos[1] > self.screen_h + 200 and 
                self.right_pos[1] > self.screen_h + 200):
                self.active = False
    
    
      
    def slice(self):
        """CV slicing into two halves"""
        if self.sliced:
            return
        
        self.sliced = True
        
        if self.is_bomb:
            # Bomb doesn't split - just marks as hit
            self.exploded = True
            return
        
        self.half_left, self.half_right, loff, roff = slice_fruit_image(self.image)
        
        # Halves separate with more dramatic velocity
        self.left_pos = [self.x + loff - 10, self.y]
        self.right_pos = [self.x + roff + 10, self.y]
        
        # Fly apart faster based on slice momentum
        self.left_vel = [-6 - random.random() * 3, -3]
        self.right_vel = [6 + random.random() * 3, -3]
  
  

    def draw(self, background):
        if self.is_bomb:
            # if self.sliced:
            #     # Explosion flash then gone
            #     if self.y < self.screen_h + 100:
            #         cv2.circle(background, (int(self.x), int(self.y)), 80 + int(self.y/10), (0, 0, 255), -1)
            
            if self.sliced:
                # Create transparent overlay
                overlay = background.copy()
                size = 50  # Fixed smaller size
                cv2.circle(overlay, (int(self.x), int(self.y)), size, (0, 0, 255), -1)
                
                # Blend with opacity (0.3 = 30% red, 70% original)
                alpha = 0.3
                cv2.addWeighted(overlay, alpha, background, 1 - alpha, 0, background)
            else:
                overlay_image(background, self.image, self.x, self.y)
            return
            
        if not self.sliced:
            overlay_image(background, self.image, self.x, self.y)
        else:
            overlay_image(background, self.half_left, 
                         self.left_pos[0], self.left_pos[1])
            overlay_image(background, self.half_right, 
                         self.right_pos[0], self.right_pos[1])
    
    
    def get_hitbox(self):
        """Circle for collision - slightly smaller than visual"""
        radius = int(self.size * 0.4)  # 40% of size for forgiving hits
        return (self.x, self.y, radius)