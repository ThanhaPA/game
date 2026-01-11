# Unity Scene Setup Guide

This guide will help you set up your Unity scene for the gesture-controlled PUBG game.

## Step-by-Step Scene Configuration

### 1. Create Base Scene Structure

**Hierarchy Organization:**
```
Scene
├── Player (with PlayerController, HealthSystem, WeaponManager, InventoryManager)
├── Camera (handled by PlayerController)
├── Enemies (empty GameObject - parent for spawned enemies)
├── Ground
├── Obstacles
├── Loot (empty GameObject - parent for loot items)
├── Canvas (UI)
└── GestureInput (singleton, separate from player)
├── GameManager
└── LootManager
```

### 2. Create Player GameObject

1. Create a Capsule in the scene (this will be your player character)
2. Name it "Player"
3. Add Components:
   - Rigidbody (Mass: 70, Constraints: Freeze Rotation)
   - Capsule Collider (Is Trigger: False, Center: 0, 0, 0)
   - Animator (create simple animation controller)

4. Create empty child GameObject "CameraHolder" under Player
   - Position: (0, 0.6, 0)
   - Add Camera component
   - Set as main camera

5. Create empty child GameObject "WeaponHolder" under CameraHolder
   - Position: (0.3, -0.2, 0.5)
   - This will hold weapon models (optional visuals)

6. Add Scripts to Player:
   ```
   - PlayerController.cs
   - HealthSystem.cs
   - WeaponManager.cs
   - InventoryManager.cs
   ```

7. Configure PlayerController in Inspector:
   ```
   Movement Settings:
   - moveSpeed: 5
   - rotationSpeed: 360
   - sprintMultiplier: 1.5

   Camera Settings:
   - mouseXSensitivity: 2
   - mouseYSensitivity: 2
   - cameraDistance: 3
   - cameraHeight: 1.5
   
   Assignments:
   - rb: [Drag Player's Rigidbody]
   - animator: [Drag Animator]
   - cameraHolder: [Drag CameraHolder GameObject]
   - weaponHolder: [Drag WeaponHolder GameObject]
   ```

### 3. Setup Enemy Prefab

1. Create new Prefab "Enemy"
   - Create Capsule
   - Name: "Enemy"
   - Position: (0, 0, 0)
   - Tag: "Enemy"

2. Add Components:
   - Rigidbody (Mass: 70, same constraints as player)
   - Capsule Collider
   - Animator (same controller as player or separate)

3. Create "WeaponHolder" child under Enemy
   - Position: (0.3, 0.6, 0.3)

4. Add Scripts:
   - EnemyAI.cs
   - WeaponManager.cs (clone and adjust)

5. Configure EnemyAI:
   ```
   AI Settings:
   - patrolSpeed: 3
   - chaseSpeed: 5
   - detectionRange: 20
   - shootRange: 15
   - reactionTime: 0.5
   - aimAccuracy: 0.8
   ```

6. Save as Prefab to Assets/Prefabs/Enemy.prefab

### 4. Setup Bullet Prefab

1. Create Sphere
   - Name: "Bullet"
   - Scale: (0.1, 0.1, 0.5)
   - Material: Bright color (e.g., yellow)

2. Add Components:
   - Rigidbody (Mass: 0.1, Gravity: Off)
   - Sphere Collider (Is Trigger: True, Radius: 0.1)
   - TrailRenderer (optional, for visual effect)

3. Add Bullet.cs script

4. Save as Prefab to Assets/Prefabs/Bullet.prefab

### 5. Setup Loot Prefab

1. Create Cube
   - Name: "LootItem"
   - Scale: (0.3, 0.3, 0.3)
   - Material: Gold/Orange color

2. Add Components:
   - Rigidbody (Is Kinematic: True)
   - Box Collider (Is Trigger: True)

3. Add LootItem.cs script

4. Configure LootItem in Inspector:
   ```
   - lootType: Gun/Ammo/HealthKit
   - itemName: "AR15" or "Ammo" or "HealthKit"
   - quantity: 30/25
   - rotationSpeed: 50
   - bobSpeed: 2
   ```

5. Save as Prefab to Assets/Prefabs/LootItem.prefab

### 6. Create Canvas & UI

1. Create Canvas (Right-click in Hierarchy → UI → Canvas)

