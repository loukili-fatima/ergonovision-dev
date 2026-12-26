USE ergonovision;

INSERT IGNORE INTO utilisateur (id_user, nom, role) VALUES
(1, 'Employe1', 'employe'),
(2, 'DrMedecin', 'medecin');
SELECT * FROM utilisateur;