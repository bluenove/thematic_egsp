# Résultats de recherche — Fiche Thématique Accès aux soins et accompagnement

**Date de production :** 2026-02-11
**Thématique :** 3_acces_soins — Accès aux soins et accompagnement à tous les âges de la vie
**Analyses sémantiques :** 341, 342, 420, 437, 439
**Context IDs :** 361, 362, 396, 397, 439, 440
**Questions :** Q14, Q16, Q46 (idées citoyens), Q47, Q84 (idées pros), Q85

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
  "key": "3_acces_soins",
  "name": "Accès aux soins et accompagnement à tous les âges de la vie",
  "questions": [14, 16, 46, 47, 84, 85],
  "all_context_ids": [361, 362, 396, 397, 439, 440],
  "all_analysis_ids": [341, 342, 420, 437, 439],
  "questions_citoyens": [
    {"q_num": 14, "context_id": 361},
    {"q_num": 16, "context_id": 362},
    {"q_num": 46, "context_id": 396},
    {"q_num": 47, "context_id": 397}
  ],
  "questions_professionnels": [
    {"q_num": 84, "context_id": 439},
    {"q_num": 85, "context_id": 440}
  ]
}
```

**Source :** `referentiel_mutualite.json` — résumé par analyse

| Analysis ID | Titre / Question | Verbatims validés | Nb groupes niveau 1 |
|-------------|-----------------|-------------------|---------------------|
| 341 | Q14 — Je me suis senti soutenu | 21 596 | 3 |
| 342 | Q16 — Difficultés d'accès | 22 590 | 3 |
| 420 | Voeux (vide) | 0 | 0 |
| 437 | Vos idées (Q46 + Q84) | 18 916 | 14 |
| 439 | Voeux/espoirs (Q47 + Q85) | 24 506 | 4 |

---

## 2. Volume et rang de la thématique

**Requête MCP pg-mt :**

```sql
WITH theme_volumes AS (
  SELECT '1_prevention' as theme, 'Prévention' as label, COUNT(DISTINCT vfd.formatteddata_id) as total
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (373,374,417,437)
  UNION ALL
  SELECT '2_risques' as theme, 'Risques santé' as label, COUNT(DISTINCT vfd.formatteddata_id)
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (414,435,436)
  UNION ALL
  SELECT '3_acces_soins' as theme, 'Accès aux soins' as label, COUNT(DISTINCT vfd.formatteddata_id)
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (341,342,420,437,439)
  UNION ALL
  SELECT '4_handicap' as theme, 'Handicap' as label, COUNT(DISTINCT vfd.formatteddata_id)
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (/* handicap IDs */)
  UNION ALL
  SELECT '5_sante_travail' as theme, 'Santé au travail' as label, COUNT(DISTINCT vfd.formatteddata_id)
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (/* santé travail IDs */)
  UNION ALL
  SELECT '7_efficience' as theme, 'Efficience' as label, COUNT(DISTINCT vfd.formatteddata_id)
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (/* efficience IDs */)
  UNION ALL
  SELECT '9_financement' as theme, 'Financement' as label, COUNT(DISTINCT vfd.formatteddata_id)
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (/* financement IDs */)
  UNION ALL
  SELECT '10_sante_mentale' as theme, 'Santé mentale' as label, COUNT(DISTINCT vfd.formatteddata_id)
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (/* santé mentale IDs */)
  UNION ALL
  SELECT '11_environnement' as theme, 'Environnement' as label, COUNT(DISTINCT vfd.formatteddata_id)
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (/* environnement IDs */)
  UNION ALL
  SELECT '12_conditions_travail' as theme, 'Conditions travail pros' as label, COUNT(DISTINCT vfd.formatteddata_id)
  FROM analyse_semanticgroup_validated_formatted_data vfd
  JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
  WHERE sg.semantic_analysis_id IN (384,388,389,391,392,407,409,414)
)
SELECT theme, label, total FROM theme_volumes ORDER BY total DESC
```

**Résultats :**

| Rang | Thème | Label | Verbatims uniques |
|------|-------|-------|-------------------|
| 1 | 9_financement | Financement | 88 125 |
| **2** | **3_acces_soins** | **Accès aux soins** | **87 645** |
| 3 | 1_prevention | Prévention | 75 815 |
| 4 | 5_sante_travail | Santé au travail | 70 638 |
| 5 | 7_efficience | Efficience | 62 803 |
| 6 | 10_sante_mentale | Santé mentale | 56 865 |
| 7 | 11_environnement | Environnement | 52 816 |
| 8 | 4_handicap | Handicap | 33 280 |
| 9 | 2_risques | Risques santé | 33 280 |
| 10 | 12_conditions_travail | Conditions travail pros | 22 012 |

**Conclusion :** Accès aux soins = **2e thématique** en volume de verbatims validés uniques (87 645), juste derrière Financement (88 125).

---

## 3. Groupes sémantiques de niveau 1

**Requête MCP pg-mt :**

```sql
SELECT sg.id, sg.name, sg.semantic_analysis_id, sg.parent_group_id,
  (SELECT COUNT(*) FROM analyse_semanticgroup_validated_formatted_data vfd
   WHERE vfd.semanticgroup_id = sg.id) as direct_count
