from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import csv
import os

app = Flask(__name__)
app.secret_key = '123'  # Replace with a real secret key

@app.route('/dashboard')
def dashboard():
    faculty_name = session.get('faculty_name')
    
    if not faculty_name:
        flash('You need to log in first.', 'warning')
        return redirect(url_for('login_page'))
    
    courses = []
    csv_file_path = 'Data/faculty_data.csv'
    if not os.path.exists(csv_file_path):
        flash('CSV file not found.', 'error')
        return redirect(url_for('login_page'))

    with open(csv_file_path, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row['username'] == faculty_name:
                courses.append(row['course_name'])
    
    if not courses:
        flash('No courses found for this user.', 'info')

    return render_template('dashboard.html', faculty_name=faculty_name, courses=courses)

@app.route('/attendance')
def attendance():
    attendance_files = []
    attendance_data = []

    # List all attendance files
    attendance_folder = 'attendance'
    if os.path.exists(attendance_folder):
        attendance_files = [f for f in os.listdir(attendance_folder) if f.endswith('.csv')]

    # Example of reading one of the attendance files if needed
    if attendance_files:
        # You can choose to read a specific file or handle multiple files
        latest_file = attendance_files[0]  # Example: picking the first file
        with open(os.path.join(attendance_folder, latest_file), 'r') as file:
            reader = csv.DictReader(file)
            attendance_data = list(reader)
    
    return render_template('attendance.html', files=attendance_files, data=attendance_data)

@app.route('/student_details')
def student_details():
    students_data = []

    csv_file_path = 'Data/students.csv'
    if os.path.exists(csv_file_path):
        with open(csv_file_path, 'r') as file:
            reader = csv.DictReader(file)
            students_data = list(reader)
    
    return render_template('StudentDetails.html', students=students_data)

@app.route('/students')
def get_students():
    csv_file_path = 'Data/students.csv'
    if os.path.exists(csv_file_path):
        with open(csv_file_path, 'r') as file:
            reader = csv.DictReader(file)
            students_data = list(reader)
        return jsonify(students_data)
    return jsonify([])

@app.route('/print_pdf', methods=['POST'])
def print_pdf():
    student_id = request.form['student_id']
    # Add your PDF generation logic here
    flash('PDF generated successfully.', 'success')
    return redirect(url_for('student_details'))

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        csv_file_path = 'Data/faculty_data.csv'
        if not os.path.exists(csv_file_path):
            flash('CSV file not found.', 'error')
            return redirect(url_for('login_page'))

        with open(csv_file_path, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row['username'] == username and row['password'] == password:
                    session['faculty_name'] = username
                    return redirect(url_for('dashboard'))
            flash('Invalid username or password.', 'error')
    return render_template('login.html')

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        flash('Password reset link has been sent to your email.', 'info')
        return redirect(url_for('login_page'))
    return render_template('forgot_password.html')

@app.route('/logout')
def logout():
    session.pop('faculty_name', None)
    return redirect(url_for('login_page'))

if __name__ == '__main__':
    app.run(debug=True)
