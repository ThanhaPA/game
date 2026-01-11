using UnityEngine;

/// <summary>
/// Represents a loot item (gun, ammo, health kit) in the game world.
/// </summary>
public class LootItem : MonoBehaviour
{
    public enum LootType
    {
        Gun,
        Ammo,
        HealthKit
    }

    [SerializeField] private LootType lootType;
    [SerializeField] private string itemName;
    [SerializeField] private int quantity = 1;
    [SerializeField] private float rotationSpeed = 50f;
    [SerializeField] private float bobSpeed = 2f;
    [SerializeField] private float bobAmount = 0.3f;

    private Vector3 originalPosition;
    private Collider triggerCollider;

    private void Start()
    {
        originalPosition = transform.position;
        triggerCollider = GetComponent<Collider>();
        
        if (triggerCollider != null)
        {
            triggerCollider.isTrigger = true;
        }
    }

    private void Update()
    {
        // Rotate item
        transform.Rotate(Vector3.up, rotationSpeed * Time.deltaTime);

        // Bob up and down
        Vector3 newPos = originalPosition;
        newPos.y += Mathf.Sin(Time.time * bobSpeed) * bobAmount;
        transform.position = newPos;
    }

    private void OnTriggerEnter(Collider collision)
    {
        if (collision.CompareTag("Player"))
        {
            PlayerController player = collision.GetComponent<PlayerController>();
            InventoryManager inventory = collision.GetComponent<InventoryManager>();
            
            if (player != null && inventory != null)
            {
                ApplyLoot(player, inventory);
                Destroy(gameObject);
            }
        }
    }

    private void ApplyLoot(PlayerController player, InventoryManager inventory)
    {
        switch (lootType)
        {
            case LootType.Gun:
                inventory.AddWeapon(itemName);
                Debug.Log($"Picked up {itemName}");
                break;

            case LootType.Ammo:
                inventory.AddAmmo(itemName, quantity);
                Debug.Log($"Picked up {quantity} ammo for {itemName}");
                break;

            case LootType.HealthKit:
                player.Heal(quantity);
                Debug.Log($"Used health kit, restored {quantity} health");
                break;
        }
    }

    public LootType GetLootType() => lootType;
    public string GetItemName() => itemName;
    public int GetQuantity() => quantity;
}
