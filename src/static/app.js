// ===== 1. Réglages et textes =====
const MINUTES_PAUSE = 50; // doit rester égal à SEUIL_PAUSE de vision.py
const TITRES = {
  TETE_TROP_PROCHE: "Vous êtes trop près de l'écran",
  EPAULES_VOUTEES: "Vos épaules se voûtent",
  PAUSE_REQUISE: "Il est temps de faire une pause",
};

let modeDemo = false;
const heureDebut = Date.now();

function el(id) {
  return document.getElementById(id);
}

// ===== 2. Vue employé =====
function simulerEtat() {
  const secondes = (Date.now() - heureDebut) / 1000;
  const mauvais = Math.sin(secondes / 7) > 0.5;
  return {
    personne: true,
    calibre: true,
    en_calibration: false,
    score: mauvais ? 46 : 88 - Math.round(3 * Math.sin(secondes)),
    alerte: mauvais ? "EPAULES_VOUTEES" : null,
    conseil: mauvais ? "Roulez les épaules en arrière 10 fois." : null,
    minutes: 18 + secondes / 20,
    zones: { nuque: true, epaules: !mauvais },
    erreur: null,
  };
}

async function lireEtat() {
  try {
    const reponse = await fetch("/api/etat");
    if (!reponse.ok) {
      throw new Error("réponse refusée");
    }
    modeDemo = false;
    return await reponse.json();
  } catch (erreur) {
    modeDemo = true;
    return simulerEtat();
  }
}

function couleurScore(score) {
  if (score >= 70) {
    return "var(--menthe)";
  }
  if (score >= 40) {
    return "var(--ambre)";
  }
  return "var(--corail)";
}

function ecrireBandeau(symbole, titre, texte, enAlerte) {
  el("pt").textContent = symbole;
  el("a-titre").textContent = titre;
  el("a-texte").textContent = texte;
  el("alerte").classList.toggle("mal", enAlerte);
}

function afficher(etat) {
  const score = etat.score;
  const couleur = score === null ? "var(--violet)" : couleurScore(score);
  document.documentElement.style.setProperty("--etat", couleur);
  el("score").textContent = score === null ? "--" : score;
  el("jauge").style.strokeDasharray = (score === null ? 0 : score) + " 100";

  el("minutes").textContent = Math.floor(etat.minutes);
  const part = Math.min(100, (etat.minutes / MINUTES_PAUSE) * 100);
  el("barre").style.width = part + "%";

  const zones = etat.zones || { nuque: true, epaules: true };
  el("z-nuque").classList.toggle("mal", !zones.nuque);
  el("z-epaules-g").classList.toggle("mal", !zones.epaules);
  el("z-epaules-d").classList.toggle("mal", !zones.epaules);

  if (etat.erreur) {
    ecrireBandeau("!", "Problème de webcam", etat.erreur, true);
  } else if (etat.blocage) {
    ecrireBandeau(
      "!",
      "Session bloquée",
      etat.blocage + ". Cliquez sur « J'ai fait ma pause ».",
      true
    );
  } else if (etat.info) {
    ecrireBandeau("i", "Information", etat.info, false);
  } else if (etat.en_calibration) {
    ecrireBandeau(
      "…",
      "Calibration en cours",
      "Gardez le dos droit et regardez l'écran.",
      false
    );
  } else if (!etat.calibre) {
    ecrireBandeau(
      "1",
      "Calibrez votre bonne posture",
      "Asseyez-vous bien droit puis cliquez sur Calibrer.",
      false
    );
  } else if (!etat.personne) {
    ecrireBandeau(
      "?",
      "Aucune personne détectée",
      "Placez-vous face à la caméra.",
      false
    );
  } else if (etat.alerte) {
    ecrireBandeau(
      "!",
      TITRES[etat.alerte] || "Alerte posture",
      etat.conseil || "Corrigez votre posture.",
      true
    );
  } else {
    ecrireBandeau("✓", "Bonne posture", "Continuez ainsi.", false);
  }

  if (modeDemo) {
    el("statut").textContent = "Mode démonstration (serveur non joignable)";
  } else if (etat.base_ok === false) {
    el("statut").textContent = "Webcam active, base de données indisponible";
  } else {
    el("statut").textContent = etat.statut || "Connecté";
  }
}

async function boucle() {
  afficher(await lireEtat());
  setTimeout(boucle, 700);
}

async function envoyer(adresse) {
  try {
    const reponse = await fetch(adresse, { method: "POST" });
    if (reponse.ok) {
      afficher(await lireEtat());
    }
  } catch (erreur) {
    // serveur non joignable : on ne fait rien
  }
}

