-- db.sql

-- WARNING: Before running the application, ensure you have created the database:
-- CREATE DATABASE certificate_portal_db;
-- USE certificate_portal_db;

CREATE TABLE IF NOT EXISTS certificates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cert_id VARCHAR(50) UNIQUE NOT NULL,
    student_id VARCHAR(50) UNIQUE NOT NULL,
    student_name VARCHAR(255) NOT NULL,
    college_name VARCHAR(255) NOT NULL,
    phone_no VARCHAR(20) UNIQUE NOT NULL,
    domain VARCHAR(100) NOT NULL,
    duration VARCHAR(50) NOT NULL,
    join_date DATE NOT NULL,
    end_date DATE NOT NULL,
    qr_code_data TEXT NOT NULL,
    cert_file_path VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Note: User authentication is handled simply via config.py for this demo.
-- For production, you would need a separate 'users' table.
