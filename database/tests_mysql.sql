USE ergonovision;
INSERT INTO session_travail (id_user) VALUES (1);
SET @s = LAST_INSERT_ID();

INSERT INTO alerte (id_session, type_alerte, zone, gravite)
VALUES (@s, 'PAUSE_REQUISE', 'general', 'CRITIQUE');

INSERT INTO alerte (id_session, type_alerte, zone)
VALUES (@s, 'EPAULES_VOUTEES', 'epaules');

SELECT * FROM journal_critique;