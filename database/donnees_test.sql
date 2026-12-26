USE ergonovision;

INSERT IGNORE INTO utilisateur (id_user, nom, role) VALUES
(1, 'Employe1', 'employe'),
(2, 'DrMedecin', 'medecin');
SELECT * FROM utilisateur;

-- ===== Il y a 6 jours : mauvaise journée pour la nuque =====
SET @d = NOW() - INTERVAL 6 DAY - INTERVAL 1 HOUR;
INSERT INTO session_travail (id_user, debut, fin) VALUES (1, @d, @d + INTERVAL 1 HOUR);
SET @s = LAST_INSERT_ID();
INSERT INTO mesure (id_session, angle_nuque, incl_epaules, distance_rel, score, date_mesure) VALUES
(@s, 22, 4, 1.30, 55, @d + INTERVAL 5 MINUTE),
(@s, 18, 3, 1.20, 62, @d + INTERVAL 30 MINUTE);
INSERT INTO alerte (id_session, type_alerte, zone, date_alerte) VALUES
(@s, 'TETE_TROP_PROCHE', 'nuque', @d + INTERVAL 5 MINUTE),
(@s, 'TETE_TROP_PROCHE', 'nuque', @d + INTERVAL 20 MINUTE),
(@s, 'TETE_TROP_PROCHE', 'nuque', @d + INTERVAL 40 MINUTE);

-- ===== Il y a 4 jours : épaules =====
SET @d = NOW() - INTERVAL 4 DAY - INTERVAL 1 HOUR;
INSERT INTO session_travail (id_user, debut, fin) VALUES (1, @d, @d + INTERVAL 1 HOUR);
SET @s = LAST_INSERT_ID();
INSERT INTO mesure (id_session, angle_nuque, incl_epaules, distance_rel, score, date_mesure) VALUES
(@s, 10, 8, 1.05, 70, @d + INTERVAL 10 MINUTE),
(@s, 9, 6, 1.00, 78, @d + INTERVAL 40 MINUTE);
INSERT INTO alerte (id_session, type_alerte, zone, date_alerte) VALUES
(@s, 'EPAULES_VOUTEES', 'epaules', @d + INTERVAL 10 MINUTE),
(@s, 'EPAULES_VOUTEES', 'epaules', @d + INTERVAL 35 MINUTE);

-- ===== Il y a 2 jours : pause =====
SET @d = NOW() - INTERVAL 2 DAY - INTERVAL 1 HOUR;
INSERT INTO session_travail (id_user, debut, fin) VALUES (1, @d, @d + INTERVAL 1 HOUR);
SET @s = LAST_INSERT_ID();
INSERT INTO mesure (id_session, angle_nuque, incl_epaules, distance_rel, score, date_mesure) VALUES
(@s, 7, 2, 1.00, 88, @d + INTERVAL 15 MINUTE);
INSERT INTO alerte (id_session, type_alerte, zone, date_alerte) VALUES
(@s, 'PAUSE_REQUISE', 'general', @d + INTERVAL 50 MINUTE);

-- ===== Aujourd'hui : une alerte critique =====
SET @d = NOW() - INTERVAL 1 HOUR;
INSERT INTO session_travail (id_user, debut) VALUES (1, @d);
SET @s = LAST_INSERT_ID();
INSERT INTO mesure (id_session, angle_nuque, incl_epaules, distance_rel, score, date_mesure) VALUES
(@s, 15, 5, 1.15, 65, @d + INTERVAL 10 MINUTE);
INSERT INTO alerte (id_session, type_alerte, zone, gravite, date_alerte) VALUES
(@s, 'EPAULES_VOUTEES', 'epaules', 'CRITIQUE', @d + INTERVAL 10 MINUTE);

SELECT * FROM v_historique_hebdo ORDER BY jour;
SELECT * FROM v_score_jour ORDER BY jour;