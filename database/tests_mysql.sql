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