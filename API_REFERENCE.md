# 📚 Complete API Reference & Developer Guide

## Python Gesture Recognition API

### `gesture_recognizer.py`

#### `GestureType` Enum
```python
class GestureType(Enum):
    IDLE = "idle"                      # No gesture detected
    MOVE_FORWARD = "move_forward"      # Open palm
    STOP = "stop"                      # Closed fist
    AIM = "aim"                        # Index pointing
    SHOOT = "shoot"                    # Thumb-index pinch
    RELOAD = "reload"                  # Two fingers raised
    WEAPON_CHANGE_LEFT = "weapon_left"     # Swipe left
    WEAPON_CHANGE_RIGHT = "weapon_right"   # Swipe right
```

#### `GestureData` Dataclass
```python
@dataclass
class GestureData:
    gesture_type: GestureType              # Detected gesture
    confidence: float                      # Confidence 0-1
    hand_positions: dict                   # Hand landmark positions
    timestamp: float                       # Unix timestamp
```

#### `GestureRecognizer` Class

**Constructor:**
```python
recognizer = GestureRecognizer(
    min_confidence=0.7,      # Confidence threshold
    smoothing_frames=3       # History for smoothing
)
```

**Key Methods:**

```python
# Main gesture recognition
gesture_data = recognizer.recognize_gesture(frame)
# Returns: GestureData object

# Draw landmarks on frame
frame = recognizer.draw_landmarks(frame, gesture_data)
# Returns: Frame with overlays

# Internal helper methods:
distance = recognizer.calculate_distance(point1, point2)
is_palm = recognizer.is_palm_open(hand_landmarks)
is_fist = recognizer.is_closed_fist(hand_landmarks)
is_pointing = recognizer.is_index_pointing(hand_landmarks)
is_pinch = recognizer.is_pinch(hand_landmarks)
are_two_up = recognizer.are_two_fingers_raised(hand_landmarks)
swipe = recognizer.detect_swipe(hand_landmarks_history)
```

#### `GestureServer` Class

**Constructor:**
```python
server = GestureServer(port=5555)
```

**Methods:**
```python
server.run()        # Start gesture recognition loop
server.stop()       # Stop the server

# Broadcasts gesture data as JSON:
{
    "gesture": "move_forward",
    "confidence": 0.85,
    "positions": {"wrist": {"x": 0.5, "y": 0.3, "z": 0.1}},
    "timestamp": 1234567890.123
}
```

## Unity C# API

### `GestureInput.cs`

**Enum:**
```csharp
public enum GestureType
{
    Idle,           // No gesture
    MoveForward,    // Open palm
    Stop,           // Closed fist
    Aim,            // Index pointing
    Shoot,          // Thumb-index pinch
    Reload,         // Two fingers
    WeaponLeft,     // Swipe left
    WeaponRight     // Swipe right
}
```

**Singleton Pattern:**
```csharp
GestureInput gestureInput = GestureInput.Instance;
```

**Methods:**
```csharp
// Get current gesture being performed
GestureType gesture = gestureInput.GetCurrentGesture();

// Get confidence of current gesture (0-1)
float confidence = gestureInput.GetGestureConfidence();

// Get hand position on screen (0-1, normalized)
Vector2 handPos = gestureInput.GetHandPosition();

// Check if connected to gesture server
bool connected = gestureInput.IsConnected();
```

### `PlayerController.cs`

**Public Methods:**
```csharp
// Take damage from attack
player.TakeDamage(float damage, Vector3 hitDirection);

// Heal player
player.Heal(float amount);

// Get player health
float health = player.GetHealth();
float maxHealth = player.GetMaxHealth();

// Check if aiming
bool aiming = player.IsAiming();
```

