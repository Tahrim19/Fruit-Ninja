## tests whether the slicing function works correctly by displaying the original fruit and the two halves side by side. 
## This is a visual test to confirm that the slicing logic is correct and that the halves are properly extracted from the original image.

import sys
from pathlib import Path

# Add parent directory to path so we can import modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from desktop.renderer import AssetLoader, slice_fruit_image, overlay_image
import cv2
import numpy as np

def main():
    print("Loading assets...")
    assets = AssetLoader()
    
    # Get a fruit
    fruit = assets.get_fruit('orange', target_size=200)
    print(f"Original: {fruit.shape}")
    
    # Slice it
    left, right, loff, roff = slice_fruit_image(fruit)
    print(f"Left: {left.shape}, Right: {right.shape}")
    
    # Create display
    h, w = 400, 600
    display = np.zeros((h, w, 3), dtype=np.uint8)
    
    # Place original at top
    overlay_image(display, fruit, w//4, h//4)
    cv2.putText(display, "ORIGINAL", (w//4 - 50, h//4 - 60), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    # Place halves at bottom
    overlay_image(display, left, w//3, 3*h//4)
    overlay_image(display, right, 2*w//3, 3*h//4)
    cv2.putText(display, "LEFT", (w//3 - 30, 3*h//4 - 40), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    cv2.putText(display, "RIGHT", (2*w//3 - 30, 3*h//4 - 40), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    
    cv2.imshow("CV Slicing Test", display)
    print("Press any key to exit")
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()