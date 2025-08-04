from flask import Flask, request, jsonify, redirect, abort
from datetime import datetime
import string
import random

app = Flask(__name__)
store = {}

def generate_short_code(length=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def validate_url(url):
    return url.startswith("http://") or url.startswith("https://")

@app.route('/')
def health_check():
    return jsonify({"status": "healthy", "service": "URL Shortener API"}), 200

@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()
    url = data.get("url")

    if not url or not validate_url(url):
        return jsonify({"error": "Invalid URL"}), 400

    short_code = generate_short_code()
    while short_code in store:
        short_code = generate_short_code()

    store[short_code] = {
        "url": url,
        "clicks": 0,
        "created_at": datetime.utcnow().isoformat()
    }

    return jsonify({
        "short_code": short_code,
        "short_url": f"http://localhost:5000/{short_code}"
    }), 201

@app.route('/<short_code>', methods=['GET'])
def redirect_url(short_code):
    data = store.get(short_code)
    if not data:
        abort(404)
    data["clicks"] += 1
    return redirect(data["url"])

@app.route('/api/stats/<short_code>', methods=['GET'])
def stats(short_code):
    data = store.get(short_code)
    if not data:
        return jsonify({"error": "Short code not found"}), 404
    return jsonify({
        "url": data["url"],
        "clicks": data["clicks"],
        "created_at": data["created_at"]
    })

# expose store for tests
if __name__ != '__main__':
    from types import SimpleNamespace
    app.store = store
