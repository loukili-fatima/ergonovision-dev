
from vision import choisir_alerte, calculer_score, comparer, moyenner

print("--- moyenner")
liste = [
    {"nuque": 2, "epaules": 1, "largeur": 200, "cou": 1.0},
    {"nuque": 4, "epaules": 3, "largeur": 210, "cou": 0.5},
]
print(moyenner(liste))

print("--- comparer")
reference = {"nuque": 2.0, "epaules": 1.0, "largeur": 200.0, "cou": 0.9}
mesures = {"nuque": 12.0, "epaules": 3.0, "largeur": 240.0, "cou": 0.45}
print(comparer(mesures, reference))

print("--- choisir_alerte (minutes, distance, cou)")
print(choisir_alerte(60, 1.0, 1.0))
print(choisir_alerte(10, 1.4, 1.0))
print(choisir_alerte(10, 1.0, 0.7))
print(choisir_alerte(10, 1.0, 1.0))
print(choisir_alerte(60, 1.5, 0.5))

print("--- calculer_score")
bonne = {"nuque": 0, "epaules": 0, "distance": 1.0, "cou": 1.0}
proche = {"nuque": 0, "epaules": 0, "distance": 1.3, "cou": 1.0}
voutee = {"nuque": 0, "epaules": 0, "distance": 1.0, "cou": 0.7}
penchee = {"nuque": 10, "epaules": 0, "distance": 1.0, "cou": 1.0}
melange = {"nuque": 10, "epaules": 0, "distance": 1.1, "cou": 0.9}
catastrophe = {"nuque": 40, "epaules": 20, "distance": 1.5, "cou": 0.5}
for nom, ecarts in (("bonne", bonne), ("proche", proche), ("voutee", voutee),
                    ("penchee", penchee), ("melange", melange),
                    ("catastrophe", catastrophe)):
    print(nom, ":", calculer_score(ecarts))