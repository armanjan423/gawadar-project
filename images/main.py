#! python3.13
import cv2
import face_recognition
import os
import numpy as np
from datetime import datetime 
import sys
import winsound
import warnings

# Hide the annoying warnings to keep terminal clean
warnings.filterwarnings("ignore", category=UserWarning)

# 1. Setup paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)
CSV_PATH = os.path.join(BASE_DIR, 'Attendance.csv')
IMAGES_PATH = os.path.join(BASE_DIR, 'Images')

# 2. Python versions check
if sys.version_info.major == 3 and sys.version_info.minor == 14:
    print("ERROR: Please use Python 3.13")
    sys.exit(1)

# 3. Initialize CSV
if not os.path.exists(CSV_PATH) or os.path.getsize(CSV_PATH) == 0:
    with open(CSV_PATH, 'w') as f:
        f.write('Name,Time,Date')

# 4. Load images
images = []
classNames = []
if not os.path.exists(IMAGES_PATH):
    os.makedirs(IMAGES_PATH)

myList = os.listdir(IMAGES_PATH)
print("--------------------------------------------------")
print(f"Loading images from: {IMAGES_PATH}")

for cl in myList:
    curImg = cv2.imread(os.path.join(IMAGES_PATH, cl))
    if curImg is not None:
        images.append(curImg)
        classNames.append(os.path.splitext(cl)[0].upper())

def findEncodings(images):
    encodeList = []
    for img in images:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encodes = face_recognition.face_encodings(img)
        if len(encodes) > 0:
            encodeList.append(encodes[0])
    return encodeList

print("Encoding faces... please wait...")
encodeListKnown = findEncodings(images)
print(f"✅ Encoding Complete. Loaded {len(encodeListKnown)} faces.")
print("--------------------------------------------------")

def markAttendance(name):
    now = datetime.now()
    dateString = now.strftime('%d-%m-%Y')
    timeString = now.strftime('%H:%M:%S')
    
    # Read CSV to check
    with open(CSV_PATH, 'r') as f:
        lines = f.readlines()
    
    already_marked = False
    for line in lines:
        if f"{name.upper()}" in line and dateString in line:
            already_marked = True
            break
            
    if not already_marked:
        with open(CSV_PATH, 'a') as f:
            f.write(f'\n{name.upper()},{timeString},{dateString}')
        print(f"🎉 SUCCESS: Attendance saved for {name} at {timeString}!")
        winsound.Beep(1000, 500)
    else:
        # Still print this so the user knows it's working!
        print(f"👀 I see you, {name}! (Attendance already saved for today)")
    
    sys.stdout.flush()

# 5. Camera Start
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    cap = cv2.VideoCapture(1)

print("\n🚀 SYSTEM IS LIVE & SCANNING...")
print("Press 'q' on the camera window to exit.")

while True:
    success, img = cap.read()
    if not success: break
    
    imgS = cv2.resize(img, (0,0), None, 0.25, 0.25)
    imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)

    facesCurFrame = face_recognition.face_locations(imgS)
    encodesCurFrame = face_recognition.face_encodings(imgS, facesCurFrame)

    for encodeFace, faceLoc in zip(encodesCurFrame, facesCurFrame):
        matches = face_recognition.compare_faces(encodeListKnown, encodeFace)
        faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)

        if len(faceDis) > 0:
            matchIndex = np.argmin(faceDis)
            # Use a balanced threshold (0.5 is a good middle ground)
            # 0.45 was too strict, 0.6 is too loose.
            if matches[matchIndex] and faceDis[matchIndex] < 0.5:
                name = classNames[matchIndex]
                markAttendance(name)

                # Draw the green box ONLY for recognized students
                y1, x2, y2, x1 = faceLoc
                y1, x2, y2, x1 = y1*4, x2*4, y2*4, x1*4
                cv2.rectangle(img, (x1, y1), (x2, y2), (0,255,0), 2)
                cv2.rectangle(img, (x1, y2-35), (x2, y2), (0,255,0), cv2.FILLED)
                cv2.putText(img, name, (x1+6, y2-6), cv2.FONT_HERSHEY_COMPLEX, 1, (255,255,255), 2)

    cv2.imshow("Smart Attendance System", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
