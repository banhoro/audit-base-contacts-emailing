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

- [X] **1. Génération des données** : script Python reproductible
- [X] **2. Nettoyage et qualité** : doublons, adresses invalides, valeurs manquantes, formats, score de qualité de la base
- [X] **3. Analyse en SQL** : indicateurs par segment et par campagne (ouverture, clic, rebond, désabonnement)
- [X] **4. Segmentation** : score d’engagement ou segmentation RFM, avec interprétation métier
- [x] **5. Modélisation** : prédiction du clic ou du désabonnement, avec validation croisée et métriques adaptées
- [x] **6. Tableau de bord et recommandations** : restitution visuelle et 3 à 4 actions concrètes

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


### Audit et nettoyage (Python / Pandas)

- **Base exploitable :** 16 519 contacts exploitables sur 20 800 lignes brutes (82,6 %), avec un score de qualité moyen de 94,8 / 100 après déduplication.
- **Conformité et nettoyage :** 1 293 contacts sans consentement identifiés (dont 585 ciblés à tort), priorité donnée aux statuts `désabonné` et `rebond` lors de la suppression des doublons, standardisation des pays et des dates, et vérification des adresses par regex.

### Analyse des campagnes (SQL / SQLite)
- **Acquisition :** le parrainage arrive en tête (32,5 % d'ouverture, 7,4 % de clic, 0,23 % de désabonnement), suivi du site web (27,6 % d'ouverture). L'achat de base dégrade la délivrabilité (92,8 %) pour un taux de clic de 0,5 %.
- **Personnalisation et envoi :** les objets personnalisés montent jusqu'à 30,4 % d'ouverture. Le jeudi est le meilleur jour d'envoi (25,3 % d'ouverture), alors que le samedi tombe à 14,9 %.
- **Pression commerciale :** l'engagement reste stable jusqu'à 10 e-mails reçus (entre 23,4 % et 30,2 % d'ouverture), puis baisse à partir du 11e envoi (19,9 %).

### Segmentation comportementale R-F-I (Python / Pandas)
- **Répartition des 16 519 contacts exploitables :** 12,9 % de Champions (2 125 contacts, 4,8 ouvertures et 1,6 clic en moyenne), 22,4 % de Fidèles (3 708 contacts, 2,5 ouvertures mais 0,1 clic), 35,2 % de contacts À réactiver (5 815 contacts inactifs depuis 229 jours en moyenne) et 29,5 % de Dormants (4 871 contacts sans engagement).
- **Priorités d'action :** lancer une séquence de réactivation sur les 5 815 contacts décrocheurs, renforcer les incitations au clic auprès des Fidèles et alléger la fréquence d'envoi sur les Dormants.

### Modélisation prédictive de l'engagement (scikit-learn)
- **Objectif :** prédire si un contact exploitable va cliquer au moins une fois (`a_clique`) à partir de son historique d'envois, d'ouvertures, de sa récence et de sa source d'acquisition.
- **Modèle retenu :** régression logistique entraînée sur 80 % de la base exploitable et évaluée sur 20 % (3 304 contacts de test).
- **Performances :** ROC-AUC de **0,840**, exactitude globale (`accuracy`) de **81 %**, précision de **68 %** sur les cliqueurs (rappel de 42 %, logique au vu du déséquilibre de la base : 24 % de cliqueurs).
- **Variables les plus influentes :** le parrainage (`+1,01`), le site web (`+0,84`), les salons (`+0,82`) et le nombre d'ouvertures (`+0,59`) tirent la probabilité de clic vers le haut, tandis que le jeu concours (`+0,17`) et le volume d'envois (`+0,002`) pèsent peu et que l'ancienneté depuis la dernière ouverture (`-0,002`) la réduit.

## Recommandations métier

1. **Concentrer l'acquisition sur les canaux rentables :** le parrainage, le site web et les salons génèrent les contacts les plus enclins à cliquer ; limiter les budgets jeux concours qui attirent une audience peu qualifiée.
2. **Lancer une campagne de réactivation ciblée :** les 5 815 contacts du segment *À réactiver* (35,2 % de la base) représentent le principal levier de croissance à court terme via une séquence de reprise de contact.
3. **Travailler la conversion des Fidèles :** avec 2,5 ouvertures en moyenne mais seulement 0,1 clic, ce segment lit les messages sans passer à l'action ; tester des appels à l'action (CTA) plus visibles et des offres personnalisées.
4. **Protéger la délivrabilité face aux Dormants :** réduire la fréquence d'envoi sur les 4 871 contacts *Dormants* (29,5 %) et prévoir une sortie de base après un dernier message de confirmation, car augmenter le volume d'envois n'améliore pas le clic.

## Tableau de bord Tableau Public

- Consulter le tableau de bord interactif : [Audit base contacts e-mailing](https://public.tableau.com/authoring/Auditbasecontactse-mailing/Tableaudebord1#1)

## Limites
- Les données sont simulées : les effets observés reflètent des hypothèses posées dans la génération, pas un comportement réel de clients.
- Le projet démontre une démarche d’analyse (qualité, SQL, segmentation, évaluation d’un modèle), pas des résultats généralisables.



## Auteure

Mariam Banhoro - Master 1 IA, Développement et Data (IPSSI)


[Portfolio](https://mariam-banhoro.netlify.app) 
