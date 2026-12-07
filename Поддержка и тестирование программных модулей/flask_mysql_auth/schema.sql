CREATE DATABASE IF NOT EXISTS flask_auth DEFAULT CHARACTER SET utf8mb4;
USE flask_auth;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_name VARCHAR(64) NOT NULL UNIQUE,
    user_password VARCHAR(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Учебная запись из задания. При повторном запуске пароль не меняется.
INSERT INTO users (user_name, user_password)
VALUES ('Vladimir Putin', '123456789')
ON DUPLICATE KEY UPDATE user_name = users.user_name;
