using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// Manages player health, damage, and healing.
/// Updates UI health bar.
/// </summary>
public class HealthSystem : MonoBehaviour
{
    [SerializeField] private Image healthBar;
    [SerializeField] private Text healthText;
    [SerializeField] private CanvasGroup damageIndicator;
    [SerializeField] private float damageFlashDuration = 0.2f;

    private float currentHealth = 100f;
    private float maxHealth = 100f;
    private float lastDamageTime = 0f;

    public void UpdateHealth(float health, float max)
    {
        currentHealth = health;
        maxHealth = max;

        if (healthBar != null)
        {
            healthBar.fillAmount = currentHealth / maxHealth;
        }

        if (healthText != null)
        {
            healthText.text = $"Health: {currentHealth:F0}/{maxHealth:F0}";
        }

        lastDamageTime = Time.time;
        if (damageIndicator != null)
        {
            damageIndicator.alpha = 0.5f;
        }
    }

    private void Update()
    {
        // Fade damage indicator
        if (damageIndicator != null && Time.time - lastDamageTime > damageFlashDuration)
        {
            damageIndicator.alpha = Mathf.Max(0, damageIndicator.alpha - Time.deltaTime);
        }
    }

    public float GetHealth() => currentHealth;
    public float GetMaxHealth() => maxHealth;
}