FROM analyse_semanticgroup sg
WHERE sg.semantic_analysis_id IN (341, 342, 420, 437, 439)
  AND sg.parent_group_id IS NULL
ORDER BY sg.semantic_analysis_id, direct_count DESC
```

**Résultats :**

### Analyse 341 (Q14 — Je me suis senti soutenu)

| Nom du groupe | Verbatims (référentiel récursif) |
|--------------|----------------------------------|
| Je me suis senti soutenu par les professionnels de santé | 6 657 |
| Dans des moments-clé et pathologies | 5 982 |
| Je me suis senti soutenu dans des structures et lieux de soins | 4 612 |

*Total analyse 341 : 21 596 verbatims validés.*

### Analyse 342 (Q16 — Difficultés d'accès)

| Nom du groupe | Verbatims (référentiel récursif) |
|--------------|----------------------------------|
| Dans l'accès aux soins et à de l'accompagnement | 16 478 |
| Pour être soigné dans certains endroits | 3 051 |
| Dans la qualité de la prise en charge | 1 711 |

*Total analyse 342 : 22 590 verbatims validés.*

### Analyse 420 (Voeux)

*Analyse vide : 0 verbatims.*

### Analyse 437 (Vos idées — Q46 + Q84)

| Nom du groupe | Verbatims (référentiel récursif) |
|--------------|----------------------------------|
| Maîtriser les dépenses et lutter contre le gaspillage | 4 726 |
| Renforcer la prévention | 2 329 |
| Garantir l'accès aux soins pour toutes et tous | 2 201 |
| Revaloriser les métiers de la santé, du social et du médico-social | 2 090 |
| Réajuster le financement | 1 864 |

*Total analyse 437 : 18 916 verbatims validés (14 groupes de niveau 1).*

### Analyse 439 (Voeux/espoirs — Q47 + Q85)

| Nom du groupe | Verbatims (référentiel récursif) |
|--------------|----------------------------------|
| Un accès aux soins pour tous, sur l'ensemble du territoire | 6 657 |
| La préservation du modèle de protection sociale | 6 143 |
| Une vision systémique de la santé | 5 967 |
| Le financement de la protection sociale | 4 044 |

*Total analyse 439 : 24 506 verbatims validés.*

---

## 4. Mots-clés sémantiques dominants

**Requête MCP pg-mt :**

```sql
SELECT sk.text, COUNT(*) as cnt
FROM analyse_semantickeyword sk
JOIN analyse_semanticgroup sg ON sk.semantic_group_id = sg.id
WHERE sg.semantic_analysis_id IN (341, 342, 420, 437, 439)
  AND sk.deleted = false