el("bt-calibrer").addEventListener("click", () => envoyer("/api/calibrer"));
el("bt-pause").addEventListener("click", () => envoyer("/api/pause"));
el("bt-minutes").addEventListener("click", () => envoyer("/api/ajouter_minutes"));
el("video").addEventListener("error", () => {
  el("video").style.display = "none";
});

// ===== 3. Vue médecin =====
const ZONES_CARTE = [
  ["nuque", "Nuque"],
  ["epaules", "Épaules"],
  ["general", "Pauses"],
];

function formaterJour(date) {
  const mois = String(date.getMonth() + 1).padStart(2, "0");
  const jour = String(date.getDate()).padStart(2, "0");
  return date.getFullYear() + "-" + mois + "-" + jour;
}

function derniersJours() {
  const jours = [];
  for (let i = 6; i >= 0; i--) {
    const date = new Date();
    date.setDate(date.getDate() - i);
    jours.push(formaterJour(date));
  }
  return jours;
}

function donneesDemo() {
  const lignes = [];
  const jours = derniersJours();
  for (let i = 0; i < jours.length; i++) {
    for (let k = 0; k < ZONES_CARTE.length; k++) {
      const facteur = ZONES_CARTE[k][0] === "epaules" ? 9 : 5;
      const nb = Math.round(Math.abs(Math.sin(i * 1.7 + k * 2.3)) * facteur);
      if (nb > 0) {
        lignes.push({ jour: jours[i], zone: ZONES_CARTE[k][0], nb: nb });
      }
    }
  }
  const rapport = "EPAULES_VOUTEES : 24 fois.\nTETE_TROP_PROCHE : 11 fois.\n"
    + "PAUSE_REQUISE : 6 fois.";
  return { lignes: lignes, rapport: rapport, demo: true };
}

async function chargerHistorique() {
  try {
    const reponse = await fetch("/api/historique");
    if (!reponse.ok) {
      throw new Error("route absente");
    }
    return await reponse.json();
  } catch (erreur) {
    return donneesDemo();
  }
}

function dessinerCarte(lignes) {
  const jours = derniersJours();
  let maximum = 1;
  for (const ligne of lignes) {
    maximum = Math.max(maximum, ligne.nb);
  }

  let html = "";
  jours.forEach((jour, colonne) => {
    const x = 110 + colonne * 72;
    const nom = new Date(jour + "T12:00:00")
      .toLocaleDateString("fr-FR", { weekday: "short" });
    html += `<text class="jour" x="${x}" y="22" text-anchor="middle">${nom}</text>`;
  });

  ZONES_CARTE.forEach(([zone, libelle], rang) => {
    const y = 70 + rang * 55;
    html += `<text class="lib" x="0" y="${y + 5}">${libelle}</text>`;
    jours.forEach((jour, colonne) => {
      let nb = 0;
      for (const ligne of lignes) {
        if (ligne.jour === jour && ligne.zone === zone) {
          nb = nb + ligne.nb;
        }
      }
      const x = 110 + colonne * 72;
      const rayon = nb > 0 ? 10 + (22 * nb) / maximum : 5;
      let couleur = "var(--lilas)";
      if (nb > 0) {
        const part = nb / maximum;
        couleur = part > 0.66 ? "var(--corail)"
          : part > 0.33 ? "var(--ambre)" : "var(--menthe)";
      }
      html += `<circle cx="${x}" cy="${y}" r="${rayon.toFixed(1)}" fill="${couleur}">`
        + `<title>${libelle} : ${nb} alerte(s)</title></circle>`;
      if (nb > 0) {
        html += `<text class="nb" x="${x}" y="${y}">${nb}</text>`;
      }
    });
  });
  el("carte").innerHTML = html;
}

async function afficherMedecin() {
  const donnees = await chargerHistorique();
  dessinerCarte(donnees.lignes);
  el("rapport").textContent = donnees.rapport || "Aucun rapport pour le moment.";
  el("demo").hidden = !donnees.demo;
}

function choisirVue(nom) {
  document.body.dataset.vue = nom;
  el("bt-employe").setAttribute("aria-pressed", nom === "employe");
  el("bt-medecin").setAttribute("aria-pressed", nom === "medecin");
  if (nom === "medecin") {
    afficherMedecin();
  }
}

el("bt-employe").addEventListener("click", () => choisirVue("employe"));
el("bt-medecin").addEventListener("click", () => choisirVue("medecin"));
el("b-cloturer").addEventListener("click", () => envoyer("/api/cloturer"));

// ===== 4. Démarrage =====
boucle();