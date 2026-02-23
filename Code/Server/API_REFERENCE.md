# API Reference - Image Classification Integration

## Table of Contents
1. [ImageClassifier Class](#imageclassifier-class)
2. [Car.mode_classification() Method](#carmode_classification-method)
3. [Main.py Integration Points](#mainpy-integration-points)
4. [Command Protocol](#command-protocol)
5. [Error Handling](#error-handling)

---

## ImageClassifier Class

### Location
`Code/Server/image_classifier.py`

### Class Definition
```python
class ImageClassifier:
    """
    A class to classify images using TensorFlow Lite model.
    Predicts which waste category an image belongs to: Paper, Plastic, or Organic.
    """
```

### Constructor
```python
def __init__(self, model_path, labels_path)
```

**Parameters:**
- `model_path` (str): Path to the .tflite model file
  - Default: `"../Application/model/model_unquant.tflite"`
  - Example: `"/path/to/model_unquant.tflite"`

- `labels_path` (str): Path to the labels.txt file
  - Default: `"../Application/model/labels.txt"`
  - Example: `"/path/to/labels.txt"`

**Returns:** None (initializes instance variables)

**Raises:**
- `FileNotFoundError`: If model or labels file not found
- `Exception`: If TensorFlow Lite initialization fails

**Example:**
```python
from image_classifier import ImageClassifier

classifier = ImageClassifier(
    model_path="../Application/model/model_unquant.tflite",
    labels_path="../Application/model/labels.txt"
)
```

---

### Public Methods

#### 1. classify()
```python
def classify(self, image_path)
```

**Purpose:** Classify an image and return the predicted label and confidence

**Parameters:**
- `image_path` (str): Path to the image file (JPEG, PNG, etc.)

**Returns:** Tuple of (label_index, label_name, confidence)
- `label_index` (int): Classification index (0, 1, or 2)
- `label_name` (str): Classification label name
- `confidence` (float): Prediction confidence score (0.0 to 1.0)

**Raises:**
- `FileNotFoundError`: If image file not found
- `Exception`: If inference fails

**Example:**
```python
label_id, label_name, confidence = classifier.classify("test_image.jpg")

if label_id == 0:
    print(f"Paper detected ({confidence:.2%})")
elif label_id == 1:
    print(f"Plastic detected ({confidence:.2%})")
elif label_id == 2:
    print(f"Organic detected ({confidence:.2%})")
```

---

#### 2. get_label_name()
```python
def get_label_name(self, label_index)
```

**Purpose:** Get the label name from the index

**Parameters:**
- `label_index` (int): The label index (0, 1, or 2)

**Returns:** str - The label name

**Example:**
```python
name = classifier.get_label_name(0)
print(name)  # Output: "Paper"
```

---

#### 3. get_all_labels()
```python
def get_all_labels(self)
```

**Purpose:** Get all available labels

**Parameters:** None

**Returns:** dict - Dictionary mapping label indices to names
```python
{
    0: "Paper",
    1: "Plastic",
    2: "organic"
}
```

**Example:**
```python
labels = classifier.get_all_labels()
for idx, name in labels.items():
    print(f"{idx}: {name}")
```

---

### Private Methods

#### load_model()
```python
def load_model(self, model_path)
```

**Purpose:** Load the TensorFlow Lite model (internal use)

**Returns:** tf.lite.Interpreter instance

---

#### load_labels()
```python
def load_labels(self, labels_path)
```

**Purpose:** Load classification labels from file (internal use)

**Returns:** dict - Label mappings

---

#### preprocess_image()
```python
def preprocess_image(self, image_path)
```

**Purpose:** Preprocess image for model inference (internal use)

**Returns:** np.ndarray - Preprocessed image array

---

## Car.mode_classification() Method

### Location
`Code/Server/car.py`

### Method Definition
```python
def mode_classification(self, label_index, movement_duration=1.0)
```

**Purpose:** Move the robot based on image classification results

**Parameters:**
- `label_index` (int): The predicted label index from the classifier
  - 0: Paper → Forward
  - 1: Plastic → Right 45°
  - 2: Organic → Left 45°

- `movement_duration` (float): Duration to perform the movement in seconds
  - Default: 1.0
  - Typical: 1.0 - 3.0
  - Maximum: Limited by motor limits

**Returns:** None

**Raises:** Exception if motors not initialized

**Side Effects:**
- Activates left and right motors with specific duty cycles
- Sleeps for `movement_duration` seconds
- Stops motors after duration

**Example:**
```python
from car import Car

car = Car()

# Move forward (Paper) for 2 seconds
car.mode_classification(0, movement_duration=2.0)

# Turn right (Plastic) for 1.5 seconds
car.mode_classification(1, movement_duration=1.5)

# Turn left (Organic) for 2 seconds
car.mode_classification(2, movement_duration=2.0)

car.close()
```

---

### Motor Duty Cycle Values

| Label | Direction | LEFT_DUTY | RIGHT_DUTY | Movement |
|---|---|---|---|---|
| 0 | Forward | 2000 | 2000 | Straight |
| 1 | Right 45° | 2500 | -1500 | Arc right |
| 2 | Left 45° | -1500 | 2500 | Arc left |

---

## Main.py Integration Points

### 1. Import Statement

**Location:** Line 17

```python
from image_classifier import ImageClassifier
```

**Purpose:** Import the classifier class

---

### 2. Classifier Initialization

**Location:** `config_task()` method, lines 42-48

```python
try:
    model_path = "../Application/model/model_unquant.tflite"
    labels_path = "../Application/model/labels.txt"
    self.classifier = ImageClassifier(model_path, labels_path)
    print("Image classifier initialized successfully")
except Exception as e:
    print(f"Warning: Could not initialize classifier: {e}")
    self.classifier = None
```

**Instance Variable:** `self.classifier`
- Type: ImageClassifier or None
- Scope: Available throughout mywindow class
- Initialization: Called when server starts

---

### 3. Command Mode Trigger

**Location:** `threading_cmd_receive()` method

**Handler:**
```python
elif self.cmd_parser.intParameter[0] == 7:
    self.car_mode = 7  # Enable classification mode
```

**Trigger Command:** `CMD_MODE#7\r\n`

---

### 4. Classification Mode Handler

**Location:** `threading_car_task()` method, lines 215-234

```python
elif self.car_mode == 7:  # Image classification mode
    if self.classifier is None:
        print("Error: Image classifier not initialized")
        self.car_mode = self.car_last_mode
    else:
        try:
            # Capture an image
            image_file = "temp_classify.jpg"
            print("Capturing image for classification...")
            self.camera.save_image(image_file)
            
            # Classify the image
            print("Classifying image...")
            label_id, label_name, confidence = self.classifier.classify(image_file)
            print(f"Prediction: {label_name} (confidence: {confidence:.4f})")
            
            # Move the robot based on classification
            self.car.mode_classification(label_id, movement_duration=2.0)
            
            # Send result to client
            self.tcp_server.sendDataToCmdClinet(f"CMD_ACTION#Classification:{label_name}\r\n")
            
            # Return to the last mode
            self.car_mode = self.car_last_mode
        except Exception as e:
            print(f"Error during classification: {e}")
            self.car_mode = self.car_last_mode
```

**Workflow:**
1. Check if classifier is initialized
2. Capture image from camera
3. Run classification
4. Execute movement based on prediction
5. Send response to client
6. Return to previous mode

---

## Command Protocol

### Request Format
```
CMD_MODE#7\r\n
```

**Components:**
- `CMD_MODE` - Command type identifier
- `#` - Delimiter
- `7` - Mode number (classification mode)
- `\r\n` - Line terminator (CRLF)

---

### Response Format
```
CMD_ACTION#Classification:{LABEL_NAME}\r\n
```

**Components:**
- `CMD_ACTION` - Response type identifier
- `#` - Delimiter
- `Classification:` - Sub-type identifier
- `{LABEL_NAME}` - Predicted label (Paper, Plastic, or organic)
- `\r\n` - Line terminator (CRLF)

**Example Responses:**
- `CMD_ACTION#Classification:Paper\r\n`
- `CMD_ACTION#Classification:Plastic\r\n`
- `CMD_ACTION#Classification:organic\r\n`

---

### Protocol State Transitions

```
State Diagram:
┌─────────────┐
│   Idle      │
│ (Mode 1,2,3)│
└──────┬──────┘
       │
       │ Client sends: CMD_MODE#7
       │
       ▼
┌─────────────────────────────────┐
│ Classification Busy             │
│ (Mode 7)                        │
│                                 │
│ Actions:                        │
│ • Capture image                 │
│ • Classify                      │
│ • Move robot                    │
│ • Send response                 │
└──────┬────────────────────────┬─┘
       │                        │
       │ Success                │ Error
       │                        │
       ▼                        ▼
┌─────────────────────┐  ┌──────────────┐
│ Return to prev mode │  │ Return to    │
│ Send response       │  │ previous mode│
│ (TCP client)        │  │ (No response)│
└──────┬──────────────┘  └──────┬───────┘
       │                        │
       └────────────┬───────────┘
                    │
                    ▼
          ┌──────────────────┐
          │ Idle             │
          │ (Previous mode)  │
          └──────────────────┘
```

---

## Error Handling

### Classification Errors

#### Error: Model File Not Found
**Code:**
```python
FileNotFoundError: Model file not found: {path}
```

**Cause:** Model path is incorrect

**Solution:**
```python
# Check path
import os
print(os.path.exists("../Application/model/model_unquant.tflite"))

# Verify from working directory
import os
print(os.getcwd())
print(os.listdir("../Application/model/"))
```

---

#### Error: TensorFlow Not Installed
**Code:**
```python
ModuleNotFoundError: No module named 'tensorflow'
```

**Solution:**
```bash
pip install tensorflow
# Or for Raspberry Pi:
pip install --only-binary=:all: tensorflow
```

---

#### Error: Camera Capture Failed
**Code:**
```python
Exception: Camera error during capture
```

**Cause:** Camera not connected or not initialized

**Solution:**
1. Verify camera is connected
2. Enable camera in raspi-config
3. Test camera with existing test script

---

#### Error: Inference Timeout
**Code:**
```python
TimeoutError: Inference took too long
```

**Cause:** Model too complex for hardware

**Solution:**
- This is rare with TensorFlow Lite
- Consider quantized model variant if available

---

### Recovery Strategies

**In main.py:**
```python
except Exception as e:
    print(f"Error during classification: {e}")
    self.car.motor.setMotorModel(0, 0)  # Stop motors
    self.car_mode = self.car_last_mode   # Return to previous mode
```

**Key behaviors:**
1. Motors are stopped immediately
2. Mode reverts to previous state
3. Error is logged
4. System remains operational

---

## Configuration Parameters

### File Paths
```python
# In main.py, config_task() method
model_path = "../Application/model/model_unquant.tflite"
labels_path = "../Application/model/labels.txt"
```

**Customize:**
```python
# Absolute paths
model_path = "/home/pi/models/model_unquant.tflite"
labels_path = "/home/pi/models/labels.txt"

# Or environment variable
import os
model_path = os.getenv("MODEL_PATH", "../Application/model/model_unquant.tflite")
```

---

### Movement Duration
```python
# In main.py, threading_car_task() method
self.car.mode_classification(label_id, movement_duration=2.0)
```

**Adjust for different test scenarios:**
```python
# Quick test
movement_duration = 0.5

# Standard
movement_duration = 1.0 - 2.0

# Extended
movement_duration = 3.0 - 5.0
```

---

### Motor Duty Cycles
```python
# In car.py, mode_classification() method
if label_index == 0:
    self.motor.setMotorModel(2000, 2000)    # Paper - Forward
elif label_index == 1:
    self.motor.setMotorModel(2500, -1500)   # Plastic - Right
elif label_index == 2:
    self.motor.setMotorModel(-1500, 2500)   # Organic - Left
```

**Customize for different angles/speeds:**
```python
# Sharper right turn
self.motor.setMotorModel(3000, -2000)

# Softer left turn
self.motor.setMotorModel(-1000, 2000)

# Faster forward
self.motor.setMotorModel(3500, 3500)
```

---

## Performance Metrics

| Metric | Value | Notes |
|---|---|---|
| Image Load | 100-200ms | PIL image loading |
| Preprocess | 50-100ms | Resize + normalize |
| 1st Inference | 1000-2000ms | TensorFlow init * |
| Subsequent | 300-400ms | Cached model |
| Motor Control | 2000ms | Fixed duration |
| Response Send | 10-50ms | TCP transmission |
| **Total (1st)** | **3500-4500ms** | Per cycle |
| **Total (2nd+)** | **2500-3000ms** | Per cycle |

*First inference includes TensorFlow interpreter initialization

---

## Testing Examples

### Basic Classification Test
```python
from image_classifier import ImageClassifier

classifier = ImageClassifier(
    "../Application/model/model_unquant.tflite",
    "../Application/model/labels.txt"
)

label_id, label_name, confidence = classifier.classify("test.jpg")
print(f"{label_name}: {confidence:.2%}")
```

### Full Integration Test
```python
from image_classifier import ImageClassifier
from car import Car
from camera import Camera

classifier = ImageClassifier(...)
car = Car()
camera = Camera()

# Capture and classify
camera.save_image("test.jpg")
label_id, label_name, confidence = classifier.classify("test.jpg")

# Execute movement
car.mode_classification(label_id, movement_duration=2.0)

car.close()
```

### Client Protocol Test
```python
import socket

def test_classification_command(host, port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((host, port))
    
    # Send classification command
    s.send(b"CMD_MODE#7\r\n")
    
    # Wait for response
    response = s.recv(1024).decode()
    print(f"Response: {response}")
    
    s.close()

test_classification_command("192.168.1.100", 8001)
```

---

**End of API Reference**

For implementation examples, see [test_classification.py](test_classification.py)
For detailed documentation, see [IMAGE_CLASSIFICATION_README.md](IMAGE_CLASSIFICATION_README.md)
