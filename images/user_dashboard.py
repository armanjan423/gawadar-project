import cv2
import face_recognition
import os
import numpy as np
from datetime import datetime
import tkinter as tk
from tkinter import messagebox
import winsound
import threading
import time
from PIL import Image, ImageTk

# ---------------- CONFIGURATION ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, 'Attendance.csv')
IMAGES_PATH = os.path.join(BASE_DIR, 'Images')

# ---------------- ATTENDANCE LOGIC ----------------
def mark_attendance(name):
    now = datetime.now()
    date_str = now.strftime('%d-%m-%Y')
    time_str = now.strftime('%H:%M:%S')
    
    with open(CSV_PATH, 'r') as f:
        lines = f.readlines()
    
    already_marked = False
    for line in lines:
        if f"{name.upper()}" in line and date_str in line:
            already_marked = True
            break
            
    if not already_marked:
        with open(CSV_PATH, 'a') as f:
            f.write(f'\n{name.upper()},{time_str},{date_str}')
        return "SUCCESS"
    else:
        return "ALREADY"

# ---------------- POPUP NOTIFICATION ----------------
def show_notification(name, status):
    popup = tk.Toplevel()
    popup.title("Attendance Status")
    popup.geometry("350x120")
    popup.attributes("-topmost", True)
    
    bg = "#4CAF50" if status == "SUCCESS" else "#2196F3"
    popup.configure(bg=bg)
    
    msg = f"✅ {name}\nPresent Marked!" if status == "SUCCESS" else f"ℹ️ {name}\nAlready Marked Today"
    
    tk.Label(popup, text=msg, font=("Arial", 14, "bold"), fg="white", bg=bg, pady=20).pack(expand=True)
    
    # Sound
    if status == "SUCCESS":
        winsound.Beep(1000, 400)
    else:
        winsound.Beep(600, 200)

    # Auto close
    popup.after(3000, popup.destroy)

# ---------------- USER CAMERA INTERFACE ----------------
class UserCameraApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Attendance Camera")
        self.root.geometry("700x600")
        self.root.configure(bg="#000000")
        
        # Camera Feed
        self.video_label = tk.Label(root, bg="#000000")
        self.video_label.pack(expand=True, fill="both")

        # Load Faces
        self.known_encodings = []
        self.known_names = []
        self.load_encodings()

        self.running = True
        self.last_popup_time = {} # To avoid repeating popups instantly
        
        self.cap = cv2.VideoCapture(0)
        self.thread = threading.Thread(target=self.run_camera, daemon=True)
        self.thread.start()

    def load_encodings(self):
        for file in os.listdir(IMAGES_PATH):
            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                img = cv2.imread(os.path.join(IMAGES_PATH, file))
                rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                enc = face_recognition.face_encodings(rgb)
                if enc:
                    self.known_encodings.append(enc[0])
                    self.known_names.append(os.path.splitext(file)[0].upper())

    def run_camera(self):
        while self.running:
            ret, frame = self.cap.read()
            if not ret: break

            # Detection
            small_frame = cv2.resize(frame, (0,0), None, 0.25, 0.25)
            rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            face_locs = face_recognition.face_locations(rgb_small)
            face_encs = face_recognition.face_encodings(rgb_small, face_locs)

            for enc, loc in zip(face_encs, face_locs):
                face_dis = face_recognition.face_distance(self.known_encodings, enc)
                if len(face_dis) > 0:
                    best_match = np.argmin(face_dis)
                    if face_dis[best_match] < 0.5: # Threshold
                        name = self.known_names[best_match]
                        
                        # Trigger Attendance
                        now = time.time()
                        if name not in self.last_popup_time or (now - self.last_popup_time[name] > 10):
                            status = mark_attendance(name)
                            self.root.after(0, lambda n=name, s=status: show_notification(n, s))
                            self.last_popup_time[name] = now

                        # Draw Box
                        y1, x2, y2, x1 = [v*4 for v in loc]
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv2.putText(frame, name, (x1+6, y2-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

            # Display
            frame = cv2.flip(frame, 1)
            img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(img)
            img_tk = ImageTk.PhotoImage(image=img)
            
            self.video_label.imgtk = img_tk
            self.video_label.configure(image=img_tk)
            time.sleep(0.01)

    def close(self):
        self.running = False
        self.cap.release()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = UserCameraApp(root)
    root.mainloop()
