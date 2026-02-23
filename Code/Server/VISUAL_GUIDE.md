# Image Classification Integration - Visual Guide & Examples

## 1. System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        ROBOT SYSTEM                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐                                              │
│  │  TensorFlow  │                                              │
│  │    Lite      │                                              │
│  │   Model      │                                              │
│  │ (.tflite)    │                                              │
│  └──────┬───────┘                                              │
│         │                                                      │
│  ┌──────▼────────────────────────────────────────────────┐   │
│  │        ImageClassifier (image_classifier.py)        │   │
│  │  • Load model & labels                               │   │
│  │  • Preprocess images                                 │   │
│  │  • Run inference                                     │   │
│  │  • Return predictions                                │   │
│  └──────┬─────────────────────────────────────────────┬──┘   │
│         │                                               │      │
│  ┌──────▼────────────────┐  ┌─────────────────────┬──▼───┐   │
│  │   Camera Module       │  │    Car Control      │      │   │
│  │ (camera.py)          │  │    (car.py)         │      │   │
│  │                      │  │                     │      │   │
│  │ • Capture images     │  │ • Motor control     │      │   │
│  │ • Stream video       │  │ • Servo control     │      │   │
│  └──────────────────────┘  └────────┬────────────┘      │   │
│                                     │                    │   │
│                          ┌──────────▼──────────┐        │   │
│                          │  mode_classification│        │   │
│                          │   (NEW METHOD)      │        │   │
│                          │ Label → Movement    │        │   │
│                          └──────────┬──────────┘        │   │
│                                     │                    │   │
│          ┌──────────────────────────┼──────────────────┐│   │
│          │                          │                  ││   │
│    ┌─────▼────┐           ┌─────────▼────┐      ┌─────▼─┐  │
│    │   LEFT   │           │    RIGHT     │      │ SERVO │  │
│    │  MOTOR   │           │    MOTOR     │      │       │  │
│    └──────────┘           └──────────────┘      └───────┘  │
│          │                          │                       │
│    ┌─────▼──────────────────────────▼─────┐               │
│    │      PHYSICAL ROBOT MOVEMENT          │               │
│    │  Paper → Forward                      │               │
│    │  Plastic → Right 45°                  │               │
│    │  Organic → Left 45°                   │               │
│    └───────────────────────────────────────┘               │
│                                                             │
└─────────────────────────────────────────────────────────────┘
            │
            │ TCP/IP Command & Response
            │
    ┌───────▼──────────────┐
    │  CLIENT APPLICATION  │
    │  (Python/JS/etc)     │
    │                      │
    │  CMD_MODE#7   →      │
    │  ← Classification    │
    │     Result           │
    └──────────────────────┘
```

---

## 2. Data Flow Diagram

```
CLIENT                          SERVER                       HARDWARE
  │                               │                            │
  │  1. Send CMD_MODE#7          │                            │
  ├──────────────────────────────→                            │
  │                               │                            │
  │                               │  2. Receive command       │
  │                               │  3. Trigger mode 7        │
  │                               │                            │
  │                               │  4. Request image         │
  │                               ├──────────────────────────→│
  │                               │                            │
  │                               │  5. Capture from camera   │
  │                               │←──────────────────────────┤
  │                               │                            │
  │                               │  6. Load image_classifier │
  │                               │  7. Preprocess image      │
  │                               │                            │
  │                               │  8. Run TF-Lite inference │
  │                               │     [2-3 seconds]        │
  │                               │                            │
  │                               │  9. Get prediction        │
  │                               │     (label + confidence)   │
  │                               │                            │
  │                               │  10. Call mode_motion()   │
  │                               │                            │
  │                               │  11. Set motor values     │
  │                               ├──────────────────────────→│
  │                               │                            │
  │                               │  12. Motor runs for 2 sec │
  │                               │  13. Motor stops          │
  │                               │←──────────────────────────┤
  │                               │                            │
  │                               │  14. Format response      │
  │                               │  15. Send result to client│
  │  16. Receive classification   │                            │
  │←──────────────────────────────┤                            │
  │                               │                            │
  │                               │  16. Return to prev mode  │
  │                               │                            │
