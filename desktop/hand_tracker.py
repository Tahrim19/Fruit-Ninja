# import cv2
# import mediapipe as mp
# from datetime import datetime
# from collections import deque  

# model_path = 'mp-model/hand_landmarker.task'

# BaseOptions = mp.tasks.BaseOptions
# HandLandmarker = mp.tasks.vision.HandLandmarker
# HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
# VisionRunningMode = mp.tasks.vision.RunningMode

# # options configure model file, mode and callback
# options = HandLandmarkerOptions(
#     base_options=BaseOptions(model_asset_path=model_path),
#     running_mode=VisionRunningMode.VIDEO,
#     min_hand_detection_confidence=0.5,
#     min_hand_presence_confidence=0.5,
# )

# # Trail configuration
# TRAIL_LENGTH = 20  # Number of points in trail (higher = longer trail)
# trail_points = deque(maxlen=TRAIL_LENGTH)  # Auto-removes old points

# def draw_landmarks_and_trail(display_frame, result): 
#     """Draw index finger tip with trailing effect"""
#     if result.hand_landmarks:
#         for hand_landmarks in result.hand_landmarks:
#             # Landmark 8 = Index finger tip
#             index_tip = hand_landmarks[8]
            
#             h, w, _ = display_frame.shape
#             x = int(index_tip.x * w)
#             y = int(index_tip.y * h)
            
#             # Store point for trail
#             trail_points.append((x, y))
            
#             # Draw trail (connecting lines)
#             if len(trail_points) > 1:
#                 # Draw fading line segments
#                 for i in range(1, len(trail_points)):
#                     # Calculate alpha (opacity) based on position in trail
#                     # Newer points = brighter, older = dimmer
#                     alpha = int(255 * (i / len(trail_points)))
#                     color = (255 - alpha, 0, 255)  # Pink to dark gradient
#                     thickness = max(1, int(4 * (i / len(trail_points))))
                    
#                     cv2.line(display_frame, 
#                             trail_points[i-1], 
#                             trail_points[i], 
#                             color, 
#                             thickness)
            
#             # Draw current index tip (brightest)
#             cv2.circle(display_frame, (x, y), 8, (203, 192, 255), -1)  # Pink fill

            
#             # Return current position for game logic later
#             return (x, y)
    
#     return None  # No hand detected

# # create actual inference engine
# with HandLandmarker.create_from_options(options) as landmarker:
#     cap = cv2.VideoCapture(0)

#     while cap.isOpened():
#         success, frame = cap.read()
#         if not success:
#             print("ignoring empty camera frame.")
#             continue
        
#         frame = cv2.flip(frame, 1)
#         display_frame = frame.copy()
#         rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

#         mp_image = mp.Image(
#             image_format=mp.ImageFormat.SRGB,
#             data=rgb_frame
#         )

#         timestamp_ms = int(datetime.now().timestamp() * 1000)
#         result = landmarker.detect_for_video(mp_image, timestamp_ms)
          
#         # Updated function call
#         finger_pos = draw_landmarks_and_trail(display_frame, result)
        
#         # ADD THIS - Debug info on screen
#         if finger_pos:
#             cv2.putText(display_frame, f"Trail points: {len(trail_points)}", 
#                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
#             cv2.putText(display_frame, f"Pos: {finger_pos}", 
#                        (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
#         else:
#             # Clear trail when hand is lost (optional - prevents stray lines)
#             trail_points.clear()
#             cv2.putText(display_frame, "No hand detected", 
#                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
      
#         cv2.imshow("Fruit Ninja", display_frame)

#         if cv2.waitKey(1) & 0xFF == 27:
#             break
        
# cap.release()
# cv2.destroyAllWindows()



import cv2
import mediapipe as mp
from datetime import datetime

class HandTracker:
    def __init__(self, model_path='mp-model/hand_landmarker.task'):
        BaseOptions = mp.tasks.BaseOptions
        HandLandmarker = mp.tasks.vision.HandLandmarker
        HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
        VisionRunningMode = mp.tasks.vision.RunningMode
        
        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=model_path),
            running_mode=VisionRunningMode.VIDEO,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
        )
        
        self.landmarker = HandLandmarker.create_from_options(options)
        self.trail_points = []  # Store for trail drawing
    
    def process(self, bgr_frame):
        """Process frame, return (x, y) of index finger tip or None"""
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        timestamp = int(datetime.now().timestamp() * 1000)
        
        result = self.landmarker.detect_for_video(mp_image, timestamp)
        
        if result.hand_landmarks:
            tip = result.hand_landmarks[0][8]
            h, w = bgr_frame.shape[:2]
            pos = (int(tip.x * w), int(tip.y * h))
            self.trail_points.append(pos)
            if len(self.trail_points) > 20:
                self.trail_points.pop(0)
            return pos
        
        self.trail_points.clear()
        return None
    
    def draw_trail(self, frame):
        """Draw pink trail behind finger"""
        if len(self.trail_points) < 2:
            return
        
        for i in range(1, len(self.trail_points)):
            alpha = int(255 * i / len(self.trail_points))
            # Pink/purple gradient
            color = (255, 192 - alpha//3, 203)
            thickness = max(2, int(4 * i / len(self.trail_points)))
            cv2.line(frame, self.trail_points[i-1], self.trail_points[i], 
                    color, thickness)
        
        # Draw current tip
        if self.trail_points:
            x, y = self.trail_points[-1]
            cv2.circle(frame, (x, y), 8, (203, 192, 255), -1)