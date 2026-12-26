-- Création de la base
CREATE DATABASE IF NOT EXISTS ergonovision
  CHARACTER SET utf8mb4;

USE ergonovision;

-- Table des utilisateurs
CREATE TABLE IF NOT EXISTS utilisateur (
    id_user  INT AUTO_INCREMENT PRIMARY KEY,
    nom  VARCHAR(100) NOT NULL,
    role ENUM('employe', 'medecin') NOT NULL
);
-- Table des sessions de travail
CREATE TABLE IF NOT EXISTS session_travail (
    id_session INT AUTO_INCREMENT PRIMARY KEY,
    id_user    INT NOT NULL,
    debut      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fin        DATETIME NULL,
    FOREIGN KEY (id_user) REFERENCES utilisateur(id_user)
);