**Configuration:**
```csharp
[SerializeField] private MovementSettings movementSettings;
// moveSpeed: 5 m/s
// rotationSpeed: 360 deg/sec
// sprintMultiplier: 1.5x

[SerializeField] private CameraSettings cameraSettings;
// mouseXSensitivity: 2
// mouseYSensitivity: 2
// cameraDistance: 3 meters
// cameraHeight: 1.5 meters
```

### `WeaponManager.cs`

**Stats Class:**
```csharp
public class WeaponStats
{
    public string weaponName;           // Name
    public int ammo;                    // Current ammo
    public int magCapacity;             // Magazine size
    public float fireRate;              // Rounds/second
    public float damage;                // Damage per shot
    public float recoilForce;           // Recoil impulse
    public float bulletSpread;          // Spread degrees
    public float range;                 // Max range (meters)
}
```

**Methods:**
```csharp
// Fire current weapon
weaponManager.Fire();

// Reload magazine
weaponManager.Reload();

// Switch weapons
weaponManager.SelectNextWeapon();
weaponManager.SelectPreviousWeapon();

// Get weapon info
int ammo = weaponManager.GetCurrentAmmo();
int magCap = weaponManager.GetMagCapacity();
string name = weaponManager.GetCurrentWeaponName();
float dmg = weaponManager.GetCurrentDamage();
```

### `EnemyAI.cs`

**AI State:**
```csharp
public enum AIState
{
    Patrolling,    // Moving between waypoints
    Searching,     // Looking for player
    Chasing,       // Running toward player
    Fighting       // Shooting at player
}
```

**Configuration:**
```csharp
public class AISettings
{
    public float patrolSpeed = 3f;          // m/s
    public float chaseSpeed = 5f;           // m/s
    public float detectionRange = 20f;      // meters
    public float shootRange = 15f;          // meters
    public float reactionTime = 0.5f;       // seconds
    public float aimAccuracy = 0.8f;        // 0-1
}
```

**Interface (IDamageable):**
```csharp
public interface IDamageable
{
    void TakeDamage(float damage, Vector3 hitDirection);
}

// Implemented by: PlayerController, EnemyAI
```

### `GameManager.cs`

**Singleton:**
```csharp
GameManager gameManager = GameManager.Instance;
```

**Methods:**
```csharp
// Register enemy kill
gameManager.RegisterKill();

// Get game statistics
int kills = gameManager.GetKills();
float time = gameManager.GetGameTime();     // Seconds
int wave = gameManager.GetWaveNumber();
int enemies = gameManager.GetEnemyCount();
```

**Configuration:**
```csharp
public int initialEnemyCount = 10;         // Starting enemies
public Vector3 mapCenter = Vector3.zero;    // Map center
public float mapRadius = 50f;               // Map size
public float waveInterval = 30f;            // Seconds between waves
public float damageZoneRadius = 30f;        // Safe zone size
public float damageZoneIntensity = 1f;      // Damage per meter outside
```

### `LootItem.cs`

**Loot Types:**
```csharp
public enum LootType
{
    Gun,           // Weapon drop
    Ammo,          // Ammunition
    HealthKit      // Health restoration
}
```

**Properties:**
```csharp
public LootType GetLootType();              // Get item type
public string GetItemName();                // Get item name
public int GetQuantity();                   // Get quantity
```

### `InventoryManager.cs`

**Methods:**
```csharp
// Add items to inventory
inventory.AddWeapon(string weaponName);
inventory.AddAmmo(string weaponType, int amount);
inventory.AddConsumable(string itemName, int quantity);

// Get inventory contents
List<InventoryItem> weapons = inventory.GetWeapons();
List<InventoryItem> ammo = inventory.GetAmmunition();
List<InventoryItem> items = inventory.GetConsumables();
```

### `GameUI.cs`

**Connected to UI Elements:**
```csharp
[SerializeField] private Image gestureIndicator;    // Gesture color
[SerializeField] private Text gestureText;          // Gesture name
[SerializeField] private Image ammoDisplay;         // Ammo bar
[SerializeField] private Text ammoText;             // Ammo counter
[SerializeField] private Text weaponNameText;       // Weapon name
[SerializeField] private Image confidenceBar;       // Confidence meter
```

