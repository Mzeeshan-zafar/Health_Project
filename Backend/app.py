from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import pandas as pd
import sqlite3 
from datetime import datetime

app = Flask(__name__)
CORS(app)

try:
    with open('health_model.pkl', 'rb') as file:
        model = pickle.load(file)
except FileNotFoundError:
    model = None

def get_db_connection():
    conn = sqlite3.connect('health_tracker.db')
    conn.row_factory = sqlite3.Row 
    return conn

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    name, email, password, role = data.get('name'), data.get('email'), data.get('password'), data.get('role')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)', (name, email, password, role))
        conn.commit()
        return jsonify({'message': 'User created successfully!'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Email already exists. Please login.'}), 409
    finally:
        conn.close()

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email, password = data.get('email'), data.get('password')
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE email = ? AND password = ?', (email, password))
    user = cursor.fetchone()
    conn.close()

    if user:
        return jsonify({'message': 'Login successful!', 'user': {'id': user['id'], 'name': user['name'], 'email': user['email'], 'role': user['role']}}), 200
    else:
        return jsonify({'error': 'Invalid email or password'}), 401

@app.route('/predict', methods=['POST'])
def predict_health():
    if model is None:
        return jsonify({'error': 'AI Model not loaded.'}), 500

    try:
        data = request.get_json()
        features = pd.DataFrame([data['vitals']]) 
        prediction = model.predict(features)[0]
        
        bp = int(data['vitals']['trestbps'])
        
        if prediction == 1 or bp >= 150:
            result = "Warning: High Risk Detected. Please consult a doctor."
        else:
            result = "Status: Healthy. Keep up the good work!"
            
        user_id = data.get('user_id')
        if user_id:
            local_time = datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO vitals (user_id, age, trestbps, chol, thalach, prediction_result, date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, data['vitals']['age'], data['vitals']['trestbps'], data['vitals']['chol'], data['vitals']['thalach'], result, local_time))
            conn.commit()
            conn.close()

        return jsonify({'prediction': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/<int:user_id>', methods=['GET'])
def get_history(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # EXACTLY AS REQUESTED: Grabs ONLY the last 10 entries
    cursor.execute('SELECT trestbps, thalach, date FROM vitals WHERE user_id = ? ORDER BY id DESC LIMIT 10', (user_id,))
    rows = cursor.fetchall()
    conn.close()

    # Reverses them so the graph draws from left to right!
    rows.reverse()

    bp_history = [row['trestbps'] for row in rows]
    hr_history = [row['thalach'] for row in rows]
    dates = [row['date'] for row in rows] 
    
    return jsonify({'bp': bp_history, 'hr': hr_history, 'dates': dates}), 200

@app.route('/api/all_patients', methods=['GET'])
def get_all_patients():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, name, email FROM users WHERE role = 'Patient'")
    users = cursor.fetchall()
    
    patients_data = []
    for u in users:
        cursor.execute('SELECT trestbps, thalach, prediction_result, date FROM vitals WHERE user_id = ? ORDER BY id DESC LIMIT 1', (u['id'],))
        vital = cursor.fetchone()
        
        patients_data.append({
            'id': u['id'], 'name': u['name'], 'email': u['email'],
            'latest_bp': vital['trestbps'] if vital else 'N/A',
            'latest_hr': vital['thalach'] if vital else 'N/A',
            'status': vital['prediction_result'] if vital else 'No Data Yet',
            'last_update': vital['date'] if vital else 'N/A'
        })
    conn.close()
    return jsonify(patients_data), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)