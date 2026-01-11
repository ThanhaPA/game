using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Manages game map loot spawning and inventory management.
/// </summary>
public class LootManager : MonoBehaviour
{
    [System.Serializable]
    public class LootSpawn
    {
        public Vector3 spawnPosition;
        public LootItem.LootType lootType;
        public string itemName;
        public int quantity;
    }

    [SerializeField] private GameObject lootItemPrefab;
    [SerializeField] private List<LootSpawn> lootSpawns = new List<LootSpawn>();
    [SerializeField] private float respawnTime = 30f;

    private List<LootItem> activeLoots = new List<LootItem>();

    private void Start()
    {
        SpawnAllLoot();
    }

    private void SpawnAllLoot()
    {
        foreach (LootSpawn spawn in lootSpawns)
        {
            SpawnLoot(spawn);
        }
    }

    private void SpawnLoot(LootSpawn spawn)
    {
        GameObject lootGO = Instantiate(lootItemPrefab, spawn.spawnPosition, Quaternion.identity);
        LootItem loot = lootGO.GetComponent<LootItem>();
        
        if (loot != null)
        {
            activeLoots.Add(loot);
        }
    }

    public void SpawnRandomLoot(Vector3 position)
    {
        // Spawn random loot at specific location (e.g., where enemy died)
        LootItem.LootType[] types = { LootItem.LootType.Ammo, LootItem.LootType.HealthKit };
        LootItem.LootType randomType = types[Random.Range(0, types.Length)];
        
        LootSpawn spawn = new LootSpawn
        {
            spawnPosition = position,
            lootType = randomType,
            itemName = randomType == LootItem.LootType.Ammo ? "AR15" : "HealthKit",
            quantity = randomType == LootItem.LootType.Ammo ? 30 : 25
        };

        SpawnLoot(spawn);
    }
}
