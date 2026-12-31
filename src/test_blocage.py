# test_blocage.py : vérifie le blocage après 2 h sans pause
import db

id_session = db.ouvrir_session(1)
db.ecrire(
    "employe",
    "UPDATE session_travail SET debut = NOW() - INTERVAL 3 HOUR"
    " WHERE id = %s",
    (id_session,),
)
print("sans pause :", db.enregistrer_mesure(id_session, 10, 2, 1.0, 80))
db.enregistrer_pause(id_session)
print("après une pause :", db.enregistrer_mesure(id_session, 10, 2, 1.0, 80))