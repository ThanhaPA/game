using UnityEngine;
using ZeroMQ;
using System;
using Newtonsoft.Json;
using System.Collections.Generic;

/// <summary>
/// Receives gesture data from Python gesture recognition server via ZMQ.
/// Provides real-time gesture input to the game.
/// </summary>
public class GestureInput : MonoBehaviour
{
    [System.Serializable]
    public class GestureMessage
    {
        public string gesture;
        public float confidence;
        public Dictionary<string, object> positions;
        public double timestamp;
    }

    public enum GestureType
    {
        Idle,
        MoveForward,
        Stop,
        Aim,
        Shoot,
        Reload,
        WeaponLeft,
        WeaponRight
    }

    private ZSocket subscriber;
    private GestureMessage lastGesture;
    private GestureType currentGesture = GestureType.Idle;
    private float gestureConfidence = 0f;
    private Vector2 handPosition = Vector2.zero;
    private bool isConnected = false;
    
    public static GestureInput Instance { get; private set; }
    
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
        ConnectToGestureServer();
    }

    private void ConnectToGestureServer()
    {
        try
        {
            ZContext context = new ZContext();
            subscriber = new ZSocket(context, ZSocketType.SUB);
            subscriber.Connect("tcp://127.0.0.1:5555");
            subscriber.Subscribe("");
            
            isConnected = true;
            Debug.Log("Connected to Gesture Recognition Server");
        }
        catch (Exception e)
        {
            Debug.LogError($"Failed to connect to gesture server: {e.Message}");
            isConnected = false;
        }
    }

    private void Update()
    {
        if (!isConnected) return;

        try
        {
            byte[] data = subscriber.ReceiveFrame(ZSocketFlags.DontWait);
            if (data != null)
            {
                string json = System.Text.Encoding.UTF8.GetString(data);
                lastGesture = JsonConvert.DeserializeObject<GestureMessage>(json);
                
                if (lastGesture != null)
                {
                    UpdateGestureState();
                }
            }
        }
        catch (ZException)
        {
            // No data available, skip
        }
        catch (Exception e)
        {
            Debug.LogError($"Error receiving gesture data: {e.Message}");
        }
    }

    private void UpdateGestureState()
    {
        gestureConfidence = lastGesture.confidence;
        
        // Map gesture string to enum
        currentGesture = lastGesture.gesture switch
        {
            "move_forward" => GestureType.MoveForward,
            "stop" => GestureType.Stop,
            "aim" => GestureType.Aim,
            "shoot" => GestureType.Shoot,
            "reload" => GestureType.Reload,
            "weapon_left" => GestureType.WeaponLeft,
            "weapon_right" => GestureType.WeaponRight,
            _ => GestureType.Idle
        };

        // Extract hand position if available
        if (lastGesture.positions != null && lastGesture.positions.ContainsKey("wrist"))
        {
            var wrist = lastGesture.positions["wrist"] as Newtonsoft.Json.Linq.JObject;
            if (wrist != null)
            {
                handPosition = new Vector2(
                    (float)(double)wrist["x"],
                    (float)(double)wrist["y"]
                );
            }
        }
    }

    public GestureType GetCurrentGesture() => currentGesture;
    public float GetGestureConfidence() => gestureConfidence;
    public Vector2 GetHandPosition() => handPosition;
    public bool IsConnected() => isConnected;

    private void OnDestroy()
    {
        if (subscriber != null)
        {
            subscriber.Close();
        }
    }
}
