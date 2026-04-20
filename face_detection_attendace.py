import cv2
import numpy as np
import face_recognition
import os
from datetime import datetime
import urllib.request
import pickle

# ESP32-CAM Configuration
ESP32_CAM_URL = 'http://192.168.0.221/cam-hi.jpg'  # YOUR ESP32 IP

# Paths
path = 'Training_images'
encodings_file = 'face_encodings.pickle'

def train_face_recognizer():
    """Generate face encodings for all training images using deep learning"""
    
    print("🔄 Generating face encodings (deep learning)...")
    print("="*50)
    
    known_encodings = []
    known_names = []
    
    # Load all training images
    for filename in os.listdir(path):
        if filename.endswith(('.jpg', '.png', '.jpeg', '.webp')):
            # Extract person name (remove extension and numbers)
            name = os.path.splitext(filename)[0]
            # Clean up name (remove _1, _2, etc.)
            import re
            name = re.sub(r'[_-]\d+$', '', name)
            name = name.replace('_', ' ').title()
            
            # Load image
            img_path = os.path.join(path, filename)
            img = cv2.imread(img_path)
            
            if img is None:
                print(f"  ⚠️ Could not read: {filename}")
                continue
            
            # Convert BGR to RGB (face_recognition uses RGB)
            rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # Detect face locations and compute encodings
            face_locations = face_recognition.face_locations(rgb_img)
            face_encodings = face_recognition.face_encodings(rgb_img, face_locations)
            
            if len(face_encodings) == 0:
                print(f"  ⚠️ No face detected in: {filename}")
                continue
            
            # Use the first face found (assuming one face per training image)
            encoding = face_encodings[0]
            known_encodings.append(encoding)
            known_names.append(name)
            
            print(f"  ✅ {name} ← {filename}")
    
    if len(known_encodings) == 0:
        print("\n❌ No faces found in any training images!")
        return False
    
    # Save encodings to file
    data = {
        "encodings": known_encodings,
        "names": known_names
    }
    
    with open(encodings_file, 'wb') as f:
        pickle.dump(data, f)
    
    print("\n" + "="*50)
    print("✅ ENCODING COMPLETE!")
    print("="*50)
    
    # Show unique names
    unique_names = list(set(known_names))
    for name in unique_names:
        count = known_names.count(name)
        print(f"   {name}: {count} training image(s)")
    
    print(f"\n   TOTAL: {len(unique_names)} person(s) registered")
    print("="*50)
    
    return True

def get_esp32_frame():
    """Fetch image from ESP32-CAM"""
    try:
        img_resp = urllib.request.urlopen(ESP32_CAM_URL, timeout=5)
        imgnp = np.array(bytearray(img_resp.read()), dtype=np.uint8)
        img = cv2.imdecode(imgnp, -1)
        return img
    except Exception:
        return None

def markAttendance(name):
    """Record attendance in CSV file"""
    filename = 'Attendance.csv'
    
    if not os.path.isfile(filename):
        with open(filename, 'w') as f:
            f.write('Name,Time,Date\n')
    
    with open(filename, 'r+') as f:
        myDataList = f.readlines()
        nameList = [line.split(',')[0] for line in myDataList if line.strip()]
        
        if name not in nameList:
            now = datetime.now()
            dtString = now.strftime('%H:%M:%S')
            dateString = now.strftime('%Y-%m-%d')
            f.writelines(f'{name},{dtString},{dateString}\n')
            print(f"✅ Attendance marked for: {name} at {dtString}")

# ========== MAIN EXECUTION ==========

# Check if encodings exist, if not, create them
if not os.path.exists(encodings_file):
    print("📚 Encodings not found. Training from images...")
    
    if not os.path.exists(path):
        os.makedirs(path)
        print(f"\n❌ Please add face images to '{path}' folder!")
        print(f"\n   Example:")
        print(f"   {path}/elon_musk_1.jpg")
        print(f"   {path}/elon_musk_2.jpg")
        print(f"   {path}/your_name_1.jpg")
        exit(1)
    
    if len(os.listdir(path)) == 0:
        print(f"\n❌ No images found in '{path}' folder!")
        exit(1)
    
    success = train_face_recognizer()
    if not success:
        exit(1)
else:
    print("✅ Loading existing face encodings...")

# Load face encodings
with open(encodings_file, 'rb') as f:
    data = pickle.load(f)
    known_encodings = data["encodings"]
    known_names = data["names"]

print(f"\n🎯 Face Recognition Attendance System Started")
print(f"👥 Registered people: {list(set(known_names))}")
print(f"📷 Using deep learning face recognition (99%+ accuracy)")