```

---

## 3. State Machine Diagram

```
                    START
                      │
                      ▼
        ┌─────────────────────────────┐
        │   Server Waiting             │
        │   (Previous Mode Active)     │
        └─────────────────────────────┘
                      │
    ┌─────────────────┴─────────────────┐
    │   Client CMD_MODE#7 Received      │
    └─────────────────┬─────────────────┘
                      │
                      ▼
        ┌─────────────────────────────┐
        │ Capture Image from Camera   │
        └──────────┬──────────────────┘
                   │
          ┌────────▼─────────┐
          │ Capture Failed?  │
          └────┬──────────┬──┘
               │          │
              YES        NO
               │          │
               ▼          ▼
         ┌─────────┐  ┌──────────────────────┐
         │  Return │  │ Load Image Classifier│
         │  to Old │  │ Preprocess Image     │
         │   Mode  │  │ Run Inference        │
         └─────────┘  └──────────┬───────────┘
                                 │
                      ┌──────────▼──────────┐
                      │ Classification Failed?│
                      └────┬───────────┬────┘
                           │           │
                          YES         NO
                           │           │
                           ▼           ▼
                      ┌──────────┐  ┌────────────────────┐
                      │ Return   │  │ Get Label Index    │
                      │ to Old   │  │ Call mode_classify │
                      │ Mode     │  │ Paper (0)          │
                      └──────────┘  │ Plastic (1)        │
                                    │ Organic (2)        │
                                    └──────────┬─────────┘
                                              │
                            ┌─────────────────┼─────────────────┐
                            │                 │                 │
                            ▼                 ▼                 ▼
                      ┌──────────────┐ ┌─────────────┐ ┌──────────────┐
                      │  Forward     │ │ Right 45°   │ │ Left 45°     │
                      │  LEFT=2000   │ │ LEFT=2500   │ │ LEFT=-1500   │
                      │  RIGHT=2000  │ │ RIGHT=-1500 │ │ RIGHT=2500   │
                      └──────┬───────┘ └──────┬──────┘ └───────┬──────┘
                             │                │              │
                             │        ┌───────┴────┬────────┘
                             │        │            │
                             ▼        ▼            ▼
                        Motor Control (2 seconds)
                             │        │            │
                             └────────┴────────────┘
                                      │
                                      ▼
                        ┌──────────────────────────┐
                        │ Motors Stop              │
                        │ Return to Previous Mode  │
                        └──────────────────────────┘
                                      │
                                      ▼
                        ┌──────────────────────────┐
                        │ Send Response to Client  │
                        │ CMD_ACTION#Classification│
                        └──────────────────────────┘
                                      │
                                      ▼
                        ┌──────────────────────────┐
                        │ Server Idle              │
                        │ Waiting for Next Command │
                        └──────────────────────────┘
```

---

## 4. Command Protocol Diagram

```
CLIENT REQUEST:
┌────────────────────────────────────┐
│  Command Format: CMD_MODE#{MODE}   │
│  Example: "CMD_MODE#7\r\n"         │
│  Size: 10 bytes + CRLF             │
└────────────────────────────────────┘

SERVER RESPONSE:
┌────────────────────────────────────────────────────────┐
│  Response Format: CMD_ACTION#Classification:{LABEL}    │
│  Example: "CMD_ACTION#Classification:Paper\r\n"      │
│  Example: "CMD_ACTION#Classification:Plastic\r\n"    │
│  Example: "CMD_ACTION#Classification:organic\r\n"    │
└────────────────────────────────────────────────────────┘

TIMELINE:
┌──────┬──────┬──────────┬──────────┬──────────┬────────────┐
│      │      │          │          │          │            │
▼      ▼      ▼          ▼          ▼          ▼            ▼
T0    T100   T400    T1400       T3400      T3500         T3600
│      │      │          │          │          │            │
└─ Client ─┴─ Msg ─┴─ Image ─┴─ Inference ─┴─ Movement ─┴─ Response ─┴
  sends    received captured (2000ms)      (2000ms)    received
  cmd      by       by                   executed
 (1ms)    server    classifier
(T100ms) (T300ms)


