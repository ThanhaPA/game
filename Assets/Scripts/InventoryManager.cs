using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Manages player inventory and item pickups.
/// </summary>
public class InventoryManager : MonoBehaviour
{
    [System.Serializable]
    public class InventoryItem
    {
        public string itemName;
        public int quantity;
        public LootItem.LootType type;
    }

    [SerializeField] private int maxWeapons = 3;
    private List<InventoryItem> weapons = new List<InventoryItem>();
    private List<InventoryItem> ammunition = new List<InventoryItem>();
    private List<InventoryItem> consumables = new List<InventoryItem>();

    public void AddWeapon(string weaponName)
    {
        if (weapons.Count >= maxWeapons)
        {
            Debug.Log("Weapon inventory full!");
            return;
        }

        InventoryItem weapon = weapons.Find(w => w.itemName == weaponName);
        if (weapon != null)
        {
            weapon.quantity++;
        }
        else
        {
            weapons.Add(new InventoryItem
            {
                itemName = weaponName,
                quantity = 1,
                type = LootItem.LootType.Gun
            });
        }

        Debug.Log($"Added weapon: {weaponName}");
    }

    public void AddAmmo(string weaponType, int amount)
    {
        InventoryItem ammo = ammunition.Find(a => a.itemName == weaponType);
        if (ammo != null)
        {
            ammo.quantity += amount;
        }
        else
        {
            ammunition.Add(new InventoryItem
            {
                itemName = weaponType,
                quantity = amount,
                type = LootItem.LootType.Ammo
            });
        }

        Debug.Log($"Added {amount} ammo for {weaponType}");
    }

    public void AddConsumable(string itemName, int quantity)
    {
        InventoryItem consumable = consumables.Find(c => c.itemName == itemName);
        if (consumable != null)
        {
            consumable.quantity += quantity;
        }
        else
        {
            consumables.Add(new InventoryItem
            {
                itemName = itemName,
                quantity = quantity,
                type = LootItem.LootType.HealthKit
            });
        }

        Debug.Log($"Added {quantity} {itemName}");
    }

    public List<InventoryItem> GetWeapons() => weapons;
    public List<InventoryItem> GetAmmunition() => ammunition;
    public List<InventoryItem> GetConsumables() => consumables;
}
