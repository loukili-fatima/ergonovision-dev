-- Création de la base
CREATE DATABASE IF NOT EXISTS ergonovision
  CHARACTER SET utf8mb4;

USE ergonovision;

-- Table des utilisateurs
CREATE TABLE IF NOT EXISTS utilisateur (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    nom  VARCHAR(100) NOT NULL,
    role ENUM('employe', 'medecin') NOT NULL
);
SHOW TABLES;
DESCRIBE utilisateur;