using UnityEngine;

/// <summary>
/// Weapon configuration scriptable object for easy weapon customization.
/// </summary>
[CreateAssetMenu(fileName = "Weapon", menuName = "ScriptableObjects/Weapon")]
public class WeaponConfig : ScriptableObject
{
    public string weaponName;
    public int maxAmmo;
    public int magCapacity;
    public float fireRate;      // Rounds per second
    public float damage;
    public float recoilForce;
    public float bulletSpread;  // In degrees
    public float range;         // In meters
    public float reloadTime;    // In seconds
    public AudioClip fireSound;
    public AudioClip reloadSound;
    public Sprite weaponIcon;
}
