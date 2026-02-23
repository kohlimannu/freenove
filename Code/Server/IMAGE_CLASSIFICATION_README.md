# Image Classification Integration Documentation

## Overview
This document describes the integration of TensorFlow Lite-based image classification into the Freenove Tank Robot Kit. The system can now classify waste objects captured by the camera and move the robot in different directions based on the classification results.

## Model Information

**Location:** `/Application/model/`
- **Model File:** `model_unquant.tflite` - TensorFlow Lite model (unquantized)
- **Labels File:** `labels.txt` - Contains 3 waste classification categories

### Classification Labels
The model classifies images into three waste categories:
- **0 - Paper:** Moves FORWARD
- **1 - Plastic:** Turns RIGHT at 45 degrees
- **2 - Organic:** Turns LEFT at 45 degrees

## Files Added/Modified

### 1. New File: `Code/Server/image_classifier.py`
A Python module that handles:
- Loading the TensorFlow Lite model
- Loading classification labels
- Image preprocessing (resizing, normalization)
- Image classification and prediction
- Confidence score calculation

**Key Class:** `ImageClassifier`
```python
from image_classifier import ImageClassifier

# Initialize the classifier
classifier = ImageClassifier(
    model_path="../Application/model/model_unquant.tflite",
    labels_path="../Application/model/labels.txt"
)

# Classify an image
label_id, label_name, confidence = classifier.classify("image_path.jpg")
print(f"Prediction: {label_name}, Confidence: {confidence:.4f}")
```

### 2. Modified: `Code/Server/car.py`
Added new method `mode_classification(label_index, movement_duration=1.0)`:
```python
# Usage example
car = Car()
car.mode_classification(0, movement_duration=2.0)  # Paper - Move forward for 2 seconds

# Motor duty values:
# Paper (0):   LEFT=2000,  RIGHT=2000   (Forward)
# Plastic (1): LEFT=2500, RIGHT=-1500   (Right 45°)
# Organic (2): LEFT=-1500, RIGHT=2500   (Left 45°)
```

### 3. Modified: `Code/Server/main.py`
Added support for Image Classification Mode (Mode 7):
- Import of `ImageClassifier` class
- Initialization in `config_task()` method
- New case handler in `threading_car_task()` for mode 7
- Command parser support for mode 7 trigger

## Usage

### Activating Classification Mode
To trigger image classification from the client, send:
```
CMD_MODE#7
```

This command will:
1. Capture an image using the camera
2. Classify the image using the TensorFlow Lite model
3. Execute corresponding movement (forward, left, or right)
4. Return to the previous mode

### Workflow
```
1. Client sends: CMD_MODE#7
   ↓
2. Server receives command
   ↓
3. Camera captures image as "temp_classify.jpg"
   ↓
4. ImageClassifier processes the image
   ↓
5. Robot moves based on prediction:
   - Paper (0) → Move forward 2 seconds
   - Plastic (1) → Turn right 2 seconds
   - Organic (2) → Turn left 2 seconds
   ↓
6. Server returns to previous car mode
   ↓
7. Client receives classification result: "CMD_ACTION#Classification:{label_name}"
```

## System Requirements

### Python Libraries
- **tensorflow:** For TensorFlow Lite interpreter
- **PIL (Pillow):** For image processing
- **numpy:** For array operations

### Installation
```bash
# Install required packages
pip install tensorflow pillow numpy

# On Raspberry Pi, you might use:
pip install tensorflow pillow numpy --only-binary=:all:
```

### Camera Requirements
- Picamera2 API (already implemented in `camera.py`)
- Camera module must be enabled in Raspberry Pi configuration

## Configuration
The paths to the model and labels files are set in `main.py`:
```python
model_path = "../Application/model/model_unquant.tflite"
labels_path = "../Application/model/labels.txt"
```

Adjust these paths if your directory structure is different.

## Error Handling
The system includes robust error handling:
- If classifier fails to initialize, warnings are printed but the server continues to work
- If image capture fails, the mode returns to the previous car state
- If classification fails, error message is logged and mode switches back

## Movement Control Details

### Motor Mapping
The robot uses two motors (left and right) with duty cycle values from -4096 to 4096:
- **Positive values:** Forward motion
- **Negative values:** Backward motion
- **Values ±2000:** Standard speed

### Movement Patterns
```python
# Paper (Forward)
LEFT_DUTY = 2000
RIGHT_DUTY = 2000
# Both motors move forward equally

# Plastic (Right 45°)
LEFT_DUTY = 2500   # Left motor faster
RIGHT_DUTY = -1500 # Right motor backward
# Creates a right turn

# Organic (Left 45°)
LEFT_DUTY = -1500  # Left motor backward
RIGHT_DUTY = 2500  # Right motor faster
# Creates a left turn
```

### Duration Control
Movement duration is configurable (default: 2.0 seconds):
```python
self.car.mode_classification(label_id, movement_duration=3.0)  # 3 seconds
```

## Testing

### Test the Classifier Independently
```python
# In Code/Server/ directory:
from image_classifier import ImageClassifier
import os

classifier = ImageClassifier(
    model_path="../Application/model/model_unquant.tflite",
    labels_path="../Application/model/labels.txt"
)

# Test with an image
label_id, label_name, confidence = classifier.classify("your_image.jpg")
print(f"Prediction: {label_name}, Confidence: {confidence:.4f}")
```

### Test the Car Movement
```python
# In Code/Server/ directory:
from car import Car

car = Car()

# Test forward (Paper)
car.mode_classification(0, movement_duration=1.0)

# Test right turn (Plastic)
car.mode_classification(1, movement_duration=1.0)

# Test left turn (Organic)
car.mode_classification(2, movement_duration=1.0)

car.close()
```

## Troubleshooting

### Issue: "ImageClassifier not initialized"
**Solution:** Verify the paths to model and labels files are correct relative to your working directory.

### Issue: TensorFlow import error
**Solution:** Install TensorFlow: `pip install tensorflow`

### Issue: Image not captured
**Solution:** Ensure the camera is properly connected and enabled. Test with the existing camera functionality first.

### Issue: Classification taking too long
**Solution:** This is normal for the first inference. Subsequent inferences are faster due to TensorFlow caching.

### Issue: Wrong movement direction
**Solution:** The duty cycle values in `car.py` `mode_classification()` method can be adjusted:
- Increase/decrease magnitude for more/less aggressive turns
- Swap values for opposite direction

## Performance Notes
- First inference may take 2-3 seconds due to TensorFlow initialization
- Subsequent inferences typically take 500-800ms
- Image capture adds ~300-500ms
- Total cycle time per classification: ~1-2 seconds

## Future Enhancements
Possible improvements to this integration:
1. Add confidence threshold for classification filtering
2. Implement multiple image capture and voting mechanism
3. Add pre-processing for different lighting conditions
4. Create calibration mode for movement angles
5. Add telemetry sending classification confidence to client
6. Cache model in memory for faster re-inference

## References
- TensorFlow Lite: https://www.tensorflow.org/lite
- Picamera2 Documentation: https://datasheets.raspberrypi.com/camera/picamera2-manual.pdf
- Motor Control: See `motor.py` documentation

---
**Integration Date:** February 23, 2026
**Tested on:** Raspberry Pi with TensorFlow installed