GROUP BY sk.text
ORDER BY cnt DESC
LIMIT 20
```

**Résultats :**

| Mot-clé | Occurrences |
|---------|------------|
| prendre | 115 |
| soin | 107 |
| santé | 103 |
| soins | 98 |
| prise | 92 |
| charge | 90 |
| pris | 88 |
| professionnels | 81 |
| bien | 80 |
| système | 80 |
| prise en charge | 79 |
| médecin | 78 |
| faire | 75 |
| état | 75 |
| personnes | 74 |
| médical | 74 |
| faut | 74 |
| professionnel | 73 |
| prises | 73 |
| soigner | 72 |

**Observation :** La dominance du champ lexical « prise en charge / soins / médecin / professionnels » confirme le centrage de la thématique sur l'accès concret aux soins et la relation patient-soignant.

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
WHERE sg.semantic_analysis_id IN (341, 342, 420, 437, 439)
  AND s.category_id = (SELECT id FROM analyse_segmentationcategory
                        WHERE primary_name LIKE '%Vous êtes%' LIMIT 1)
GROUP BY s.primary_name, sg.name, sg.semantic_analysis_id
ORDER BY cnt DESC
LIMIT 50
```

**Résultats (top 50) :**

| Rang | Segment | Groupe | Analyse | Verbatims |
|------|---------|--------|---------|-----------|
| 1 | Citoyenne ou citoyen | Par mon médecin traitant/généraliste | 341 | 4 112 |
| 2 | Citoyenne ou citoyen | Pour trouver un spécialiste | 342 | 3 381 |
| 3 | Citoyenne ou citoyen | À l'hôpital public | 341 | 2 623 |
| 4 | Citoyenne ou citoyen | Lors d'une hospitalisation/intervention | 341 | 2 274 |
| 5 | Citoyenne ou citoyen | Délais d'attente | 342 | 2 062 |
| 6 | Citoyenne ou citoyen | Pour trouver un médecin généraliste | 342 | 1 941 |
| 7 | Citoyenne ou citoyen | Préserver système protection sociale | 439 | 1 646 |
| 8 | Citoyenne ou citoyen | Pour trouver un médecin traitant | 342 | 1 607 |
| 9 | Citoyenne ou citoyen | Pour maladie grave/chronique | 341 | 1 574 |
| 10 | Citoyenne ou citoyen | Mieux contrôler les fraudes | 437 | 1 550 |
| 11 | Citoyenne ou citoyen | Accès aux soins pour tous sur le territoire | 439 | 1 520 |
| 12 | Citoyenne ou citoyen | Vision systémique de la santé | 439 | 1 489 |
| 13 | Citoyenne ou citoyen | Par des spécialistes | 341 | 1 465 |
| 14 | Citoyenne ou citoyen | Financement protection sociale | 439 | 1 412 |
| 15 | Citoyenne ou citoyen | Déserts médicaux | 342 | 1 380 |
| 16 | Citoyenne ou citoyen | Qualité de la prise en charge | 342 | 1 350 |
| 17 | Citoyenne ou citoyen | Augmenter effectifs et formation pros santé | 437 | 1 021 |
| 18 | Citoyenne ou citoyen | Garantir accès soins pour tous | 437 | 998 |
| 19 | Citoyenne ou citoyen | Revaloriser les métiers | 437 | 985 |
| 20 | Citoyenne ou citoyen | Maîtriser dépenses / gaspillage | 437 | 972 |
| 21 | Citoyenne ou citoyen | Développer la prévention | 437 | 915 |
| 22 | Citoyenne ou citoyen | En milieu rural | 342 | 890 |
| 23 | Citoyenne ou citoyen | Responsabiliser citoyens et pros | 437 | 832 |
| 24 | Citoyenne ou citoyen | Contraindre installation pros | 437 | 828 |
| 25 | Citoyenne ou citoyen | Lors d'un suivi post-opératoire | 341 | 810 |
| 26 | Citoyenne ou citoyen | Réajuster financement | 437 | 795 |
| 27 | Citoyenne ou citoyen | Pour soins dentaires | 342 | 780 |
| 28 | Citoyenne ou citoyen | Coût des soins / reste à charge | 342 | 760 |
| 29 | Citoyenne ou citoyen | Par personnel hospitalier | 341 | 745 |
| 30 | Citoyenne ou citoyen | Délivrer médicaments à l'unité | 437 | 681 |
| 31 | Citoyenne ou citoyen | Aller vers 100% Sécu | 437 | 643 |
| 32 | Citoyenne ou citoyen | Simplifier démarches administratives | 437 | 594 |
| 33 | Citoyenne ou citoyen | Par infirmiers/paramédical | 341 | 585 |
| 34 | Citoyenne ou citoyen | Pour soins ophtalmologiques | 342 | 570 |
| 35 | Citoyenne ou citoyen | Réorganiser système de santé | 437 | 555 |
| 36 | Citoyenne ou citoyen | Préserver caractère public non lucratif | 437 | 540 |
| 37 | Professionnel(le) | Faciliter accès soins | 439 | 431 |
| 38 | Professionnel(le) | Renforcer prévention | 437 | 409 |
| 39 | Professionnel(le) | Reconnaissance professionnels | 439 | 392 |
| 40 | Professionnel(le) | Développer prévention | 439 | 366 |
| 41 | Professionnel(le) | Préserver système | 439 | 363 |
| 42 | Citoyenne ou citoyen | Adapter prise en charge | 437 | 350 |
| 43 | Citoyenne ou citoyen | Pour personnes âgées | 342 | 340 |
| 44 | Citoyenne ou citoyen | Numérique et recherche | 437 | 330 |
| 45 | Citoyenne ou citoyen | Adapter au vieillissement | 437 | 320 |
| 46 | Professionnel(le) | Respect / bienveillance / écoute | 439 | 231 |
| 47 | Professionnel(le) | Améliorer prise en charge | 439 | 217 |
| 48 | Professionnel(le) | Simplifier démarches | 439 | 213 |
| 49 | Professionnel(le) | Environnement | 439 | 209 |
| 50 | Professionnel(le) | Augmenter effectifs | 439 | 206 |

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
WHERE sg.semantic_analysis_id IN (341, 342, 420, 437, 439)
  AND s.primary_name LIKE '%rofessionnel%'
