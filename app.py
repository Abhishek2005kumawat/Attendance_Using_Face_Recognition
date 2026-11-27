from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
from datetime import datetime
import subprocess
import threading

app = Flask(__name__)

# Global variable to track training status
training_in_progress = False

@app.route('/')
def index():
    return render_template('index.html', selected_date='', no_data=False)

@app.route('/attendance', methods=['POST'])
def attendance():
    selected_date = request.form.get('selected_date')
    selected_date_obj = datetime.strptime(selected_date, '%Y-%m-%d')
    formatted_date = selected_date_obj.strftime('%Y-%m-%d')

    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()

    cursor.execute("SELECT name, time FROM attendance WHERE date = ?", (formatted_date,))
    attendance_data = cursor.fetchall()

    conn.close()

    if not attendance_data:
        return render_template('index.html', selected_date=selected_date, no_data=True)
    
    return render_template('index.html', selected_date=selected_date, attendance_data=attendance_data)

@app.route('/run_script/<script_name>')
def run_script(script_name):
    global training_in_progress

    if script_name == 'register_face':
        threading.Thread(target=subprocess.run, args=(['python', 'get_faces_from_camera_tkinter.py'],)).start()
    elif script_name == 'train':
        if not training_in_progress:
            training_in_progress = True
            threading.Thread(target=run_training_script).start()
    elif script_name == 'attendance_taker':
        threading.Thread(target=subprocess.run, args=(['python', 'attendance_taker.py'],)).start()
    return redirect(url_for('index'))

def run_training_script():
    global training_in_progress
    try:
        # Run the training script in the terminal
        subprocess.run(['python', 'features_extraction_to_csv.py'], check=True)
    finally:
        training_in_progress = False

@app.route('/training_status')
def training_status():
    global training_in_progress
    print(f"Training in progress: {training_in_progress}")  # Debugging
    return jsonify({'training_in_progress': training_in_progress})

if __name__ == '__main__':
    app.run(debug=True)