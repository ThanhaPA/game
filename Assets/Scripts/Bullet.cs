using UnityEngine;

/// <summary>
/// Represents a bullet in the game with damage, range, and lifetime.
/// </summary>
public class Bullet : MonoBehaviour
{
    private Vector3 direction;
    private float range;
    private float damage;
    private float travelDistance = 0f;
    private Vector3 spawnPosition;

    public void Initialize(Vector3 fireDirection, float maxRange, float bulletDamage)
    {
        direction = fireDirection.normalized;
        range = maxRange;
        damage = bulletDamage;
        spawnPosition = transform.position;
    }

    private void FixedUpdate()
    {
        // Move bullet
        Vector3 movement = direction * Time.fixedDeltaTime * 50f;
        transform.position += movement;
        travelDistance += movement.magnitude;

        // Rotate to face direction
        transform.rotation = Quaternion.LookRotation(direction);

        // Check if exceeded range
        if (travelDistance > range)
        {
            Destroy(gameObject);
        }

        // Raycasting for hitting enemies
        RaycastHit hit;
        if (Physics.Raycast(transform.position - direction * 0.5f, direction, out hit, 0.5f))
        {
            // Hit something
            IDamageable damageable = hit.collider.GetComponent<IDamageable>();
            if (damageable != null)
            {
                damageable.TakeDamage(damage, direction);
            }

            Destroy(gameObject);
        }
    }

    private void OnTriggerEnter(Collider collision)
    {
        if (collision.CompareTag("Enemy") || collision.CompareTag("Player"))
        {
            IDamageable damageable = collision.GetComponent<IDamageable>();
            if (damageable != null)
            {
                damageable.TakeDamage(damage, direction);
            }
            Destroy(gameObject);
        }
    }
}