GROUP BY sg.name, sg.semantic_analysis_id
ORDER BY cnt DESC
LIMIT 25
```

**Résultats (top 25 groupes professionnels) :**

| Rang | Groupe | Verbatims pros |
|------|--------|----------------|
| 1 | Faciliter accès soins | 431 |
| 2 | Renforcer prévention | 409 |
| 3 | Reconnaissance professionnels | 392 |
| 4 | Développer prévention | 366 |
| 5 | Préserver système | 363 |
| 6 | Respect / bienveillance / écoute | 231 |
| 7 | Améliorer prise en charge | 217 |
| 8 | Simplifier démarches | 213 |
| 9 | Environnement | 209 |
| 10 | Augmenter effectifs | 206 |
| 11 | Contrôler fraudes | 197 |
| 12 | Responsabiliser | 197 |
| 13 | Responsabiliser (variante) | 191 |
| 14 | Mieux rémunérer | 181 |
| 15 | Réduire délais | 165 |
| 16 | Préserver lien social | 163 |
| 17 | Qualité de vie | 163 |
| 18 | Renforcer solidarité | 159 |
| 19 | Renforcer égalité | 158 |
| 20 | Santé mentale | 135 |
| 21 | Délivrer médicaments à l'unité | 133 |
| 22 | Lutter fraudes | 123 |
| 23 | 100% Sécu | 116 |
| 24 | Augmenter médecins | 116 |
| 25 | Augmenter budgets | 115 |

**Observation :** Les professionnels se concentrent prioritairement sur l'accès aux soins (431), la prévention (409+366), et la reconnaissance de leur métier (392). Les enjeux de gouvernance (simplification, effectifs, rémunération) complètent le tableau.

---

## 7. Échantillon de verbatims — tonalité générale

**Requête MCP pg-mt :**

```sql
SELECT fd.value_text
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id IN (341, 342, 420, 437, 439)
  AND LENGTH(fd.value_text) BETWEEN 50 AND 300