TIMING BREAKDOWN:
├─ Client Send: ~1ms
├─ Server Receive: ~100ms
├─ Image Capture: ~300-500ms (T100-T400)
├─ TF-Lite Inference: ~500-800ms (T400-T1400) *First: 2-3s
├─ Movement Execution: ~2000ms (T1400-T3400)
├─ Response Prepare: ~100ms (T3400-T3500)
├─ Response Send: ~100ms (T3500-T3600)
│
└─ TOTAL: ~3000-4000ms
```

---

## 5. Image Classification Process

```
INPUT IMAGE (JPEG/PNG)
        │
        ▼
┌─────────────────────────────┐
│  Load Image with PIL        │
│  (Format conversion)        │
└────────────────┬────────────┘
                 │
        ┌────────▼────────┐
        │ Current Size: ?  │
        │ Target Size: 224×224 (example)
        └────────┬────────┘
                 │
                 ▼
        ┌────────────────────────┐
        │ Resize Image           │
        │ Using PIL.Image.LANCZOS│
        │ Output: 224×224        │
        └────────┬───────────────┘
                 │
                 ▼
        ┌────────────────────────────────┐
        │ Convert to NumPy Array         │
        │ Shape: (224, 224, 3)           │
        │ Values: 0-255 (uint8)          │
        └────────┬───────────────────────┘
                 │
                 ▼
        ┌────────────────────────────────┐
        │ Normalize Pixel Values         │
        │ Input Range: [0, 255]          │
        │ Output Range: [0.0, 1.0]       │
        │ Division by 255.0              │
        │ Data Type: float32             │
        └────────┬───────────────────────┘
                 │
                 ▼
        ┌────────────────────────────────┐
        │ Add Batch Dimension            │
        │ Shape: (1, 224, 224, 3)        │
        │ Batch size: 1                  │
        └────────┬───────────────────────┘
                 │
                 ▼
        ┌────────────────────────────────┐
        │ TensorFlow Lite Interpreter    │
        │ set_tensor()                   │
        │ invoke() [RUN INFERENCE]       │
        │ get_tensor() [GET OUTPUT]      │
        └────────┬───────────────────────┘
                 │
        ┌────────▼─────────────────┐
        │ Raw Output Predictions:   │
        │ [0.1, 0.7, 0.2]          │
        │ Shape: (1, 3)            │
        │ 3 classes (Paper/Plastic/Organic)
        └────────┬──────────────────┘
                 │
        ┌────────▼──────────────────────────┐
        │ Find Maximum (Argmax)             │
        │ Index: 1                          │
        │ Confidence: 0.7 (70%)             │
        └────────┬───────────────────────────┘
                 │
        ┌────────▼──────────────────────────┐
        │ Map Index to Label                │
        │ 0 → "Paper"                       │
        │ 1 → "Plastic"     ← SELECTED      │
        │ 2 → "organic"                     │
        └────────┬───────────────────────────┘
                 │
                 ▼
        ┌──────────────────────────────────┐
        │ PREDICTION OUTPUT:              │
        │ Label ID: 1                     │
        │ Label Name: "Plastic"           │
        │ Confidence: 0.7 (70%)           │
        └──────────────────────────────────┘
```

---

## 6. Motor Control Reference

```
DUTY CYCLE VALUES: Range -4096 to +4096

