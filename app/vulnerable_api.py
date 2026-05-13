"""
API VULNÉRABLE (Back-end invisible pour la démo CSRF)
Port: 5000
"""

from flask import Flask, request, jsonify, session
from functools import wraps
import mysql.connector
from mysql.connector import Error
from flask_cors import CORS

app = Flask(__name__)
app.secret_key = "cle_secrete_non_securisee"

# Autoriser les requêtes cross-origin depuis Streamlit et l'attaquant
CORS(app, supports_credentials=True)


def get_connection():
    try:
        return mysql.connector.connect(
            host="db",
            port=3306,
            user="root",
            password="root",
            database="esante_db",
            charset="utf8mb4",
            collation="utf8mb4_unicode_ci",
            use_unicode=True
        )
    except Error as e:
        print("Erreur de connexion MySQL :", e)
        return None


def execute_write(query, params=None):
    conn = get_connection()

    if conn is None:
        return False, "DB Error"

    try:
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()

        cursor.close()
        conn.close()

        return True, "Success"

    except Error as e:
        return False, str(e)


def execute_select(query, params=None, fetchone=False):
    conn = get_connection()

    if conn is None:
        return None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())

        result = cursor.fetchone() if fetchone else cursor.fetchall()

        cursor.close()
        conn.close()

        return result

    except Error as e:
        print("Erreur SQL :", e)
        return None


# Auto-login invisible depuis Streamlit
@app.route("/api/auto-login")
def auto_login():
    username = request.args.get("username")

    if not username:
        return "Missing username", 400

    user = execute_select(
        "SELECT id, role FROM users WHERE username = %s",
        (username,),
        fetchone=True
    )

    if user:
        session["user_id"] = user["id"]
        session["role"] = user["role"]
        return "Logged in", 200

    return "User not found", 404


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Non authentifié"}), 401

        return f(*args, **kwargs)

    return decorated


def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if session.get("role") != role:
                return jsonify({"error": "Rôle incorrect"}), 403

            return f(*args, **kwargs)

        return decorated

    return decorator


# ROUTE VULNÉRABLE PATIENT
@app.route("/patient/profile/change-password", methods=["POST"])
@login_required
@role_required("patient")
def patient_change_password():
    new_password = request.form.get("new_password", "")

    execute_write(
        "UPDATE users SET password = %s WHERE id = %s",
        (new_password, session["user_id"])
    )

    return jsonify({"status": "success"})


# ROUTE VULNÉRABLE DOCTEUR
@app.route("/doctor/appointments/cancel", methods=["GET"])
@login_required
@role_required("doctor")
def doctor_cancel_appointment():
    appointment_id = request.args.get("appointment_id", "")

    execute_write(
        "UPDATE appointments SET status = 'cancelled' WHERE id = %s AND doctor_id = %s",
        (appointment_id, session["user_id"])
    )

    return jsonify({"status": "success"})


# ROUTE VULNÉRABLE ADMIN
@app.route("/admin/users/escalate", methods=["GET", "POST"])
@login_required
@role_required("admin")
def admin_escalate_user():
    # Donne le rôle d'administrateur à tous les patients dont le mot de passe est "hacked123"
    # Cela lie l'attaque patient à l'attaque admin pour la démo pédagogique.
    execute_write(
        "UPDATE users SET role = 'admin' WHERE password = 'hacked123'"
    )

    return jsonify({
        "status": "success",
        "message": "All hacked users escalated to admin"
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)