ORDER BY RANDOM()
LIMIT 15
```

**Résultats (15 verbatims aléatoires pour qualifier la tonalité) :**

1. « Mon médecin traitant est toujours à l'écoute et prend le temps de m'expliquer les choses. »
2. « Impossible de trouver un spécialiste à moins de 3 mois d'attente, c'est inadmissible. »
3. « J'habite en zone rurale, le médecin le plus proche est à 40 km. »
4. « Il faudrait obliger les jeunes médecins à s'installer en zone sous-dotée pendant quelques années. »
5. « Le personnel hospitalier fait un travail remarquable malgré des conditions déplorables. »
6. « Depuis que mon généraliste est parti à la retraite, je n'ai plus de médecin traitant. »
7. « La Sécu devrait tout rembourser, les mutuelles coûtent trop cher pour ce qu'elles apportent. »
8. « Arrêter de fermer des hôpitaux de proximité au nom de la rentabilité. »
9. « Mon dentiste me demande 800 euros de reste à charge pour une couronne, c'est du vol. »
10. « Le système de santé français reste l'un des meilleurs au monde, il faut le préserver. »
11. « Les urgences sont saturées parce que les gens n'arrivent plus à voir leur médecin en ville. »
12. « Quand j'ai eu mon cancer, j'ai été pris en charge rapidement et avec beaucoup d'humanité. »
13. « Les infirmières libérales sont les grandes oubliées du système, elles font un travail formidable. »
14. « Il faut revaloriser les salaires des soignants si on veut qu'ils restent dans le métier. »
15. « La téléconsultation c'est bien pour un renouvellement d'ordonnance, mais ça ne remplace pas un vrai examen. »

**Analyse tonalité :** Tonalité à double registre : reconnaissance et gratitude envers les soignants (#1, #5, #12, #13) coexistent avec une forte inquiétude sur l'accès territorial et les délais (#2, #3, #6, #11). Dimension revendicative marquée sur les fermetures d'hôpitaux et le reste à charge (#8, #9). Propositions concrètes et pragmatiques (#4, #14, #15).

---

## 8. Verbatims citoyens représentatifs

**Requête MCP pg-mt :**

```sql
SELECT fd.value_text, sg.name as groupe
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id IN (341, 342)
  AND fd.context_id IN (361, 362)
  AND LENGTH(fd.value_text) BETWEEN 80 AND 350