## Communication Protocol

### ZMQ Message Format

**Channel:** `tcp://127.0.0.1:5555` (PUB-SUB)

**Message Type:** JSON

**Example:**
```json
{
    "gesture": "move_forward",
    "confidence": 0.87,
    "positions": {
        "wrist": {
            "x": 0.45,
            "y": 0.32,
            "z": 0.1
        }
    },
    "timestamp": 1673456789.123
}
```

**Fields:**
- `gesture`: String, gesture name from GestureType
- `confidence`: Float 0-1, detection confidence
- `positions`: Dict, hand landmark positions (normalized 0-1)
- `timestamp`: Float, Unix timestamp

## Data Types & Ranges

### Confidence Values
```
0.0     - No hand detected
0.0-0.7 - Low confidence (ignored)
0.7+    - Valid gesture detection
1.0     - Highest confidence
```

### Hand Positions
```
x: 0.0 (left) to 1.0 (right)
y: 0.0 (top) to 1.0 (bottom)
z: 0.0 (near) to 1.0 (far)
```

### Damage Values
```
Player health:     0-100
Enemy health:      0-50
Weapon damage:     10-50 per shot
Healing:           10-50 per kit
Zone damage:       1 per meter outside
```

### Distance/Range
```
Detection range:   10-25 meters
Shoot range:       10-20 meters
Map radius:        30-100 meters
Camera distance:   2-5 meters
```

## Common Use Cases

### Example 1: Custom Gesture Detection

```python
# In gesture_recognizer.py
def is_thumbs_up(self, hand_landmarks):
    thumb_tip = hand_landmarks[4]
    index_pip = hand_landmarks[6]
    palm = hand_landmarks[9]
    
    thumb_up = thumb_tip.y < index_pip.y
    others_down = all([
        hand_landmarks[i].y > palm.y
        for i in [8, 12, 16, 20]
    ])
    
    return thumb_up and others_down
```

### Example 2: Custom Weapon

```csharp
// In WeaponManager.cs Start()
weapons.Add(new WeaponStats
{
    weaponName = "Sniper",
    ammo = 100,
    magCapacity = 5,
    fireRate = 1,           // 1 shot/sec
    damage = 100,           // One-shot kill
    recoilForce = 50,       // High recoil
    bulletSpread = 0.01f,   // Very accurate
    range = 500f            // Long range
});
```

### Example 3: Custom AI Behavior

```csharp
// In EnemyAI.cs
private void Fight()
{
    // Increased accuracy as wave progresses
    float waveBonus = GameManager.Instance.GetWaveNumber() * 0.05f;
    float accuracy = aiSettings.aimAccuracy + waveBonus;
    accuracy = Mathf.Min(accuracy, 0.95f);  // Cap at 0.95
    
    // More aggressive in later waves
    float baseReaction = aiSettings.reactionTime;
    reactionTimer -= (baseReaction - (waveBonus * 0.05f));
}
```

## Performance Considerations

### Gesture Recognition
- **CPU**: ~20-30% on mid-range CPU
- **Memory**: ~200MB for MediaPipe model
- **Latency**: 30-50ms per frame
- **FPS**: 25-30 at 1280x720

### Game Engine
- **Target FPS**: 60 (1280x720 resolution)
- **Memory**: 500-800MB with 30 enemies
- **CPU**: Scales with enemy count
- **GPU**: VRAM 2-4GB recommended

### Optimization Tips
```python
# Python: Reduce resolution
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 960)

# Unity: Use object pooling
BulletPool pool = GetComponent<BulletPool>();
Bullet bullet = pool.GetBullet();

# Reduce draw calls
StaticBatchingUtility.Combine();
```

---

**This API reference covers all major systems!** 🎯

For more details, see inline code comments or documentation files.
