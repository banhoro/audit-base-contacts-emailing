#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Génération d’un jeu de données SYNTHÉTIQUE : base de contacts et campagnes e-mailing.

Projet : audit de base de contacts et analyse de campagnes e-mailing.

Les données sont entièrement simulées. Elles servent à démontrer une méthode
(qualité des données, SQL, segmentation, modélisation), pas à tirer des
conclusions sur un marché réel. Dites-le clairement dans le README du projet.

Utilisation
-----------
    pip install -r requirements.txt
    python generer_donnees_emailing.py                      # 20 000 contacts, graine 42
    python generer_donnees_emailing.py --n-contacts 5000 --seed 7 --sortie data/raw

Fichiers produits dans le dossier de sortie
-------------------------------------------
    contacts.csv    : base de contacts, VOLONTAIREMENT sale (à nettoyer à l’étape 2)
    campagnes.csv   : 12 campagnes sur un an
    envois.csv      : un envoi par contact ciblé et par campagne (résultats)
    _verite_terrain.json : les défauts injectés et les effets cachés.
                           N’OUVREZ PAS ce fichier avant d’avoir terminé votre
                           analyse : il sert à vérifier ensuite ce que vous avez
                           retrouvé ou manqué.

Relations : envois.contact_id -> contacts.contact_id ; envois.campagne_id -> campagnes.campagne_id.
Les doublons de contacts n’ont aucun envoi (à vous de le repérer et de décider quoi en faire).
"""
from __future__ import annotations

import argparse
import json
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

DATE_REF = pd.Timestamp("2026-11-24")

# Paramètres par source d’acquisition.
# part : poids dans la base ; ouv / clic / desabo : multiplicateurs d’engagement ;
# p_hard : probabilité de rebond dur par envoi ; p_non : part sans consentement ;
# p_invalide : part d’adresses e-mail invalides.
SOURCES = {
    "Site web":        {"part": 0.30, "ouv": 1.15, "clic": 1.10, "desabo": 0.8, "p_hard": 0.004, "p_non": 0.02, "p_invalide": 0.02},
    "Salon":           {"part": 0.15, "ouv": 1.00, "clic": 1.00, "desabo": 1.0, "p_hard": 0.006, "p_non": 0.02, "p_invalide": 0.02},
    "Parrainage":      {"part": 0.10, "ouv": 1.35, "clic": 1.30, "desabo": 0.6, "p_hard": 0.003, "p_non": 0.01, "p_invalide": 0.01},
    "Réseaux sociaux": {"part": 0.18, "ouv": 0.85, "clic": 0.90, "desabo": 1.1, "p_hard": 0.008, "p_non": 0.03, "p_invalide": 0.02},
    "Jeu concours":    {"part": 0.17, "ouv": 0.60, "clic": 0.60, "desabo": 1.6, "p_hard": 0.015, "p_non": 0.08, "p_invalide": 0.03},
    "Achat de base":   {"part": 0.10, "ouv": 0.35, "clic": 0.30, "desabo": 2.5, "p_hard": 0.050, "p_non": 0.35, "p_invalide": 0.08},
}

# Taux de base par type de campagne : ouverture, puis clic parmi les ouvertures.
TYPES = {
    "Newsletter":   {"ouv": 0.24, "clic": 0.12},
    "Promotion":    {"ouv": 0.20, "clic": 0.20},
    "Événement":    {"ouv": 0.26, "clic": 0.15},
    "Réactivation": {"ouv": 0.09, "clic": 0.06},
}

# (identifiant, nom, date, type, heure d’envoi, objet, objet personnalisé)
CAMPAGNES = [
    ("CMP01", "Newsletter novembre", "2025-11-04", "Newsletter", 10, "Les nouveautés du mois", False),
    ("CMP02", "Black Friday - lancement", "2025-11-20", "Promotion", 8, "Black Friday : jusqu’à -40 %", False),
    ("CMP03", "Black Friday - dernier rappel", "2025-11-25", "Promotion", 18, "Dernières heures pour profiter de -40 %", False),
    ("CMP04", "Newsletter décembre", "2025-12-18", "Newsletter", 9, "{prenom}, votre sélection de fin d’année", True),
    ("CMP05", "Newsletter janvier", "2026-01-17", "Newsletter", 11, "Bonne année : nos engagements 2026", False),
    ("CMP06", "Invitation webinaire", "2026-02-12", "Événement", 12, "Rejoignez notre webinaire du 5 mars", False),
    ("CMP07", "Promotion printemps", "2026-03-16", "Promotion", 10, "{prenom}, le printemps arrive avec -20 %", True),
    ("CMP08", "Réactivation", "2026-04-16", "Réactivation", 10, "Vous nous manquez : un cadeau vous attend", False),
    ("CMP09", "Soldes d’été", "2026-06-11", "Promotion", 9, "{prenom}, les soldes d’été commencent", True),
    ("CMP10", "Soldes d’été - rappel", "2026-06-20", "Promotion", 19, "Soldes : derniers jours", False),
    ("CMP11", "Newsletter rentrée", "2026-09-15", "Newsletter", 9, "Rentrée : ce qui change pour vous", False),
    ("CMP12", "Événement client", "2026-10-15", "Événement", 14, "{prenom}, soirée clients le 12 novembre", True),
]

PRENOMS = [
    "Camille", "Lucas", "Emma", "Hugo", "Léa", "Nathan", "Inès", "Yanis", "Sarah", "Mehdi",
    "Aminata", "Kevin", "Julie", "Karim", "Chloé", "Thomas", "Fatou", "Maxime", "Manon", "Ibrahim",
    "Laura", "Antoine", "Nadia", "Romain", "Awa", "Julien", "Sofia", "Pierre", "Mariama", "Alexandre",
    "Clara", "Samuel", "Amandine", "Moussa", "Élodie", "Bastien", "Priscilla", "Adama", "Margaux", "Théo",
]
NOMS = [
    "Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit", "Durand", "Leroy", "Moreau",
    "Simon", "Laurent", "Lefebvre", "Michel", "Garcia", "David", "Bertrand", "Roux", "Vincent", "Fournier",
    "Morel", "Girard", "André", "Mercier", "Dupont", "Lambert", "Bonnet", "François", "Martinez", "Legrand",
    "Diallo", "Traoré", "Koné", "Ouattara", "Bamba", "Coulibaly", "Benali", "Haddad", "Nguyen", "Silva",
]
DOMAINES = {
    "gmail.com": 0.44, "outlook.com": 0.12, "yahoo.fr": 0.08, "orange.fr": 0.08, "hotmail.fr": 0.07,
    "free.fr": 0.05, "icloud.com": 0.03, "societe-alpha.fr": 0.04, "groupe-delta.com": 0.04,
    "agence-nova.fr": 0.03, "cabinet-lumen.fr": 0.02,
}
TYPOS_DOMAINES = {
    "gmail.com": "gmial.com", "hotmail.fr": "hotmial.fr", "yahoo.fr": "yahooo.fr",
    "outlook.com": "outlok.com", "orange.fr": "orange.f",
}
PAYS = ["France", "Belgique", "Suisse", "Canada", "Côte d’Ivoire", "Maroc", "Allemagne", "Luxembourg"]
P_PAYS = [0.68, 0.07, 0.04, 0.05, 0.06, 0.05, 0.03, 0.02]
ISO_PAYS = {
    "France": "FR", "Belgique": "BE", "Suisse": "CH", "Canada": "CA", "Côte d’Ivoire": "CI",
    "Maroc": "MA", "Allemagne": "DE", "Luxembourg": "LU",
}
MULT_JOUR = {0: 1.0, 1: 1.1, 2: 1.1, 3: 1.1, 4: 1.0, 5: 0.8, 6: 0.8}


def _ascii(texte: str) -> str:
    """Minuscules, sans accents ni caractères spéciaux (pour construire les e-mails)."""
    t = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode("ascii")
    return "".join(c for c in t.lower() if c.isalnum())


def _mult_heure(heure: int) -> float:
    if 8 <= heure <= 10:
        return 1.10
    if 11 <= heure <= 14:
        return 1.00
    if 15 <= heure <= 17:
        return 0.95
    return 0.85


def _corrompre_email(email: str, rng: np.random.Generator) -> str:
    """Rend une adresse invalide de façon réaliste (faute de frappe, @ manquant, etc.)."""
    local, domaine = email.split("@")
    choix = int(rng.integers(0, 5))
    if choix == 0:
        return f"{local}{domaine}"  # @ manquant
    if choix == 1:
        return f"{local}@{TYPOS_DOMAINES.get(domaine, domaine.rsplit('.', 1)[0] + '.con')}"
    if choix == 2:
        return f"{local.replace('.', '..')}@{domaine}"  # points doublés
    if choix == 3:
        return f"{local} @{domaine}"  # espace avant le @
    return f"{local}@{domaine.split('.')[0]}"  # extension manquante


def generer_contacts(n: int, rng: np.random.Generator) -> pd.DataFrame:
    """Population « vraie » de n contacts uniques, avant l’ajout des défauts de saisie."""
    noms_sources = list(SOURCES)
    source = rng.choice(noms_sources, size=n, p=[SOURCES[s]["part"] for s in noms_sources])
    prenoms = rng.choice(PRENOMS, size=n)
    noms = rng.choice(NOMS, size=n)
    p_dom = np.array(list(DOMAINES.values()))
    domaines = rng.choice(list(DOMAINES), size=n, p=p_dom / p_dom.sum())

    # E-mails uniques
    emails, vus = [], set()
    for i in range(n):
        base = f"{_ascii(prenoms[i])}.{_ascii(noms[i])}"
        email = f"{base}{rng.integers(1, 9999)}@{domaines[i]}"
        while email in vus:
            email = f"{base}{rng.integers(1, 99999)}@{domaines[i]}"
        vus.add(email)
        emails.append(email)

    # Adresses invalides (plus fréquentes pour les bases achetées)
    p_inval = np.array([SOURCES[s]["p_invalide"] for s in source])
    invalide = rng.random(n) < p_inval
    for i in np.flatnonzero(invalide):
        emails[i] = _corrompre_email(emails[i], rng)

    # Dates d’inscription : plus de contacts récents que de contacts anciens
    debut, fin = pd.Timestamp("2019-01-01"), pd.Timestamp("2026-10-31")
    jours = (rng.beta(2.4, 1.2, size=n) * (fin - debut).days).astype(int)
    dates = debut + pd.to_timedelta(jours, unit="D")

    # Consentement : les bases achetées sont les moins propres
    p_non = np.array([SOURCES[s]["p_non"] for s in source])
    consentement = np.where(rng.random(n) < p_non, "Non", "Oui")
    envoye_malgre = rng.random(n) < 0.5  # la moitié des « Non » reçoit quand même les envois

    return pd.DataFrame({
        "contact_id": [f"C{k + 1:06d}" for k in range(n)],
        "email": emails,
        "prenom": prenoms,
        "nom": noms,
        "date_inscription": dates,
        "source": source,
        "pays": rng.choice(PAYS, size=n, p=P_PAYS),
        "consentement": consentement,
        "_facteur": rng.lognormal(mean=-0.18, sigma=0.6, size=n),  # engagement individuel (moyenne 1)
        "_email_invalide": invalide,
        "_envoyable": (consentement == "Oui") | envoye_malgre,
    })


def construire_campagnes() -> pd.DataFrame:
    campagnes = pd.DataFrame(CAMPAGNES, columns=[
        "campagne_id", "nom", "date_envoi", "type", "heure_envoi", "objet", "objet_personnalise",
    ])
    campagnes["date_envoi"] = pd.to_datetime(campagnes["date_envoi"])
    return campagnes.sort_values("date_envoi").reset_index(drop=True)


def simuler_envois(contacts: pd.DataFrame, campagnes: pd.DataFrame, rng: np.random.Generator):
    """Simule, campagne après campagne, qui reçoit, ouvre, clique et se désabonne."""
    n = len(contacts)
    ids = contacts["contact_id"].to_numpy()
    dates_insc = contacts["date_inscription"].to_numpy()
    pays = contacts["pays"].to_numpy()
    facteur = contacts["_facteur"].to_numpy()
    invalide = contacts["_email_invalide"].to_numpy()
    envoyable = contacts["_envoyable"].to_numpy()
    src = contacts["source"]
    m_ouv = src.map({s: v["ouv"] for s, v in SOURCES.items()}).to_numpy(dtype=float)
    m_clic = src.map({s: v["clic"] for s, v in SOURCES.items()}).to_numpy(dtype=float)
    m_desabo = src.map({s: v["desabo"] for s, v in SOURCES.items()}).to_numpy(dtype=float)
    p_hard_src = src.map({s: v["p_hard"] for s, v in SOURCES.items()}).to_numpy(dtype=float)

    exclu = np.zeros(n, dtype=bool)      # désabonné ou rebond dur : ne reçoit plus rien
    desabo = np.zeros(n, dtype=bool)
    hard = np.zeros(n, dtype=bool)
    derniere = np.full(n, np.datetime64("NaT", "ns"), dtype="datetime64[ns]")
    blocs = []
    precedente = None

    for _, camp in campagnes.iterrows():
        date = camp["date_envoi"]
        d64 = date.to_datetime64()
        ecart = (date - precedente).days if precedente is not None else 999

        # Ciblage
        eligible = (dates_insc <= d64) & ~exclu & envoyable
        if camp["type"] == "Promotion":
            eligible &= rng.random(n) < 0.75
        elif camp["type"] == "Événement":
            eligible &= np.isin(pays, ["France", "Belgique", "Suisse"])
        elif camp["type"] == "Réactivation":
            dernier_contact = np.where(np.isnat(derniere), dates_insc, derniere)
            eligible &= (d64 - dernier_contact) > np.timedelta64(180, "D")
        idx = np.flatnonzero(eligible)
        m = len(idx)
        if m == 0:
            precedente = date
            continue

        # Rebonds (une adresse invalide rebondit presque toujours)
        p_hard = np.where(invalide[idx], 0.92, p_hard_src[idx])
        hard_b = rng.random(m) < p_hard
        soft_b = (~hard_b) & (rng.random(m) < 0.015)
        delivre = ~(hard_b | soft_b)

        # Ouvertures
        anciennete = (d64 - dates_insc[idx]) / np.timedelta64(1, "D") / 365.25
        m_anc = np.where(anciennete < 1, 1.10, np.where(anciennete < 3, 1.0, 0.75))
        m_perso = 1.20 if camp["objet_personnalise"] else 1.0
        m_jour = MULT_JOUR[date.dayofweek]
        m_heure = _mult_heure(int(camp["heure_envoi"]))
        t = TYPES[camp["type"]]
        p_ouv = np.clip(t["ouv"] * m_ouv[idx] * facteur[idx] * m_jour * m_heure * m_perso * m_anc, 0.005, 0.90)
        ouvert = delivre & (rng.random(m) < p_ouv)

        # Clics (parmi les ouvertures)
        p_clic = np.clip(t["clic"] * m_clic[idx] * np.sqrt(facteur[idx]), 0.005, 0.80)
        clique = ouvert & (rng.random(m) < p_clic)

        # Désabonnements (parmi les ouvertures) ; doublés si la campagne suit la précédente de trop près
        fatigue = 2.0 if ecart < 10 else 1.0
        p_desabo = np.clip(0.012 * m_desabo[idx] * fatigue, 0.0, 0.20)
        desabonne = ouvert & (rng.random(m) < p_desabo)

        # Mise à jour de l’état des contacts
        exclu[idx[hard_b]] = True
        exclu[idx[desabonne]] = True
        hard[idx[hard_b]] = True
        desabo[idx[desabonne]] = True
        derniere[idx[ouvert | clique]] = d64

        blocs.append(pd.DataFrame({
            "campagne_id": camp["campagne_id"],
            "contact_id": ids[idx],
            "date_envoi": date + pd.Timedelta(hours=int(camp["heure_envoi"])),
            "delivre": delivre.astype(int),
            "type_rebond": np.where(hard_b, "hard", np.where(soft_b, "soft", "")),
            "ouvert": ouvert.astype(int),
            "clique": clique.astype(int),
            "desabonne": desabonne.astype(int),
        }))
        precedente = date

    envois = pd.concat(blocs, ignore_index=True)
    envois.insert(0, "envoi_id", [f"E{k:07d}" for k in range(1, len(envois) + 1)])
    return envois, {"desabo": desabo, "hard": hard, "derniere_activite": derniere}


def salir_contacts(contacts: pd.DataFrame, rng: np.random.Generator):
    """Ajoute les défauts de saisie réalistes. Retourne la table « sale » et le bilan des défauts."""
    colonnes = ["contact_id", "email", "prenom", "nom", "date_inscription", "source", "pays",
                "consentement", "statut", "derniere_activite"]
    df = contacts[colonnes].copy()
    n = len(df)
    verite = {}

    # 1. Doublons (même personne, nouvel identifiant, e-mail écrit autrement, aucun envoi)
    n_dup = int(round(0.04 * n))
    idx = rng.choice(n, size=n_dup, replace=False)
    verite["n_doublons"] = n_dup
    verite["n_doublons_de_desabonnes"] = int((df.iloc[idx]["statut"] == "désabonné").sum())
    dup = df.iloc[idx].copy()
    dup["contact_id"] = [f"C{n + k + 1:06d}" for k in range(n_dup)]
    emails = dup["email"].to_numpy(dtype=object).copy()
    for k, v in enumerate(rng.integers(0, 4, size=n_dup)):
        e = emails[k]
        emails[k] = [e.upper(), f"{e} ", e.capitalize(), e][int(v)]
    dup["email"] = emails
    dup["prenom"] = dup["prenom"].str.upper()
    dup["date_inscription"] = (
        dup["date_inscription"] + pd.to_timedelta(rng.integers(0, 31, size=n_dup), unit="D")
    ).clip(upper=DATE_REF)
    dup["statut"] = "actif"
    dup["derniere_activite"] = pd.NaT
    df = pd.concat([df, dup], ignore_index=True)

    # 2. Valeurs manquantes
    m = rng.random(len(df)) < 0.05
    df.loc[m, "prenom"] = None
    verite["n_prenoms_manquants"] = int(m.sum())
    m = rng.random(len(df)) < 0.03
    df.loc[m, "pays"] = None
    verite["n_pays_manquants"] = int(m.sum())
    m = rng.random(len(df)) < 0.01
    df.loc[m, "statut"] = None
    verite["n_statuts_manquants"] = int(m.sum())

    # 3. Pays écrits de plusieurs façons
    candidats = np.flatnonzero(df["pays"].notna().to_numpy() & (rng.random(len(df)) < 0.15))
    for i in candidats:
        valeur = df.at[i, "pays"]
        df.at[i, "pays"] = [valeur.lower(), valeur.upper(), ISO_PAYS[valeur], f"{valeur} "][int(rng.integers(0, 4))]
    verite["n_pays_non_standard"] = int(len(candidats))

    # 4. Deux formats de date d’inscription
    dates = df["date_inscription"]
    s = dates.dt.strftime("%Y-%m-%d")
    m = rng.random(len(df)) < 0.02
    s[m] = dates[m].dt.strftime("%d/%m/%Y")
    df["date_inscription"] = s
    verite["n_dates_format_jj_mm_aaaa"] = int(m.sum())

    df["derniere_activite"] = pd.to_datetime(df["derniere_activite"]).dt.strftime("%Y-%m-%d")

    # 5. Mélange des lignes
    df = df.iloc[rng.permutation(len(df))].reset_index(drop=True)
    return df, verite


def main() -> None:
    parser = argparse.ArgumentParser(description="Génère un jeu de données e-mailing synthétique.")
    parser.add_argument("--n-contacts", type=int, default=20000, help="nombre de contacts uniques (défaut : 20000)")
    parser.add_argument("--seed", type=int, default=42, help="graine aléatoire (défaut : 42)")
    parser.add_argument("--sortie", type=str, default="data/raw", help="dossier de sortie (défaut : data/raw)")
    args = parser.parse_args()

    rng = np.random.default_rng(args.seed)
    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)

    contacts = generer_contacts(args.n_contacts, rng)
    campagnes = construire_campagnes()
    envois, etat = simuler_envois(contacts, campagnes, rng)

    contacts["statut"] = np.where(etat["hard"], "rebond", np.where(etat["desabo"], "désabonné", "actif"))
    contacts["derniere_activite"] = pd.to_datetime(etat["derniere_activite"])

    cibles = set(envois["contact_id"])
    n_sans_consentement_cibles = int(((contacts["consentement"] == "Non") & contacts["contact_id"].isin(cibles)).sum())

    contacts_sortie, verite = salir_contacts(contacts, rng)
    verite.update({
        "n_contacts_uniques": int(args.n_contacts),
        "n_emails_invalides": int(contacts["_email_invalide"].sum()),
        "n_contacts_sans_consentement": int((contacts["consentement"] == "Non").sum()),
        "n_contacts_sans_consentement_mais_cibles": n_sans_consentement_cibles,
        "effets_caches": {
            "source": "Parrainage et Site web engagent le plus ; Réseaux sociaux un peu moins ; Jeu concours et Achat de base nettement moins, avec plus de désabonnements. Achat de base : très fort taux de rebond et 35 % sans consentement.",
            "type_de_campagne": "Événement et Newsletter ouvrent le mieux ; Promotion a le meilleur taux de clic parmi les ouvertures ; Réactivation est très faible.",
            "jour_et_heure": "Mardi à jeudi : environ +10 % d’ouvertures ; week-end : environ -20 % ; envois entre 8 h et 10 h : environ +10 %, après 18 h : environ -15 %.",
            "personnalisation_objet": "Un objet avec le prénom augmente les chances d’ouverture d’environ 20 %.",
            "anciennete": "Moins d’un an d’ancienneté : +10 % d’ouvertures ; plus de 3 ans : -25 %.",
            "fatigue": "CMP03 et CMP10 sont envoyées moins de 10 jours après la campagne précédente : les désabonnements y sont doublés.",
            "ciblage": "Promotion : 75 % des contacts éligibles ; Événement : France, Belgique et Suisse uniquement ; Réactivation : contacts sans activité depuis plus de 180 jours.",
            "conformite": "La moitié des contacts sans consentement reçoit quand même les campagnes (risque RGPD à signaler dans l’audit). Les doublons de contacts désabonnés réapparaissent comme « actif ».",
            "qualite": "Les adresses invalides rebondissent presque toujours dès le premier envoi.",
        },
    })

    contacts_sortie.to_csv(sortie / "contacts.csv", index=False, encoding="utf-8")
    campagnes_sortie = campagnes.copy()
    campagnes_sortie["date_envoi"] = campagnes_sortie["date_envoi"].dt.strftime("%Y-%m-%d")
    campagnes_sortie["objet_personnalise"] = campagnes_sortie["objet_personnalise"].map({True: "oui", False: "non"})
    campagnes_sortie.to_csv(sortie / "campagnes.csv", index=False, encoding="utf-8")
    envois_sortie = envois.copy()
    envois_sortie["date_envoi"] = envois_sortie["date_envoi"].dt.strftime("%Y-%m-%d %H:%M:%S")
    envois_sortie.to_csv(sortie / "envois.csv", index=False, encoding="utf-8")
    with open(sortie / "_verite_terrain.json", "w", encoding="utf-8") as f:
        json.dump(verite, f, ensure_ascii=False, indent=2)

    delivres = envois["delivre"].sum()
    print(f"contacts.csv   : {len(contacts_sortie):>8} lignes (dont {verite['n_doublons']} doublons)")
    print(f"campagnes.csv  : {len(campagnes_sortie):>8} lignes")
    print(f"envois.csv     : {len(envois_sortie):>8} lignes")
    print(f"Taux d’ouverture global (sur délivrés) : {envois['ouvert'].sum() / delivres:.1%}")
    print(f"Taux de clic global (sur délivrés)     : {envois['clique'].sum() / delivres:.1%}")
    print(f"Taux de désabonnement (sur délivrés)   : {envois['desabonne'].sum() / delivres:.2%}")
    print(f"Fichiers écrits dans : {sortie.resolve()}")


if __name__ == "__main__":
    main()