┌────────────────────────────────────────────────────────┐
│  PAPER (Label 0) - FORWARD MOVEMENT                    │
├────────────────────────────────────────────────────────┤
│  LEFT_MOTOR = 2000  (positive = forward)              │
│  RIGHT_MOTOR = 2000 (positive = forward)              │
│                                                        │
│   ────────────      ────────────                       │
│  │ LEFT WHEEL │    │ RIGHT WHEEL │                     │
│  │    FWD     │    │     FWD      │                    │
│  │   2000     │    │     2000     │                    │
│   ────────────      ────────────                       │
│                                                        │
│  Result: Moving FORWARD in straight line             │
│  Duration: 2.0 seconds (configurable)                │
└────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────┐
│  PLASTIC (Label 1) - RIGHT TURN AT ~45°               │
├────────────────────────────────────────────────────────┤
│  LEFT_MOTOR = 2500  (positive = forward, FASTER)     │
│  RIGHT_MOTOR = -1500 (negative = backward)           │
│                                                        │
│   ────────────      ────────────                       │
│  │ LEFT WHEEL │    │ RIGHT WHEEL │                     │
│  │   FAST     │    │   BACKWARD   │                    │
│  │   2500     │    │   -1500      │                    │
│   ────────────      ────────────                       │
│                  ╱                                     │
│               ╱                                        │
│            ╱  (Robot rotates RIGHT)                    │
│                                                        │
│  Result: Right turn (approximately 45°)              │
│  Duration: 2.0 seconds (configurable)                │
└────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────┐
│  ORGANIC (Label 2) - LEFT TURN AT ~45°                │
├────────────────────────────────────────────────────────┤
│  LEFT_MOTOR = -1500 (negative = backward)            │
│  RIGHT_MOTOR = 2500 (positive = forward, FASTER)    │
│                                                        │
│   ────────────      ────────────                       │
│  │ LEFT WHEEL │    │ RIGHT WHEEL │                     │
│  │ BACKWARD   │    │   FAST      │                    │
│  │  -1500     │    │   2500      │                    │
│   ────────────      ────────────                       │
│                                                        │
│               ╲                                        │
│                ╲                                       │
│                  ╲  (Robot rotates LEFT)              │
│                                                        │
│  Result: Left turn (approximately 45°)               │
│  Duration: 2.0 seconds (configurable)                │
└────────────────────────────────────────────────────────┘

DUTY CYCLE SCALE:
┌─────────────────────────────────────────────────────────┐
│ -4096 ─────── -2000 ───── 0 ───── 2000 ─────── 4096    │
│   FULL      MEDIUM     STOP    MEDIUM      FULL        │
│  BACKWARD   BACKWARD           FORWARD      FORWARD    │
│  REVERSE    REVERSE            SPEED        SPEED      │
└─────────────────────────────────────────────────────────┘

Typical Speed Ranges:
├─ -4096 to -3000: Very fast backward
├─ -3000 to -1000: Normal backward
├─ -1000 to +1000: Very slow / stop zone
├─ +1000 to +3000: Normal forward
└─ +3000 to +4096: Very fast forward
```

---

## 7. Integration Checklist for Developers

```
PRE-DEPLOYMENT CHECKLIST:

SETUP:
  ☐ Install TensorFlow: pip install tensorflow
  ☐ Install Pillow: pip install pillow numpy
  ☐ Verify model file exists: Application/model/model_unquant.tflite
  ☐ Verify labels file exists: Application/model/labels.txt
  ☐ Verify camera is connected to Raspberry Pi
  ☐ Camera enabled in raspi-config

CODE VERIFICATION:
  ☐ image_classifier.py exists and imports work
  ☐ car.py has mode_classification() method
  ☐ main.py imports ImageClassifier
  ☐ classifier initialized in config_task()
  ☐ Mode 7 handler added in threading_car_task()
  ☐ Command parser supports mode 7
  ☐ Response format matches documentation

TESTING:
  ☐ Test classifier with sample image
  ☐ Test all three movements (Paper, Plastic, Organic)
  ☐ Test with camera capture
  ☐ Test client command: CMD_MODE#7
  ☐ Verify response format
  ☐ Check error logging
  ☐ Test mode switching (return to previous mode)

DOCUMENTATION:
  ☐ Read INTEGRATION_SUMMARY.md
  ☐ Read IMAGE_CLASSIFICATION_README.md
  ☐ Read CLIENT_INTEGRATION_GUIDE.md
  ☐ Review code comments in image_classifier.py
  ☐ Review code comments in modified files

DEPLOYMENT:
  ☐ All tests pass
  ☐ No error messages in logs
  ☐ Robot movements correct
  ☐ Client can trigger mode 7
  ☐ Response received from server
  ☐ Documentation updated
  ☐ Version control commit

PRODUCTION:
  ☐ Monitor classification accuracy
  ☐ Log inference times
  ☐ Check error rates
  ☐ Gather usage statistics
  ☐ Plan performance optimizations
  ☐ Document any issues found
