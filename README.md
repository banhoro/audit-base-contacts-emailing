# Audit d’une base de contacts et analyse de campagnes e-mailing

Projet de portfolio data, réalisé sur des **données entièrement simulées** : audit de la qualité d’une base de contacts, analyse de la performance de campagnes e-mailing, segmentation et modélisation.

**Statut : en cours.** Les sections « Résultats » et « Recommandations » seront complétées à la fin de chaque étape.

## Contexte

Une entreprise fictive dispose d’une base d’environ 20 000 contacts et a envoyé 12 campagnes e-mailing sur un an (newsletters, promotions, événements, réactivation). La base est issue de plusieurs sources d’acquisition et présente les défauts habituels d’une base CRM : doublons, adresses invalides, champs manquants, formats incohérents, contacts inactifs.

Le projet répond à la question suivante : **dans quel état est cette base, et comment améliorer la performance des campagnes ?**

## Questions métier

1. Quelle part de la base est réellement exploitable (qualité des données) ?
2. Quelles sources d’acquisition et quels segments engagent le plus ?
3. Quelles campagnes, quels jours et quelles heures d’envoi performent le mieux ?
4. Quels contacts risquent de se désabonner ou de ne plus répondre ?
5. Quels risques de conformité apparaissent (consentement, doublons, contacts désabonnés) ?

## Données

Les données sont générées par le script `generer_donnees_emailing.py` (graine fixée pour la reproductibilité). Elles servent à démontrer une **méthode** : elles ne permettent pas de tirer des conclusions sur un marché réel.

| Table | Contenu |
|---|---|
| `contacts` | Identifiant, e-mail, prénom, nom, date d’inscription, source, pays, consentement, statut, dernière activité |
| `campagnes` | Identifiant, nom, date et heure d’envoi, type, objet, personnalisation |
| `envois` | Un envoi par contact ciblé et par campagne : livraison, rebond, ouverture, clic, désabonnement |

Volumes par défaut : environ 20 800 lignes de contacts (dont des doublons), 12 campagnes et 150 000 envois.

## Méthode et livrables

- [ ] **1. Génération des données** : script Python reproductible
- [ ] **2. Nettoyage et qualité** : doublons, adresses invalides, valeurs manquantes, formats, score de qualité de la base
- [ ] **3. Analyse en SQL** : indicateurs par segment et par campagne (ouverture, clic, rebond, désabonnement)
- [ ] **4. Segmentation** : score d’engagement ou segmentation RFM, avec interprétation métier
- [ ] **5. Modélisation** : prédiction du clic ou du désabonnement, avec validation croisée et métriques adaptées
- [ ] **6. Tableau de bord et recommandations** : restitution visuelle et 3 à 4 actions concrètes

## Outils

Python (pandas, scikit-learn), SQL (SQLite), Jupyter, Tableau Public, Git et GitHub.

## Structure du dépôt

```
audit-base-contacts-emailing/
  README.md
  requirements.txt
  generer_donnees_emailing.py
  data/            données générées (non versionnées)
  notebooks/       un notebook par étape
  sql/             requêtes d’analyse
  dashboard/       captures et lien du tableau de bord
```

## Reproduire le projet

```bash
pip install -r requirements.txt
python generer_donnees_emailing.py --sortie data/raw
```

## Calendrier prévisionnel (indicatif)

| Période | Étape |
|---|---|
| Semaine du 24 novembre | Cadrage, dépôt GitHub, génération des données |
| Semaine du 1er décembre | Nettoyage et score de qualité |
| Semaine du 8 décembre | Analyse en SQL |
| Semaine du 15 décembre | Segmentation |
| Du 22 décembre au 4 janvier | Modélisation |
| Semaine du 5 janvier | Tableau de bord et recommandations |
| Semaine du 12 janvier | Relecture, mise en forme et mise en ligne |

## Résultats

*À compléter à la fin de chaque étape.*

## Limites

- Les données sont simulées : les effets observés reflètent des hypothèses posées dans la génération, pas un comportement réel de clients.
- Le projet démontre une démarche d’analyse (qualité, SQL, segmentation, évaluation d’un modèle), pas des résultats généralisables.

## Auteure

Mariam Banhoro - Master 1 IA, Développement et Data (IPSSI)
[Portfolio](https://mariam-banhoro.netlify.app) - [LinkedIn](https://www.linkedin.com/in/mariam-banhoro)
