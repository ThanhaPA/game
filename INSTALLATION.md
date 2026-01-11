# Installation & Troubleshooting Guide

## 🔧 Complete Installation Instructions

### Prerequisites Check

Before starting, ensure you have:
- [x] Windows 10/11
- [x] Python 3.8+ installed
- [x] Unity 2021 LTS or newer
- [x] Webcam (30 FPS recommended)

Verify Python installation:
```bash
python --version  # Should be 3.8+
pip --version
```

## 📦 Step 1: Python Environment Setup

### 1A. Create Virtual Environment

```bash
# Navigate to project
cd C:\Users\DELL\OneDrive\Desktop\pubg

# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### 1B. Install Dependencies

```bash
# Install required packages
pip install -r Requirements/requirements.txt
```

**Expected output:**
```
Successfully installed mediapipe-0.10.0
Successfully installed opencv-python-4.8.0.74
Successfully installed numpy-1.24.3
Successfully installed pyzmq-25.1.0
```

### 1C. Verify Installation

```bash
# Test each package
python -c "import mediapipe; print('MediaPipe OK')"
python -c "import cv2; print('OpenCV OK')"
python -c "import numpy; print('NumPy OK')"
python -c "import zmq; print('ZMQ OK')"
```

All should print "OK".

## 🎮 Step 2: Unity Setup

### 2A. Create Project

1. Open Unity Hub
2. New Project → 3D
3. Name: "PUBG"
4. Location: Anywhere (you'll copy scripts here)

### 2B. Install Dependencies

**Option 1: Via NuGet Package Manager**
1. Window → TextMesh Pro → Import TMP Essentials
2. Tools → NuGet Manager (if installed)
3. Search "ZeroMQ" and "Newtonsoft.Json"
4. Install both

**Option 2: Manual Installation**
1. Download ZeroMQ package
2. Extract to `Assets/Plugins/`
3. Add reference in your C# scripts

### 2C. Import Scripts

1. Create folder: `Assets/Scripts/`
2. Copy all `.cs` files from `pubg\Assets\Scripts\`
3. Unity will auto-compile

## 🚀 Step 3: Running the Game

### 3A. Start Gesture Recognition Server

```bash
# In project directory, with venv activated
python GestureRecognition/gesture_recognizer.py
```

**Expected output:**
```
Gesture Recognition Server starting on port 5555
Press 'q' to quit
Camera opened successfully
FPS: 29.8
Gesture: idle
Confidence: 0.00
```

**Troubleshooting:**
- If camera won't open: Check other apps aren't using it
- If FPS is low: Reduce resolution in script
- If no gestures detected: Ensure good lighting

### 3B. Run Unity Game

1. Create simple scene with:
   - Ground plane
   - Player (Capsule with PlayerController script)
   - Enemy spawner
   - GameUI canvas

2. Press Play

3. Make hand gestures:
   - Open hand to move
   - Pinch to shoot
   - etc.

## ⚙️ Detailed Troubleshooting

### Python Issues

#### "ModuleNotFoundError: No module named 'mediapipe'"

**Solution:**
```bash
# Ensure venv is activated
venv\Scripts\activate

# Reinstall mediapipe
pip install --upgrade mediapipe
```

#### "ZMQ Connection refused"

**Causes:**
- ZMQ not installed
- Port 5555 already in use
- Gesture server not running

**Solutions:**
```bash
# Check if port is in use
netstat -an | find "5555"

# Kill process using port (if needed)
taskkill /PID <process_id> /F

# Verify ZMQ
pip install --upgrade pyzmq

# Check firewall
# Windows Defender Firewall → Allow app through → Python
```

#### "Camera not found"

**Solutions:**
1. Check webcam works: Open Camera app
2. Try different camera index in script:
   ```python
   cap = cv2.VideoCapture(1)  # Try 1 instead of 0
   ```
3. Restart Python
4. Restart computer

#### Low FPS (< 20)

**Solutions:**
```python
# In gesture_recognizer.py, reduce resolution:
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)   # Down from 1280
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)  # Down from 720