# Test ESP32 connection
print(f"\n🔍 Testing connection to ESP32-CAM...")
try:
    test_img = get_esp32_frame()
    if test_img is not None:
        print(f"   ✅ ESP32-CAM is reachable!")
    else:
        print(f"   ❌ Cannot reach ESP32-CAM. Check IP address.")
except:
    print(f"   ❌ Cannot reach ESP32-CAM. Check IP address.")

print("\n🎥 Starting live recognition... Press 'q' to quit\n")

# Main recognition loop
frame_count = 0
skip_frames = 2  # Process every 2nd frame for performance
marked_this_session = []  # Track who was marked today

while True:
    img = get_esp32_frame()
    
    if img is None:
        cv2.waitKey(500)
        continue
    
    frame_count += 1
    
    # Skip frames for performance
    if frame_count % skip_frames != 0:
        # Still show the frame
        small_img = cv2.resize(img, (0, 0), fx=0.5, fy=0.5)
        cv2.imshow('ESP32-CAM Face Recognition', small_img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        continue
    
    # Process frame for face recognition
    # Resize for faster processing (25% of original)
    small_img = cv2.resize(img, (0, 0), fx=0.25, fy=0.25)
    rgb_small = cv2.cvtColor(small_img, cv2.COLOR_BGR2RGB)
    
    # Detect faces in current frame
    face_locations = face_recognition.face_locations(rgb_small)
    face_encodings = face_recognition.face_encodings(rgb_small, face_locations)
    
    # For display, use the original sized image
    display_img = img.copy()
    
    for face_encoding in face_encodings:
        # Compare with known faces
        matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
        name = "UNKNOWN"
        color = (0, 0, 255)  # Red for unknown
        
        # Calculate face distances (lower = better match)
        face_distances = face_recognition.face_distance(known_encodings, face_encoding)
        
        if len(face_distances) > 0:
            best_match_index = np.argmin(face_distances)
            
            if matches[best_match_index]:
                name = known_names[best_match_index]
                color = (0, 255, 0)  # Green for recognized
                
                # Mark attendance (once per session)
                if name not in marked_this_session:
                    markAttendance(name)
                    marked_this_session.append(name)
        
        # Draw rectangle and label on the display image
        # Note: We need to scale back the face locations (since we processed at 25%)
        # For simplicity, we'll just show text on the display
        
    # For this version, we need to detect faces again on the display image
    # to draw rectangles. Let's do a simpler approach:
    rgb_display = cv2.cvtColor(display_img, cv2.COLOR_BGR2RGB)
    display_face_locations = face_recognition.face_locations(rgb_display)
    display_face_encodings = face_recognition.face_encodings(rgb_display, display_face_locations)
    
    for (top, right, bottom, left), face_encoding in zip(display_face_locations, display_face_encodings):
        # Compare with known faces
        matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
        name = "UNKNOWN"
        color = (0, 0, 255)
        
        face_distances = face_recognition.face_distance(known_encodings, face_encoding)
        
        if len(face_distances) > 0:
            best_match_index = np.argmin(face_distances)
            confidence = 1 - face_distances[best_match_index]  # Convert to confidence
            
            if matches[best_match_index]:
                name = known_names[best_match_index]
                color = (0, 255, 0)
                
                # Mark attendance if not already marked
                if name not in marked_this_session:
                    markAttendance(name)
                    marked_this_session.append(name)
                
                # Show confidence
                display_name = f"{name} ({confidence*100:.1f}%)"
            else:
                display_name = f"UNKNOWN"
        else:
            display_name = "UNKNOWN"
        
        # Draw rectangle and label
        cv2.rectangle(display_img, (left, top), (right, bottom), color, 2)
        cv2.rectangle(display_img, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
        cv2.putText(display_img, display_name, (left + 6, bottom - 6),
                   cv2.FONT_HERSHEY_COMPLEX, 0.7, (255, 255, 255), 2)
    
    # Show info
    cv2.putText(display_img, f"Registered: {len(set(known_names))} people", (10, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    # Resize for display if too large
    if display_img.shape[1] > 800:
        display_img = cv2.resize(display_img, (800, int(800 * display_img.shape[0] / display_img.shape[1])))
    
    cv2.imshow('ESP32-CAM Face Recognition (Deep Learning)', display_img)
    
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('r'):
        print("\n🔄 Retraining with current images...")
        if os.path.exists(encodings_file):
            os.remove(encodings_file)
        success = train_face_recognizer()
        if success:
            with open(encodings_file, 'rb') as f:
                data = pickle.load(f)
                known_encodings = data["encodings"]
                known_names = data["names"]
            marked_this_session = []
            print("✅ Model updated and reloaded!")

cv2.destroyAllWindows()
print("\n📊 Session ended. Attendance saved to Attendance.csv")