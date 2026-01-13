import cv2
import face_recognition
import numpy as np
import pandas as pd
import os
import time
from datetime import datetime
from flask import Flask, render_template, Response, request, jsonify, send_file

app = Flask(__name__)

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, 'images')
ATTENDANCE_FILE = os.path.join(BASE_DIR, 'Attendance.csv')

def initialize_files():
    if not os.path.exists(IMAGE_DIR):
        os.makedirs(IMAGE_DIR)
    if not os.path.exists(ATTENDANCE_FILE) or os.stat(ATTENDANCE_FILE).st_size < 10:
        pd.DataFrame(columns=['Name', 'Date', 'Time']).to_csv(ATTENDANCE_FILE, index=False)

initialize_files()

# Load known faces with HIGH ACCURACY
known_face_encodings = []
known_face_names = []

def load_known_faces():
    global known_face_encodings, known_face_names
    known_face_encodings = []
    known_face_names = []
    if not os.path.exists(IMAGE_DIR): return
    for filename in os.listdir(IMAGE_DIR):
        if filename.lower().endswith(('.jpg', '.png', '.jpeg')):
            image_path = os.path.join(IMAGE_DIR, filename)
            try:
                image = face_recognition.load_image_file(image_path)
                encodings = face_recognition.face_encodings(image, num_jitters=5)
                if encodings:
                    known_face_encodings.append(encodings[0])
                    known_face_names.append(os.path.splitext(filename)[0].strip().upper())
            except Exception as e:
                print(f"Error loading {filename}: {e}")

load_known_faces()

def mark_attendance(name):
    name = name.strip().upper()
    initialize_files()
    try:
        df = pd.read_csv(ATTENDANCE_FILE)
        df['Name'] = df['Name'].astype(str).str.strip().str.upper()
    except Exception:
        df = pd.DataFrame(columns=['Name', 'Date', 'Time'])

    now = datetime.now()
    date_str = now.strftime('%d-%m-%Y')
    time_str = now.strftime('%H:%M:%S')
    
    if not ((df['Name'] == name) & (df['Date'] == date_str)).any():
        new_entry = pd.DataFrame([[name, date_str, time_str]], columns=['Name', 'Date', 'Time'])
        df = pd.concat([df, new_entry], ignore_index=True)
        df.to_csv(ATTENDANCE_FILE, index=False)
        return True, "Success"
    return False, "Already Marked"

# State
camera_active = True
last_detection = {"name": "", "status": "", "time": 0}

class Camera:
    def __init__(self): self.video = None
    def start(self):
        if self.video is None or not self.video.isOpened():
            self.video = cv2.VideoCapture(0)
            if not self.video.isOpened(): self.video = cv2.VideoCapture(1)
        return self.video.isOpened()
    def stop(self):
        if self.video is not None and self.video.isOpened():
            self.video.release()
            self.video = None
    def get_frame(self):
        if self.video is None or not self.video.isOpened(): return None
        success, frame = self.video.read()
        return frame if success else None

camera = Camera()

