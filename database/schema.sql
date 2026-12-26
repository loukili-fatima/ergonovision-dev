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
-- Table des pauses
CREATE TABLE IF NOT EXISTS pause (
    id_pause   INT AUTO_INCREMENT PRIMARY KEY,
    id_session INT NOT NULL,
    date_pause DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_session) REFERENCES session_travail(id_session)
);

-- Table des mesures
CREATE TABLE IF NOT EXISTS mesure (
    id_mesure    INT AUTO_INCREMENT PRIMARY KEY,
    id_session   INT NOT NULL,
    angle_nuque  FLOAT NOT NULL,
    incl_epaules FLOAT NOT NULL,
    distance_rel FLOAT NOT NULL,
    score        INT NOT NULL CHECK (score BETWEEN 0 AND 100),
    date_mesure  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_session) REFERENCES session_travail(id_session)
);
-- Table des alertes
CREATE TABLE IF NOT EXISTS alerte (
    id_alerte   INT AUTO_INCREMENT PRIMARY KEY,
    id_session  INT NOT NULL,
    type_alerte ENUM('TETE_TROP_PROCHE', 'EPAULES_VOUTEES', 'PAUSE_REQUISE') NOT NULL,
    zone        ENUM('nuque', 'epaules', 'general') NOT NULL,
    gravite     ENUM('LEGERE', 'CRITIQUE') NOT NULL DEFAULT 'LEGERE',
    date_alerte DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_session) REFERENCES session_travail(id_session)
);

-- Journal des alertes critiques
CREATE TABLE IF NOT EXISTS journal_critique (
    id_journal INT AUTO_INCREMENT PRIMARY KEY,
    id_alerte  INT NOT NULL UNIQUE,
    date_copie DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_alerte) REFERENCES alerte(id_alerte)
);

-- Rapports hebdomadaires
CREATE TABLE IF NOT EXISTS rapport_hebdo (
    id_rapport      INT AUTO_INCREMENT PRIMARY KEY,
    id_user         INT NOT NULL,
    contenu         TEXT NOT NULL,
    date_generation DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_user) REFERENCES utilisateur(id_user)
);
-- Trigger : journaliser les alertes critiques
DELIMITER //
CREATE TRIGGER IF NOT EXISTS trg_alerte_critique
AFTER INSERT ON alerte
FOR EACH ROW
BEGIN
    IF NEW.gravite = 'CRITIQUE' THEN
        INSERT INTO journal_critique (id_alerte)
        VALUES (NEW.id_alerte);
    END IF;
END //
DELIMITER ;
-- Trigger : bloquer après 2 h sans pause
DELIMITER //
CREATE TRIGGER IF NOT EXISTS trg_bloque_session
BEFORE INSERT ON mesure
FOR EACH ROW
BEGIN
    DECLARE v_reference DATETIME;

    SELECT COALESCE(MAX(p.date_pause), MAX(s.debut))
    INTO v_reference
    FROM session_travail s
    LEFT JOIN pause p ON p.id_session = s.id_session
    WHERE s.id_session = NEW.id_session;

    IF TIMESTAMPDIFF(MINUTE, v_reference, NEW.date_mesure) > 120 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Session bloquee : faites une pause';
    END IF;
END //
DELIMITER ;
-- Trigger : décider si une alerte est critique
DELIMITER //
CREATE TRIGGER IF NOT EXISTS trg_gravite_alerte
BEFORE INSERT ON alerte
FOR EACH ROW
BEGIN
    DECLARE v_repetitions INT;
    DECLARE v_ignorees INT;

    -- même alerte dans les 10 dernières minutes
    SELECT COUNT(*) INTO v_repetitions
    FROM alerte
    WHERE id_session = NEW.id_session
      AND type_alerte = NEW.type_alerte
      AND date_alerte BETWEEN NEW.date_alerte - INTERVAL 10 MINUTE
                          AND NEW.date_alerte;

    -- anciennes demandes de pause restées sans pause
    SELECT COUNT(*) INTO v_ignorees
    FROM alerte a
    WHERE a.id_session = NEW.id_session
      AND a.type_alerte = 'PAUSE_REQUISE'
      AND a.date_alerte <= NEW.date_alerte - INTERVAL 10 MINUTE
      AND NOT EXISTS (SELECT 1 FROM pause p
                      WHERE p.id_session = a.id_session
                        AND p.date_pause >= a.date_alerte);

    IF v_repetitions >= 2
       OR (NEW.type_alerte = 'PAUSE_REQUISE' AND v_ignorees > 0) THEN
        SET NEW.gravite = 'CRITIQUE';
    END IF;
END //
DELIMITER ;
