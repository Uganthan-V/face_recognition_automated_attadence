

from flask import Flask, render_template, request
from pymongo import MongoClient

# Flask app setup
app = Flask(__name__)

# MongoDB setup
client = MongoClient("mongodb://localhost:27017")
db = client["Attendance"]  # Database name

@app.route("/", methods=["GET", "POST"])
def index():
    attendance_percentages = {}
    student_name = ""

    if request.method == "POST":
        # Get the student's name from the form input
        student_name = request.form["student_name"].upper()  # Ensure name is in uppercase
        student_collection = db[student_name]

        # Fetch the total number of classes for each subject
        subject_classes_collection = db["SUBJECT_CLASSES"]

        # Calculate attendance percentage for each subject
        for subject_record in subject_classes_collection.find():
            subject_name = subject_record["subject_name"]
            total_classes = subject_record["class_count"]

            # Get the number of attended classes for the student in this subject
            attended_classes = student_collection.count_documents({"subject": subject_name})

            # Calculate the attendance percentage
            if total_classes > 0:
                attendance_percentage = (attended_classes / total_classes) * 100
            else:
                attendance_percentage = 0

            # Store the result in the dictionary
            attendance_percentages[subject_name] = attendance_percentage

    return render_template("index.html", student_name=student_name, attendance_percentages=attendance_percentages)

if __name__ == "__main__":
    app.run(debug=True)