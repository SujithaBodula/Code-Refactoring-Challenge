from flask import Flask, request, jsonify, abort
import sqlite3
from sqlite3 import Error
import os

app = Flask(__name__)

DATABASE = os.path.join(os.path.dirname(__file__), 'users.db')

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # Enables dict-like access
    return conn

def validate_user_data(data, require_password=True):
    if not isinstance(data, dict):
        abort(400, description="Invalid input format")
    name = data.get('name')
    email = data.get('email')
    password = data.get('password') if require_password else None
    if not name or not email or (require_password and not password):
        abort(400, description="Missing required fields")
    return name, email, password

@app.route('/')
def home():
    return jsonify({"message": "User Management System"}), 200

@app.route('/users', methods=['GET'])
def get_all_users():
    try:
        conn = get_db_connection()
        users = conn.execute("SELECT id, name, email FROM users").fetchall()
        conn.close()
        return jsonify([dict(user) for user in users]), 200
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    try:
        conn = get_db_connection()
        user = conn.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,)).fetchone()
        conn.close()
        if user:
            return jsonify(dict(user)), 200
        else:
            return jsonify({"error": "User not found"}), 404
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route('/users', methods=['POST'])
def create_user():
    try:
        data = request.get_json(force=True)
        name, email, password = validate_user_data(data)
        conn = get_db_connection()
        conn.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)", (name, email, password))
        conn.commit()
        conn.close()
        return jsonify({"message": "User created"}), 201
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route('/user/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    try:
        data = request.get_json(force=True)
        name = data.get('name')
        email = data.get('email')
        if not name or not email:
            abort(400, description="Missing required fields")
        conn = get_db_connection()
        cur = conn.execute("UPDATE users SET name = ?, email = ? WHERE id = ?", (name, email, user_id))
        conn.commit()
        conn.close()
        if cur.rowcount == 0:
            return jsonify({"error": "User not found"}), 404
        return jsonify({"message": "User updated"}), 200
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route('/user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    try:
        conn = get_db_connection()
        cur = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        if cur.rowcount == 0:
            return jsonify({"error": "User not found"}), 404
        return jsonify({"message": f"User {user_id} deleted"}), 200
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route('/search', methods=['GET'])
def search_users():
    name = request.args.get('name')
    if not name:
        return jsonify({"error": "Please provide a name to search"}), 400
    try:
        conn = get_db_connection()
        users = conn.execute("SELECT id, name, email FROM users WHERE name LIKE ?", (f'%{name}%',)).fetchall()
        conn.close()
        return jsonify([dict(user) for user in users]), 200
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json(force=True)
        email = data.get('email')
        password = data.get('password')
        if not email or not password:
            abort(400, description="Missing email or password")
        conn = get_db_connection()
        user = conn.execute("SELECT id FROM users WHERE email = ? AND password = ?", (email, password)).fetchone()
        conn.close()
        if user:
            return jsonify({"status": "success", "user_id": user["id"]}), 200
        else:
            return jsonify({"status": "failed"}), 401
    except Error as e:
        return jsonify({"error": str(e)}), 500

@app.errorhandler(400)
def bad_request(e):
    return jsonify({"error": str(e)}), 400

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5009, debug=True)