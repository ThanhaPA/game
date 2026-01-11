# Gesture-Controlled PUBG Battle Royale Game

A third-person battle royale shooting game controlled entirely through real-time hand gestures using MediaPipe and OpenCV, integrated with Unity.

## Features

✅ **Real-Time Gesture Recognition**
- Open palm → Move forward
- Closed fist → Stop
- Index finger pointing → Aim
- Thumb + index pinch → Shoot
- Two fingers raised → Reload
- Swipe left/right → Change weapon

✅ **Core Gameplay**
- Third-person camera system
- Weapon recoil and bullet spread
- Realistic health/damage system
- Enemy AI bots with combat logic
- Loot system (guns, ammo, health kits)
- Safe zone mechanic (shrinking zone with damage)
- Enemy waves with increasing difficulty

✅ **Advanced Mechanics**
- Real-time hand tracking with confidence scoring
- Smooth gesture filtering with history-based smoothing
- Low-latency ZMQ communication between Python and Unity
- Gesture feedback visualization
- Ammo counter and weapon display
- Damage indicator
- FPS counter in gesture recognition

## Project Structure

```
pubg/
├── GestureRecognition/
│   └── gesture_recognizer.py       # MediaPipe gesture detection server
├── Assets/
│   ├── Scripts/
│   │   ├── GestureInput.cs         # ZMQ client for gesture data
│   │   ├── PlayerController.cs     # Third-person movement & actions
│   │   ├── WeaponManager.cs        # Weapon, ammo, recoil mechanics
│   │   ├── Bullet.cs               # Bullet behavior & hit detection
│   │   ├── HealthSystem.cs         # Health bar & damage UI
│   │   ├── EnemyAI.cs              # Enemy behavior & combat
│   │   ├── LootItem.cs             # Loot spawning & pickup
│   │   ├── LootManager.cs          # Loot spawn management
│   │   ├── InventoryManager.cs     # Player inventory
│   │   ├── GameUI.cs               # HUD & UI updates
│   │   ├── GameManager.cs          # Game state & waves
│   │   └── IDamageable.cs          # Damage interface
│   ├── Prefabs/                    # Enemy, bullet, loot prefabs
│   ├── Materials/                  # Materials & textures
│   └── UI/                         # Canvas & UI panels
└── Requirements/
    └── requirements.txt            # Python dependencies
```

## Installation & Setup

### 1. Python Setup (Gesture Recognition)

```bash
# Navigate to the project directory
cd C:\Users\DELL\OneDrive\Desktop\pubg

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r Requirements/requirements.txt
```

### 2. Start Gesture Recognition Server

```bash
python GestureRecognition/gesture_recognizer.py
```

This will:
- Open your webcam
- Display real-time hand tracking with landmarks
- Recognize gestures and display them on screen
- Broadcast gesture data via ZMQ on port 5555
- Show FPS and gesture confidence

Keep this running while playing the game.

### 3. Unity Setup

1. **Create New 3D Scene** in Assets/
2. **Install Required Packages:**
   - Add `ZeroMQ` package via NuGet/Package Manager
   - Add `Newtonsoft.Json` for JSON parsing
   - TextMesh Pro (built-in)

3. **Scene Setup:**
   - Create Ground plane
   - Add PlayerController script to player GameObject
   - Add GestureInput as separate GameObject (singleton)
   - Create enemy prefab with EnemyAI, Rigidbody, Collider
   - Create bullet prefab
   - Create loot item prefab
   - Setup Canvas with UI elements

4. **Configuration:**
   - Assign weapon stats in WeaponManager
   - Set patrol points for enemy AI
   - Configure loot spawn locations
   - Adjust camera distance and sensitivity

## Gesture Mapping

| Gesture | Action | Confidence |
|---------|--------|------------|
| Open Palm | Move Forward | 0.85+ |
| Closed Fist | Stop | 0.95+ |
| Index Pointing | Aim | 0.85+ |
| Thumb-Index Pinch | Shoot | 0.90+ |
| Two Fingers Raised | Reload | 0.90+ |
| Swipe Left | Previous Weapon | 0.80+ |
| Swipe Right | Next Weapon | 0.80+ |

## Performance Optimization

### Gesture Recognition (Python)
- **Target:** 30 FPS @ 1280x720
- Mediapipe Lite model for real-time detection
- ZMQ PUB-SUB for non-blocking communication
- Gesture history filtering (3-frame smoothing)
- Cooldown between gesture changes (100ms)

