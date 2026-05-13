DROP DATABASE IF EXISTS esante_db;

CREATE DATABASE esante_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE esante_db;

SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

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
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    appointment_date DATETIME NOT NULL,
    status ENUM('confirmed', 'cancelled', 'completed') DEFAULT 'confirmed',
    reason VARCHAR(255),
    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE medical_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    diagnosis VARCHAR(255),
    allergies VARCHAR(255),
    treatment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE medical_notes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    note TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE CASCADE
) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO users (username, password, full_name, email, role, phone, blood_type, specialty) VALUES
('admin', 'admin123', 'Admin E-Santé', 'admin@esante.local', 'admin', '0600000000', NULL, NULL),
('dr_salma', 'doctor123', 'Dr. Salma Bennani', 'salma@esante.local', 'doctor', '0611111111', NULL, 'Médecine générale'),
('dr_amine', 'doctor123', 'Dr. Amine El Fassi', 'amine@esante.local', 'doctor', '0622222222', NULL, 'Cardiologie'),
('youssef', 'password123', 'Youssef El Amrani', 'youssef@esante.local', 'patient', '0633333333', 'O+', NULL),
('fatima', 'password123', 'Fatima Zahra Alaoui', 'fatima@esante.local', 'patient', '0644444444', 'A+', NULL),
('dr_hassan', 'doctor123', 'Dr. Hassan Idrissi', 'hassan@esante.local', 'doctor', '0655555555', NULL, 'Dermatologie'),
('ahmed', 'password123', 'Ahmed Tazi', 'ahmed@esante.local', 'patient', '0666666666', 'B+', NULL),
('khadija', 'password123', 'Khadija Mansouri', 'khadija@esante.local', 'patient', '0677777777', 'AB+', NULL),
('omar', 'password123', 'Omar Chraibi', 'omar@esante.local', 'patient', '0688888888', 'O-', NULL),
('aicha', 'password123', 'Aicha Lahlou', 'aicha@esante.local', 'patient', '0699999999', 'A-', NULL),
('brahim', 'password123', 'Brahim Berrada', 'brahim@esante.local', 'patient', '0610101010', 'B-', NULL);

INSERT INTO appointments (patient_id, doctor_id, appointment_date, status, reason) VALUES
(4, 2, '2026-05-10 10:00:00', 'confirmed', 'Consultation générale'),
(4, 3, '2026-05-15 14:30:00', 'confirmed', 'Contrôle cardiologie'),
(5, 2, '2026-05-12 09:00:00', 'confirmed', 'Analyse et suivi médical'),
(7, 6, '2026-05-11 09:00:00', 'completed', 'Problème de peau'),
(8, 2, '2026-05-14 11:00:00', 'confirmed', 'Visite annuelle'),
(9, 3, '2026-05-16 10:30:00', 'confirmed', 'Palpitations'),
(10, 6, '2026-05-18 15:00:00', 'confirmed', 'Contrôle dermatologique'),
(11, 2, '2026-05-20 09:30:00', 'confirmed', 'Fièvre et toux'),
(4, 6, '2026-05-22 14:00:00', 'confirmed', 'Acné'),
(5, 3, '2026-05-25 11:30:00', 'cancelled', 'Indisponibilité');

INSERT INTO medical_records (patient_id, diagnosis, allergies, treatment) VALUES
(4, 'Fatigue chronique légère', 'Aucune allergie connue', 'Repos, hydratation, bilan sanguin'),
(5, 'Suivi médical général', 'Pénicilline', 'Contrôle régulier'),
(7, 'Acné sévère', 'Aucune', 'Crème et antibiotiques'),
(8, 'En bonne santé', 'Pollen', 'Antihistaminiques si besoin'),
(9, 'Hypertension légère', 'Arachides', 'Régime sans sel');

INSERT INTO medical_notes (patient_id, doctor_id, note) VALUES
(4, 2, 'Patient stable. Recommandation : suivi dans deux semaines.'),
(4, 3, 'Contrôle cardiaque prévu. Aucun signe critique observé.'),
(5, 2, 'Patiente à suivre pour réaction allergique connue.'),
(7, 6, 'Prescription donnée pour 3 mois.'),
(8, 2, 'Rien à signaler. Patiente en pleine forme.'),
(9, 3, 'Holter 24h prescrit pour vérifier le rythme cardiaque.');