```

---

## 8. Quick Reference Card

```
╔════════════════════════════════════════════════════════════╗
║     IMAGE CLASSIFICATION - QUICK REFERENCE               ║
╚════════════════════════════════════════════════════════════╝

COMMAND TO TRIGGER:
  CMD_MODE#7

SYSTEM RESPONSE:
  CMD_ACTION#Classification:{LABEL}\r\n

CLASSIFICATION RESULTS:
  0: Paper     → Forward 2s     → (LEFT: 2000, RIGHT: 2000)
  1: Plastic   → Right 45°      → (LEFT: 2500, RIGHT: -1500)
  2: Organic   → Left 45°       → (LEFT: -1500, RIGHT: 2500)

TIMING:
  Image Capture:    300-500ms
  1st Inference:    2000-3000ms
  Subsequent:       500-800ms
  Movement:         2000ms
  TOTAL:            3000-4000ms

KEY FILES:
  • image_classifier.py    → Core classification
  • car.py (mode_classification) → Movement control
  • main.py                → Integration logic
  • test_classification.py → Testing script

STATUS:
  ✓ Model Loaded:       ../Application/model/model_unquant.tflite
  ✓ Labels Loaded:      ../Application/model/labels.txt
  ✓ Camera Ready:       Picamera2 API
  ✓ Motors Ready:       tankMotor class

TROUBLESHOOTING:
  Issue: No response?
    → Check: Model/labels path, TensorFlow install

  Issue: Wrong direction?
    → Check: Motor duty cycle values, motor wiring

  Issue: Slow inference?
    → Note: First call is slower, subsequent calls faster

  Issue: Camera not working?
    → Check: Camera connected, enabled, Picamera2 installed
```

---

## 9. Example Sequence Diagram

```
CLIENT              TCP SERVER           CLASSIFIER          MOTORS
  │                     │                    │                │
  │  Send CMD_MODE#7    │                    │                │
  ├────────────────────→│                    │                │
  │                     │                    │                │
  │                     │ Capture Image      │                │
  │                     │────────────────────→│                │
  │                     │                    │                │
  │                     │ Load Model         │                │
  │                     │ Preprocess Image   │                │
  │                     │────────────────────→│                │
  │                     │                    │                │
  │                     │ Run Inference      │                │
  │                     │ [2-3 sec]          │                │
  │                     │←────────────────────│                │
  │                     │                    │                │
  │                     │ Get Prediction     │                │
  │                     │ (e.g., "Paper")    │                │
  │                     │                    │                │
  │                     │ Set Motor Values   │                │
  │                     │───────────────────────────────────→│
  │                     │                    │                │
  │                     │                    │                │
  │                     │                    │    Motor Run    │
  │                     │                    │     [2 sec]     │
  │                     │                    │                │
  │                     │                    │    Motor Stop   │
  │                     │←────────────────────────────────────│
  │                     │                    │                │
  │  Response           │                    │                │
  │←────────────────────│                    │                │
  │ Classification     │                    │                │
  │ Result             │                    │                │
  │                    │                    │                │
```

---

## 10. Performance Graph

```
INFERENCE TIME DISTRIBUTION

TIME (ms)
3000 │     ╔══════╗
     │     ║      ║
2500 │     ║      ║  First Inference
     │     ║      ║  (TensorFlow setup)
2000 │╔════╬══════╣
     │║    ║      ║
1500 │║    ║      ║
     │║    ║      ║
1000 │║    ╠════════  Subsequent
     │║    ║   ║Inferences (cached)
 500 │║    ║   ║
     │║    ║   ║
   0 └┴────┴───┴─── IMAGE CALLS
     1st  2nd  3rd... nth
     
Legend:
  ║   = Image Capture (300-500ms)
  ════ = TensorFlow Inference
  ╠════ = Motor Control (2000ms)

Total per cycle: ~3-4 seconds
Bottleneck: Initial TF setup (≤2-3s)
Usage: Perfect for real-time robot control
```

---

**This visual guide complements the technical documentation and helps understand the complete integration system.**

