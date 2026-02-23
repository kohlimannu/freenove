# Client Integration Guide - Image Classification Mode

## Quick Reference

To trigger image classification on the robot, send the following command from the client:

```
CMD_MODE#7
```

## What Happens When You Send CMD_MODE#7

1. **Server captures** an image using the robot's camera
2. **Model processes** the image using TensorFlow Lite
3. **Robot moves** based on waste classification:
   - **Paper (0)** → Moves **FORWARD** for 2 seconds
   - **Plastic (1)** → Turns **RIGHT** at ~45° for 2 seconds
   - **Organic (2)** → Turns **LEFT** at ~45° for 2 seconds
4. **Server responds** with classification result
5. **Robot returns** to previous operating mode

## Expected Server Response

After classification, the server will send back:

```
CMD_ACTION#Classification:{LABEL_NAME}\r\n
```

Example responses:
- `CMD_ACTION#Classification:Paper\r\n`
- `CMD_ACTION#Classification:Plastic\r\n`
- `CMD_ACTION#Classification:organic\r\n`

## Motor Duty Cycle Values (Technical Details)

For reference, the motor control values used for each classification:

| Classification | Left Motor | Right Motor | Movement |
|---|---|---|---|
| Paper (0) | 2000 | 2000 | Forward |
| Plastic (1) | 2500 | -1500 | Right 45° |
| Organic (2) | -1500 | 2500 | Left 45° |

Motor values range from -4096 to +4096:
- **Positive:** Forward motion
- **Negative:** Backward motion
- **0:** Stop

## Protocol Sequence Example

### Client                          Server
```
CLIENT SENDS:  CMD_MODE#7    →     SERVER RECEIVES
                             ←     Camera captures image
                             ←     Classification starts
                             ←     Prediction: Paper (0)
                             ←     Robot moves forward
                             ←     Movement completes
               ←             SERVER SENDS: CMD_ACTION#Classification:Paper\r\n
```

## Error Handling

If an error occurs during classification:
- The server will log the error
- The robot will stop (motor set to 0, 0)
- The mode will revert to the last active mode (usually mode 1)
- No response will be sent (or error message if implemented)

## Integration with Client Application

### Python Client Example
```python
import socket

def send_classification_command(host, port):
    """Send classification mode command to robot server."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((host, port))
        
        # Send classification mode command
        command = "CMD_MODE#7\r\n"
        sock.send(command.encode())
        print(f"Sent: {command.strip()}")
        
        # Wait for response
        response = sock.recv(1024).decode()
        print(f"Received: {response.strip()}")
        
        sock.close()
        return response
        
    except Exception as e:
        print(f"Error: {e}")
        return None

# Usage
if __name__ == "__main__":
    send_classification_command("192.168.1.100", 8001)  # Robot IP and port
```

### JavaScript/Node.js Client Example
```javascript
const net = require('net');

function sendClassificationCommand(host, port) {
  const socket = new net.Socket();
  
  socket.connect(port, host, () => {
    const command = 'CMD_MODE#7\r\n';
    socket.write(command);
    console.log(`Sent: ${command.trim()}`);
  });
  
  socket.on('data', (data) => {
    console.log(`Received: ${data.toString().trim()}`);
    socket.destroy();
  });
  
  socket.on('error', (err) => {
    console.error(`Error: ${err.message}`);
  });
}

// Usage
sendClassificationCommand('192.168.1.100', 8001); // Robot IP and port
```

## Timing Considerations

- **Image capture:** ~300-500ms
- **Classification inference:** ~500-800ms (first inference may take 2-3s)
- **Movement execution:** 2000ms (configurable)
- **Total time:** ~3-4 seconds per classification cycle

Plan your client interactions accordingly.

## Setting Confidence Threshold (Advanced)

If you want to implement a confidence threshold in the client, check if the model confidence is acceptable:

Recommended thresholds:
- **High confidence:** > 0.8 (80%) - Always execute movement
- **Medium confidence:** 0.5-0.8 - Execute with caution
- **Low confidence:** < 0.5 - Reject classification, retry

Currently, the server executes movement regardless of confidence. This can be modified in `main.py` if needed.

## Troubleshooting Client Integration

### Issue: No response from server
**Solutions:**
1. Check if TCP server is running (should show "Server On" in UI)
2. Verify correct IP address and port
3. Check network connectivity
4. Ensure TCP client is connected (video server)

### Issue: Robot doesn't move
**Solutions:**
1. Check if camera is connected
2. Verify classifier initialized (check server logs)
3. Try sending CMD_MODE#1 then CMD_MODE#7
4. Ensure motors are powered and functional

### Issue: Wrong movement direction
**Solutions:**
1. Verify motor orientations are correct
2. Check if motor duty cycle values are swapped
3. Calibrate motor speeds in `car.py`

### Issue: Slow response
**Solutions:**
1. First inference is slower (TensorFlow initialization)
2. Subsequent calls will be faster
3. Consider doing a "warmup" classification before actual use

## Mode Numbers Reference

For completeness, here are all robot modes:
- **0:** Command mode (stop)
- **1:** Sonar mode (ultrasonic obstacle avoidance)
- **2:** Sonar mode (servo-based obstacle avoidance)
- **3:** Infrared mode (line following with clamping)
- **4:** Action mode - Clamp stop
- **5:** Action mode - Clamp up
- **6:** Action mode - Clamp down
- **7:** Image Classification mode *(NEW)*

## Summary

**Command:** `CMD_MODE#7`
**Response:** `CMD_ACTION#Classification:{LABEL}\r\n`
**Duration:** ~3-4 seconds total
**Movement:** Based on waste type classification
**Fallback:** Returns to previous mode after completion

---

For detailed technical information, see [IMAGE_CLASSIFICATION_README.md](IMAGE_CLASSIFICATION_README.md)
