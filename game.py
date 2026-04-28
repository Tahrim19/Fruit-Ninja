import cv2
import random
from datetime import datetime, timedelta
from collections import deque
import numpy as np

from hand_tracker import HandTracker
from fruit import Fruit
from renderer import AssetLoader

class FruitNinjaGame:
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        self.screen_w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.screen_h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        # Game over conditions
        self.missed_fruits = 0
        self.max_misses = 5  # Game over after 5 missed fruits
        self.bomb_hits = 0
        self.max_bomb_hits = 3  # Game over after 3 bomb slices
        self.game_over = False
        self.game_over_reason = ""
        
        print(f"Screen: {self.screen_w}x{self.screen_h}")
        
        # Assets
        print("Loading assets...")
        self.assets = AssetLoader()
        
        # Hand tracking
        self.tracker = HandTracker()
        
        # Game state
        self.fruits = []
        self.score = 0
        self.game_duration = 60  # seconds
        self.start_time = None
        self.last_spawn = datetime.now()
        self.spawn_interval = 1.2
        
        self.fruit_types = ['pear', 'lime', 'orange']
        
        # Visual effects
        self.slice_effects = []  # Particle bursts
    
   
    def spawn_fruit(self):
        """Spawn fruit or bomb"""
        elapsed = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        
        # 15% chance for bomb, increases slightly over time
        bomb_chance = 0.15 + (elapsed / 600)  # Up to 25% by end
        is_bomb = random.random() < bomb_chance
        
        if is_bomb:
            fruit = Fruit(self.screen_w, self.screen_h, 'bomb', self.assets, elapsed, is_bomb=True)
        else:
            fruit_type = random.choice(self.fruit_types)
            fruit = Fruit(self.screen_w, self.screen_h, fruit_type, self.assets, elapsed)
        
        self.fruits.append(fruit)
    
    
    def check_collisions(self):
        """Check trail vs fruits/bombs"""
        trail = self.tracker.trail_points
        if len(trail) < 2:
            return
        
        for fruit in self.fruits:
            if fruit.sliced or not fruit.active:
                continue
            
            fx, fy, fr = fruit.get_hitbox()
            
            for i in range(1, len(trail)):
                if self._line_hits_circle(trail[i-1], trail[i], (fx, fy, fr)):
                    fruit.slice()
                    
                    if fruit.is_bomb:
                        self.bomb_hits += 1
                        print(f"BOOM! Bomb hit {self.bomb_hits}/{self.max_bomb_hits}")
                        if self.bomb_hits >= self.max_bomb_hits:
                            self.game_over = True
                            self.game_over_reason = "Too many bombs!"
                    else:
                        self.score += 10
                        print(f"Sliced {fruit.type}! Score: {self.score}")
                    break
    
    
    def _line_hits_circle(self, p1, p2, circle):
        """Distance from circle center to line segment"""
        x1, y1 = p1
        x2, y2 = p2
        cx, cy, r = circle
        
        # Vector line
        dx, dy = x2 - x1, y2 - y1
        if dx == 0 and dy == 0:
            return (cx - x1)**2 + (cy - y1)**2 < r*r
        
        # Project circle center onto line
        t = max(0, min(1, ((cx - x1) * dx + (cy - y1) * dy) / (dx*dx + dy*dy)))
        
        closest_x = x1 + t * dx
        closest_y = y1 + t * dy
        
        dist_sq = (cx - closest_x)**2 + (cy - closest_y)**2
        return dist_sq < r * r
    
    def draw_ui(self, frame):
        """Score and timer"""
        # Score (top left)
        cv2.putText(frame, f"Score: {self.score}", (20, 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
        cv2.putText(frame, f"Score: {self.score}", (20, 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (203, 192, 255), 2)
        
        # Timer (top right)
        if self.start_time:
            elapsed = (datetime.now() - self.start_time).total_seconds()
            remaining = max(0, int(self.game_duration - elapsed))
            mins, secs = divmod(remaining, 60)
            time_str = f"{mins:01d}:{secs:02d}"
            
            # Background for readability
            cv2.rectangle(frame, (self.screen_w - 180, 10), (self.screen_w - 20, 70), (0, 0, 0), -1)
            cv2.putText(frame, time_str, (self.screen_w - 170, 55), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
            
            if remaining < 10:
                color = (0, 0, 255)  # Red warning
            else:
                color = (0, 255, 0)  # Green
            cv2.putText(frame, time_str, (self.screen_w - 170, 55), cv2.FONT_HERSHEY_SIMPLEX, 1.5, color, 2)
            
         # Missed fruits (hearts/lives style)
        lives_x = 20
        for i in range(self.max_misses):
            color = (0, 0, 255) if i < self.missed_fruits else (0, 255, 0)
            cv2.circle(frame, (lives_x + i * 30, 100), 10, color, -1)
        
        # Bomb danger indicator
        if self.bomb_hits > 0:
            cv2.putText(frame, f"BOMBS: {self.bomb_hits}/{self.max_bomb_hits}", (self.screen_w - 200, 100), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
    
    
    def show_game_over(self):
        """Display final score and reason"""
        # Create overlay
        overlay = np.zeros((self.screen_h, self.screen_w, 3), dtype=np.uint8)
        
        # Game Over text 
        cv2.putText(overlay, "GAME OVER", (self.screen_w//2 - 160, self.screen_h//2 - 100),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 4)
        
        # Reason 
        cv2.putText(overlay, self.game_over_reason, (self.screen_w//2 - 220, self.screen_h//2),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
        
        # Final score 
        cv2.putText(overlay, f"Final Score: {self.score}", (self.screen_w//2 - 170, self.screen_h//2 + 100),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.0, (203, 192, 255), 3)
        
        # Instructions 
        cv2.putText(overlay, "Press any key to exit", (self.screen_w//2 - 170, self.screen_h//2 + 180),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        
        # Show for 3 seconds or until key
        cv2.imshow("Fruit Ninja", overlay)
        cv2.waitKey(5000)  # 5 seconds, or press key
        
        print(f"\nGame Over: {self.game_over_reason}")
        print(f"Final Score: {self.score}")
        print(f"Bombs hit: {self.bomb_hits}/{self.max_bomb_hits}")
        print(f"Fruits missed: {self.missed_fruits}/{self.max_misses}")
   
    def run(self):
        """Main loop"""
        print("Starting Fruit Ninja!")
        print("Slash fruits with your index finger!")
        print("Press ESC to quit")
        
        self.start_time = datetime.now()
        
        while self.cap.isOpened():
            success, frame = self.cap.read()
            if not success:
                continue
            
            # Mirror for natural feel
            frame = cv2.flip(frame, 1)
            display = frame.copy()
            
            # Update hand tracking
            finger_pos = self.tracker.process(frame)
            
            # Spawn fruits
            now = datetime.now()
            if (now - self.last_spawn).total_seconds() > self.spawn_interval:
                self.spawn_fruit()
                self.last_spawn = now
                # Increase difficulty
                self.spawn_interval = max(0.4, self.spawn_interval * 0.995)
            
            # Update physics
            for fruit in self.fruits[:]:
                fruit.update()
                if not fruit.active:
                    # check if missed fruit
                    if fruit.missed and not fruit.is_bomb:
                        self.missed_fruits += 1
                        print(f"Missed fruits: {self.missed_fruits}/{self.max_misses}")
                        if self.missed_fruits >= self.max_misses:
                            self.game_over = True
                            self.game_over_reason = "Too many missed fruits!"
                    self.fruits.remove(fruit)
                    
            # check for game over
            if self.game_over:
                self.show_game_over()
                break
            
            # Check time
            elapsed = (datetime.now() - self.start_time).total_seconds()
            if elapsed >= self.game_duration:
                self.game_over_reason = "Time's up!"
                self._show_game_over()
                break
            
            # Check slashes
            self.check_collisions()
            
            # Draw everything
            for fruit in self.fruits:
                fruit.draw(display)
            
            # Draw hand trail
            self.tracker.draw_trail(display)
            
            # Draw UI
            self.draw_ui(display)
            
            # Show
            cv2.imshow("Fruit Ninja", display)
            
            # Check game end
            elapsed = (datetime.now() - self.start_time).total_seconds()
            if elapsed >= self.game_duration:
                print(f"\nTIME'S UP! Final Score: {self.score}")
                break
            
            if cv2.waitKey(1) & 0xFF == 27:
                print(f"\nGame quit. Final Score: {self.score}")
                break
        
        self.cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    game = FruitNinjaGame()
    game.run()