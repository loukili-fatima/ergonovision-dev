USE ergonovision;
INSERT INTO session_travail (id_user) VALUES (1);
SET @s = LAST_INSERT_ID();

INSERT INTO alerte (id_session, type_alerte, zone, gravite)
VALUES (@s, 'PAUSE_REQUISE', 'general', 'CRITIQUE');

INSERT INTO alerte (id_session, type_alerte, zone)
VALUES (@s, 'EPAULES_VOUTEES', 'epaules');

SELECT * FROM journal_critique;
INSERT INTO session_travail (id_user, debut)
VALUES (1, NOW() - INTERVAL 3 HOUR);
SET @s = LAST_INSERT_ID();

-- 1) doit être refusé : erreur 1644
INSERT INTO mesure (id_session, angle_nuque, incl_epaules, distance_rel, score)
VALUES (@s, 10, 2, 1.0, 80);

INSERT INTO pause (id_session) VALUES (@s);

-- 2) doit maintenant réussir
INSERT INTO mesure (id_session, angle_nuque, incl_epaules, distance_rel, score)
VALUES (@s, 10, 2, 1.0, 80);

INSERT INTO session_travail (id_user) VALUES (1);
SET @s = LAST_INSERT_ID();

-- répétition : la 3e doit être CRITIQUE
INSERT INTO alerte (id_session, type_alerte, zone) VALUES (@s, 'EPAULES_VOUTEES', 'epaules');
INSERT INTO alerte (id_session, type_alerte, zone) VALUES (@s, 'EPAULES_VOUTEES', 'epaules');
INSERT INTO alerte (id_session, type_alerte, zone) VALUES (@s, 'EPAULES_VOUTEES', 'epaules');

-- pause ignorée : la 2e doit être CRITIQUE
INSERT INTO alerte (id_session, type_alerte, zone, date_alerte)
VALUES (@s, 'PAUSE_REQUISE', 'general', NOW() - INTERVAL 15 MINUTE);
INSERT INTO alerte (id_session, type_alerte, zone) VALUES (@s, 'PAUSE_REQUISE', 'general');

SELECT type_alerte, gravite, date_alerte FROM alerte WHERE id_session = @s;
CALL sp_rapport_hebdo(1);
SELECT * FROM rapport_hebdo ORDER BY id_rapport DESC LIMIT 1;

SELECT * FROM v_historique_hebdo;
SELECT * FROM v_score_jour;

INSERT INTO session_travail (id_user) VALUES (1);
SET @s = LAST_INSERT_ID();

CALL sp_cloturer_session(@s);

SELECT * FROM session_travail WHERE id_session = @s;
SELECT * FROM rapport_hebdo ORDER BY id_rapport DESC LIMIT 1;

-- doit être refusé : déjà clôturée
CALL sp_cloturer_session(@s);