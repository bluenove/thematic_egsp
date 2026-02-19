# Résultats de recherche — Fiche Thématique Prévention

**Date de production :** 2026-02-11
**Thématique :** 1_prevention — Prévention
**Analyses sémantiques :** 373, 374, 417, 437
**Context IDs :** 393, 394, 396, 437, 439
**Questions :** Q44, Q45, Q46 (idées citoyens), Q83, Q84 (idées pros)

---

## TABLE DES MATIÈRES

1. [Paramètres de la thématique](#1-paramètres-de-la-thématique)
2. [Volume et rang de la thématique](#2-volume-et-rang-de-la-thématique)
3. [Groupes sémantiques de niveau 1](#3-groupes-sémantiques-de-niveau-1)
4. [Mots-clés sémantiques dominants](#4-mots-clés-sémantiques-dominants)
5. [Segmentation citoyens vs professionnels par groupe](#5-segmentation-citoyens-vs-professionnels-par-groupe)
6. [Distribution professionnels sur les groupes](#6-distribution-professionnels-sur-les-groupes)
7. [Échantillon de verbatims — tonalité générale](#7-échantillon-de-verbatims--tonalité-générale)
8. [Verbatims citoyens représentatifs](#8-verbatims-citoyens-représentatifs)
9. [Verbatims professionnels représentatifs](#9-verbatims-professionnels-représentatifs)
10. [Verbatims solutions citoyens](#10-verbatims-solutions-citoyens)
11. [Verbatims solutions professionnels](#11-verbatims-solutions-professionnels)
12. [Recherche web — Définition et politiques publiques](#12-recherche-web--définition-et-politiques-publiques)
13. [Recherche web — Statistiques et chiffres clés](#13-recherche-web--statistiques-et-chiffres-clés)

---

## 1. Paramètres de la thématique

**Source :** `themes_enriched_mapping.json`

```json
{
  "key": "1_prevention",
  "name": "Prévention",
  "questions": [44, 45, 46, 83, 84],
  "all_context_ids": [393, 394, 396, 437, 439],
  "all_analysis_ids": [373, 374, 417, 437],
  "questions_citoyens": [
    {"q_num": 44, "context_id": 393},
    {"q_num": 45, "context_id": 394},
    {"q_num": 46, "context_id": 396}
  ],
  "questions_professionnels": [
    {"q_num": 83, "context_id": 437},
    {"q_num": 84, "context_id": 439}
  ]
}
```

**Source :** `referentiel_mutualite.json` — résumé par analyse

| Analysis ID | Titre / Question | Verbatims validés | Nb groupes niveau 1 |
|-------------|-----------------|-------------------|---------------------|
| 373 | Q44 — Habitudes pour protéger votre santé | 21 015 | 5 |
| 374 | Q45 — Santé mentale | 28 558 | 9 |
| 417 | Q83 — Actions prévention professionnels | 7 292 | 4 |
| 437 | Vos idées (Q46 + Q84) | 18 916 | 14 |

---

## 2. Volume et rang de la thématique

**Requête MCP pg-mt :**

```sql
WITH theme_volumes AS (
  SELECT '1_prevention' as theme, COUNT(DISTINCT vfd.formatteddata_id) as total
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (373,374,417,437)
  UNION ALL
  SELECT '2_risques' as theme, COUNT(DISTINCT vfd.formatteddata_id)
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (414,435,436)
  UNION ALL
  SELECT '3_acces_soins' as theme, COUNT(DISTINCT vfd.formatteddata_id)
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (341,342,420,437,439)
  UNION ALL
  SELECT '12_conditions_travail' as theme, COUNT(DISTINCT vfd.formatteddata_id)
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (384,388,389,391,392,407,409,414)
)
SELECT theme, total FROM theme_volumes ORDER BY total DESC
```

**Résultats :**

| Thème | Verbatims uniques |
|-------|-------------------|
| 3_acces_soins | 87 645 |
| **1_prevention** | **75 815** |
| 2_risques | 33 280 |
| 12_conditions_travail | 22 012 |

**Conclusion :** Prévention = **2e thématique** en volume de verbatims validés uniques.

---

## 3. Groupes sémantiques de niveau 1

**Requête MCP pg-mt :**

```sql
SELECT sg.id, sg.name, sg.semantic_analysis_id, sg.parent_group_id,
  (SELECT COUNT(*) FROM analyse_semanticgroup_validated_formatted_data vfd
   WHERE vfd.semanticgroup_id = sg.id) as direct_count
FROM analyse_semanticgroup sg
WHERE sg.semantic_analysis_id IN (373, 374, 417, 437)
  AND sg.parent_group_id IS NULL
ORDER BY sg.semantic_analysis_id, direct_count DESC
```

**Résultats :**

### Analyse 373 (Q44 — Habitudes santé)

| ID | Nom du groupe | Comptage direct |
|----|--------------|-----------------|
| 373 | Autre | 106 |
| 794 | Les besoins exprimés en termes de modalités | 0 (parent) |
| 1402 | Autres leviers d'actions | 0 (parent) |
| 1400 | Les besoins exprimés en termes de champs de prévention | 0 (parent) |
| 1248 | Je n'ai besoin de rien | 0 (parent) |

*Note : les groupes parents ont un comptage direct de 0, les verbatims sont dans les sous-groupes. Le référentiel indique : "Besoins en modalités" = 11 967 verbatims récursifs, "Champs de prévention" = 6 925.*

### Analyse 374 (Q45 — Santé mentale)

| ID | Nom du groupe | Comptage direct |
|----|--------------|-----------------|
| 1659 | Responsabiliser davantage les hommes et femmes politiques | 241 |
| 374 | Autre | 122 |
| 747 | Les facteurs sociaux | 0 (parent) |
| 613 | Absence de proposition / Sans avis | 0 (parent) |
| 744 | L'accès au soin et qualité de la prise en charge | 0 (parent) |
| 745 | La santé mentale dans le milieu professionnel | 0 (parent) |
| 742 | La prévention, sensibilisation & lutte contre la stigmatisation | 0 (parent) |
| 746 | Les modes de vie & bien-être individuel | 0 (parent) |
| 966 | Le changement de paradigme en santé mentale | 0 (parent) |

*Référentiel : "Accès au soin" = 10 623, "Prévention & sensibilisation" = 6 630, "Modes de vie" = 5 660.*

### Analyse 417 (Q83 — Actions prévention pros)

| ID | Nom du groupe | Comptage direct |
|----|--------------|-----------------|
| 417 | Autre | 37 |
| 1145 | Les modalités d'action mises en place | 0 (parent) |
| 1160 | Les leviers d'action "institutionnels" | 0 (parent) |
| 1159 | Les actions mises en place par champs de prévention | 0 (parent) |

*Référentiel : "Modalités d'action" = 3 299, "Champs de prévention" = 3 251.*

### Analyse 437 (Vos idées)

| ID | Nom du groupe | Comptage direct |
|----|--------------|-----------------|
| 683 | Autre | 154 |
| 1050 | Aucune idée | 45 |
| 916 | Revaloriser les métiers de la santé, du social et du médico-social | 1 |
| 716 | Renforcer la prévention | 0 (parent) |
| 1338 | Développer le numérique et la recherche | 0 (parent) |
| 1341 | Revoir le périmètre de la protection sociale | 0 (parent) |
| 913 | Améliorer la gouvernance | 0 (parent) |
| 914 | Maîtriser les dépenses et lutter contre le gaspillage | 0 (parent) |
| 917 | Réorganiser le système de santé | 0 (parent) |
| 909 | Réajuster le financement | 0 (parent) |
| 915 | Garantir l'accès aux soins pour toutes et tous | 0 (parent) |
| 1842 | Préserver le caractère public et non lucratif du système | 0 (parent) |
| 694 | Adapter la prise en charge | 0 (parent) |
| 1339 | Adapter le système au vieillissement | 0 (parent) |

*Référentiel : "Renforcer la prévention" = 2 329 verbatims récursifs.*

---

## 4. Mots-clés sémantiques dominants

**Requête MCP pg-mt :**

```sql
SELECT sk.text, COUNT(*) as cnt
FROM analyse_semantickeyword sk
JOIN analyse_semanticgroup sg ON sk.semantic_group_id = sg.id
WHERE sg.semantic_analysis_id IN (373, 374, 417, 437)
  AND sk.deleted = false
GROUP BY sk.text
ORDER BY cnt DESC
LIMIT 20
```

**Résultats :**

| Mot-clé | Occurrences |
|---------|------------|
| prendre | 100 |
| santé | 98 |
| état | 98 |
| mieux | 88 |
| entreprises | 86 |
| bien | 83 |
| ensemble | 83 |
| enfants | 81 |
| environnement | 81 |
| développer | 80 |
| soins | 78 |
| encourager | 76 |
| personnes | 76 |
| prise | 73 |
| faut | 72 |
| soin | 72 |
| faciliter | 71 |
| favoriser | 70 |
| travail | 70 |
| éviter | 69 |

---

## 5. Segmentation citoyens vs professionnels par groupe

**Requête MCP pg-mt :**

```sql
SELECT s.primary_name AS segment, sg.name AS groupe, sg.semantic_analysis_id, COUNT(vfd.id) as cnt
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_participantprofile pp ON pp.participant_id = fd.participant_id
JOIN analyse_participantprofile_segmentations pps ON pps.participantprofile_id = pp.id
JOIN analyse_segmentation s ON s.id = pps.segmentation_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id IN (373, 374, 417, 437)
  AND s.category_id = (SELECT id FROM analyse_segmentationcategory
                        WHERE primary_name LIKE '%Vous êtes%' LIMIT 1)
GROUP BY s.primary_name, sg.name, sg.semantic_analysis_id
ORDER BY cnt DESC
LIMIT 40
```

**Résultats (top 40) :**

| Segment | Groupe | Analyse | Verbatims |
|---------|--------|---------|-----------|
| Citoyenne ou citoyen | Conseil et accompagnement individualisés, personnalisés | 373 | 6 499 |
| Citoyenne ou citoyen | Augmenter le nombre de spécialistes (psychologues, psychiatres, etc.) | 374 | 1 940 |
| Citoyenne ou citoyen | Améliorer la prise en charge et l'accompagnement des troubles psychiques | 374 | 1 895 |
| Citoyenne ou citoyen | Sensibiliser dès le plus jeune âge (à l'école) | 374 | 1 684 |
| Citoyenne ou citoyen | Améliorer l'information et la sensibilisation du public | 374 | 1 660 |
| Citoyenne ou citoyen | Mieux contrôler les fraudes | 437 | 1 550 |
| Citoyenne ou citoyen | Limiter l'accès aux écrans et aux réseaux sociaux | 374 | 1 489 |
| Citoyenne ou citoyen | Faciliter l'accès aux spécialistes de la santé mentale | 374 | 1 485 |
| Citoyenne ou citoyen | Améliorer les conditions de travail | 374 | 1 340 |
| Citoyenne ou citoyen | Rembourser les soins en santé mentale (psychologues, psychothérapie, etc.) | 374 | 1 235 |
| Citoyenne ou citoyen | Améliorer la détection des troubles de santé mentale | 374 | 1 220 |
| Citoyenne ou citoyen | Former davantage les soignants à la santé mentale | 374 | 1 218 |
| Citoyenne ou citoyen | Incitation | 373 | 1 187 |
| Citoyenne ou citoyen | Augmenter le nombre de structures et les capacités d'accueil | 374 | 1 153 |
| Citoyenne ou citoyen | Développer la prévention autour de la santé mentale | 374 | 1 129 |
| Citoyenne ou citoyen | Information | 373 | 1 098 |
| Citoyenne ou citoyen | Développer les espaces d'écoute et renforcer l'écoute interpersonnelle | 374 | 1 059 |
| Citoyenne ou citoyen | Augmenter les effectifs et la formation des professionnels de santé | 437 | 1 021 |
| Citoyenne ou citoyen | Suivi et conseil à la pratique sportive adaptée | 373 | 1 014 |
| Citoyenne ou citoyen | Développer une vraie politique de la santé mentale et y allouer davantage de moyens financiers | 374 | 1 012 |
| Citoyenne ou citoyen | Réduire la charge mentale et le stress | 374 | 971 |
| Professionnel(le) | Promotion de l'activité physique et lutte contre la sédentarité | 417 | 965 |
| Citoyenne ou citoyen | Lutter contre la stigmatisation et lever le tabou autour de la santé mentale | 374 | 937 |
| Citoyenne ou citoyen | Développer la prévention | 437 | 915 |
| Citoyenne ou citoyen | Promouvoir l'activité physique | 374 | 883 |
| Citoyenne ou citoyen | Conseils et accompagnement | 373 | 865 |
| Citoyenne ou citoyen | Responsabiliser les citoyens et professionnels | 437 | 832 |
| Citoyenne ou citoyen | Contraindre l'installation et le choix des pratiques des professionnels | 437 | 828 |
| Citoyenne ou citoyen | Rien, j'ai besoin de rien | 373 | 781 |
| Citoyenne ou citoyen | Absence d'opinion / Je ne sais pas | 374 | 757 |
| Citoyenne ou citoyen | Maintenir un climat social et économique sain | 374 | 755 |
| Citoyenne ou citoyen | Encourager le lien social | 374 | 692 |
| Citoyenne ou citoyen | Délivrer des médicaments à l'unité | 437 | 681 |
| Citoyenne ou citoyen | Conseils alimentaires, nutritionnels, diététiques | 373 | 679 |
| Professionnel(le) | Des actions d'information et d'éducation auprès des patients | 417 | 665 |
| Citoyenne ou citoyen | Aller vers le 100% Sécu (supprimer les mutuelles) | 437 | 643 |
| Citoyenne ou citoyen | Simplifier les démarches administratives | 437 | 594 |
| Citoyenne ou citoyen | Lutte contre le stress et l'anxiété | 373 | 590 |
| Citoyenne ou citoyen | Plus de temps pour faire plus de sport | 373 | 578 |
| Citoyenne ou citoyen | Lutte contre les addictions (tabac, alcool, écran, etc.) | 373 | 561 |

---

## 6. Distribution professionnels sur les groupes

**Requête MCP pg-mt :**

```sql
SELECT sg.name AS groupe, sg.semantic_analysis_id, COUNT(vfd.id) as cnt
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_participantprofile pp ON pp.participant_id = fd.participant_id
JOIN analyse_participantprofile_segmentations pps ON pps.participantprofile_id = pp.id
JOIN analyse_segmentation s ON s.id = pps.segmentation_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id IN (373, 374, 417, 437)
  AND sg.parent_group_id IS NULL
  AND s.primary_name LIKE '%rofessionnel%'
GROUP BY sg.name, sg.semantic_analysis_id
ORDER BY cnt DESC
LIMIT 25
```

**Résultats :**

| Groupe | Analyse | Verbatims pros |
|--------|---------|----------------|
| Autre (417) | 417 | 44 |
| Autre (437) | 437 | 44 |
| Aucune idée | 437 | 3 |
| Revaloriser les métiers | 437 | 1 |

*Note : les professionnels ont un volume beaucoup plus faible au niveau des groupes de premier niveau à comptage direct. L'essentiel de leurs contributions est dans les sous-groupes (analyse 417 principalement, avec 965 verbatims dans "Promotion activité physique" et 665 dans "Actions d'information et d'éducation").*

---

## 7. Échantillon de verbatims — tonalité générale

**Requête MCP pg-mt :**

```sql
SELECT fd.value_text
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id IN (373, 374, 417, 437)
  AND LENGTH(fd.value_text) BETWEEN 50 AND 300
ORDER BY RANDOM()
LIMIT 15
```

**Résultats (15 verbatims aléatoires pour qualifier la tonalité) :**

1. « Laisser la direction des hôpitaux à des professionnels de santé et non des comptables »
2. « Mutuelle trop élever pour les personnes qui travaille. Et ceux qui dorment tout est gratuit »
3. « former les personnels pour les rendre plus compréhensifs !!!!! »
4. « Remboursement de l'ostéopathie qui évite des consultations très chères ensuite »
5. « Une meilleure information par une recherche française d'excellence. »
6. « Depuis ma retraite, j'ai déjà beaucoup amélioré mes habitudes »
7. « Tout est dans la prévention à travailler au physique et au mental »
8. « Renforcer l'attractivité des métiers de la santé mentale »
9. « Stopper la couverture santé gratuite pour les étrangers comme les américains qui prennent leur retraite en France, ou la faire payer. C'est scandaleux »
10. « Un chef de service qui engendre du stress devrait être recadre et prendre la place du salarié harcelé. Et non un chef ne doit pas être soutenu par sa hiérarchie lorsqu'on plus le harcèlement est sournois »
11. « Trouver qq'un qui vous écoute mais aussi se prendre en main soi-même. »
12. « Une bonne écoute avec des réponses aux questions posées »
13. « Réformer l'accueil en CHS ( moins de médicaments et plus d'activités et de présence de soignants »
14. « Mettre en place une médecine du travail pour les enseignants »
15. « Créer du lien entre les personnes / Interdire les réseaux sociaux aux enfants et ados »

**Analyse tonalité :** Tonalité dominante constructive et propositionnelle, avec une dimension revendicative mesurée.

---

## 8. Verbatims citoyens représentatifs

**Requête MCP pg-mt :**

```sql
SELECT fd.value_text, sg.name as groupe
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id IN (373, 374)
  AND fd.context_id IN (393, 394)
  AND LENGTH(fd.value_text) BETWEEN 80 AND 350
ORDER BY RANDOM()
LIMIT 12
```

**Résultats (12 candidats) :**

| Verbatim | Groupe |
|----------|--------|
| « enseigner "les problèmes de santé liés au stress, identifier le stress" au lycée » | Réduire la charge mentale et le stress |
| « Changer les mentalités des parents, professeurs qui parfois considère les psychologues ou personnes travaillant dans ce domaine comme des personnes chez qui il ne faut pas aller. Que ce serait la "honte"... » | Former des citoyens et des collaborateurs dans les entreprises |
| « Former les médecins à l'endobiogénie et prescrire des plantes en première intention tout comme le fait le Mexique. Voir le travail du Docteur Jean-Christophe CHARRIE. Interdire la production de malbouffe qui provoque des maladies et cela est connu de longue date. » | Améliorer les conditions de travail |
| « Que les enfants aient une bien meilleure éducation ; cela leur donnera des bases solides et une capacité à mener une vie responsable de leurs actes » | Sensibiliser dès le plus jeune âge (à l'école) |
| « Développement de la médecine préventive y compris dans le cadre des consultations par les médecins généralistes. » | Conseils de mon médecin traitant ou de professionnels |
| « la psychiatrie en France ne cesse de décliner, les investissements (chambres à l'hôpital, aide aux malades) sont sous évalués. mieux prendre soin de la santé mentale c'est investir (recruter les soignants en rendant les métiers attractifs, financer l'hôpital public, qu'il y ait un accompagnement des malades : plus de CMP, CMPP ) » | Développer une vraie politique de la santé mentale |
| « mieux écouter les gens, et surtout approfondir d'ou vient ce mal être, en faire une étude très poussée » | Développer les espaces d'écoute |
| « La possibilité d'avoir recours à des psychologues et psychiatres plus facilement et en fonction des revenus adaptés la prise en charge » | Améliorer la prise en charge des troubles psychiques |
| « Remboursement des soins même ceux dit de confort! La crème solaire lorsque l'on est suivi pour un cancer de la peau n'est pas du confort et pourtant elle ne fait pas l'objet d'un remboursement! » | Remboursement de la médecine douce |
| « Intervenir dans toutes les entreprises pour sensibiliser les dirigeants à la santé mentale » | Améliorer l'information et la sensibilisation du public |
| « Avoir plus de professionnels de santé, plus de prévention dans école sur les lieux de travail » | Sensibiliser dès le plus jeune âge (à l'école) |
| « Aménagement du temps de travail pour avoir du temps pour bouger et lutter contre la sédentarité » | Lutte contre la sédentarité |

**Verbatims retenus dans la fiche :** #6 (psychiatrie), #4 (éducation enfants), #12 (temps de travail/sédentarité)

---

## 9. Verbatims professionnels représentatifs

**Requête MCP pg-mt :**

```sql
SELECT fd.value_text
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id = 417
  AND fd.context_id = 437
  AND LENGTH(fd.value_text) BETWEEN 80 AND 400
ORDER BY RANDOM()
LIMIT 10
```

**Résultats (10 candidats) :**

1. « Sport santé pour prévenir la perte d'autonomie, obésité, patients avec comorbidités. »
2. « Mettre en avant l'importance de l'hygiène de vie pour éviter de tomber malade ou éviter les rechutes/les aggravations »
3. « Prévention de la malbouffe, rééquilibrage nutritionnel pendant la grossesse pour le couple »
4. « Mettre en place un parcours prévention spécifique à chaque patient (demander aux branches professionnelles les facteurs de risques en lien avec la prévoyance, la famille, l'exposition dans son lieu de vie...) »
5. « Lorsque c'est recommandé rediriger vers une pratique de l'activité physique adaptée »
6. « Je suis formée en évaluation et dépistage des troubles du sommeil, addictions, stress et sédentarité. Je propose des actions de prévention en entreprises sur ces thématiques. Je propose des cours de sport collectifs. »
7. « Éducation à la santé personnalisée (explication des mécanismes : digestion, stress, inflammation, sommeil, hormones. Mise en lien entre symptômes, mode de vie et terrain. Déculpabilisation : sortir du "c'est de ma faute". Je rends le patient acteur, ce qui est un pilier de la prévention. »
8. « Actions sur les foires et salons pas forcément de santé pour éducation à la santé : foire de Nemours, actions petit déjeuner à l'école, hygiène bucco-dentaire lors kermesse de l'ecole »
9. « Permettre l accès à une qualité de vie pour chacun dans les domaines de l entretien physique »
10. « Développer des cafés parents, activités avec les familles plusieurs fois par an, sur des thèmes précis. »

**Verbatims retenus dans la fiche :** #7 (éducation santé personnalisée), #4 (parcours prévention), #6 (formation dépistage)

---

## 10. Verbatims solutions citoyens

**Requête MCP pg-mt :**

```sql
SELECT fd.value_text
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id = 437
  AND sg.name ILIKE '%prévention%'
  AND fd.context_id = 396
  AND LENGTH(fd.value_text) BETWEEN 60 AND 400
ORDER BY RANDOM()
LIMIT 10
```

**Résultats (10 candidats) :**

1. « Agir sur la prévention, en éduquant la population dès l'école, permettant aux individus d'être acteurs de leur santé »
2. « Inculquer la prévention dès le jeune âge et tout au loin du primaire et secondaire: un investissement sur un comportement plus adapté. »
3. « Faire baisser les cotisations pour les personnes effectuant des actions de prévention »
4. « mettre l'accent sur la prévention des maladies (petites conférences, jeux, etc..) »
5. « Valoriser davantage la prévention et l'éducation à la santé des citoyens dès le plus jeune âge. »
6. « Revenir à du bon sens et notamment en privilégiant la prévention et en stoppant la surconsommation »
7. « Mettre les mutuelles aux coeurs de la prévention avec des actions »
8. « psychoéducquer les enfants et les adolescents pour leurs apprendre à gérér leurs emotions, dédiaboliser les gens qui se reposent, et les rassurer sur leurs capacité à agir »
9. « Économiser sur les campagnes publicitaires de prévention, elles sont peu efficaces. »
10. « Plus de promotion pour la santé dans les écoles, on est mauvais en France sur ce sujet: s'inspirer des modèles dans les pays où ça fonctionne »

**Verbatims retenus dans la fiche :** #1, #2, #10

---

## 11. Verbatims solutions professionnels

**Requête MCP pg-mt :**

```sql
SELECT fd.value_text
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id = 437
  AND sg.name ILIKE '%prévention%'
  AND fd.context_id = 439
  AND LENGTH(fd.value_text) BETWEEN 60 AND 400
ORDER BY RANDOM()
LIMIT 10
```

**Résultats (10 candidats) :**

1. « Favoriser le curatif plutôt que la prévention dans un système médical actuellement insuffisant. »
2. « La prévention par l'éducation n'est pas assez développée en France »
3. « Éducation des personnes à la prévention de la santé et à l'économie des prises en charge en santé »
4. « Ré-orienter en faveur de la prévention, syst très orienté vers les soins et trop peu en prevention »
5. « Mettre l'ergothérapie au cœur du système (prévention, accompagnement…) »
6. « Allouer des budgets pour des actions de prévention et les mesurer »
7. « Augmenter les connaissances des citoyens sur la prévention en santé »
8. « Améliorer la prévention avec plus de communications entre professionnels de santé »
9. « Implication des mairies dans les projets de santé publique et de prévention »
10. « Sanctionner l'absence de mise en place de dispositifs de prévention et de soutien psychosocial dans le cadre du haut degré de solidarité. »

**Verbatims retenus dans la fiche :** #4, #6, #7+#8 (combinés)

---

## 12. Recherche web — Définition et politiques publiques

**Requête :** `prévention santé France définition enjeux politique publique 2024 2025`

**Sources consultées :**
- [Plan national de Santé Publique](https://sante.gouv.fr/IMG/pdf/plan_national_de_sante_publique__psnp.pdf)
- [Annexe PLF 2025 — Prévention en santé](https://www.budget.gouv.fr/documentation/file-download/28448)
- [Programme de travail 2024 — Santé publique France](https://www.santepubliquefrance.fr/les-actualites/2024/programme-de-travail-2024-de-sante-publique-france-les-travaux-menes-autour-de-six-grands-enjeux)
- [CESE — Les enjeux de la prévention en matière de santé](https://www.lecese.fr/travaux-publies/les-enjeux-de-la-prevention-en-matiere-de-sante)
- [Stratégie 2025-2030 — Santé publique France](https://www.santepubliquefrance.fr/a-propos/notre-organisation/nos-objectifs-notre-programme-de-travail/strategie-2025-2030-pour-repondre-aux-grands-enjeux-de-sante-publique)

**Éléments retenus pour la fiche :**
- Définition OMS de la prévention
- Les 3 niveaux de prévention (primaire, secondaire, tertiaire)
- Plan « Priorité Prévention » et Stratégie nationale de santé
- Réduction des inégalités sociales et territoriales
- Tabac : 75 000 morts/an, 1ère cause de mortalité évitable
- COP 2024-2028 de Santé publique France
- Stratégie 2025-2030 : vieillissement, inégalités, changements climatiques, menaces sanitaires
- CESE : rendez-vous de prévention réguliers, gouvernance rénovée interministérielle
- Baromètre SPF 2024 : fort gradient socio-économique

---

## 13. Recherche web — Statistiques et chiffres clés

**Requête :** `statistiques prévention santé France chiffres clés DREES INSEE 2024 2025 dépenses prévention`

**Sources consultées :**
- [DREES — Les dépenses de santé en 2024, Édition 2025](https://drees.solidarites-sante.gouv.fr/publications-communique-de-presse-infographie-documents-de-reference/250930-Panorama-d%C3%A9penses-de-sant%C3%A9)
- [DREES — Les dépenses de santé en 2023, Édition 2024](https://drees.solidarites-sante.gouv.fr/publications-communique-de-presse-documents-de-reference/panoramas-de-la-drees/241120-Panorama-CNS24)
- [Vie Publique — Dépenses de santé : soins moins nombreux mais plus coûteux](https://www.vie-publique.fr/en-bref/296268-depenses-de-sante-en-hausse-en-2023)

**Éléments retenus pour la fiche :**
- DCSi 2024 : 333 milliards d'euros (+3,6 %)
- Dépenses de prévention : +0,9 % en 2024 (après -50,4 % entre 2021-2023 post-Covid)
- Soins hospitaliers : 120,8 milliards (47 % de la CSBM), +2,9 %
- Coûts de gestion du système : +4,9 %

---

## Méthodologie de sélection des verbatims

Pour chaque bloc de verbatims (Blocs 7 et 9), la méthode suivante a été appliquée :

1. **Requête aléatoire** : extraction de 10-12 candidats via `ORDER BY RANDOM()` avec filtres sur la longueur (80-400 caractères) et les context_ids appropriés
2. **Critères de sélection manuelle :**
   - Représentativité (issu d'un cluster dominant en volume)
   - Clarté et lisibilité de la formulation
   - Caractère illustratif des tendances identifiées (pas anecdotique)
   - Diversité des angles (ne pas sélectionner 3 verbatims sur le même sous-thème)
3. **Mention dans la fiche** des verbatims retenus avec indication du cluster d'origine

---

*Fichier de traçabilité généré automatiquement lors de la production de la Fiche Thématique Prévention.*
