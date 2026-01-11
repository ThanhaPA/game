using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Manages weapons, recoil, bullet spread, and ammunition.
/// </summary>
public class WeaponManager : MonoBehaviour
{
    [System.Serializable]
    public class WeaponStats
    {
        public string weaponName;
        public int ammo;
        public int magCapacity;
        public float fireRate;
        public float damage;
        public float recoilForce;
        public float bulletSpread;
        public float range;
        public GameObject prefab;
    }

    [SerializeField] private List<WeaponStats> weapons = new List<WeaponStats>();
    [SerializeField] private int currentWeaponIndex = 0;
    [SerializeField] private Transform firePoint;
    [SerializeField] private GameObject bulletPrefab;
    [SerializeField] private ParticleSystem muzzleFlash;
    
    private float lastFireTime = 0f;
    private int currentMagAmmo;
    private Rigidbody rb;
    private Camera mainCamera;

    private void Start()
    {
        rb = GetComponent<Rigidbody>();
        mainCamera = Camera.main;

        if (weapons.Count > 0)
        {
            currentMagAmmo = weapons[currentWeaponIndex].magCapacity;
        }
    }

    public void Fire()
    {
        if (weapons.Count == 0) return;

        WeaponStats currentWeapon = weapons[currentWeaponIndex];
        float timeSinceLastShot = Time.time - lastFireTime;

        if (timeSinceLastShot < 1f / currentWeapon.fireRate || currentMagAmmo <= 0)
            return;

        // Fire bullet
        Vector3 fireDirection = GetAimDirection();
        ApplyBulletSpread(ref fireDirection, currentWeapon.bulletSpread);
        
        InstantiateBullet(firePoint.position, fireDirection, currentWeapon.damage);

        // Apply recoil
        ApplyRecoil(fireDirection, currentWeapon.recoilForce);

        // Visual effects
        if (muzzleFlash != null)
        {
            muzzleFlash.Play();
        }

        // Audio (add your audio code here)

        currentMagAmmo--;
        lastFireTime = Time.time;

        Debug.Log($"Fired {currentWeapon.weaponName}. Ammo: {currentMagAmmo}/{currentWeapon.magCapacity}");
    }

    public void Reload()
    {
        if (weapons.Count == 0) return;

        WeaponStats currentWeapon = weapons[currentWeaponIndex];
        
        if (currentMagAmmo == currentWeapon.magCapacity)
            return; // Already full

        currentMagAmmo = currentWeapon.magCapacity;
        Debug.Log($"Reloaded {currentWeapon.weaponName}");
    }

    public void SelectNextWeapon()
    {
        currentWeaponIndex = (currentWeaponIndex + 1) % weapons.Count;
        currentMagAmmo = weapons[currentWeaponIndex].magCapacity;
        Debug.Log($"Switched to {weapons[currentWeaponIndex].weaponName}");
    }

    public void SelectPreviousWeapon()
    {
        currentWeaponIndex--;
        if (currentWeaponIndex < 0) currentWeaponIndex = weapons.Count - 1;
        currentMagAmmo = weapons[currentWeaponIndex].magCapacity;
        Debug.Log($"Switched to {weapons[currentWeaponIndex].weaponName}");
    }

    private Vector3 GetAimDirection()
    {
        // Get direction from camera (player aim direction)
        return mainCamera.transform.forward;
    }

    private void ApplyBulletSpread(ref Vector3 direction, float spread)
    {
        // Add random spread to bullet
        float randomX = Random.Range(-spread, spread);
        float randomY = Random.Range(-spread, spread);
        float randomZ = Random.Range(-spread, spread);

        direction = (direction + new Vector3(randomX, randomY, randomZ)).normalized;
    }

    private void InstantiateBullet(Vector3 position, Vector3 direction, float damage)
    {
        GameObject bullet = Instantiate(bulletPrefab, position, Quaternion.identity);
        Bullet bulletScript = bullet.GetComponent<Bullet>();
        
        if (bulletScript != null)
        {
            bulletScript.Initialize(direction, weapons[currentWeaponIndex].range, damage);
        }

        Rigidbody bulletRb = bullet.GetComponent<Rigidbody>();
        if (bulletRb != null)
        {
            bulletRb.velocity = direction * 50f; // Bullet speed
        }
    }

    private void ApplyRecoil(Vector3 fireDirection, float recoilForce)
    {
        if (rb == null) return;

        // Apply recoil as upward and backward force
        Vector3 recoilDirection = -fireDirection + Vector3.up * 0.3f;
        rb.AddForce(recoilDirection * recoilForce, ForceMode.Impulse);
    }

    public int GetCurrentAmmo() => currentMagAmmo;
    public int GetMagCapacity() => weapons[currentWeaponIndex].magCapacity;
    public string GetCurrentWeaponName() => weapons[currentWeaponIndex].weaponName;
    public float GetCurrentDamage() => weapons[currentWeaponIndex].damage;
}
