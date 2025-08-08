

import cv2
import face_recognition
import numpy as np
from pymongo import MongoClient
from datetime import datetime

# MongoDB setup
client = MongoClient("mongodb://localhost:27017")
db = client["Attendance"]  # Database name

subject_name = input("Enter the subject NAME: ").upper()  # Input subject name

# Video capture setup
video = cv2.VideoCapture(0)

# Load face images and encode them
faces = [
    ("Thanya", r"photos\thanya.jpg"),
    ("Swathi", r"photos\swathi.jpg"),
    ("Srujan", r"photos\srujan.jpg"),
    ("Ugandhan", r"photos\Ugandhan.jpg"),
]

known_face_encoding = []
known_face_names = []

# Encodings collection
encodings_collection = db["ENCODINGS"]

for name, image_path in faces:
    img = face_recognition.load_image_file(image_path)
    encodings = face_recognition.face_encodings(img)

    if encodings:
        face_encoding = encodings[0]
        known_face_encoding.append(face_encoding)
        known_face_names.append(name)

        # Store encoding in MongoDB if not already present
        if not encodings_collection.find_one({"name": name}):
            encoding_record = {"name": name, "face_encoding": face_encoding.tolist()}
            encodings_collection.insert_one(encoding_record)
            print(f"Stored encoding for {name}.")
        else:
            print(f"Encoding for {name} already exists in the database.")
    else:
        print(f"No encoding found for {name}. Skipping.")

# Subject class tracking collection
subject_classes_collection = db["SUBJECT_CLASSES"]

# Flag to ensure the message is printed only once per hour
attendance_message_printed = False

while True:
    ret, frame = video.read()
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Get the current time and current hour
    current_time = datetime.now()
    current_hour = current_time.strftime('%Y-%m-%d %H')  # Format: 'YYYY-MM-DD HH'

    face_locations = face_recognition.face_locations(rgb_frame)
    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

    # Check if attendance has already been taken for the subject in the current hour
    subject_record = subject_classes_collection.find_one({"subject_name": subject_name})

    if subject_record:
        # Retrieve the last recorded attendance hour
        last_attendance_hour = subject_record.get("last_attendance_hour")

        if last_attendance_hour == current_hour:
            if not attendance_message_printed:
                print(f"Attendance already recorded for {subject_name} at {current_hour}.")
                attendance_message_printed = True
        else:
            # Update the last_attendance_hour field
            subject_classes_collection.update_one(
                {"subject_name": subject_name},
                {"$set": {"last_attendance_hour": current_hour}}
            )
            print(f"Recording attendance for {subject_name} at {current_hour}.")
            attendance_message_printed = False  # Reset for the next hour
    else:
        # If the subject record doesn't exist, create it with the current hour
        subject_classes_collection.insert_one(
            {"subject_name": subject_name, "class_count": 1, "last_attendance_hour": current_hour}
        )
        print(f"First class for {subject_name} recorded at {current_hour}.")
        attendance_message_printed = False  # Reset for the next hour

    for face_location, face_encoding in zip(face_locations, face_encodings):
        matches = face_recognition.compare_faces(known_face_encoding, face_encoding)
        name = "Unknown"
        face_distance = face_recognition.face_distance(known_face_encoding, face_encoding)
        best_match_index = np.argmin(face_distance)
        if matches[best_match_index]:
            name = known_face_names[best_match_index]

            # Create a collection for the student in uppercase if it doesn't exist
            student_collection = db[name.upper()]  # Ensure collection name is in uppercase

            # Check if already recorded for this subject and hour
            record_exists = student_collection.find_one({"subject": subject_name, "hour": current_hour})

            if not record_exists:
                # Log to MongoDB
                attendance_record = {
                    "subject": subject_name,
                    "date": current_time.strftime('%Y-%m-%d'),
                    "hour": current_hour,
                    "time": current_time
                }
                student_collection.insert_one(attendance_record)
                print(f"{name} logged at {current_time}.")
            else:
                print(f"{name} already logged this hour.")

        # Draw rectangle and label
        top, right, bottom, left = face_location
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    # Display frame
    cv2.imshow('Camera', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
video.release()
cv2.destroyAllWindows()
