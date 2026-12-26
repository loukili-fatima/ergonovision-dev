USE ergonovision;

CREATE USER IF NOT EXISTS 'employe'@'localhost' IDENTIFIED BY 'Emp#2026';
CREATE USER IF NOT EXISTS 'medecin'@'localhost' IDENTIFIED BY 'Med#2026';

-- L'employé enregistre ses données
GRANT INSERT ON ergonovision.session_travail TO 'employe'@'localhost';
GRANT INSERT ON ergonovision.pause           TO 'employe'@'localhost';
GRANT INSERT ON ergonovision.mesure          TO 'employe'@'localhost';
GRANT INSERT ON ergonovision.alerte          TO 'employe'@'localhost';
GRANT EXECUTE ON PROCEDURE ergonovision.sp_cloturer_session TO 'employe'@'localhost';

-- Le médecin lit seulement
GRANT SELECT ON ergonovision.v_historique_hebdo TO 'medecin'@'localhost';
GRANT SELECT ON ergonovision.v_score_jour       TO 'medecin'@'localhost';
GRANT SELECT ON ergonovision.rapport_hebdo      TO 'medecin'@'localhost';
GRANT SELECT ON ergonovision.journal_critique   TO 'medecin'@'localhost';
