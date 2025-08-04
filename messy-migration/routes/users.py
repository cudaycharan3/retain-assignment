from flask import Blueprint, request, jsonify
import sqlite3
import json
from werkzeug.exceptions import BadRequest

users_bp = Blueprint('users', __name__)
conn = sqlite3.connect('users.db', check_same_thread=False)
cursor = conn.cursor()

def validate_json(required_keys, data):
    if not isinstance(data, dict):
        raise BadRequest("Invalid JSON structure")
    missing = [key for key in required_keys if key not in data]
    if missing:
        raise BadRequest(f"Missing fields: {', '.join(missing)}")

@users_bp.route('/users', methods=['GET'])
def get_all_users():
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    return jsonify(users), 200

@users_bp.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    return jsonify(user) if user else ("User not found", 404)

@users_bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    validate_json(['name', 'email', 'password'], data)

    cursor.execute(
        "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
        (data['name'], data['email'], data['password'])
    )
    conn.commit()
    return jsonify({"message": "User created"}), 201

@users_bp.route('/user/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    fields = []
    values = []

    for field in ['name', 'email']:
        if field in data:
            fields.append(f"{field} = ?")
            values.append(data[field])

    if not fields:
        return jsonify({"error": "No valid fields"}), 400

    values.append(user_id)
    query = f"UPDATE users SET {', '.join(fields)} WHERE id = ?"
    cursor.execute(query, values)
    conn.commit()
    return jsonify({"message": "User updated"}), 200

@users_bp.route('/user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    return jsonify({"message": f"User {user_id} deleted"}), 200

@users_bp.route('/search', methods=['GET'])
def search_users():
    name = request.args.get('name', '')
    if not name:
        return jsonify({"error": "Missing name param"}), 400

    cursor.execute("SELECT * FROM users WHERE name LIKE ?", ('%' + name + '%',))
    users = cursor.fetchall()
    return jsonify(users), 200

@users_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    validate_json(['email', 'password'], data)

    cursor.execute(
        "SELECT * FROM users WHERE email = ? AND password = ?",
        (data['email'], data['password'])
    )
    user = cursor.fetchone()

    if user:
        return jsonify({"status": "success", "user_id": user[0]})
    else:
        return jsonify({"status": "failed"}), 401
