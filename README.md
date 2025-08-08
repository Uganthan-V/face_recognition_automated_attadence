# Attendance Tracking System with Face Recognition

This project implements an **Attendance Tracking System** that uses **face recognition** to mark attendance for students in a class. The system stores attendance records in a **MongoDB** database and displays attendance statistics on a **Flask** web application.

## Features

- **Face Recognition**: Detects faces of students via webcam using `face_recognition` and `opencv-python`.
- **MongoDB Integration**: Stores attendance data and student face encodings in MongoDB.
- **Flask Web App**: Displays attendance statistics for a given student and subject.

## Requirements
Flask==3.1.0
numpy==1.24.3
pymongo==4.5.0
opencv-python==4.8.0.76
face-recognition==1.3.0


### Python Libraries
pymongo,flask,datetime,numpy,face_recognition,cv2

Make sure to install the following dependencies:

```bash
pip install opencv-python face_recognition numpy pymongo flask

or 

pip install -r requirements.txt
