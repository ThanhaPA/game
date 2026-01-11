using UnityEngine;
using System.Collections;

/// <summary>
/// AI bot controller for enemy characters.
/// Handles patrolling, searching, aiming, and combat.
/// </summary>
public class EnemyAI : MonoBehaviour, IDamageable
{
    [System.Serializable]
    public class AISettings
    {
        public float patrolSpeed = 3f;
        public float chaseSpeed = 5f;
        public float detectionRange = 20f;
        public float shootRange = 15f;
        public float reactionTime = 0.5f;
        public float aimAccuracy = 0.8f;
    }

    [SerializeField] private AISettings aiSettings = new AISettings();
    [SerializeField] private Rigidbody rb;
    [SerializeField] private Animator animator;
    [SerializeField] private WeaponManager weaponManager;
    [SerializeField] private Transform[] patrolPoints;
    
    private float health = 50f;
    private float maxHealth = 50f;
    private Transform player;
    private PlayerController playerController;
    private bool hasDetectedPlayer = false;
    private float reactionTimer = 0f;
    private int currentPatrolIndex = 0;
    private float lastShotTime = 0f;

    public enum AIState
    {
        Patrolling,
        Searching,
        Chasing,
        Fighting
    }

    private AIState currentState = AIState.Patrolling;

    private void Start()
    {
        player = GameObject.FindGameObjectWithTag("Player")?.transform;
        playerController = player?.GetComponent<PlayerController>();
        
        if (patrolPoints.Length == 0)
        {
            // Create a simple patrol pattern if none set
            patrolPoints = new Transform[] { transform };
        }
    }

    private void Update()
    {
        if (player == null) return;

        float distanceToPlayer = Vector3.Distance(transform.position, player.position);
        
        // Update AI state based on player distance
        if (distanceToPlayer < aiSettings.detectionRange)
        {
            hasDetectedPlayer = true;
        }

        if (hasDetectedPlayer)
        {
            currentState = distanceToPlayer < aiSettings.shootRange ? AIState.Fighting : AIState.Chasing;
        }
        else
        {
            currentState = AIState.Patrolling;
        }

        // Execute current state behavior
        switch (currentState)
        {
            case AIState.Patrolling:
                Patrol();
                break;
            case AIState.Searching:
                Search();
                break;
            case AIState.Chasing:
                Chase();
                break;
            case AIState.Fighting:
                Fight();
                break;
        }

        UpdateAnimations();
    }

    private void Patrol()
    {
        if (patrolPoints.Length == 0) return;

        Transform targetPoint = patrolPoints[currentPatrolIndex];
        Vector3 directionToPoint = (targetPoint.position - transform.position).normalized;
        
        // Move towards patrol point
        if (rb != null)
        {
            rb.velocity = new Vector3(directionToPoint.x * aiSettings.patrolSpeed, rb.velocity.y, 
                                    directionToPoint.z * aiSettings.patrolSpeed);
        }

        // Rotate towards target
        transform.rotation = Quaternion.Lerp(transform.rotation, 
                                            Quaternion.LookRotation(directionToPoint), 
                                            Time.deltaTime * 2f);

        // Switch to next patrol point if reached
        if (Vector3.Distance(transform.position, targetPoint.position) < 1f)
        {
            currentPatrolIndex = (currentPatrolIndex + 1) % patrolPoints.Length;
        }
    }

    private void Search()
    {
        // Look around for player
        transform.Rotate(Vector3.up, 50f * Time.deltaTime);
        
        if (rb != null)
        {
            rb.velocity = new Vector3(0, rb.velocity.y, 0);
        }
    }

    private void Chase()
    {
        Vector3 directionToPlayer = (player.position - transform.position).normalized;
        
        // Move towards player
        if (rb != null)
        {
            rb.velocity = new Vector3(directionToPlayer.x * aiSettings.chaseSpeed, rb.velocity.y,
                                    directionToPlayer.z * aiSettings.chaseSpeed);
        }

        // Rotate towards player
        transform.rotation = Quaternion.Lerp(transform.rotation,
                                            Quaternion.LookRotation(directionToPlayer),
                                            Time.deltaTime * 3f);
    }

    private void Fight()
    {
        reactionTimer -= Time.deltaTime;
        
        Vector3 directionToPlayer = (player.position - transform.position).normalized;
        
        // Strafe while shooting
        Vector3 strafeDirection = Vector3.Cross(directionToPlayer, Vector3.up);
        if (Random.value > 0.5f) strafeDirection = -strafeDirection;
        
        if (rb != null)
        {
            rb.velocity = new Vector3(strafeDirection.x * aiSettings.patrolSpeed, rb.velocity.y,
                                    strafeDirection.z * aiSettings.patrolSpeed);
        }

        // Aim at player
        transform.rotation = Quaternion.Lerp(transform.rotation,
                                            Quaternion.LookRotation(directionToPlayer),
                                            Time.deltaTime * 4f);

        // Shoot with some inaccuracy
        if (reactionTimer <= 0 && weaponManager != null)
        {
            // Add aim offset based on accuracy setting
            float inaccuracy = 1f - aiSettings.aimAccuracy;
            
            reactionTimer = 1f / (weaponManager.GetCurrentDamage() / 10f); // Fire rate based on damage
            weaponManager.Fire();
        }
    }

    private void UpdateAnimations()
    {
        if (animator == null) return;

        float speed = rb.velocity.magnitude;
        animator.SetFloat("Speed", speed);
        animator.SetBool("IsAiming", currentState == AIState.Fighting);
    }

    public void TakeDamage(float damage, Vector3 hitDirection)
    {
        health -= damage;
        Debug.Log($"Enemy hit! Health: {health}");
        
        if (health <= 0)
        {
            Die();
        }
    }

    private void Die()
    {
        Debug.Log("Enemy died!");
        Destroy(gameObject);
    }

    public float GetHealth() => health;
}
