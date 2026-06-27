"""
Vehicle Damage Detection using YOLOv8
Based on research: YOLO achieves real-time defect detection in automotive manufacturing [citation:1][citation:4]
"""

import cv2
import numpy as np
from PIL import Image
import streamlit as st
from ultralytics import YOLO
import os

class VehicleDamageDetector:
    def __init__(self, model_path="models/best.pt"):
        """
        Initialize YOLO model for vehicle damage detection
        Reference: YOLOv8 achieves 83.3 FPS on edge devices [citation:4]
        """
        self.model_path = model_path
        self.model = None
        self.class_names = {
            0: "dent",
            1: "scratch", 
            2: "crack",
            3: "shattered_glass",
            4: "broken_lamp",
            5: "flat_tire"
        }
        self.load_model()
    
    def load_model(self):
        """Load YOLO model - research shows YOLO variants achieve 76.9% accuracy on paint defects [citation:2]"""
        try:
            if os.path.exists(self.model_path):
                self.model = YOLO(self.model_path)
                st.success("✅ Model loaded successfully!")
            else:
                st.warning("⚠️ Model not found. Using default YOLOv8n...")
                self.model = YOLO("yolov8n.pt")
        except Exception as e:
            st.error(f"Error loading model: {e}")
            self.model = None
    
    def detect_damage(self, image):
        """
        Run inference on image
        Research: YOLO variants achieve 99% accuracy on shattered glass detection [citation:10]
        """
        if self.model is None:
            return None, None
        
        # Run inference
        results = self.model(image)
        
        # Extract detections
        detections = []
        for r in results:
            boxes = r.boxes
            if boxes is not None:
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    conf = box.conf[0].item()
                    cls = int(box.cls[0].item())
                    
                    # Get class name
                    class_name = self.class_names.get(cls, f"class_{cls}")
                    
                    detections.append({
                        'class': class_name,
                        'confidence': conf,
                        'bbox': [int(x1), int(y1), int(x2), int(y2)]
                    })
        
        # Annotate image
        annotated = self.annotate_image(image, detections)
        
        return annotated, detections
    
    def annotate_image(self, image, detections):
        """Draw bounding boxes on image"""
        img = np.array(image.copy())
        
        colors = {
            'dent': (0, 255, 0),
            'scratch': (255, 0, 0),
            'crack': (0, 0, 255),
            'shattered_glass': (255, 255, 0),
            'broken_lamp': (255, 0, 255),
            'flat_tire': (0, 255, 255)
        }
        
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            class_name = det['class']
            conf = det['confidence']
            color = colors.get(class_name, (255, 255, 255))
            
            # Draw box
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"{class_name}: {conf:.2f}"
            cv2.putText(img, label, (x1, y1-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return Image.fromarray(img)

# Sample images for demonstration (32-5 format)
def get_sample_images():
    """Create sample images for testing"""
    sample_images = []
    
    # Create dummy images with simulated damage
    for i in range(32):
        # Create blank image
        img = np.ones((640, 640, 3), dtype=np.uint8) * 200
        
        # Simulate different damage types
        damage_type = i % 6
        if damage_type == 0:  # Dent
            cv2.circle(img, (200 + i*10, 300), 30, (100, 100, 100), -1)
        elif damage_type == 1:  # Scratch
            cv2.line(img, (100 + i*5, 200), (500 + i*5, 400), (50, 50, 50), 3)
        elif damage_type == 2:  # Crack
            cv2.line(img, (300, 100), (400, 500), (30, 30, 30), 2)
        elif damage_type == 3:  # Shattered Glass
            for _ in range(10):
                cv2.line(img, (200 + i*3, 300 + i*2), 
                        (400 + i*2, 500 + i*3), (200, 200, 200), 1)
        elif damage_type == 4:  # Broken Lamp
            cv2.rectangle(img, (300 + i*2, 200), (400 + i*2, 300), (100, 100, 50), -1)
        else:  # Flat Tire
            cv2.circle(img, (500 + i*2, 500), 50, (50, 50, 50), 10)
        
        sample_images.append(img)
    
    # Return 5 example images (the "32-5" format: 32 training, 5 example)
    return sample_images[:5]