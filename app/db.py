import mysql.connector
from mysql.connector import Error


def get_connection():
    try:
        connection = mysql.connector.connect(
            host="db",
            port=3306,
            user="root",
            password="root",
            database="esante_db",
            charset="utf8mb4",
            collation="utf8mb4_unicode_ci",
            use_unicode=True
        )
        return connection

    except Error as e:
        print("Erreur de connexion à MySQL :", e)
        return None


def execute_select(query, params=None, fetchone=False):
    connection = get_connection()

    if connection is None:
        return None

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())

        if fetchone:
            result = cursor.fetchone()
        else:
            result = cursor.fetchall()

        cursor.close()
        connection.close()
        return result

    except Error as e:
        print("Erreur SQL :", e)
        return None


def test_connection():
    connection = get_connection()

    if connection is None:
        return False, "Connexion échouée"

    try:
        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE();")
        database_name = cursor.fetchone()

        cursor.close()
        connection.close()

        return True, f"Connexion réussie à la base : {database_name[0]}"

    except Error as e:
        return False, f"Erreur SQL : {e}"


# ---------------------------
# AUTH
# ---------------------------
def get_user_by_credentials(username, password):
    query = """
        SELECT id, username, full_name, email, role, phone, blood_type, specialty
        FROM users
        WHERE username = %s AND password = %s
    """
    return execute_select(query, (username, password), fetchone=True)


# ---------------------------
# ADMIN
# ---------------------------
def get_admin_stats():
    total_users = execute_select(
        "SELECT COUNT(*) AS total FROM users",
        fetchone=True
    )

    total_doctors = execute_select(
        "SELECT COUNT(*) AS total FROM users WHERE role = 'doctor'",
        fetchone=True
    )

    total_patients = execute_select(
        "SELECT COUNT(*) AS total FROM users WHERE role = 'patient'",
        fetchone=True
    )

    total_appointments = execute_select(
        "SELECT COUNT(*) AS total FROM appointments",
        fetchone=True
    )

    return {
        "total_users": total_users["total"] if total_users else 0,
        "total_doctors": total_doctors["total"] if total_doctors else 0,
        "total_patients": total_patients["total"] if total_patients else 0,
        "total_appointments": total_appointments["total"] if total_appointments else 0
    }


def get_all_users():
    query = """
        SELECT id, full_name, username, email, role, phone, blood_type, specialty
        FROM users
        ORDER BY role, full_name
    """
    return execute_select(query)


def get_recent_appointments():
    query = """
        SELECT 
            a.id,
            p.full_name AS patient,
            d.full_name AS doctor,
            a.appointment_date,
            a.status,
            a.reason
        FROM appointments a
        JOIN users p ON a.patient_id = p.id
        JOIN users d ON a.doctor_id = d.id
        ORDER BY a.appointment_date DESC
        LIMIT 8
    """
    return execute_select(query)


# ---------------------------
# DOCTOR
# ---------------------------
def get_doctor_stats(doctor_id):
    total_appointments = execute_select(
        "SELECT COUNT(*) AS total FROM appointments WHERE doctor_id = %s",
        (doctor_id,),
        fetchone=True
    )

    total_patients = execute_select(
        "SELECT COUNT(DISTINCT patient_id) AS total FROM appointments WHERE doctor_id = %s",
        (doctor_id,),
        fetchone=True
    )

    total_notes = execute_select(
        "SELECT COUNT(*) AS total FROM medical_notes WHERE doctor_id = %s",
        (doctor_id,),
        fetchone=True
    )

    return {
        "total_appointments": total_appointments["total"] if total_appointments else 0,
        "total_patients": total_patients["total"] if total_patients else 0,
        "total_notes": total_notes["total"] if total_notes else 0
    }


def get_doctor_appointments(doctor_id):
    query = """
        SELECT
            a.id,
            p.full_name AS patient,
            a.appointment_date,
            a.status,
            a.reason
        FROM appointments a
        JOIN users p ON a.patient_id = p.id
        WHERE a.doctor_id = %s
        ORDER BY a.appointment_date ASC
    """
    return execute_select(query, (doctor_id,))


