using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Main game manager handling game logic, spawning, and game states.
/// </summary>
public class GameManager : MonoBehaviour
{
    public enum GameState
    {
        Menu,
        Playing,
        Paused,
        GameOver
    }

    [SerializeField] private int initialEnemyCount = 10;
    [SerializeField] private GameObject enemyPrefab;
    [SerializeField] private Vector3 mapCenter = Vector3.zero;
    [SerializeField] private float mapRadius = 50f;
    [SerializeField] private float waveInterval = 30f;
    [SerializeField] private float damageZoneRadius = 30f;
    [SerializeField] private float damageZoneIntensity = 1f;

    private GameState currentState = GameState.Menu;
    private List<EnemyAI> activeEnemies = new List<EnemyAI>();
    private int kills = 0;
    private float gameTime = 0f;
    private float nextWaveTime = 0f;
    private int waveNumber = 0;
    private PlayerController player;

    public static GameManager Instance { get; private set; }

    private void Awake()
    {
        if (Instance == null)
        {
            Instance = this;
        }
        else
        {
            Destroy(gameObject);
        }
    }

    private void Start()
    {
        player = FindObjectOfType<PlayerController>();
        currentState = GameState.Playing;
        
        SpawnInitialEnemies();
        nextWaveTime = Time.time + waveInterval;
    }

    private void Update()
    {
        if (currentState != GameState.Playing)
            return;

        gameTime += Time.deltaTime;

        // Check for new wave
        if (Time.time >= nextWaveTime)
        {
            SpawnEnemyWave();
            nextWaveTime = Time.time + waveInterval;
        }

        // Apply damage to players outside safe zone
        ApplySafeZoneDamage();

        // Clean up dead enemies
        activeEnemies.RemoveAll(e => e == null);

        // Check game over condition
        if (player != null && player.GetHealth() <= 0)
        {
            currentState = GameState.GameOver;
            EndGame();
        }
    }

    private void SpawnInitialEnemies()
    {
        for (int i = 0; i < initialEnemyCount; i++)
        {
            SpawnEnemy();
        }
    }

    private void SpawnEnemyWave()
    {
        waveNumber++;
        int enemiesToSpawn = Mathf.Min(initialEnemyCount + waveNumber, 30); // Max 30 enemies
        
        for (int i = 0; i < enemiesToSpawn; i++)
        {
            SpawnEnemy();
        }

        Debug.Log($"Wave {waveNumber} started with {enemiesToSpawn} enemies");
    }

    private void SpawnEnemy()
    {
        Vector3 spawnPos = GetRandomSpawnPoint();
        GameObject enemyGO = Instantiate(enemyPrefab, spawnPos, Quaternion.identity);
        EnemyAI enemy = enemyGO.GetComponent<EnemyAI>();
        
        if (enemy != null)
        {
            activeEnemies.Add(enemy);
        }
    }

    private Vector3 GetRandomSpawnPoint()
    {
        Vector3 randomDir = Random.insideUnitSphere * mapRadius;
        randomDir.y = 0;
        return mapCenter + randomDir;
    }

    private void ApplySafeZoneDamage()
    {
        if (player == null) return;

        float distanceFromCenter = Vector3.Distance(player.transform.position, mapCenter);
        
        if (distanceFromCenter > damageZoneRadius)
        {
            float excessDistance = distanceFromCenter - damageZoneRadius;
            float damage = excessDistance * damageZoneIntensity * Time.deltaTime;
            player.TakeDamage(damage, Vector3.zero);
        }
    }

    private void EndGame()
    {
        Debug.Log($"GAME OVER! Kills: {kills}, Time: {gameTime:F2}s, Enemies Defeated: {kills}");
        Time.timeScale = 0f; // Pause game
    }

    public void RegisterKill()
    {
        kills++;
        Debug.Log($"Kills: {kills}");
    }

    public int GetKills() => kills;
    public float GetGameTime() => gameTime;
    public int GetWaveNumber() => waveNumber;
    public int GetEnemyCount() => activeEnemies.Count;
}
