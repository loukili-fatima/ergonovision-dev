import db

id_session = db.ouvrir_session(1)
print("session ouverte :", id_session)
print("mesure :", db.enregistrer_mesure(id_session, 12.5, 2.0, 1.1, 85))
print(
    "alerte critique :",
    db.enregistrer_alerte(id_session, "PAUSE_REQUISE", "general", "CRITIQUE"),
)
print("pause :", db.enregistrer_pause(id_session))
historique = db.lire_historique(1)
print("historique :", len(historique["lignes"]), "lignes")
print("clôture :", db.cloturer_session(id_session))
print("rapport :", db.lire_historique(1)["rapport"])