def get_doctor_patients(doctor_id):
    query = """
        SELECT DISTINCT
            p.id,
            p.full_name,
            p.email,
            p.phone,
            p.blood_type
        FROM appointments a
        JOIN users p ON a.patient_id = p.id
        WHERE a.doctor_id = %s
        ORDER BY p.full_name
    """
    return execute_select(query, (doctor_id,))


# ---------------------------
# PATIENT
# ---------------------------
def get_patient_profile(patient_id):
    query = """
        SELECT id, full_name, username, email, role, phone, blood_type
        FROM users
        WHERE id = %s
    """
    return execute_select(query, (patient_id,), fetchone=True)


def get_patient_appointments(patient_id):
    query = """
        SELECT
            a.id,
            d.full_name AS doctor,
            d.specialty,
            a.appointment_date,
            a.status,
            a.reason
        FROM appointments a
        JOIN users d ON a.doctor_id = d.id
        WHERE a.patient_id = %s
        ORDER BY a.appointment_date ASC
    """
    return execute_select(query, (patient_id,))


def get_patient_record(patient_id):
    query = """
        SELECT
            diagnosis,
            allergies,
            treatment,
            created_at
        FROM medical_records
        WHERE patient_id = %s
        ORDER BY created_at DESC
        LIMIT 1
    """
    return execute_select(query, (patient_id,), fetchone=True)


def get_patient_notes(patient_id):
    query = """
        SELECT
            d.full_name AS doctor,
            mn.note,
            mn.created_at
        FROM medical_notes mn
        JOIN users d ON mn.doctor_id = d.id
        WHERE mn.patient_id = %s
        ORDER BY mn.created_at DESC
    """
    return execute_select(query, (patient_id,))


# ---------------------------
# WRITE OPERATIONS
# ---------------------------
def execute_write(query, params=None):
    connection = get_connection()

    if connection is None:
        return False, "Connexion à la base échouée"

    try:
        cursor = connection.cursor()
        cursor.execute(query, params or ())
        connection.commit()

        cursor.close()
        connection.close()

        return True, "Opération effectuée avec succès"

    except Error as e:
        return False, f"Erreur SQL : {e}"


# ---------------------------
# PATIENT ACTIONS
# ---------------------------
def update_patient_password_vulnerable(patient_id, new_password):
    """
    Fonction volontairement vulnérable :
    - pas de vérification de l'ancien mot de passe
    - pas de token anti-CSRF
    - pas de confirmation forte
    - mot de passe stocké en clair pour simplifier le TP
    """
    query = """
        UPDATE users
        SET password = %s
        WHERE id = %s AND role = 'patient'
    """
    return execute_write(query, (new_password, patient_id))


def cancel_patient_appointment_vulnerable(appointment_id, patient_id):
    """
    Fonction volontairement vulnérable :
    - pas de token anti-CSRF
    - action sensible directe
    """
    query = """
        UPDATE appointments
        SET status = 'cancelled'
        WHERE id = %s AND patient_id = %s
    """
    return execute_write(query, (appointment_id, patient_id))


# ---------------------------
# ADMIN ACTIONS
# ---------------------------
def add_user(
    username,
    password,
    full_name,
    email,
    role,
    phone=None,
    blood_type=None,
    specialty=None
):
    query = """
        INSERT INTO users (
            username,
            password,
            full_name,
            email,
            role,
            phone,
            blood_type,
            specialty
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    return execute_write(
        query,
        (
            username,
            password,
            full_name,
            email,
            role,
            phone,
            blood_type,
            specialty
        )
    )


def update_user(user_id, full_name, email, role, phone, blood_type, specialty):
    query = """
        UPDATE users
        SET full_name = %s,
            email = %s,
            role = %s,
            phone = %s,
            blood_type = %s,
            specialty = %s
        WHERE id = %s
    """
    return execute_write(
        query,
        (
            full_name,
            email,
            role,
            phone,
            blood_type,
            specialty,
            user_id
        )
    )