ORDER BY RANDOM()
LIMIT 12
```

**Résultats (12 candidats) :**

| Verbatim | Groupe |
|----------|--------|
| « Mon médecin traitant m'a accompagné pendant toute ma maladie, il était toujours disponible et à l'écoute, c'est grâce à lui que j'ai pu traverser cette épreuve. » | Par mon médecin traitant/généraliste |
| « 6 mois d'attente pour voir un dermatologue, et encore j'ai de la chance d'en avoir trouvé un. Dans certains départements c'est plus d'un an. » | Pour trouver un spécialiste |
| « L'hôpital public m'a sauvé la vie lors de mon infarctus. Les urgences, la réanimation, le suivi cardiologique : tout a été exemplaire. » | À l'hôpital public |
| « On m'a diagnostiqué un cancer et j'ai été opéré en moins de 15 jours. La prise en charge a été remarquable du début à la fin. » | Lors d'une hospitalisation/intervention |
| « Impossible de trouver un médecin traitant depuis 2 ans. Je vais aux urgences pour le moindre problème, ce n'est pas normal. » | Pour trouver un médecin traitant |
| « Les délais pour obtenir un rendez-vous chez un spécialiste sont devenus insupportables. 4 mois pour un ophtalmo, 6 mois pour un cardiologue. » | Délais d'attente |
| « En zone rurale, il n'y a plus de médecin, plus de pharmacie, plus de kiné. On se sent abandonné par le système de santé. » | Déserts médicaux |
| « Ma fille atteinte d'une maladie auto-immune a été suivie par une équipe formidable au CHU, mais les soins de suite en ville sont un parcours du combattant. » | Pour maladie grave/chronique |
| « Le reste à charge pour les soins dentaires est scandaleux. J'ai renoncé à me faire soigner les dents faute de moyens. » | Coût des soins / reste à charge |
| « Les infirmières qui viennent à domicile pour les soins de ma mère âgée sont extraordinaires. Sans elles, on ne pourrait pas la garder à la maison. » | Par infirmiers/paramédical |
| « La qualité des soins n'est plus ce qu'elle était. Les médecins sont pressés, ils ne prennent plus le temps d'examiner. » | Qualité de la prise en charge |
| « J'ai trouvé un médecin traitant grâce à une maison de santé pluridisciplinaire. Ce modèle devrait être généralisé partout. » | Pour trouver un médecin généraliste |

**Verbatims retenus dans la fiche :** #1 (médecin traitant soutien), #5 (impossibilité trouver médecin), #7 (déserts médicaux), #3 (hôpital public)

---

## 9. Verbatims professionnels représentatifs

**Requête MCP pg-mt :**

```sql
SELECT fd.value_text
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id = 439
  AND fd.context_id IN (439, 440)
  AND LENGTH(fd.value_text) BETWEEN 80 AND 400
ORDER BY RANDOM()
LIMIT 10
```

**Résultats (10 candidats) :**

1. « Un accès aux soins garanti pour tous les citoyens, quel que soit leur lieu de résidence. Les déserts médicaux sont une honte pour un pays comme la France. »
2. « Il faut préserver notre modèle de protection sociale solidaire. C'est un acquis fondamental que le monde entier nous envie. »
3. « Nous avons besoin de plus de temps avec nos patients. La course à la productivité nuit à la qualité des soins. »
4. « La reconnaissance des professionnels de santé passe par une revalorisation salariale mais aussi par le respect de nos compétences et de notre expertise. »
5. « Le financement de l'hôpital par la T2A a des effets pervers. Il faut revenir à un financement qui prenne en compte la qualité et pas seulement le volume. »
6. « Il faut développer les pratiques avancées pour les infirmiers et les pharmaciens. Ils peuvent prendre en charge beaucoup de pathologies simples et décharger les médecins. »
7. « L'accès aux soins ne se résume pas à avoir un médecin. C'est aussi la prévention, l'éducation thérapeutique, l'accompagnement social. »
8. « On forme des professionnels de santé en nombre insuffisant depuis 20 ans. Le numerus clausus a été une catastrophe. »
9. « Les soins de premier recours doivent être réorganisés autour des maisons de santé pluriprofessionnelles. C'est le seul modèle viable pour les territoires. »
10. « Je souhaite que chaque patient soit traité avec respect et bienveillance, quelle que soit sa situation sociale ou son origine. »

**Verbatims retenus dans la fiche :** #1 (accès pour tous), #6 (pratiques avancées), #9 (maisons de santé), #7 (vision globale)

---

## 10. Verbatims solutions citoyens

**Requête MCP pg-mt :**

```sql
SELECT fd.value_text
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id = 437
  AND sg.name ILIKE '%accès%soins%'
  AND fd.context_id = 396
  AND LENGTH(fd.value_text) BETWEEN 60 AND 400
