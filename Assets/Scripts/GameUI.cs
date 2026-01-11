using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// Manages game UI: gestures, ammo counter, health, minimap, etc.
/// </summary>
public class GameUI : MonoBehaviour
{
    [SerializeField] private Image gestureIndicator;
    [SerializeField] private Text gestureText;
    [SerializeField] private Image ammoDisplay;
    [SerializeField] private Text ammoText;
    [SerializeField] private Image weaponIcon;
    [SerializeField] private Text weaponNameText;
    [SerializeField] private CanvasGroup gestureConfidenceDisplay;
    [SerializeField] private Image confidenceBar;

    private WeaponManager weaponManager;
    private GestureInput gestureInput;
    private PlayerController playerController;

    private void Start()
    {
        weaponManager = FindObjectOfType<PlayerController>().GetComponent<WeaponManager>();
        gestureInput = GestureInput.Instance;
        playerController = FindObjectOfType<PlayerController>();
    }

    private void Update()
    {
        if (gestureInput == null || !gestureInput.IsConnected())
            return;

        UpdateGestureDisplay();
        UpdateWeaponDisplay();
        UpdateGestureConfidence();
    }

    private void UpdateGestureDisplay()
    {
        GestureInput.GestureType gesture = gestureInput.GetCurrentGesture();
        
        // Update gesture indicator color
        if (gestureIndicator != null)
        {
            gestureIndicator.color = gesture switch
            {
                GestureInput.GestureType.MoveForward => Color.green,
                GestureInput.GestureType.Stop => Color.red,
                GestureInput.GestureType.Aim => Color.yellow,
                GestureInput.GestureType.Shoot => Color.magenta,
                GestureInput.GestureType.Reload => Color.cyan,
                GestureInput.GestureType.WeaponLeft => new Color(1, 0.5f, 0),
                GestureInput.GestureType.WeaponRight => new Color(1, 0.5f, 0),
                _ => Color.gray
            };
        }

        // Update gesture text
        if (gestureText != null)
        {
            gestureText.text = $"Gesture: {gesture.ToString().ToUpper()}";
        }
    }

    private void UpdateWeaponDisplay()
    {
        if (weaponManager == null) return;

        if (ammoText != null)
        {
            int currentAmmo = weaponManager.GetCurrentAmmo();
            int magCapacity = weaponManager.GetMagCapacity();
            ammoText.text = $"{currentAmmo}/{magCapacity}";
            
            // Change color based on ammo level
            if (currentAmmo <= magCapacity * 0.25f)
            {
                ammoText.color = Color.red;
            }
            else if (currentAmmo <= magCapacity * 0.5f)
            {
                ammoText.color = Color.yellow;
            }
            else
            {
                ammoText.color = Color.green;
            }
        }

        if (weaponNameText != null)
        {
            weaponNameText.text = weaponManager.GetCurrentWeaponName();
        }
    }

    private void UpdateGestureConfidence()
    {
        float confidence = gestureInput.GetGestureConfidence();
        
        if (confidenceBar != null)
        {
            confidenceBar.fillAmount = confidence;
        }

        if (gestureConfidenceDisplay != null)
        {
            // Show confidence bar only when hand detected
            gestureConfidenceDisplay.alpha = confidence > 0.5f ? 1f : 0.3f;
        }
    }
}
