CREATE DATABASE IF NOT EXISTS esante_db;
USE esante_db;

DROP TABLE IF EXISTS medical_notes;
DROP TABLE IF EXISTS medical_records;
DROP TABLE IF EXISTS appointments;
DROP TABLE IF EXISTS users;


CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    role ENUM('admin', 'doctor', 'patient') NOT NULL,
    phone VARCHAR(20),
    blood_type VARCHAR(5),
    specialty VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    appointment_date DATETIME NOT NULL,
    status ENUM('confirmed', 'cancelled', 'completed') DEFAULT 'confirmed',
    reason VARCHAR(255),
    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE medical_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    diagnosis VARCHAR(255),
    allergies VARCHAR(255),
    treatment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE medical_notes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    note TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE CASCADE
);

INSERT INTO users (username, password, full_name, email, role, phone, blood_type, specialty) VALUES
('admin', 'admin123', 'Admin E-Santé', 'admin@esante.local', 'admin', '0600000000', NULL, NULL),
('dr_salma', 'doctor123', 'Dr. Salma Bennani', 'salma@esante.local', 'doctor', '0611111111', NULL, 'Médecine générale'),
('dr_amine', 'doctor123', 'Dr. Amine El Fassi', 'amine@esante.local', 'doctor', '0622222222', NULL, 'Cardiologie'),
('youssef', 'password123', 'Youssef El Amrani', 'youssef@esante.local', 'patient', '0633333333', 'O+', NULL),
('fatima', 'password123', 'Fatima Zahra Alaoui', 'fatima@esante.local', 'patient', '0644444444', 'A+', NULL);

INSERT INTO appointments (patient_id, doctor_id, appointment_date, status, reason) VALUES
(4, 2, '2026-05-10 10:00:00', 'confirmed', 'Consultation générale'),
(4, 3, '2026-05-15 14:30:00', 'confirmed', 'Contrôle cardiologie'),
(5, 2, '2026-05-12 09:00:00', 'confirmed', 'Analyse et suivi médical');

INSERT INTO medical_records (patient_id, diagnosis, allergies, treatment) VALUES
(4, 'Fatigue chronique légère', 'Aucune allergie connue', 'Repos, hydratation, bilan sanguin'),
(5, 'Suivi médical général', 'Pénicilline', 'Contrôle régulier');

INSERT INTO medical_notes (patient_id, doctor_id, note) VALUES
(4, 2, 'Patient stable. Recommandation : suivi dans deux semaines.'),
(4, 3, 'Contrôle cardiaque prévu. Aucun signe critique observé.'),
(5, 2, 'Patiente à suivre pour réaction allergique connue.');