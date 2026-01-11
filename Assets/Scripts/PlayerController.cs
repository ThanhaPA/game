using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Manages player character controller with gesture-based movement and actions.
/// Handles animation, movement, aiming, and action triggering.
/// </summary>
public class PlayerController : MonoBehaviour
{
    [System.Serializable]
    public class MovementSettings
    {
        public float moveSpeed = 5f;
        public float rotationSpeed = 360f;
        public float sprintMultiplier = 1.5f;
    }

    [System.Serializable]
    public class CameraSettings
    {
        public float mouseXSensitivity = 2f;
        public float mouseYSensitivity = 2f;
        public float minYAngle = -30f;
        public float maxYAngle = 60f;
        public Transform thirdPersonTarget;
        public float cameraDistance = 3f;
        public float cameraHeight = 1.5f;
    }

    [SerializeField] private MovementSettings movementSettings = new MovementSettings();
    [SerializeField] private CameraSettings cameraSettings = new CameraSettings();
    [SerializeField] private Rigidbody rb;
    [SerializeField] private Animator animator;
    [SerializeField] private Transform cameraHolder;
    [SerializeField] private Transform weaponHolder;
    
    private float currentHealth = 100f;
    private float maxHealth = 100f;
    private Vector3 moveDirection = Vector3.zero;
    private bool isAiming = false;
    private bool isSprinting = false;
    private float rotationX = 0f;
    private float rotationY = 0f;

    private WeaponManager weaponManager;
    private HealthSystem healthSystem;
    private GestureInput gestureInput;

    private void Start()
    {
        gestureInput = GestureInput.Instance;
        weaponManager = GetComponent<WeaponManager>();
        healthSystem = GetComponent<HealthSystem>();

        if (cameraSettings.thirdPersonTarget == null)
        {
            cameraSettings.thirdPersonTarget = transform;
        }

        currentHealth = maxHealth;
    }

    private void Update()
    {
        if (gestureInput == null || !gestureInput.IsConnected())
            return;

        HandleGestureInput();
        UpdateCamera();
        UpdateAnimations();
    }

    private void HandleGestureInput()
    {
        GestureInput.GestureType gesture = gestureInput.GetCurrentGesture();
        float confidence = gestureInput.GetGestureConfidence();

        if (confidence < 0.7f) // Low confidence, ignore
            return;

        switch (gesture)
        {
            case GestureInput.GestureType.MoveForward:
                moveDirection = transform.forward;
                isSprinting = false;
                break;

            case GestureInput.GestureType.Stop:
                moveDirection = Vector3.zero;
                isSprinting = false;
                break;

            case GestureInput.GestureType.Aim:
                isAiming = true;
                break;

            case GestureInput.GestureType.Shoot:
                if (weaponManager != null && isAiming)
                {
                    weaponManager.Fire();
                }
                isAiming = false;
                break;

            case GestureInput.GestureType.Reload:
                if (weaponManager != null)
                {
                    weaponManager.Reload();
                }
                break;

            case GestureInput.GestureType.WeaponLeft:
                if (weaponManager != null)
                {
                    weaponManager.SelectPreviousWeapon();
                }
                break;

            case GestureInput.GestureType.WeaponRight:
                if (weaponManager != null)
                {
                    weaponManager.SelectNextWeapon();
                }
                break;

            case GestureInput.GestureType.Idle:
            default:
                moveDirection = Vector3.zero;
                isAiming = false;
                break;
        }
    }

    private void UpdateCamera()
    {
        Vector2 handPos = gestureInput.GetHandPosition();
        
        // Map hand position to camera look direction
        // Hand X position controls horizontal rotation
        // Hand Y position controls vertical rotation
        rotationY += (handPos.x - 0.5f) * cameraSettings.mouseXSensitivity;
        rotationX -= (handPos.y - 0.5f) * cameraSettings.mouseYSensitivity;

        rotationX = Mathf.Clamp(rotationX, cameraSettings.minYAngle, cameraSettings.maxYAngle);

        // Apply rotation
        transform.rotation = Quaternion.Euler(0, rotationY, 0);
        if (cameraHolder != null)
        {
            cameraHolder.rotation = Quaternion.Euler(rotationX, rotationY, 0);
        }

        // Update third-person camera position
        if (cameraSettings.thirdPersonTarget != null)
        {
            Vector3 targetPos = cameraSettings.thirdPersonTarget.position;
            targetPos -= transform.forward * cameraSettings.cameraDistance;
            targetPos += Vector3.up * cameraSettings.cameraHeight;

            Camera.main.transform.position = Vector3.Lerp(
                Camera.main.transform.position,
                targetPos,
                Time.deltaTime * 5f
            );
        }
    }

    private void FixedUpdate()
    {
        if (rb != null && moveDirection != Vector3.zero)
        {
            float speed = movementSettings.moveSpeed * (isSprinting ? movementSettings.sprintMultiplier : 1f);
            rb.velocity = moveDirection * speed;
        }
        else if (rb != null)
        {
            rb.velocity = new Vector3(0, rb.velocity.y, 0);
        }
    }

    private void UpdateAnimations()
    {
        if (animator == null) return;

        float speed = moveDirection.magnitude;
        animator.SetFloat("Speed", speed);
        animator.SetBool("IsAiming", isAiming);
        animator.SetBool("IsSprinting", isSprinting);
    }

    public void TakeDamage(float damage, Vector3 hitDirection)
    {
        currentHealth -= damage;
        
        if (currentHealth <= 0)
        {
            Die();
        }

        if (healthSystem != null)
        {
            healthSystem.UpdateHealth(currentHealth, maxHealth);
        }
    }

    public void Heal(float amount)
    {
        currentHealth = Mathf.Min(currentHealth + amount, maxHealth);
        if (healthSystem != null)
        {
            healthSystem.UpdateHealth(currentHealth, maxHealth);
        }
    }

    private void Die()
    {
        Debug.Log("Player died!");
        gameObject.SetActive(false);
        // Trigger game over logic
    }

    public float GetHealth() => currentHealth;
    public float GetMaxHealth() => maxHealth;
    public bool IsAiming() => isAiming;
}
