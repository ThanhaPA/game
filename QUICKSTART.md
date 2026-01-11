# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Prerequisites
- Windows 10/11
- Python 3.8+
- Unity 2021 LTS or newer
- Webcam

## Installation

### 1. Python Gesture Recognition Setup

```bash
# Navigate to project
cd C:\Users\DELL\OneDrive\Desktop\pubg

# Create virtual environment
python -m venv venv

# Activate
venv\Scripts\activate

# Install dependencies
pip install -r Requirements/requirements.txt
```

### 2. Test Gesture Recognition

```bash
# Run test (make gestures in front of camera)
python GestureRecognition/test_gestures.py
```

You should see:
- Live camera feed with hand landmarks
- Gesture detection in real-time
- FPS counter
- Gesture statistics

### 3. Unity Project Setup

1. **Create New 3D Project** in Unity
2. **Install Packages:**
   - Window → TextMeshPro → Import TMP Essentials
   - Get ZeroMQ package (Asset Store or NuGet)
   - Get Newtonsoft.Json (via NuGet Manager)

3. **Copy Scripts to Assets/Scripts:**
   ```
   Copy all .cs files from pubg\Assets\Scripts\
   ```

4. **Create Scene:**
   - New → Scene
   - Save as "Game"

5. **Setup Scene** (See UNITY_SETUP.md for detailed steps)

### 4. Run the Game

**Terminal 1: Start Gesture Server**
```bash
cd C:\Users\DELL\OneDrive\Desktop\pubg
python GestureRecognition\gesture_recognizer.py
```

Wait for: `Gesture Recognition Server starting on port 5555`

**Terminal 2: Launch Unity**
- Press Play in Unity Editor

### 5. Play!

Make hand gestures:
- 👋 Open hand → Move forward
- ✊ Closed fist → Stop
- ☝️ Index up → Aim
- 🤏 Pinch → Shoot
- ✌️ Two fingers → Reload
- 👉 Swipe right → Next weapon
- 👈 Swipe left → Previous weapon

## Troubleshooting Quick Fixes

| Issue | Fix |
|-------|-----|
| "No module named 'mediapipe'" | `pip install mediapipe` |
| Gesture server won't start | Close other apps using port 5555 |
| No hand detected | Better lighting + move hand closer |
| Unity can't connect | Check gesture server is running first |
| Slow performance | Reduce camera resolution in gesture_recognizer.py |

## File Structure

```
pubg/
├── GestureRecognition/
│   ├── gesture_recognizer.py    ← Start here first!
│   └── test_gestures.py          ← Test your setup
├── Assets/Scripts/               ← Copy to Unity
├── Requirements/requirements.txt
├── README.md                      ← Full documentation
└── UNITY_SETUP.md                ← Detailed setup
```

## Next Steps

1. ✅ Run gesture_recognizer.py
2. ✅ Test with test_gestures.py
3. ✅ Setup Unity scene (follow UNITY_SETUP.md)
4. ✅ Play the game!

## Performance Tips

- **Best Lighting:** Natural light or bright room
- **Hand Position:** Keep within center 70% of camera view
- **Gesture Speed:** Make hand movements slowly and deliberately
- **Distance:** Sit 60-90cm from camera

## Need Help?

1. Check console output for errors
2. Verify all Python packages installed
3. Confirm gesture server is running
4. Check Unity console for connection errors
5. Read README.md for detailed info

---

**Let's go! Make some gestures and destroy! 🎮👋🔫**
