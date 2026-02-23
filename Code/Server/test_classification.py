#!/usr/bin/env python3
"""
Image Classification Integration Test Script
This script demonstrates how to use the image classifier with the robot car.
The robot will capture an image, classify it, and move accordingly.

Classification Mapping:
- Paper (0): Move forward
- Plastic (1): Turn right at 45 degrees  
- Organic (2): Turn left at 45 degrees

Usage:
    python3 test_classification.py [--camera] [--image path/to/image.jpg]
    
Examples:
    # Test with camera (capture new image)
    python3 test_classification.py --camera
    
    # Test with existing image
    python3 test_classification.py --image test.jpg
    
    # Run full test cycle with movements
    python3 test_classification.py --camera --move
"""

import sys
import os
import time
import argparse
from pathlib import Path

# Add the Code/Server directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from image_classifier import ImageClassifier
from car import Car
from camera import Camera


class ClassificationTest:
    """Test class for image classification integration."""
    
    def __init__(self, model_path="../Application/model/model_unquant.tflite",
                 labels_path="../Application/model/labels.txt"):
        """Initialize the test environment."""
        self.classifier = None
        self.car = None
        self.camera = None
        
        try:
            print("=" * 60)
            print("IMAGE CLASSIFICATION INTEGRATION TEST")
            print("=" * 60)
            
            # Initialize classifier
            print("\n[1/3] Initializing ImageClassifier...")
            if not os.path.exists(model_path):
                print(f"ERROR: Model file not found: {model_path}")
                print(f"      Current directory: {os.getcwd()}")
                print(f"      Files in current dir: {os.listdir('.')}")
                raise FileNotFoundError(f"Model file not found: {model_path}")
            
            self.classifier = ImageClassifier(model_path, labels_path)
            print("✓ ImageClassifier initialized successfully")
            
            # Initialize camera
            print("\n[2/3] Initializing Camera...")
            try:
                self.camera = Camera(stream_size=(400, 300))
                print("✓ Camera initialized successfully")
            except Exception as e:
                print(f"⚠ Camera initialization warning: {e}")
                print("  Proceeding without camera - will use existing images only")
            
            # Initialize car
            print("\n[3/3] Initializing Car...")
            try:
                self.car = Car()
                print("✓ Car initialized successfully")
            except Exception as e:
                print(f"⚠ Car initialization warning: {e}")
                print("  Proceeding without car - classification only")
            
            print("\n" + "=" * 60)
            
        except Exception as e:
            print(f"ERROR during initialization: {e}")
            raise
    
    def test_classification(self, image_path):
        """Test image classification."""
        if self.classifier is None:
            print("ERROR: Classifier not initialized")
            return None
        
        print(f"\n[TEST] Classifying image: {image_path}")
        print("-" * 60)
        
        try:
            if not os.path.exists(image_path):
                print(f"ERROR: Image file not found: {image_path}")
                return None
            
            # Classify the image
            start_time = time.time()
            label_id, label_name, confidence = self.classifier.classify(image_path)
            elapsed_time = time.time() - start_time
            
            # Display results
            print(f"Classification Result:")
            print(f"  Label ID:     {label_id}")
            print(f"  Label Name:   {label_name}")
            print(f"  Confidence:   {confidence:.4f} ({confidence*100:.2f}%)")
            print(f"  Time Taken:   {elapsed_time:.3f} seconds")
            print("-" * 60)
            
            return label_id, label_name, confidence
            
        except Exception as e:
            print(f"ERROR during classification: {e}")
            return None
    
    def test_movement(self, label_id, duration=1.0):
        """Test robot movement based on classification."""
        if self.car is None:
            print("WARNING: Car not initialized, skipping movement test")
            return False
        
        print(f"\n[TEST] Testing robot movement for label {label_id}")
        print("-" * 60)
        
        try:
            label_names = {0: "Paper", 1: "Plastic", 2: "Organic"}
            label_name = label_names.get(label_id, "Unknown")
            
            print(f"Starting movement: {label_name} ({label_id})")
            print(f"Duration: {duration} second(s)")
            
            # Execute the movement
            self.car.mode_classification(label_id, movement_duration=duration)
            
            print(f"Movement complete")
            print("-" * 60)
            return True
            
        except Exception as e:
            print(f"ERROR during movement test: {e}")
            return False
    
    def test_capture_and_classify(self):
        """Test capturing an image and classifying it."""
        if self.camera is None:
            print("ERROR: Camera not initialized")
            return None
        
        print(f"\n[TEST] Capture and Classify")
        print("-" * 60)
        
        try:
            # Capture image
            image_path = "test_capture.jpg"
            print(f"Capturing image: {image_path}")
            self.camera.save_image(image_path)
            print(f"✓ Image captured")
            
            # Classify
            print(f"Classifying captured image...")
            result = self.test_classification(image_path)
            
            return result
            
        except Exception as e:
            print(f"ERROR during capture and classify: {e}")
            return None
    
    def test_full_cycle(self):
        """Test full cycle: capture -> classify -> move."""
        print("\n" + "=" * 60)
        print("FULL CYCLE TEST: Capture -> Classify -> Move")
        print("=" * 60)
        
        try:
            # Capture and classify
            result = self.test_capture_and_classify()
            if result is None:
                print("Skipping movement due to classification failure")
                return False
            
            label_id, label_name, confidence = result
            
            # Test movement only if confidence is high
            if confidence < 0.5:
                print(f"⚠ Low confidence ({confidence:.2f}), skipping movement")
                return True
            
            # Perform movement
            self.test_movement(label_id, duration=1.0)
            
            print("\n✓ Full cycle test completed successfully")
            return True
            
        except Exception as e:
            print(f"ERROR during full cycle: {e}")
            return False
    
    def test_all_labels(self):
        """Test all label movements without image capture."""
        if self.car is None:
            print("ERROR: Car not initialized")
            return False
        
        print("\n" + "=" * 60)
        print("MOVEMENT TESTS FOR ALL LABELS")
        print("=" * 60)
        
        try:
            labels = {
                0: ("Paper", "Move FORWARD"),
                1: ("Plastic", "Turn RIGHT at 45°"),
                2: ("Organic", "Turn LEFT at 45°")
            }
            
            for label_id, (label_name, description) in labels.items():
                print(f"\n[{label_id}] Testing {label_name}: {description}")
                self.test_movement(label_id, duration=0.5)
                time.sleep(0.2)  # Brief pause between movements
            
            print("\n✓ All label tests completed")
            return True
            
        except Exception as e:
            print(f"ERROR during label tests: {e}")
            return False
    
    def cleanup(self):
        """Clean up resources."""
        print("\n" + "=" * 60)
        print("CLEANUP")
        print("=" * 60)
        
        try:
            if self.car is not None:
                print("Closing car...")
                self.car.close()
                print("✓ Car closed")
        except Exception as e:
            print(f"⚠ Error closing car: {e}")
        
        print("✓ Test session ended")
        print("=" * 60)


