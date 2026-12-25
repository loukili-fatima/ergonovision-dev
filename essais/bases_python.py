# angle_nuque = 12.5
# score = 82
# nom_zone = "nuque"
# print("Zone :", nom_zone)
# print(f"Angle : {angle_nuque} degrés, score : {score}/100")
# print(type(angle_nuque), type(score), type(nom_zone))


# texte = input("Combien de minutes assis ? ")
# minutes = int(texte)
# print(f"Vous êtes assis depuis {minutes} minutes")


# minutes = int(input("Combien de minutes assis ? "))

# if minutes >= 50:
#     print("Pause requise")
# elif minutes >= 40:
#     print("Pause bientôt")
# else:
#     print("Tout va bien")



# points = [(320, 180), (402, 351), (240, 351)]
# print(points[0])
# print(points[-1])
# x, y = points[1]
# print("x =", x, "y =", y)
# for point in points:
#     print("point :", point)
# points.append((300, 200))
# print("nombre de points :", len(points))


# conseils = {
#     "TETE_TROP_PROCHE": "Reculez de 20 cm.",
#     "EPAULES_VOUTEES": "Roulez les épaules.",
#     "PAUSE_REQUISE": "Levez-vous 3 minutes.",
# }
# print(conseils["PAUSE_REQUISE"])
# print(conseils.get("INCONNUE"))


# def resume(minutes, score):
#     if minutes >= 50:
#         etat = "pause"
#     else:
#         etat = "ok"
#     return etat, score


# etat, note = resume(55, 70)
# print(etat, note)



def choisir_alerte(minutes, distance, cou):
    match minutes, distance, cou:
        case m, _, _ if m >= 50:
            return "PAUSE_REQUISE"
        case _, d, _ if d > 1.25:
            return "TETE_TROP_PROCHE"
        case _, _, c if c < 0.8:
            return "EPAULES_VOUTEES"
        case _:
            return None


print(choisir_alerte(60, 1.0, 1.0))
print(choisir_alerte(10, 1.4, 1.0))
print(choisir_alerte(10, 1.0, 0.7))
print(choisir_alerte(10, 1.0, 1.0))


while (saisie := input("Minutes assis (stop pour finir) : ")) != "stop":
    minutes = int(saisie)
    print(choisir_alerte(minutes, 1.0, 1.0))