2. Add UI Elements:
   ```
   Canvas
   ├── GestureDisplay (Panel)
   │   ├── GestureIndicator (Image - circular)
   │   └── GestureText (Text)
   ├── AmmoDisplay (Panel)
   │   ├── AmmoText (Text)
   │   ├── WeaponIcon (Image)
   │   └── WeaponNameText (Text)
   ├── HealthBar (Panel)
   │   ├── HealthFill (Image - green)
   │   └── HealthText (Text)
   ├── ConfidenceBar (Panel)
   │   └── ConfidenceFill (Image)
   └── DamageIndicator (Image - red transparent)
   ```

3. Configure each element anchors and positions in Inspector

4. Add GameUI.cs script to Canvas
5. Assign all UI elements in Inspector

### 7. Setup Game Manager

1. Create empty GameObject "GameManager"
2. Add GameManager.cs script
3. Configure in Inspector:
   ```
   - initialEnemyCount: 10
   - enemyPrefab: [Drag Enemy Prefab]
   - mapCenter: (0, 0, 0)
   - mapRadius: 50
   - waveInterval: 30
   - damageZoneRadius: 30
   - damageZoneIntensity: 1
   ```

### 8. Setup Loot Manager

1. Create empty GameObject "LootManager"
2. Add LootManager.cs script
3. Configure Loot Spawns:
   ```
   Add spawn locations in lootSpawns array:
   - spawnPosition: (x, y, z)
   - lootType: Gun/Ammo/HealthKit
   - itemName: "AR15", "Ammo", etc.
   - quantity: 30/25
   ```

### 9. Setup Gesture Input

1. Create empty GameObject "GestureInput" (NOT a child of player)
2. Add GestureInput.cs script
3. This will be a singleton, so it persists across scenes

### 10. Create Ground & Environment

1. Create large Plane for ground
   - Scale: (100, 1, 100)
   - Material: Green grass texture
   - Position: (0, -0.5, 0)
   - Tag: "Ground"

2. Create obstacles:
   - Cubes for buildings
   - Add Box Colliders
   - Position around map

3. Add boundary walls (optional):
   - Create invisible cubes at map edges
   - Use colliders to keep players in bounds

### 11. Animation Setup (Optional)

1. Create simple AnimatorController
   - States: Idle, Walking, Running, Aiming, Shooting
   - Parameters: Speed (float), IsAiming (bool), IsSprinting (bool)

2. Create Transitions:
   - Any State → Aiming (IsAiming == true)
   - Walking → Running (Speed > 3)
   - Any State → Idle (Speed == 0)

3. Assign to both Player and Enemy animators

### 12. Material & Visual Setup

1. Create Materials:
   - Ground: Green grass texture
   - Bullet: Yellow metallic
   - Loot: Gold/Orange
   - Enemy: Dark red/gray
   - Player: Blue/cyan

2. Assign materials to game objects

### 13. Testing Setup

1. **Play Test Mode:**
   - Press Play
   - Start gesture_recognizer.py in separate terminal
   - Make hand gestures to player
   - Watch console for gesture recognition and game events

2. **Debug Checks:**
   - Verify GestureInput is receiving data
   - Check PlayerController is responding to gestures
   - Confirm bullets are spawning and hitting
   - Verify enemies are patrolling and attacking

## Scene Configuration Checklist

- [ ] Player GameObject with all components
- [ ] Enemy Prefab created and configured
- [ ] Bullet Prefab created and configured
- [ ] Loot Prefab created and configured
- [ ] Canvas with all UI elements
- [ ] GameManager configured
- [ ] LootManager configured
- [ ] GestureInput singleton created
- [ ] Ground and obstacles in place
- [ ] Materials assigned
- [ ] Animator controller created
- [ ] All scripts attached and configured
- [ ] Tags assigned (Player, Enemy, Ground)

## Common Issues & Solutions

### No Gestures Detected
- Start gesture_recognizer.py BEFORE pressing Play
- Check console for "Connected to Gesture Recognition Server"
- Verify hand is visible to webcam

### Objects Not Moving
- Check Rigidbody constraints are correct
- Verify scripts are attached
- Confirm FixedUpdate is being called

### UI Not Updating
- Ensure all UI elements are assigned in GameUI
- Check Canvas is set to Screen Space - Overlay
- Verify HealthSystem is updating text

### Enemies Not Spawning
- Check Enemy prefab is assigned
- Verify spawn positions are valid
- Check enemy count is > 0

---

Now you're ready to play! Start the gesture recognition server and enjoy the game! 🎮
