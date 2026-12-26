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
-- Procédure à curseur : rapport hebdomadaire
DELIMITER //
CREATE PROCEDURE IF NOT EXISTS sp_rapport_hebdo(IN p_id_user INT)
BEGIN
    -- 1. variables
    DECLARE v_fini   INT DEFAULT 0;
    DECLARE v_type   VARCHAR(30);
    DECLARE v_nombre INT;
    DECLARE v_total  INT DEFAULT 0;
    DECLARE v_texte  TEXT DEFAULT 'Alertes des 7 derniers jours : ';

    -- 2. curseur
    DECLARE cur CURSOR FOR
        SELECT a.type_alerte, COUNT(*)
        FROM alerte a
        JOIN session_travail s ON s.id_session = a.id_session
        WHERE s.id_user = p_id_user
          AND a.date_alerte >= NOW() - INTERVAL 7 DAY
        GROUP BY a.type_alerte;

    -- 3. gestionnaire de fin
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_fini = 1;

    OPEN cur;
    boucle: LOOP
        FETCH cur INTO v_type, v_nombre;
        IF v_fini = 1 THEN
            LEAVE boucle;
        END IF;
        SET v_texte = CONCAT(v_texte, v_type, ' = ', v_nombre, ' ; ');
        SET v_total = v_total + v_nombre;
    END LOOP;
    CLOSE cur;

    INSERT INTO rapport_hebdo (id_user, contenu)
    VALUES (p_id_user, CONCAT(v_texte, 'total = ', v_total));
END //
DELIMITER ;

-- Vue : alertes par utilisateur, jour et zone (7 jours)
CREATE OR REPLACE VIEW v_historique_hebdo AS
SELECT u.id_user,
       u.nom,
       DATE(a.date_alerte) AS jour,
       a.zone,
       COUNT(*) AS nb_alertes
FROM alerte a
JOIN session_travail s ON s.id_session = a.id_session
JOIN utilisateur u     ON u.id_user = s.id_user
WHERE a.date_alerte >= NOW() - INTERVAL 7 DAY
GROUP BY u.id_user, u.nom, DATE(a.date_alerte), a.zone;

-- Vue : score moyen par utilisateur et par jour
CREATE OR REPLACE VIEW v_score_jour AS
SELECT u.id_user,
       u.nom,
       DATE(m.date_mesure) AS jour,
       ROUND(AVG(m.score), 1) AS score_moyen
FROM mesure m
JOIN session_travail s ON s.id_session = m.id_session
JOIN utilisateur u     ON u.id_user = s.id_user
GROUP BY u.id_user, u.nom, DATE(m.date_mesure);
-- Procédure transactionnelle : clôturer une session
DELIMITER //
CREATE PROCEDURE IF NOT EXISTS sp_cloturer_session(IN p_id_session INT)
BEGIN
    DECLARE v_id_user INT DEFAULT NULL;

    -- en cas d'erreur : tout annuler
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT id_user INTO v_id_user
    FROM session_travail
    WHERE id_session = p_id_session AND fin IS NULL;

    IF v_id_user IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Session introuvable ou deja cloturee';
    END IF;

    UPDATE session_travail
    SET fin = NOW()
    WHERE id_session = p_id_session;

    CALL sp_rapport_hebdo(v_id_user);

    COMMIT;
END //
DELIMITER ;