def generate_frames():
    global camera_active, last_detection
    while True:
        if not camera_active:
            offline_frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(offline_frame, "SYSTEM OFFLINE", (180, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            ret, buffer = cv2.imencode('.jpg', offline_frame)
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            time.sleep(1)
            continue

        if camera.video is None: camera.start()
        frame = camera.get_frame()
        if frame is None:
            time.sleep(0.1)
            continue

        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
        face_landmarks_list = face_recognition.face_landmarks(rgb_small_frame, face_locations)

        for face_encoding, face_location, landmarks in zip(face_encodings, face_locations, face_landmarks_list):
            name = "Unknown"
            if len(known_face_encodings) > 0:
                matches = face_recognition.compare_faces(known_face_encodings, face_encoding, tolerance=0.45)
                face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
                best_idx = np.argmin(face_distances)
                if matches[best_idx] and face_distances[best_idx] < 0.45:
                    name = known_face_names[best_idx]
                    cur_t = time.time()
                    
                    # Manage Popups: Fresh scan or debounce for ALREADY status
                    if last_detection["name"] != name or (cur_t - last_detection["time"] > 10):
                        success, _ = mark_attendance(name)
                        if success:
                            last_detection = {"name": name, "status": "SUCCESS", "time": cur_t}
                        else:
                            # USER REQUEST: Show "already present" popup if already marked
                            last_detection = {"name": name, "status": "ALREADY", "time": cur_t}

            # Draw Landmarks even for Unknown to show "Scanning" feel
            for feature in ['left_eye', 'right_eye', 'left_eyebrow', 'right_eyebrow']:
                for pt in landmarks[feature]:
                    cv2.circle(frame, (pt[0]*4, pt[1]*4), 1, (0, 255, 255), -1)

            # Draw Box ONLY for registered users
            if name != "Unknown":
                top, right, bottom, left = [v * 4 for v in face_location]
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 88), 2)
                cv2.putText(frame, f"ID: {name}", (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 88), 2)
                cv2.putText(frame, "VERIFIED", (left, bottom + 25), cv2.FONT_HERSHEY_DUPLEX, 0.5, (0, 255, 88), 1)

        ret, buffer = cv2.imencode('.jpg', frame)
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

@app.route('/')
def index(): return render_template('user.html')
@app.route('/admin')
def admin(): return render_template('admin.html')
@app.route('/video_feed')
def video_feed(): return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/toggle_camera', methods=['POST'])
def toggle_camera():
    global camera_active
    status = request.json.get('status')
    if status == 'start': camera_active = True; camera.start()
    else: camera_active = False; camera.stop()
    return jsonify({"status": "success", "camera_active": camera_active})

@app.route('/get_camera_status')
def get_camera_status(): return jsonify({"status": "success", "camera_active": camera_active})

@app.route('/add_user', methods=['POST'])
def add_user():
    name = request.form.get('name', '').strip().upper()
    image = request.files.get('image')
    if name and image:
        image.save(os.path.join(IMAGE_DIR, f"{name}.jpg"))
        load_known_faces()
        return jsonify({"status": "success", "message": f"User {name} Added"})
    return jsonify({"status": "error", "message": "Invalid"})

@app.route('/remove_user', methods=['POST'])
def remove_user():
    name = request.json.get('name', '').strip().upper()
    removed = False
    for ext in ['.jpg', '.png', '.jpeg']:
        path = os.path.join(IMAGE_DIR, f"{name}{ext}")
        if os.path.exists(path): os.remove(path); removed = True
    if removed:
        load_known_faces()
        if os.path.exists(ATTENDANCE_FILE):
            df = pd.read_csv(ATTENDANCE_FILE); df['Name'] = df['Name'].astype(str).str.strip().str.upper()
            df = df[~((df['Name'] == name) & (df['Date'] == datetime.now().strftime('%d-%m-%Y')))]
            df.to_csv(ATTENDANCE_FILE, index=False)
        return jsonify({"status": "success", "message": f"User {name} Removed"})
    return jsonify({"status": "error", "message": "Not Found"})

@app.route('/list_users')
def list_users(): return jsonify({"users": known_face_names})
@app.route('/get_attendance')
def get_attendance():
    if os.path.exists(ATTENDANCE_FILE):
        try: return jsonify(pd.read_csv(ATTENDANCE_FILE).to_dict(orient='records'))
        except: pass
    return jsonify([])
@app.route('/download_attendance')
def download_attendance():
    if os.path.exists(ATTENDANCE_FILE): return send_file(ATTENDANCE_FILE, as_attachment=True)
    return "Error", 404
@app.route('/clear_attendance', methods=['POST'])
def clear_attendance():
    pd.DataFrame(columns=['Name', 'Date', 'Time']).to_csv(ATTENDANCE_FILE, index=False)
    return jsonify({"status": "success", "message": "Wiped"})

@app.route('/get_status')
def get_status():
    global last_detection
    res = last_detection.copy()
    if res["name"] != "": last_detection = {"name": "", "status": "", "time": 0}
    return jsonify(res)

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)
