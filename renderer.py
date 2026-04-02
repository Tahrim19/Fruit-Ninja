import cv2
import numpy as np

class AssetLoader:
    def __init__(self):
        self.fruits = {}
        self._load_assets()
    
    def _load_assets(self):
        """Load whole fruit assets"""
        whole_fruits_img = cv2.imread('assets/fruits.png', cv2.IMREAD_UNCHANGED)
        if whole_fruits_img is None:
            raise FileNotFoundError("fruits.png not found!")
        
        h, w = whole_fruits_img.shape[:2]
        
        # Crop individual fruits from the sprite sheet
        # Layout: 3 columns top (pear, lime, orange), 2 columns bottom (banana, strawberry)
        self.fruits = {
            'pear': self._crop(whole_fruits_img, 0, 0, w//3, h//2),
            'watermelon': self._crop(whole_fruits_img, w//3, 0, w//3, h//2),
            'orange': self._crop(whole_fruits_img, 2*w//3, 0, w//3, h//2),
            # 'banana': self._crop(whole_fruits_img, 0, h//2, w//2, h//2),
            # 'strawberry': self._crop(whole_fruits_img, w//2, h//2, w//2, h//2),
        }
        
        print(f"Loaded fruits: {list(self.fruits.keys())}")
        
        # Load bomb
        bomb_img = cv2.imread('assets/bomb.png', cv2.IMREAD_UNCHANGED)
        if bomb_img is None:
            print("Warning: bomb.png not found, using red circle")
        else:
            # Resize to match fruit sizes
            bomb_img = cv2.resize(bomb_img, (200, 200), interpolation=cv2.INTER_LANCZOS4)
        
        self.bomb = bomb_img
        print(f"Loaded bomb: {self.bomb.shape}")

    def get_bomb(self, target_size=100):
        """Get bomb image scaled"""
        return cv2.resize(self.bomb, (target_size, target_size), interpolation=cv2.INTER_LANCZOS4)
    
    def _crop(self, img, x, y, w, h):
        """Safely crop image region"""
        return img[y:y+h, x:x+w].copy()
    
    def get_fruit(self, fruit_type, target_size=None):
        """Get fruit image, optionally scaled with high quality"""
        img = self.fruits.get(fruit_type, self.fruits['pear'])
        
        if target_size and (img.shape[0] != target_size or img.shape[1] != target_size):
            img = cv2.resize(img, (target_size, target_size), interpolation=cv2.INTER_LANCZOS4)
        return img


def overlay_image(background, overlay, x, y):
    """
    Overlay transparent image on background at (x,y) center position
    Returns modified background
    """
    if overlay is None:
        return background
    
    # Ensure overlay has alpha channel
    if len(overlay.shape) == 2:
        overlay = cv2.cvtColor(overlay, cv2.COLOR_GRAY2BGRA)
    elif overlay.shape[2] == 3:
        overlay = cv2.cvtColor(overlay, cv2.COLOR_BGR2BGRA)
    
    h, w = overlay.shape[:2]
    x, y = int(x - w//2), int(y - h//2)  # Center to top-left
    
    # Bounds checking - clip to visible region
    bg_h, bg_w = background.shape[:2]
    
    if x >= bg_w or y >= bg_h or x + w <= 0 or y + h <= 0:
        return background  # Completely off-screen
    
    # Calculate overlap region
    x1, y1 = max(0, x), max(0, y)
    x2, y2 = min(bg_w, x + w), min(bg_h, y + h)
    
    ox1, oy1 = x1 - x, y1 - y
    ox2, oy2 = ox1 + (x2 - x1), oy1 + (y2 - y1)
    
    overlay_clipped = overlay[oy1:oy2, ox1:ox2]
    bg_region = background[y1:y2, x1:x2]
    
    # Alpha blending
    alpha = overlay_clipped[:, :, 3] / 255.0
    alpha_3d = np.stack([alpha, alpha, alpha], axis=2)
    
    blended = (overlay_clipped[:, :, :3] * alpha_3d + 
               bg_region[:, :, :3] * (1 - alpha_3d))
    
    background[y1:y2, x1:x2, :3] = blended.astype(np.uint8)
    
    return background


def slice_fruit_image(fruit_img, angle=0):
    """
    Split fruit image into two halves using OpenCV
    Returns: (left_half_img, right_half_img, left_offset, right_offset)
    
    angle: rotation of cut in degrees (0 = horizontal, 45 = diagonal)
    """
    h, w = fruit_img.shape[:2]
    cx, cy = w // 2, h // 2
    
    # Create masks for left and right halves
    # For now, simple horizontal cut (angle=0). Can rotate later.
    
    # Left half mask
    left_mask = np.zeros((h, w), dtype=np.uint8)
    left_mask[:, :cx] = 255  # Left side white
    
    # Right half mask  
    right_mask = np.zeros((h, w), dtype=np.uint8)
    right_mask[:, cx:] = 255  # Right side white
    
    # Apply masks to create halves
    left_half = fruit_img.copy()
    right_half = fruit_img.copy()
    
    # Set alpha channel based on mask
    if left_half.shape[2] == 4:
        left_half[:, :, 3] = cv2.bitwise_and(left_half[:, :, 3], left_mask)
        right_half[:, :, 3] = cv2.bitwise_and(right_half[:, :, 3], right_mask)
    else:
        # Add alpha if missing
        left_half = cv2.cvtColor(left_half, cv2.COLOR_BGR2BGRA)
        right_half = cv2.cvtColor(right_half, cv2.COLOR_BGR2BGRA)
        left_half[:, :, 3] = left_mask
        right_half[:, :, 3] = right_mask
    
    # Crop to content bounds (tight fit)
    left_alpha = left_half[:, :, 3]
    right_alpha = right_half[:, :, 3]
    
    left_coords = cv2.findNonZero(left_alpha)
    right_coords = cv2.findNonZero(right_alpha)
    
    if left_coords is not None:
        lx, ly, lw, lh = cv2.boundingRect(left_coords)
        left_half = left_half[ly:ly+lh, lx:lx+lw]
        left_offset_x = lx - cx  # Offset from center
    else:
        left_offset_x = -w//4
    
    if right_coords is not None:
        rx, ry, rw, rh = cv2.boundingRect(right_coords)
        right_half = right_half[ry:ry+rh, rx:rx+rw]
        right_offset_x = rx - cx
    else:
        right_offset_x = w//4
    
    return left_half, right_half, left_offset_x, right_offset_x


def test_slicing():
    """Visual test of the slicing function"""
    assets = AssetLoader()
    
    fruit = assets.get_fruit('strawberry', target_size=200)
    
    print(f"Original shape: {fruit.shape}")
    
    left, right, loff, roff = slice_fruit_image(fruit)
    
    print(f"Left half shape: {left.shape}, offset: {loff}")
    print(f"Right half shape: {right.shape}, offset: {roff}")
    
    # Display side by side
    # Pad to same height for display
    max_h = max(left.shape[0], right.shape[0])
    max_w = max(left.shape[1], right.shape[1])
    
    left_pad = np.zeros((max_h, max_w, 4), dtype=np.uint8)
    right_pad = np.zeros((max_h, max_w, 4), dtype=np.uint8)
    
    left_pad[:left.shape[0], :left.shape[1]] = left
    right_pad[:right.shape[0], :right.shape[1]] = right
    
    # Add spacing between
    spacing = np.zeros((max_h, 20, 4), dtype=np.uint8)
    spacing[:, :, 3] = 255  # Transparent spacing
    
    combined = cv2.hconcat([left_pad, spacing, right_pad])
    
    # Add labels
    labeled = np.zeros((max_h + 40, combined.shape[1], 4), dtype=np.uint8)
    labeled[40:, :] = combined
    
    cv2.putText(labeled, "LEFT HALF", (30, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                0.7, (255, 255, 255, 255), 2)
    cv2.putText(labeled, "RIGHT HALF", (max_w + 50, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                0.7, (255, 255, 255, 255), 2)
    
    # Convert to BGR for display
    display = cv2.cvtColor(labeled, cv2.COLOR_BGRA2BGR)
    
    cv2.imshow("CV Slicing Test - Press any key", display)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    test_slicing