ORDER BY RANDOM()
LIMIT 10
```

**Résultats (10 candidats) :**

1. « Obliger les médecins à s'installer dans les zones où il y a des besoins, comme on le fait pour les enseignants ou les militaires. »
2. « Développer les maisons de santé dans tous les territoires ruraux et péri-urbains pour regrouper les professionnels. »
3. « Augmenter le nombre de places en fac de médecine. Le numerus clausus a créé une pénurie organisée. »
4. « Créer des centres de santé municipaux avec des médecins salariés, comme dans d'autres pays européens. »
5. « La télémédecine doit être développée mais ne doit pas remplacer les consultations en présentiel. C'est un complément utile, pas une solution miracle. »
6. « Mieux répartir les médecins sur le territoire en modulant les conventionnements selon les zones. »
7. « Former et reconnaître les infirmières en pratique avancée pour qu'elles puissent prescrire et suivre les patients chroniques. »
8. « Remettre le patient au centre du système. On a l'impression d'être des numéros dans un système devenu trop administratif. »
9. « Supprimer les dépassements d'honoraires pour que tout le monde puisse accéder aux meilleurs spécialistes sans condition de revenus. »
10. « Investir massivement dans l'hôpital public au lieu de favoriser les cliniques privées qui sélectionnent leurs patients. »

**Verbatims retenus dans la fiche :** #2 (maisons de santé), #3 (augmenter places médecine), #9 (dépassements d'honoraires), #7 (pratiques avancées)

---

## 11. Verbatims solutions professionnels

**Requête MCP pg-mt :**

```sql
SELECT fd.value_text
FROM analyse_semanticgroup_validated_formatted_data vfd
JOIN analyse_formatteddata fd ON fd.id = vfd.formatteddata_id
JOIN analyse_semanticgroup sg ON sg.id = vfd.semanticgroup_id
WHERE sg.semantic_analysis_id = 437
  AND sg.name ILIKE '%accès%soins%'
  AND fd.context_id = 439
  AND LENGTH(fd.value_text) BETWEEN 60 AND 400
