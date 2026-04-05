### tests whether assets are loading correctly and have expected properties (size, alpha channel) ###

import sys
from pathlib import Path
# Add parent directory to path so we can import renderer
sys.path.insert(0, str(Path(__file__).parent.parent))

import cv2
from desktop.renderer import AssetLoader

def main():
    print("Loading assets...")
    assets = AssetLoader()
    
    print(f"\nAvailable fruits: {list(assets.fruits.keys())}")
    
    # Create a window to display fruits
    cv2.namedWindow("Asset Test", cv2.WINDOW_NORMAL)
    
    # Test each fruit
    for fruit_name in assets.fruits.keys():
        print(f"\nShowing: {fruit_name}")
        
        # Get the fruit image
        img = assets.get_fruit(fruit_name, target_size=200)
        
        print(f"  Image shape: {img.shape}")
        print(f"  Has alpha: {img.shape[2] == 4 if len(img.shape) == 3 else 'N/A'}")
        
        # Create a dark background to show transparency
        display = img.copy()
        
        # Show it
        cv2.imshow("Asset Test", display)
        
        print("  Press any key to see next fruit, ESC to exit")
        key = cv2.waitKey(0)
        if key == 27:  # ESC
            break
    
    cv2.destroyAllWindows()
    print("\nTest complete!")

if __name__ == "__main__":
    main()