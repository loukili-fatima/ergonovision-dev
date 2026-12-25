# angle_nuque = 12.5
# score = 82
# nom_zone = "nuque"
# print("Zone :", nom_zone)
# print(f"Angle : {angle_nuque} degrés, score : {score}/100")
# print(type(angle_nuque), type(score), type(nom_zone))


# texte = input("Combien de minutes assis ? ")
# minutes = int(texte)
# print(f"Vous êtes assis depuis {minutes} minutes")


minutes = int(input("Combien de minutes assis ? "))

if minutes >= 50:
    print("Pause requise")
elif minutes >= 40:
    print("Pause bientôt")
else:
    print("Tout va bien")