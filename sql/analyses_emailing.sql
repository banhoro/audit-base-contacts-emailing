-- 1. Performance par source d'acquisition
SELECT
    c.source,
    COUNT(DISTINCT c.contact_id) AS nb_contacts,
    COUNT(e.envoi_id) AS nb_envois,
    ROUND(100.0 * SUM(e.delivre) / COUNT(e.envoi_id), 1) AS taux_delivrabilite,
    ROUND(100.0 * SUM(e.ouvert) / SUM(e.delivre), 1) AS taux_ouverture,
    ROUND(100.0 * SUM(e.clique) / SUM(e.delivre), 1) AS taux_clic,
    ROUND(100.0 * SUM(e.desabonne) / SUM(e.delivre), 2) AS taux_desabo
FROM contacts c
JOIN envois e ON c.contact_id = e.contact_id
GROUP BY c.source
ORDER BY taux_ouverture DESC;

-- 2. Performance par campagne et personnalisation de l'objet
SELECT
    ca.campagne_id,
    ca.nom,
    ca.type,
    ca.date_envoi,
    ca.heure_envoi,
    ca.objet_personnalise,
    COUNT(e.envoi_id) AS nb_envois,
    ROUND(100.0 * SUM(e.ouvert) / SUM(e.delivre), 1) AS taux_ouverture,
    ROUND(100.0 * SUM(e.clique) / SUM(e.delivre), 1) AS taux_clic,
    ROUND(100.0 * SUM(e.desabonne) / SUM(e.delivre), 2) AS taux_desabo
FROM campagnes ca
JOIN envois e ON ca.campagne_id = e.campagne_id
GROUP BY ca.campagne_id, ca.nom, ca.type, ca.date_envoi, ca.heure_envoi, ca.objet_personnalise
ORDER BY taux_clic DESC;

-- 3. Performance par jour de la semaine
SELECT
    CASE CAST(strftime('%w', ca.date_envoi) AS INTEGER)
        WHEN 0 THEN 'Dimanche'
        WHEN 1 THEN 'Lundi'
        WHEN 2 THEN 'Mardi'
        WHEN 3 THEN 'Mercredi'
        WHEN 4 THEN 'Jeudi'
        WHEN 5 THEN 'Vendredi'
        WHEN 6 THEN 'Samedi'
    END AS jour_semaine,
    COUNT(DISTINCT ca.campagne_id) AS nb_campagnes,
    COUNT(e.envoi_id) AS nb_envois,
    ROUND(100.0 * SUM(e.ouvert) / SUM(e.delivre), 1) AS taux_ouverture,
    ROUND(100.0 * SUM(e.clique) / SUM(e.delivre), 1) AS taux_clic,
    ROUND(100.0 * SUM(e.desabonne) / SUM(e.delivre), 2) AS taux_desabo
FROM campagnes ca
JOIN envois e ON ca.campagne_id = e.campagne_id
GROUP BY jour_semaine
ORDER BY taux_ouverture DESC;

-- 4. Analyse de la fatigue marketing (CTE)
WITH volume_par_contact AS (
    SELECT
        contact_id,
        COUNT(envoi_id) AS nb_emails_recus,
        SUM(delivre) AS nb_delivres,
        SUM(ouvert) AS nb_ouverts,
        SUM(clique) AS nb_cliques,
        SUM(desabonne) AS a_desabonne
    FROM envois
    GROUP BY contact_id
)
SELECT
    nb_emails_recus,
    COUNT(contact_id) AS nb_contacts,
    ROUND(100.0 * SUM(nb_ouverts) / SUM(nb_delivres), 1) AS taux_ouverture,
    ROUND(100.0 * SUM(nb_cliques) / SUM(nb_delivres), 1) AS taux_clic,
    ROUND(100.0 * SUM(a_desabonne) / COUNT(contact_id), 2) AS pct_contacts_desabonnes
FROM volume_par_contact
WHERE nb_delivres > 0
GROUP BY nb_emails_recus
ORDER BY nb_emails_recus ASC;