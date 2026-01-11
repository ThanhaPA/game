# Game Development & Customization Guide

## Gesture Recognition Customization

### Adjusting Gesture Sensitivity

Edit `GestureRecognition/gesture_config.py`:

```python
class GestureConfig:
    GESTURE_THRESHOLDS = {
        'move_forward': 0.85,    # Increase for stricter detection
        'stop': 0.95,
        'aim': 0.85,
        'shoot': 0.90,
        'reload': 0.90,
        'weapon_left': 0.80,
        'weapon_right': 0.80
    }
    
    DISTANCE_THRESHOLDS = {
        'pinch_distance': 0.05,     # Decrease for easier pinch
        'palm_spread': 0.1,         # Increase for larger palm
        'fist_closure': 0.15,       # Decrease for tighter fist
        'pointing_distance': 0.2    # Increase for more extension
    }
```

### Adding New Gestures

1. **Create detection method** in `gesture_recognizer.py`:
```python
def is_peace_sign(self, hand_landmarks):
    """Detect peace sign (two fingers up)."""
    index_tip = hand_landmarks[8]
    middle_tip = hand_landmarks[12]
    ring_tip = hand_landmarks[16]
    palm = hand_landmarks[9]
    
    index_up = index_tip.y < palm.y
    middle_up = middle_tip.y < palm.y
    ring_down = ring_tip.y > palm.y
    
    return index_up and middle_up and ring_down
```

2. **Add to gesture detection**:
```python
elif self.is_peace_sign(hand_landmarks):
    gesture = GestureType.PEACE_SIGN
    confidence = 0.85
```

3. **Add enum** in `GestureType`:
```python
class GestureType(Enum):
    PEACE_SIGN = "peace_sign"
```

4. **Handle in Unity** `PlayerController.cs`:
```csharp
case GestureInput.GestureType.PeaceSign:
    // Handle action
    break;
```

## Game Mechanics Customization

### Weapon Customization

Edit `Assets/Scripts/WeaponManager.cs`:

```csharp
new WeaponStats
{
    weaponName = "Plasma Rifle",
    ammo = 50,
    magCapacity = 20,
    fireRate = 800,          // RPM / 60
    damage = 35,
    recoilForce = 15,
    bulletSpread = 0.03f,
    range = 150f
}
```

**Weapon Balance Tips:**
- **Damage:** 10-50 (higher = one-shot potential)
- **Fire Rate:** 1-1000 RPM
- **Spread:** 0.01-0.1 (higher = less accurate)
- **Recoil:** 5-30 (higher = harder control)

### Enemy AI Tuning

Edit `Assets/Scripts/EnemyAI.cs`:

```csharp
aiSettings.detectionRange = 25f;      // How far they see
aiSettings.shootRange = 20f;          // Optimal distance
aiSettings.aimAccuracy = 0.9f;        // 0.5-1.0
aiSettings.patrolSpeed = 3.5f;
aiSettings.chaseSpeed = 6f;
```

**Difficulty Scaling:**
```csharp
// In GameManager.cs for waves
float difficulty = (waveNumber * 0.2f);  // Increase per wave
aiSettings.aimAccuracy += difficulty;
aiSettings.detectionRange += difficulty * 5f;
```

### Map & Zone Customization

Edit `Assets/Scripts/GameManager.cs`:

```csharp
[SerializeField] private float mapRadius = 50f;        // Map size
[SerializeField] private Vector3 mapCenter = Vector3.zero;
[SerializeField] private float damageZoneRadius = 30f; // Safe zone
[SerializeField] private float waveInterval = 30f;     // Wave timing
[SerializeField] private float damageZoneIntensity = 1f; // Damage rate
```

### Player Balance Tuning

Edit `Assets/Scripts/PlayerController.cs`:

```csharp
[SerializeField] private float moveSpeed = 5f;         // 3-8 m/s
[SerializeField] private float rotationSpeed = 360f;   // degrees/sec
[SerializeField] private float sprintMultiplier = 1.5f; // 1.2-2.0x
[SerializeField] private float maxHealth = 100f;       // Health points
```

## Visual Customization

### UI Styling

Edit `Assets/Scripts/GameUI.cs`:

```csharp
// Gesture indicator colors
gestureIndicator.color = gesture switch
{
    GestureInput.GestureType.MoveForward => new Color(0, 1, 0),  // Green
    GestureInput.GestureType.Stop => new Color(1, 0, 0),         // Red
    GestureInput.GestureType.Aim => new Color(1, 1, 0),          // Yellow
    // ... etc
};

// Health bar colors
Color healthColor = currentHealth / maxHealth switch
{
    > 0.75f => Color.green,
    > 0.5f => Color.yellow,
    > 0.25f => new Color(1, 0.5f, 0),  // Orange
    _ => Color.red
};
```

