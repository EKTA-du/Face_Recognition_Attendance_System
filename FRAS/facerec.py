from flask import Flask, request, render_template, redirect, url_for, flash
import cv2
import os
import numpy as np
import joblib
from datetime import datetime
import pandas as pd
from sklearn.neighbors import KNeighborsClassifier

app = Flask(__name__)
app.secret_key = 'your_secret_key'

nimgs = 10
datetoday = datetime.today().strftime("%m_%d_%y")
datetoday2 = datetime.today().strftime("%d-%B-%Y")

face_detector = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')

# Ensure directories exist
os.makedirs('Attendance', exist_ok=True)
os.makedirs('static/faces', exist_ok=True)
if not os.path.isfile(f'Attendance/Attendance-{datetoday}.csv'):
    with open(f'Attendance/Attendance-{datetoday}.csv', 'w') as f:
        f.write('Name,Roll,Time')

def totalreg():
    return len(os.listdir('static/faces'))

def extract_faces(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return face_detector.detectMultiScale(gray, 1.2, 5, minSize=(20, 20))

def identify_face(facearray):
    model = joblib.load('static/face_recognition_model.pkl')
    return model.predict(facearray)

def train_model():
    faces, labels = [], []
    for student in os.listdir('static/faces'):
        for imgname in os.listdir(f'static/faces/{student}'):
            img = cv2.imread(f'static/faces/{student}/{imgname}')
            if img is not None:
                faces.append(cv2.resize(img, (50, 50)).ravel())
                labels.append(student)
    if faces:
        knn = KNeighborsClassifier(n_neighbors=5)
        knn.fit(np.array(faces), labels)
        joblib.dump(knn, 'static/face_recognition_model.pkl')

def extract_attendance():
    df = pd.read_csv(f'Attendance/Attendance-{datetoday}.csv')
    return df['Name'].tolist(), df['Roll'].tolist(), df['Time'].tolist(), len(df)

def add_attendance(name):
    studentname, studentid = name.split('_')
    df = pd.read_csv(f'Attendance/Attendance-{datetoday}.csv')
    if int(studentid) not in list(df['Roll']):
        with open(f'Attendance/Attendance-{datetoday}.csv', 'a') as f:
            f.write(f'\n{studentname},{studentid},{datetime.now().strftime("%H:%M:%S")}')

def getallstudents():
    studentlist, names, rolls = [], [], []
    for i in os.listdir('static/faces'):
        name, roll = i.split('_')
        names.append(name)
        rolls.append(roll)
        studentlist.append(i)
    return studentlist, names, rolls, len(studentlist)

def deletefolder(dstudent):
    for pic in os.listdir(dstudent):
        os.remove(os.path.join(dstudent, pic))
    os.rmdir(dstudent)

@app.route('/attendance')
def attendance():
    names, rolls, times, l = extract_attendance()
    return render_template('attendance.html', names=names, rolls=rolls, times=times, l=l, totalreg=totalreg(), datetoday2=datetoday2)

@app.route('/start', methods=['GET'])
def start():
    names, rolls, times, l = extract_attendance()
    if not os.path.isfile('static/face_recognition_model.pkl'):
        return render_template('attendance.html', names=names, rolls=rolls, times=times, l=l, totalreg=totalreg(), datetoday2=datetoday2, mess='There is no trained model. Please add a new face to continue.')

    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        faces = extract_faces(frame)
        if faces:
            (x, y, w, h) = faces[0]
            cv2.rectangle(frame, (x, y), (x+w, y+h), (86, 32, 251), 1)
            cv2.rectangle(frame, (x, y), (x+w, y-40), (86, 32, 251), -1)
            face = cv2.resize(frame[y:y+h, x:x+w], (50, 50))
            identified_person = identify_face(face.reshape(1, -1))
            if identified_person:
                add_attendance(identified_person[0])
                cv2.putText(frame, f'{identified_person[0]}', (x+5, y-5),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.imshow('Attendance', frame)
        if cv2.waitKey(1) == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
    names, rolls, times, l = extract_attendance()
    return render_template('attendance.html', names=names, rolls=rolls, times=times, l=l, totalreg=totalreg(), datetoday2=datetoday2)

@app.route('/add', methods=['POST'])
def add():
    newstudentname = request.form['newstudentname']
    newstudentid = request.form['newstudentid']
    studentimagefolder = f'static/faces/{newstudentname}_{newstudentid}'
    os.makedirs(studentimagefolder, exist_ok=True)
    cap = cv2.VideoCapture(0)
    i, j = 0, 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        faces = extract_faces(frame)
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 20), 2)
            cv2.putText(frame, f'Images Captured: {i}/{nimgs}', (30, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 20), 2, cv2.LINE_AA)
            if j % 5 == 0:
                name = os.path.join(studentimagefolder, f'{i}.jpg')
                cv2.imwrite(name, frame[y:y+h, x:x+w])
                i += 1
            j += 1
        if i >= nimgs:
            break

        cv2.imshow('Adding new student', frame)
        if cv2.waitKey(1) == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
    train_model()
    names, rolls, times, l = extract_attendance()
    return render_template('attendance.html', names=names, rolls=rolls, times=times, l=l, totalreg=totalreg(), datetoday2=datetoday2)

if __name__ == '__main__':
    app.run(port=5001, debug=True)
