CREATE DATABASE IF NOT EXISTS face_auth_bank;

USE face_auth_bank;

CREATE TABLE users(
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    customer_id VARCHAR(50),
    mobile VARCHAR(20),
    email VARCHAR(100),
    account VARCHAR(50),
    password VARCHAR(100),
    face_path VARCHAR(255)
);

CREATE TABLE otp_table(
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id VARCHAR(50),
    otp VARCHAR(10)
);