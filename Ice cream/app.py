from flask import Flask, request, jsonify, send_file, session, redirect
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = "supersecretkey"
CORS(app)

# ======================
# DATABASE SETUP
# ======================
def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ======================
# PAGE ROUTES
# ======================

@app.route("/")
def home():
    return send_file("index.html")

@app.route("/loginpage")
def login_page():
    return send_file("login.html")

@app.route("/registerpage")
def register_page():
    return send_file("register.html")

@app.route("/mood")
def mood_page():
    if "user" in session:
        return send_file("mood.html")
    else:
        return redirect("/loginpage")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ======================
# REGISTER
# ======================
@app.route("/register", methods=["POST"])
def register():
    data = request.json
    email = data.get("email")
    password = generate_password_hash(data.get("password"))

    try:
        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, password))
        conn.commit()
        conn.close()
        return jsonify({"message": "User registered successfully"})
    except:
        return jsonify({"message": "Email already exists"}), 400

# ======================
# LOGIN
# ======================
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()

    if user and check_password_hash(user[2], password):
        session["user"] = email
        return jsonify({"message": "Login successful"})
    else:
        return jsonify({"message": "Invalid credentials"}), 401

# ======================
# MOOD ANALYZE
# ======================
@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.json
    text = data.get("text", "").lower()

    if "happy" in text:
        message = "Celebrate your happiness 🎉"
        flavor = "Mango Delight 🥭"
    elif "sad" in text:
        message = "Let’s sweeten your mood 💜"
        flavor = "Chocolate Therapy 🍫"
    elif "stressed" in text or "tired" in text:
        message = "Relax and breathe 😌"
        flavor = "Vanilla Calm 🍦"
    elif "energetic" in text:
        message = "Boost that energy ⚡"
        flavor = "Mint Blast 🌿"
    else:
        message = "Here’s something special for you ✨"
        flavor = "Strawberry Surprise 🍓"

    return jsonify({
        "message": message,
        "flavor": flavor
    })

if __name__ == "__main__":
    app.run(debug=True)