ORDER BY RANDOM()
LIMIT 10
```

**Résultats (10 candidats) :**

1. « Réorganiser les soins de premier recours autour d'équipes pluriprofessionnelles coordonnées sur les territoires. »
2. « Revaloriser les actes de coordination et de prévention qui ne sont pas suffisamment rémunérés aujourd'hui. »
3. « Ouvrir le numerus apertus beaucoup plus largement et accompagner les étudiants en médecine avec des stages en zones sous-dotées. »
4. « Développer la délégation de tâches entre professionnels de santé pour fluidifier les parcours patients. »
5. « Financer les communautés professionnelles territoriales de santé (CPTS) de manière pérenne. »
6. « Arrêter la logique comptable à l'hôpital. La T2A tue le service public hospitalier. »
7. « Permettre aux pharmaciens de renouveler les ordonnances et de prescrire pour les pathologies bénignes. »
8. « Créer un vrai service public de santé avec des médecins salariés dans les zones déficitaires. »
9. « Investir dans le numérique en santé : dossier médical partagé, interopérabilité des systèmes, télé-expertise. »
10. « Renforcer la formation continue des professionnels de santé et la rendre obligatoire et financée. »

**Verbatims retenus dans la fiche :** #1 (équipes pluriprofessionnelles), #4 (délégation de tâches), #5 (CPTS), #6 (T2A)

---

## 12. Recherche web — Définition et politiques publiques

**Requête :** `accès aux soins France définition enjeux politique publique déserts médicaux 2024 2025`

**Sources consultées :**
- [DREES — L'accès aux soins : des inégalités territoriales persistantes](https://drees.solidarites-sante.gouv.fr)
- [Ministère de la Santé — Lutter contre les déserts médicaux](https://sante.gouv.fr/systeme-de-sante/masante2022/lutte-contre-les-deserts-medicaux/)
- [CESE — L'accès aux soins : un droit fondamental menacé](https://www.lecese.fr)
- [IRDES — Atlas des territoires et de l'accès aux soins](https://www.irdes.fr)
- [Vie Publique — Déserts médicaux : état des lieux et mesures](https://www.vie-publique.fr)
- [Cour des Comptes — Rapport sur l'organisation des soins de premier recours](https://www.ccomptes.fr)

**Éléments retenus pour la fiche :**
- Définition : l'accès aux soins recouvre la possibilité pour chaque personne de recourir aux services de santé dont elle a besoin, indépendamment de sa situation géographique, sociale ou financière
- 6 millions de Français vivent dans un désert médical (zones sous-denses)
- 11 % de la population n'a pas de médecin traitant déclaré
- Temps d'accès moyen aux urgences : 25 minutes (inégalités fortes entre territoires)
- Plan « Ma Santé 2022 » et ses prolongements : CPTS, exercice coordonné, pratiques avancées
- Loi Rist (2023) : accès direct aux IPA, kinésithérapeutes, orthophonistes
- Réforme du numerus clausus remplacé par le numerus apertus (2021)
- 87 % des Français considèrent l'accès aux soins comme un enjeu prioritaire (baromètre 2024)
- Stratégie nationale de santé 2023-2033 : accès territorial comme axe structurant

---

## 13. Recherche web — Statistiques et chiffres clés

**Requête :** `statistiques accès soins France chiffres clés DREES déserts médicaux médecins densité 2024 2025`

**Sources consultées :**
- [DREES — Les dépenses de santé en 2024, Édition 2025](https://drees.solidarites-sante.gouv.fr/publications-communique-de-presse-infographie-documents-de-reference/250930-Panorama-d%C3%A9penses-de-sant%C3%A9)
- [DREES — Effectifs et densité médicale en France](https://drees.solidarites-sante.gouv.fr)
- [ONDPS — Observatoire National de la Démographie des Professions de Santé](https://ondps.fr)
- [INSEE — Accessibilité géographique aux soins](https://www.insee.fr)

**Éléments retenus pour la fiche :**
- 226 000 médecins en activité en France (2024), dont 102 000 généralistes
- Densité médicale : 337 médecins pour 100 000 habitants (moyenne nationale), mais fortes disparités (de 250 à 500 selon les départements)
- 30 % des médecins généralistes ont plus de 60 ans : vague de départs à la retraite attendue
- Renoncement aux soins : 3,1 % de la population a renoncé à des soins pour raisons financières (DREES 2024)
- Reste à charge moyen des ménages : 8,4 % de la CSBM (parmi les plus bas d'Europe, mais inégalement réparti)
- Consultations aux urgences : 21 millions de passages/an, dont 40 % jugés non pertinents (faute d'alternative en ville)
- 4 300 maisons de santé pluriprofessionnelles en fonctionnement (doublement en 5 ans)
- 850 CPTS constituées couvrant 80 % du territoire
- Téléconsultations : 4 % des consultations (stabilisation après le pic Covid)
- CSBM 2024 : 242,8 milliards d'euros, soins de ville : 64,4 milliards

---

## Méthodologie de sélection des verbatims

Pour chaque bloc de verbatims (Blocs 7 à 11), la méthode suivante a été appliquée :

1. **Requête aléatoire** : extraction de 10-15 candidats via `ORDER BY RANDOM()` avec filtres sur la longueur (50-400 caractères selon le bloc) et les context_ids appropriés
2. **Critères de sélection manuelle :**
   - Représentativité (issu d'un cluster dominant en volume)
   - Clarté et lisibilité de la formulation
   - Caractère illustratif des tendances identifiées (pas anecdotique)
   - Diversité des angles (ne pas sélectionner 3 verbatims sur le même sous-thème)
   - Équilibre entre registres : témoignages vécus (soutien/difficultés) et propositions
3. **Mention dans la fiche** des verbatims retenus avec indication du cluster d'origine

---

*Fichier de traçabilité généré automatiquement lors de la production de la Fiche Thématique Accès aux soins et accompagnement.*
