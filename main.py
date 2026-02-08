import psutil
import pyautogui
import time
import cv2
import webbrowser
import threading
from ultralytics import YOLO

# ====== CONFIG ======
blocked_apps = {"steam.exe", "tlauncher.exe"}  # aplikasi/game yang ditutup otomatis

WORK_MINUTES = 25
BREAK_MINUTES = 5
CHECK_INTERVAL = 5  # cek tiap 5 detik

HP_DETECT_THRESHOLD = 5  # detik (testing cepat)
VIDEO_URL = "skeleton.mp4"  # ganti Skeleton Skygrim

# ====== FUNCTION ======
def check_blocked_apps():
    for proc in psutil.process_iter(['name']):
        try:
            if proc.info['name'] in blocked_apps:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except psutil.TimeoutExpired:
                    proc.kill()
                return proc.info['name']
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return None

def show_warning(message):
    pyautogui.alert(text=message, title="🚫 STOP DISTRACTION!", button="OK")

def work_timer(minutes):
    seconds = minutes * 60
    start = time.time()
    while time.time() - start < seconds:
        app = check_blocked_apps()
        if app:
            show_warning(f"{app} TERTUTUP ,FOKUS GOBLOK ELU BLM KAYA!")
        time.sleep(CHECK_INTERVAL)

def break_timer(minutes):
    seconds = minutes * 60
    show_warning(f"Break time! {minutes} menit santai dulu 🙂")
    start = time.time()
    while time.time() - start < seconds:
        time.sleep(CHECK_INTERVAL)
    show_warning("Waktunya fokus lagi! 🚀")

# ====== WEBCAM HP DETECTION ======
def webcam_hp_detection():
    hp_visible_start = None
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Webcam tidak ditemukan!")
        return

    model = YOLO("yolov5s.pt")  # pretrained YOLOv5

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        results = model(frame)
        hp_detected = False

        # cek prediksi
        for result in results:
            for box in result.boxes:
                class_id = int(box.cls[0])
                if class_id == 67:  # COCO class 67 = cell phone
                    hp_detected = True
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0,0,255), 2)
                    cv2.putText(frame, "HP detected", (x1, y1-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,0,255), 2)

        # cek durasi HP terlihat
        if hp_detected:
            if hp_visible_start is None:
                hp_visible_start = time.time()
            elapsed = time.time() - hp_visible_start
            if elapsed >= HP_DETECT_THRESHOLD:
                show_warning("Doomscrolling detected! FOKUS GOBLOK ELU BLM KAYA!")
                webbrowser.open(VIDEO_URL)
                hp_visible_start = None
        else:
            hp_visible_start = None

        cv2.imshow("HP Doomscroll Detection", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

# ====== MAIN LOOP ======
def main_loop():
    print("Safe Mode + HP Doomscroll Detection berjalan...")
    print("Tekan Ctrl + C untuk keluar")

    webcam_thread = threading.Thread(target=webcam_hp_detection, daemon=True)
    webcam_thread.start()

    try:
        while True:
            work_timer(WORK_MINUTES)
            break_timer(BREAK_MINUTES)
    except KeyboardInterrupt:
        print("\nProgram dihentikan. Good job sudah fokus 💪")

if __name__ == "__main__":
    main_loop()