def main():
    """Main test function."""
    parser = argparse.ArgumentParser(
        description="Test image classification integration with robot car"
    )
    parser.add_argument("--camera", action="store_true",
                       help="Capture image from camera before classification")
    parser.add_argument("--image", type=str,
                       help="Path to image file for classification")
    parser.add_argument("--move", action="store_true",
                       help="Execute robot movement after classification")
    parser.add_argument("--all-labels", action="store_true",
                       help="Test movement for all labels (no capture)")
    parser.add_argument("--model", type=str,
                       default="../Application/model/model_unquant.tflite",
                       help="Path to TensorFlow Lite model")
    parser.add_argument("--labels", type=str,
                       default="../Application/model/labels.txt",
                       help="Path to labels file")
    
    args = parser.parse_args()
    
    # Create test instance
    test = ClassificationTest(model_path=args.model, labels_path=args.labels)
    
    try:
        result = None
        
        if args.all_labels:
            # Test all label movements
            test.test_all_labels()
        
        elif args.camera:
            # Capture and classify
            result = test.test_capture_and_classify()
            if result and args.move:
                label_id, _, _ = result
                test.test_movement(label_id, duration=1.0)
        
        elif args.image:
            # Classify provided image
            result = test.test_classification(args.image)
            if result and args.move:
                label_id, _, _ = result
                test.test_movement(label_id, duration=1.0)
        
        else:
            # Default: show help
            parser.print_help()
            print("\nExample usage:")
            print("  python3 test_classification.py --camera --move")
            print("  python3 test_classification.py --image test.jpg --move")
            print("  python3 test_classification.py --all-labels")
    
    finally:
        test.cleanup()


if __name__ == "__main__":
    main()
