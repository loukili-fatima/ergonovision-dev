-- Tests des droits

USE ergonovision;

-- ===== Connexion : Ergo employe =====
-- autorisé
INSERT INTO session_travail (id_user) VALUES (1);

-- refusé
SELECT * FROM rapport_hebdo;

-- ===== Connexion : Ergo medecin =====
-- autorisé
SELECT * FROM v_historique_hebdo;

-- refusé (erreur 1142)
INSERT INTO alerte (id_session, type_alerte, zone)
VALUES (1, 'PAUSE_REQUISE', 'general');