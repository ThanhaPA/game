import cv2

print("Testing all camera backends...")

backends = [
    ("CAP_ANY (default)", cv2.CAP_ANY),
    ("CAP_MSMF (Media Foundation)", cv2.CAP_MSMF),
    ("CAP_DSHOW (DirectShow)", cv2.CAP_DSHOW),
]

working_backend = None
working_index = None

for name, backend in backends:
    for idx in range(3):  # Test camera indices 0, 1, 2
        cap = cv2.VideoCapture(idx, backend)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"✓ {name} with index {idx}: WORKING!")
                working_backend = backend
                working_index = idx
                cap.release()
                break
            cap.release()
        else:
            print(f"✗ {name} with index {idx}: Not available")
    if working_backend:
        break

if working_backend is not None:
    print(f"\n✓ Found working camera: index={working_index}, backend={working_backend}")
    print("\nOpening camera window for 5 seconds...")
    cap = cv2.VideoCapture(working_index, working_backend)
    for _ in range(150):  # 5 seconds at 30fps
        ret, frame = cap.read()
        if ret:
            cv2.imshow("Camera Test - Press Q to close", frame)
            if cv2.waitKey(33) & 0xFF == ord('q'):
                break
    cap.release()
    cv2.destroyAllWindows()
else:
    print("\n✗ No working camera found!")
    print("\nPossible solutions:")
    print("1. Check if camera is connected")
    print("2. Check Windows Camera Privacy settings")
    print("3. Close other apps using the camera")
    print("4. Try: Settings > Privacy > Camera > Allow apps to access camera")