# Or use lite MediaPipe model (requires code change)
```

### Unity Issues

#### "ZeroMQ not found"

**Solution:**
1. Download ZeroMQ binaries
2. Extract to `Assets/Plugins/ZeroMQ/`
3. Reimport in Unity: Assets → Reimport All

#### "GestureInput not connecting"

**Debugging:**
```csharp
// Add to GestureInput.cs Start():
Debug.Log($"Attempting connection to port 5555...");
Debug.Log($"Connected: {isConnected}");
```

Check Unity console for connection messages.

#### Scene not responding to gestures

**Checklist:**
- [ ] Gesture server is running
- [ ] "Connected to Gesture" message in Unity console
- [ ] GestureInput.Instance is set
- [ ] PlayerController has WeaponManager component
- [ ] Hand is visible to webcam
- [ ] Good lighting conditions

#### Objects not moving

**Check:**
1. PlayerController is on Player
2. Rigidbody is not kinematic
3. Constraints aren't preventing movement
4. FixedUpdate is being called

## 🔍 Testing & Validation

### Test Gesture Recognition

```bash
python GestureRecognition/test_gestures.py
```

This will:
- Show live camera feed
- Detect your gestures
- Display statistics
- Count gesture frequency

### Test Game Connection

In Unity:
1. Create a simple test scene
2. Add GestureInput only
3. Add this debug script:

```csharp
public class GestureDebug : MonoBehaviour
{
    void Update()
    {
        var gesture = GestureInput.Instance.GetCurrentGesture();
        var confidence = GestureInput.Instance.GetGestureConfidence();
        Debug.Log($"{gesture} - {confidence:F2}");
    }
}
```

Watch console while making gestures.

## 📊 Performance Optimization

### For Smooth Gameplay

**Gesture Recognition:**
- Resolution: 1280x720 @ 30 FPS (target)
- If slow, reduce to 960x540
- Ensure good lighting (no shadows)

**Game Engine:**
- Target 60 FPS in Unity
- Max ~30 enemies for stability
- Use object pooling for bullets
- Reduce draw calls

**Network:**
- ZMQ already optimized for low latency
- Gesture data is small (~100 bytes)
- Runs at ~30ms latency

## 🎯 Validation Checklist

Before playing:
- [ ] Python virtual environment activated
- [ ] All dependencies installed
- [ ] Gesture server running without errors
- [ ] Webcam visible in server window
- [ ] Gestures detected (check console)
- [ ] Unity scene set up correctly
- [ ] All scripts in Assets/Scripts/
- [ ] Player has Rigidbody (not kinematic)
- [ ] Camera follows player
- [ ] UI elements visible

## 🆘 Emergency Troubleshooting

### Nothing works - Start fresh:

```bash
# Stop everything (Ctrl+C in terminals)

# Python reset
rmdir /s venv
python -m venv venv
venv\Scripts\activate
pip install -r Requirements/requirements.txt

# Start over
python GestureRecognition/gesture_recognizer.py
# In Unity: File → New Scene → Start fresh
```

### Port conflicts:

```bash
# Find what's using port 5555
netstat -ano | find "5555"

# Kill it
taskkill /PID <pid> /F

# Or use different port in gesture_recognizer.py
# Change: self.socket.bind(f"tcp://127.0.0.1:5556")
# And in GestureInput.cs: Connect("tcp://127.0.0.1:5556")
```

### ZMQ installation fails:

```bash
# Update pip first
python -m pip install --upgrade pip

# Try alternative install
pip install pyzmq --upgrade

# Or use prebuilt wheels
pip install --only-binary :all: pyzmq
```

## 📞 Getting Help

If you're stuck:

1. **Check console output:**
   - Python: Look for error messages
   - Unity: Check Debug console
   - Windows: Check Event Viewer

2. **Verify requirements:**
   - `pip list` - Check installed packages
   - Camera test - Open Camera app
   - Port test - `netstat -an`

3. **Reset and retry:**
   - Restart Python
   - Restart Unity
   - Restart computer

4. **Check documentation:**
   - README.md - Full guide
   - QUICKSTART.md - Quick setup
   - CUSTOMIZATION.md - Advanced options

## ✅ Success Indicators

When everything works:
- ✅ Gesture server shows FPS counter
- ✅ Webcam feed is visible
- ✅ Gestures appear in console
- ✅ Unity connects to server
- ✅ Hand movements control player
- ✅ Weapons fire when pinching
- ✅ Enemies patrol and attack
- ✅ UI updates in real-time

---

**You're ready to play!** 🎮👋

Follow the QUICKSTART.md for the fastest path to gameplay.