### Particle Effects

Create muzzle flashes and impacts:

```csharp
// In WeaponManager.cs
if (muzzleFlash != null)
{
    muzzleFlash.Play();
}

// Create impact effect
ParticleSystem impact = Instantiate(impactPrefab, hitPosition, Quaternion.identity);
impact.Play();
Destroy(impact.gameObject, 2f);
```

## Performance Optimization

### Gesture Recognition Optimization

In `gesture_recognizer.py`:

```python
# Reduce resolution for better FPS
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 960)  # Down from 1280
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)  # Down from 720

# Reduce detection confidence requirement
self.hands = self.mp_hands.Hands(
    min_detection_confidence=0.4,  # Lower = faster but less accurate
    min_tracking_confidence=0.4
)

# Use lite model for faster processing
# (requires different MediaPipe configuration)
```

### Game Performance Optimization

In Unity:

```csharp
// Object pooling for bullets
public class BulletPool : MonoBehaviour
{
    private Queue<Bullet> bulletPool = new Queue<Bullet>();
    private GameObject bulletPrefab;
    
    public Bullet GetBullet()
    {
        if (bulletPool.Count > 0)
            return bulletPool.Dequeue();
        return Instantiate(bulletPrefab).GetComponent<Bullet>();
    }
    
    public void ReturnBullet(Bullet bullet)
    {
        bullet.gameObject.SetActive(false);
        bulletPool.Enqueue(bullet);
    }
}

// Reduce update frequency for distant enemies
if (Vector3.Distance(transform.position, player.position) > 50f)
    return; // Skip update if too far
```

### Network Optimization (ZMQ)

```python
# In gesture_recognizer.py
# Send only when gesture changes, not every frame
if gesture != self.last_gesture:
    self.socket.send_json(gesture_json)
    self.last_gesture = gesture
```

## Advanced Features

### Custom Game Modes

```csharp
public enum GameMode
{
    BattleRoyale,
    WaveSurvival,
    ArenaDeathMatch,
    TimeAttack
}

// Adjust mechanics based on mode
switch (gameMode)
{
    case GameMode.BattleRoyale:
        // Full BR mechanics
        break;
    case GameMode.WaveSurvival:
        // Waves without zone
        damageZoneEnabled = false;
        break;
}
```

### Leaderboard System

```csharp
[System.Serializable]
public class LeaderboardEntry
{
    public string playerName;
    public int kills;
    public float survivalTime;
    public int score;
}

public class LeaderboardManager : MonoBehaviour
{
    public void SaveScore(LeaderboardEntry entry)
    {
        // Save to PlayerPrefs or server
        string json = JsonUtility.ToJson(entry);
        PlayerPrefs.SetString($"score_{entry.playerName}", json);
    }
}
```

### Gesture Recording & Playback

```python
# Record gestures for later analysis
import json

def record_gesture_session(duration=60):
    gestures = []
    end_time = time.time() + duration
    
    while time.time() < end_time:
        gesture_data = recognizer.recognize_gesture(frame)
        gestures.append({
            'gesture': gesture_data.gesture_type.value,
            'confidence': gesture_data.confidence,
            'time': gesture_data.timestamp
        })
    
    with open('gesture_recording.json', 'w') as f:
        json.dump(gestures, f)
```

## Testing & Debugging

### Debug Console Commands

```csharp
// In GameManager.cs, add debug commands
if (Input.GetKeyDown(KeyCode.K1))
{
    player.Heal(50);
}
if (Input.GetKeyDown(KeyCode.K2))
{
    SpawnEnemy();
}
if (Input.GetKeyDown(KeyCode.K3))
{
    player.TakeDamage(10, Vector3.forward);
}
```

### Gesture Visualization

```python
# Draw confidence threshold line
threshold_x = int(recognizer.min_confidence * w)
cv2.line(frame, (threshold_x, 0), (threshold_x, h), (255, 0, 0), 2)

# Draw detection zone
cv2.circle(frame, (w//2, h//2), int(w*0.3), (0, 255, 0), 1)
```

## Deployment Checklist

- [ ] Test all gestures in different lighting
- [ ] Verify enemy AI difficulty progression
- [ ] Balance weapon stats
- [ ] Optimize performance (target 60 FPS)
- [ ] Test health/damage system
- [ ] Verify loot drops
- [ ] Test zone mechanics
- [ ] Polish UI/visuals
- [ ] Add sound effects
- [ ] Create tutorial/help
- [ ] Performance profiling
- [ ] Final playtesting

---

This guide covers most customization needs. Experiment and have fun! 🎮