### Game Engine (Unity)
- Object pooling for bullets
- Distance-based AI decision making
- Simplified enemy pathfinding
- UI update throttling
- Rigidbody caching

## Troubleshooting

### Gestures Not Recognized
1. Check lighting conditions (MediaPipe needs good lighting)
2. Ensure hand is fully visible to camera
3. Hold pose for 0.1-0.3 seconds
4. Check gesture confidence values in console

### High Latency
1. Reduce camera resolution in gesture_recognizer.py
2. Check ZMQ socket is non-blocking
3. Verify network connectivity (127.0.0.1)
4. Profile both applications for bottlenecks

### Connection Issues
1. Ensure gesture server is running first
2. Check port 5555 is not in use: `netstat -an | find "5555"`
3. Verify ZMQ installation: `python -c "import zmq"`
4. Check firewall settings

## Customization

### Add New Weapons
Edit `WeaponManager.cs`:
```csharp
new WeaponStats
{
    weaponName = "Sniper",
    ammo = 10,
    magCapacity = 5,
    fireRate = 1,
    damage = 50,
    recoilForce = 20,
    bulletSpread = 0.02f,
    range = 200
}
```

### Adjust Enemy Difficulty
Edit `EnemyAI.cs`:
```csharp
aiSettings.detectionRange = 25f;      // How far they see
aiSettings.shootRange = 20f;          // Optimal shooting distance
aiSettings.aimAccuracy = 0.85f;       // Accuracy (0-1)
aiSettings.reactionTime = 0.3f;       // Faster reaction
```

### Customize Gestures
Edit `gesture_recognizer.py`:
- Modify `is_palm_open()`, `is_closed_fist()`, etc.
- Adjust confidence thresholds
- Add new gesture detection methods
- Modify smoothing parameters

## Game Balance Settings

**Player:**
- Health: 100 HP
- Movement Speed: 5 m/s
- Sprint Multiplier: 1.5x

**Weapons:**
- AR-15: 30 damage, 600 RPM
- Pistol: 15 damage, 1000 RPM
- Shotgun: 50 damage, 60 RPM

**Safe Zone:**
- Shrinks over time
- Damage increases: 1 damage per meter outside zone
- Zone radius: 30m (adjustable)

**Enemies:**
- HP: 50
- Detection range: 20m
- Chase speed: 5 m/s
- Accuracy: 0.8 (tunable)

## Tips for Better Performance

1. **Gesture Recognition:**
   - Keep hand within frame
   - Ensure good lighting
   - Move hand smoothly
   - Maintain consistent pose duration

2. **Combat:**
   - Aim before shooting
   - Use cover against AI
   - Manage ammunition
   - Listen for enemy sounds

3. **Survival:**
   - Stay in safe zone
   - Collect loot
   - Avoid groups of enemies
   - Heal when possible

## Future Enhancements

- [ ] Multiplayer networking
- [ ] Voice chat integration
- [ ] More gesture types
- [ ] Dynamic map shrinking
- [ ] Leaderboard system
- [ ] Different game modes
- [ ] Advanced weapon customization
- [ ] Better enemy AI pathfinding
- [ ] Sound design improvements
- [ ] Procedural map generation

## System Requirements

**Hardware:**
- Webcam with 30 FPS capability
- GPU capable of running Unity 3D
- 8GB+ RAM recommended
- Processor: Intel i5 / Ryzen 5 or better

**Software:**
- Python 3.8+
- Unity 2021 LTS or newer
- Windows 10/11 (easily portable to Mac/Linux)

## Known Limitations

1. Single-player only (no multiplayer)
2. Hand tracking requires good lighting
3. Maximum ~30 enemies for stable 60 FPS
4. Gesture recognition needs clear hand view
5. ZMQ communication is localhost only

## License & Credits

This project combines:
- MediaPipe by Google
- OpenCV for computer vision
- ZeroMQ for message passing
- Unity game engine
- C# and Python

Feel free to modify and extend for your needs!

## Contact & Support

For issues or questions:
1. Check gesture recognition console for error messages
2. Review gesture confidence scores
3. Verify all dependencies are installed
4. Check Unity console for runtime errors

---

**Happy gaming! May your gestures be precise and your aim true! 🎮👋**
