
from vision import NEZ, OREILLE_G, OREILLE_D, EPAULE_G, EPAULE_D, mesurer


def fabriquer(nez, oreille_g, oreille_d, epaule_g, epaule_d):
    points = [(0, 0)] * 33
    points[NEZ] = nez
    points[OREILLE_G] = oreille_g
    points[OREILLE_D] = oreille_d
    points[EPAULE_G] = epaule_g
    points[EPAULE_D] = epaule_d
    return points


def arrondir(mesures):
    resultat = {}
    for nom in mesures:
        resultat[nom] = round(mesures[nom], 2)
    return resultat


cas = {
    "1 droite": ((300, 150), (270, 170), (330, 170), (400, 350), (200, 350)),
    "2 penchee": ((400, 150), (370, 170), (430, 170), (400, 350), (200, 350)),
    "3 epaule": ((300, 150), (270, 170), (330, 170), (400, 370), (200, 350)),
    "4 hausse": ((300, 150), (270, 170), (330, 170), (400, 310), (200, 310)),
    "5 proche": ((300, 100), (255, 125), (345, 125), (450, 400), (150, 400)),
}

for nom in cas:
    nez, og, od, eg, ed = cas[nom]
    points = fabriquer(nez, og, od, eg, ed)
    print(nom, ":", arrondir(mesurer(points)))